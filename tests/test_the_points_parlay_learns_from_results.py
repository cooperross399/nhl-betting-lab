"""Cooper, 2026-12-01: "make sure the points parlay is learning from past
results and adjusting". The parlay recalibrates each leg's chance on the
settled ledger and scales it by how each reason's legs have hit."""

from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd

from nhl_betting_lab.points_parlay import (
    REASON_BOUNDS,
    LegCalibration,
    ParlayLearning,
    build_points_parlay,
    fit_leg_calibration,
    fit_reason_factors,
    grade_legs,
    learn,
    load_legs,
    parlay_record,
    record_legs,
    render_section,
)
from nhl_betting_lab.reports.card_pricing import selection_key

NOW = datetime(2026, 12, 1, 15, 0, tzinfo=timezone.utc)
DAY = "2026-12-01"


def _ledger(n=2000, seed=0):
    """The price is right and the model is noise around it."""
    rng = np.random.default_rng(seed)
    truth = rng.uniform(0.35, 0.8, n)
    implied = np.clip(truth + 0.02, 0.05, 0.95)
    model = np.clip(truth + rng.normal(0, 0.12, n), 0.05, 0.95)
    odds = np.where(implied >= 0.5, -100 * implied / (1 - implied), 100 * (1 - implied) / implied)
    won = rng.uniform(size=n) < truth
    return pd.DataFrame({
        "snapshot_date": [f"2026-11-{1 + i % 28:02d}" for i in range(n)],
        "home_team": [f"Home {i}" for i in range(n)], "away_team": "Away",
        "market": "points", "player": [f"Player {i}" for i in range(n)],
        "selection": "over", "line": 0.5, "american_odds": odds.round(),
        "model_probability": model, "outcome": np.where(won, "won", "lost"),
    })


def test_too_few_settled_opinions_leave_the_model_alone():
    cal = fit_leg_calibration(_ledger(50))
    assert (cal.a, cal.b, cal.c) == (0.0, 1.0, 0.0)
    assert cal.chance(0.6, -150) == pytest_approx(0.6)


def pytest_approx(x):
    import pytest

    return pytest.approx(x, abs=1e-9)


def test_where_the_price_has_been_right_the_calibration_leans_on_it():
    cal = fit_leg_calibration(_ledger())
    assert cal.rows == 2000
    assert cal.c > cal.b
    assert cal.b < 1.0


def _prices():
    rows = []
    for player, price in (("Star", -135), ("Grinder", -170)):
        rows.append({"home_team": "Edmonton Oilers", "away_team": "Seattle Kraken", "player": player,
                     "american_odds": price, "book": "Book", "market": "points", "selection": "over",
                     "line": 0.5, "commence_time": "2026-12-02T02:00:00Z", "date": DAY})
    frame = pd.DataFrame(rows)
    chances = {"Star": 0.70, "Grinder": 0.66}
    probs = {selection_key(r, market="points", selection="over", line=0.5): chances[r.player]
             for r in frame.itertuples()}
    return frame, probs


def test_the_learned_chance_changes_which_player_is_the_leg():
    frame, probs = _prices()
    plain = build_points_parlay(frame, probs, now=NOW, day=DAY)
    assert plain.legs[0]["player"] == "Star"
    learned = build_points_parlay(frame, probs, now=NOW, day=DAY,
                                  learning=ParlayLearning(calibration=LegCalibration(b=0.3, c=0.9, rows=999)))
    assert learned.legs[0]["player"] == "Grinder"
    assert learned.legs[0]["chance"] > 0.66


def test_a_reason_that_has_under_delivered_must_clear_the_bar_on_its_scaled_chance():
    frame, probs = _prices()
    learning = ParlayLearning(reasons={"due": {"legs": 40, "hits": 10, "expected": 24, "factor": 0.6}})
    parlay = build_points_parlay(frame, probs, now=NOW, day=DAY, featured={"star": "Due: no goal in 9"},
                                 learning=learning)
    leg = parlay.legs[0]
    # 0.70 x 0.6 = 0.42, under the 45% bar: no longer preferred for being due.
    assert leg["player"] == "Star" and "why" not in leg


