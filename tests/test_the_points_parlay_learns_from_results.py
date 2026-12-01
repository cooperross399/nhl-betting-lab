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
    for player, price in (("Star", 150), ("Grinder", -300)):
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
             "player": "Connor McDavid", "why": "Hot: goal in 3 straight", "model_probability": 0.8,
             "chance": 0.82, "american_odds": -400, "book": "Book"},
            {"date": DAY, "home_team": "Boston Bruins", "away_team": "Toronto Maple Leafs",
             "player": "David Pastrnak", "model_probability": 0.7, "chance": 0.7,
             "american_odds": -250, "book": "Book"}]
    assert record_legs(tmp_path, DAY, legs)
    assert not record_legs(tmp_path, DAY, [dict(legs[0], player="Someone Else")])
    frame = load_legs(tmp_path, seed=None)
    assert list(frame["player"]) == ["Connor McDavid", "David Pastrnak"]
    ledger = pd.DataFrame({
        "snapshot_date": [DAY, DAY], "home_team": ["Edmonton Oilers", "Boston Bruins"],
        "away_team": ["Seattle Kraken", "Toronto Maple Leafs"], "market": "points",
        "player": ["Connor McDavid", "David Pastrnak"], "selection": "over", "line": 0.5,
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