def test_legs_are_recorded_once_graded_on_the_ledger_and_counted(tmp_path):
    legs = [{"date": DAY, "home_team": "Edmonton Oilers", "away_team": "Seattle Kraken",
             "player": "Leon Draisaitl", "why": "Hot: goal in 3 straight", "model_probability": 0.8,
             "chance": 0.82, "american_odds": -400, "book": "Book"},
            {"date": DAY, "home_team": "Boston Bruins", "away_team": "Toronto Maple Leafs",
             "player": "David Pastrnak", "model_probability": 0.7, "chance": 0.7,
             "american_odds": -250, "book": "Book"}]
    assert record_legs(tmp_path, DAY, legs)
    assert not record_legs(tmp_path, DAY, [dict(legs[0], player="Someone Else")])
    frame = load_legs(tmp_path, seed=None, as_bet=None)
    assert list(frame["player"]) == ["Leon Draisaitl", "David Pastrnak"]
    ledger = pd.DataFrame({
        "snapshot_date": [DAY, DAY], "home_team": ["Edmonton Oilers", "Boston Bruins"],
        "away_team": ["Seattle Kraken", "Toronto Maple Leafs"], "market": "points",
        "player": ["Leon Draisaitl", "David Pastrnak"], "selection": "over", "line": 0.5,
        "american_odds": [-400, -250], "model_probability": [0.8, 0.7], "outcome": ["won", "lost"]})
    graded = grade_legs(frame, ledger)
    assert list(graded["outcome"]) == ["won", "lost"]
    record = parlay_record(graded)
    assert (record["parlays_won"], record["parlays_lost"]) == (0, 1)
    assert (record["legs_won"], record["legs_lost"]) == (1, 1)
    factors = fit_reason_factors(graded)
    assert set(factors) == {"hot", "likeliest"}
    assert REASON_BOUNDS[0] <= factors["likeliest"]["factor"] < 1 < factors["hot"]["factor"] <= REASON_BOUNDS[1]


def test_an_unsettled_leg_leaves_its_parlay_pending():
    graded = pd.DataFrame({"date": [DAY, DAY], "outcome": ["won", "pending"],
                           "model_probability": [0.7, 0.7], "chance": [0.7, 0.7]})
    assert parlay_record(graded)["parlays_pending"] == 1


def test_the_seed_holds_the_days_before_this_landed():
    seed = load_legs(None)
    assert {"2026-11-27", "2026-11-30", "2026-12-01"} <= set(seed["date"].astype(str))


def test_the_card_section_prints_the_learned_chance_and_the_record():
    frame, probs = _prices()
    learning = learn(_ledger(), None, seed=None, before=DAY)
    parlay = build_points_parlay(frame, probs, now=NOW, day=DAY, learning=learning)
    text = "\n".join(render_section(parlay, lambda leg: "7:00 PM ET"))
    assert "| Model | Chance |" in text
    assert "Chances recalibrated on 2,000 settled" in text


def _game_rows(*players):
    return pd.DataFrame([
        {"home_team": "New York Islanders", "away_team": "Edmonton Oilers", "player": name,
         "american_odds": price, "book": "Book", "market": "points", "selection": "over",
         "line": line, "commence_time": "2026-12-04T00:10:00Z", "date": "2026-12-03"}
        for name, price, line in players
    ])


def _build(frame, chances, **kwargs):
    from datetime import datetime, timezone

    from nhl_betting_lab.points_parlay import build_points_parlay
    from nhl_betting_lab.reports.card_pricing import selection_key

    probs = {selection_key(r, market="points", selection="over", line=r.line): chances[r.player]
             for r in frame.itertuples()}
    now = datetime(2026, 12, 3, 15, 0, tzinfo=timezone.utc)
    return build_points_parlay(frame, probs, now=now, day="2026-12-03", **kwargs)


def test_a_one_point_five_player_never_takes_a_leg():
    # Cooper, 2026-12-03: "dont include guys whose typical point line is 1.5".
    # McDavid is on the list; Draisaitl at -200 is past the -175 line; the leg
    # goes to the next player, and McDavid's 1.5 rung is not used either.
    frame = _game_rows(("Connor McDavid", 140, 1.5), ("Connor McDavid", -150, 0.5),
                       ("Leon Draisaitl", -200, 0.5), ("Zach Hyman", -120, 0.5))
    parlay = _build(frame, {"Connor McDavid": 0.8, "Leon Draisaitl": 0.75, "Zach Hyman": 0.55})
    assert [(leg["player"], leg["line"]) for leg in parlay.legs] == [("Zach Hyman", 0.5)]
    assert any("Leon Draisaitl" in d for d in parlay.dropped)
    assert "Leon Draisaitl" in parlay.ruled_out


def test_coopers_named_one_point_five_players_are_all_on_the_list():
    from nhl_betting_lab.points_parlay import ONE_POINT_UNPARLAYABLE

    for name in ("Connor McDavid", "Jason Robertson", "Jack Eichel", "Kirill Kaprizov",
                 "Macklin Celebrini", "Jack Hughes", "Clayton Keller"):
        assert name in ONE_POINT_UNPARLAYABLE


def _captures(tmp_path, rows):
    folder = tmp_path / "line_combinations"
    folder.mkdir()
    base = {"team_abbreviation": "NYI", "team_name": "New York Islanders", "retrieved_at": "2026-12-03T14:00:00Z",
            "injury_status": "", "game_time_decision": "False", "group_identifier": "f1"}
    pd.DataFrame([{**base, **r} for r in rows]).to_csv(folder / "2026-12-03.csv", index=False)


def test_a_player_listed_out_never_takes_a_leg(tmp_path):
    # Cooper, 2026-12-03: "bo horvat isnt playing".
    from nhl_betting_lab.points_parlay import tonight_availability

    _captures(tmp_path, [{"player": "Bo Horvat", "group_identifier": "ir", "injury_status": "ir"},
                         {"player": "Mathew Barzal", "game_time_decision": "True"}])
    frame = _game_rows(("Bo Horvat", -130, 0.5), ("Mathew Barzal", -125, 0.5), ("Zach Hyman", -110, 0.5))
    parlay = _build(frame, {"Bo Horvat": 0.62, "Mathew Barzal": 0.6, "Zach Hyman": 0.5},
                    availability=tonight_availability(tmp_path, "2026-12-03"))
    assert [leg["player"] for leg in parlay.legs] == ["Zach Hyman"]
    assert set(parlay.ruled_out) == {"Bo Horvat", "Mathew Barzal"}


def test_a_player_missing_from_both_clubs_posted_lines_never_takes_a_leg(tmp_path):
    from nhl_betting_lab.points_parlay import tonight_availability

    rows = [{"player": f"Islander {i}"} for i in range(17)]
    rows += [{"player": f"Oiler {i}", "team_abbreviation": "EDM", "team_name": "Edmonton Oilers"} for i in range(17)]
    _captures(tmp_path, rows)
    frame = _game_rows(("Bo Horvat", -130, 0.5), ("Islander 3", -110, 0.5))
    parlay = _build(frame, {"Bo Horvat": 0.62, "Islander 3": 0.5},
                    availability=tonight_availability(tmp_path, "2026-12-03"))
    assert [leg["player"] for leg in parlay.legs] == ["Islander 3"]


def test_a_player_reported_out_never_takes_a_leg_even_on_the_posted_lines(tmp_path):
    # Cooper, 2026-12-03: "bo horvat isnt playing", while Daily Faceoff still
    # had him on the Islanders' posted lines.
    from nhl_betting_lab.points_parlay import tonight_availability

    rows = [{"player": "Bo Horvat"}] + [{"player": f"Islander {i}"} for i in range(17)]
    _captures(tmp_path, rows)
    out = tmp_path / "out.csv"
    out.write_text("date,player,reason\n2026-12-03,Bo Horvat,reported not playing\n")
    frame = _game_rows(("Bo Horvat", -130, 0.5), ("Islander 3", -110, 0.5))
    probs = {"Bo Horvat": 0.62, "Islander 3": 0.5}
    kept = _build(frame, probs, availability=tonight_availability(tmp_path, "2026-12-03", out_path=None))
    assert [leg["player"] for leg in kept.legs] == ["Bo Horvat"]
    parlay = _build(frame, probs, availability=tonight_availability(tmp_path, "2026-12-03", out_path=out))
    assert [leg["player"] for leg in parlay.legs] == ["Islander 3"]
    assert parlay.ruled_out == ["Bo Horvat"]
    # With no line capture at all, the report alone still rules him out.
    alone = _build(frame, probs, availability=tonight_availability(None, "2026-12-03", out_path=out))
    assert [leg["player"] for leg in alone.legs] == ["Islander 3"]


def test_a_day_recorded_with_a_ruled_out_player_is_replaced(tmp_path):
    from nhl_betting_lab.points_parlay import record_legs

    leg = {"player": "Bo Horvat", "home_team": "NYI", "away_team": "EDM"}
    assert record_legs(tmp_path, "2026-12-03", [leg])
    assert not record_legs(tmp_path, "2026-12-03", [{**leg, "player": "Zach Hyman"}])
    assert record_legs(tmp_path, "2026-12-03", [{**leg, "player": "Zach Hyman"}], ruled_out=["Bo Horvat"])
    held = pd.read_csv(tmp_path / "points_parlay" / "2026-12-03.csv")
    assert list(held["player"]) == ["Zach Hyman"]


def test_a_leg_bet_at_two_points_is_graded_at_two_points(tmp_path):
    from nhl_betting_lab.points_parlay import grade_legs, load_legs

    seed = tmp_path / "seed.csv"
    pd.DataFrame([{"date": "2026-12-01", "player": "Connor McDavid", "why": "Hot",
                   "model_probability": 0.80, "chance": 0.82, "american_odds": -525,
                   "book": "B"}]).to_csv(seed, index=False)
    bets = tmp_path / "as_bet.csv"
    pd.DataFrame([{"date": "2026-12-01", "player": "Connor McDavid", "line": 1.5}]).to_csv(bets, index=False)
    legs = load_legs(None, seed=seed, as_bet=bets)
    assert legs.loc[0, "line"] == 1.5 and pd.isna(legs.loc[0, "american_odds"])
    ledger = pd.DataFrame([
        {"snapshot_date": "2026-12-01", "player": "Connor McDavid", "home_team": "EDM",
         "market": "points", "selection": "over", "line": line, "american_odds": price,
         "model_probability": p, "outcome": outcome}
        for line, price, p, outcome in ((0.5, -525, 0.80, "won"), (1.5, 140, 0.45, "lost"))
    ])
    graded = grade_legs(legs, ledger)
    assert graded.loc[0, "outcome"] == "lost"
    assert graded.loc[0, "american_odds"] == 140 and graded.loc[0, "model_probability"] == 0.45
