"""The card's "Last night" recap and the weekly review's home/away table
(2026-12-08)."""

from __future__ import annotations

import pandas as pd

from nhl_betting_lab import last_night, weekly_review
from nhl_betting_lab.reports.gameday_card import GamedayCard, render_card


def _card(generated: str, rows: list[str]) -> str:
    return "\n".join([
        "# NHL gameday card",
        "",
        f"- Generated: {generated}",
        "",
        "## Best bets",
        "",
        "| Game | Starts | Market | Selection | Model | Edge | Price | Bet down to | Book | Units |",
        "|:-----|:-------|:-------|:----------|------:|-----:|------:|------------:|:-----|------:|",
        *rows,
        "",
        "## Leans",
        "",
    ])


CARDS = [
    _card("2026-12-06T14:40:00+00:00", [
        "| Anaheim Ducks @ Ottawa Senators | Dec 6 | `moneyline` | away | 47% | +10% | +150 | +145 | X | 1 |",
    ]),
    _card("2026-12-07T14:40:00+00:00", [
        "| Anaheim Ducks @ Ottawa Senators | Dec 7 | `moneyline` | away | 47% | +10% | +166 | +160 | X | 1 |",
        "| Philadelphia Flyers @ Winnipeg Jets | Dec 7 | `puck_line` | away +1.5 | 70% | +9% | -150 | -155 | X | 1.5 |",
        "| Philadelphia Flyers @ Winnipeg Jets | Dec 7 | `shots_on_goal` | Travis Konecny under 3.5 | 60% | +11% | +100 | -105 | X | 1 |",
    ]),
]

LEDGER = pd.DataFrame([
    {"snapshot_date": "2026-12-06", "home_team": "Ottawa Senators", "away_team": "Anaheim Ducks",
     "market": "moneyline", "player": "", "selection": "away", "line": None, "outcome": "lost"},
    {"snapshot_date": "2026-12-07", "home_team": "Ottawa Senators", "away_team": "Anaheim Ducks",
     "market": "moneyline", "player": "", "selection": "away", "line": None, "outcome": "won"},
    {"snapshot_date": "2026-12-07", "home_team": "Winnipeg Jets", "away_team": "Philadelphia Flyers",
     "market": "puck_line", "player": "", "selection": "away", "line": 1.5, "outcome": "lost"},
])


def test_last_night_lists_yesterdays_best_bets_with_results():
    payload = last_night.build(CARDS, today="2026-12-08", ledger=LEDGER)
    assert payload["day"] == "2026-12-07"
    picks = {p["pick"]: p for p in payload["picks"]}
    assert picks["Anaheim Ducks to win"]["result"] == "won"
    assert round(picks["Anaheim Ducks to win"]["units"], 2) == 1.66
    assert picks["Philadelphia Flyers +1.5"]["result"] == "lost"
    assert picks["Philadelphia Flyers +1.5"]["units"] == -1.5
    # No ledger row and no logs: not settled, never guessed.
    assert picks["Travis Konecny Under 3.5 shots on goal"]["result"] == "not settled yet"
    assert payload["season"] == {"won": 1, "lost": 2, "push": 0, "units": -0.84, "bets": 3}
    text = "\n".join(last_night.render(payload))
    assert "Best bets on 2026-12-07: 1-1, +0.16u at the card's stakes." in text
    assert "Season best bets: 1-2, -0.84u" in text


def test_a_day_with_no_best_bets_says_so():
    cards = CARDS + [_card("2026-12-08T14:40:00+00:00", [])]
    text = "\n".join(last_night.render(last_night.build(cards, today="2026-12-09", ledger=LEDGER)))
    assert "No best bets were listed on 2026-12-08." in text


def test_no_history_means_no_section():
    assert last_night.render(last_night.build([], today="2026-12-08", ledger=LEDGER)) == []


def test_the_recap_sits_at_the_top_of_the_card_and_is_not_a_best_bet():
    card = GamedayCard(generated_at="2026-12-08T14:40:00+00:00")
    card.last_night = last_night.render(last_night.build(CARDS, today="2026-12-08", ledger=LEDGER))
    text = render_card(card)
    assert text.index("## Last night") < text.index("- Unit size") + 200
    from nhl_betting_lab import pick_timing

    # Yesterday's picks in the recap are never read back as today's best bets.
    assert pick_timing.parse_best_bets(text) == []


def test_the_weekly_review_splits_team_picks_by_home_and_away():
    rows = []
    for i, day in enumerate(["2026-11-01", "2026-11-02", "2026-11-20", "2026-11-21"] * 12):
        for venue, units in (("home", -1.0), ("away", 0.9)):
            rows.append({"day": day, "game": f"{day}|{i}", "market": "moneyline", "side": venue,
                         "selection": venue, "american_odds": -110.0, "edge": 0.05, "units": units})
        rows.append({"day": day, "game": f"{day}|{i}", "market": "total_goals", "side": "over",
                     "selection": "over", "american_odds": -110.0, "edge": 0.05, "units": 5.0})
    venues = {r["venue"]: r for r in weekly_review.venue_trends(pd.DataFrame(rows), "2026-11-15")}
    assert set(venues) == {"home", "away"}
    assert venues["home"]["flag"] == "loses in both halves"
    assert venues["away"]["flag"] == "wins in both halves"
    assert round(venues["away"]["units"], 1) == round(0.9 * 48, 1)


def _legs():
    rows = []
    for player, chance, price in (("Alpha One", 0.80, -250), ("Bravo Two", 0.75, -200),
                                  ("Charlie Three", 0.70, -180), ("Delta Four", 0.60, -130)):
        rows.append({"date": "2026-12-07", "commence_time": "", "home_team": "Ottawa Senators",
                     "away_team": "Anaheim Ducks", "player": player, "why": "likeliest scorer",
                     "model_probability": chance, "chance": chance, "american_odds": price,
                     "book": "X", "line": 0.5})
    return pd.DataFrame(rows)


def _point_rows(outcomes):
    return pd.DataFrame([
        {"snapshot_date": "2026-12-07", "home_team": "Ottawa Senators", "away_team": "Anaheim Ducks",
         "market": "points", "player": player, "selection": "over", "line": 0.5,
         "american_odds": -150, "model_probability": 0.6, "outcome": outcome}
        for player, outcome in outcomes.items()
    ])


def test_last_night_recaps_the_points_parlay_and_its_short_versions():
    ledger = _point_rows({"Alpha One": "won", "Bravo Two": "won",
                          "Charlie Three": "won", "Delta Four": "lost"})
    recap = last_night.parlay_recap(_legs(), today="2026-12-08", ledger=ledger)
    assert recap["day"] == "2026-12-07"
    assert recap["full"]["result"] == "lost" and recap["full"]["legs_won"] == 3
    assert recap["short"][2]["result"] == "won" and recap["short"][3]["result"] == "won"
    text = "\n".join(last_night.render({"day": None, "parlay": recap}))
    assert "## Last night" in text
    assert "**Points parlay on 2026-12-07** (4 legs)" in text and ": lost, " in text
    assert "3 of 4 legs hit" in text
    assert "Missed: Delta Four." in text
    assert "The 2-leg version" in text and "The 3-leg version" in text


def test_an_unsettled_parlay_is_never_guessed():
    recap = last_night.parlay_recap(_legs(), today="2026-12-08", ledger=_point_rows({}))
    assert recap["full"]["result"] == "pending"
    text = "\n".join(last_night.render_parlay(recap))
    assert "not settled yet" in text and "no leg settled" in text


def test_the_parlay_recap_rides_under_the_best_bets():
    ledger = pd.concat([LEDGER, _point_rows({"Alpha One": "won", "Bravo Two": "won",
                                             "Charlie Three": "won", "Delta Four": "won"})])
    payload = last_night.build(CARDS, today="2026-12-08", ledger=ledger)
    payload["parlay"] = last_night.parlay_recap(_legs(), today="2026-12-08", ledger=ledger)
    text = "\n".join(last_night.render(payload))
    assert text.index("Season best bets") < text.index("Points parlay on 2026-12-07")
    assert ": won, +" in text and "4 of 4 legs hit" in text
    assert last_night.parlay_recap(_legs(), today="2026-12-07", ledger=ledger) is None


# Cooper, 2026-12-09, "all 4": last night's Due List and Hot List on the card.
def test_last_night_recaps_the_hot_list_from_its_recorded_file(tmp_path):
    from test_the_drought_forward_record import GAMES, LOGS, NAMES, listed

    from nhl_betting_lab import drought_forward

    rows = [listed(1, "Assist Man", "assists", 170), listed(3, "Test Scorer", "goals", 210, home="WPG", away="MTL",
                                                             team="WPG"),
            listed(8, "Late Game", "goals", 150, home="TOR", away="BOS", team="TOR")]
    note = drought_forward.record_list(rows, "2026-10-08", processed_dir=tmp_path, dirname="hot_list",
                                       ledger_filename=None)
    assert "3 row(s) recorded" in note and (tmp_path / "hot_list" / "2026-10-08.csv").is_file()
    recap = last_night.list_recap(tmp_path / "hot_list", name="Hot List", today="2026-10-09", logs=LOGS,
                                  games=GAMES, team_names=NAMES)
    assert recap["day"] == "2026-10-08"
    assert (recap["hits"], recap["settled"], recap["pending"]) == (1, 2, 1)
    # Assist Man won at +170 (1u), Test Scorer lost at +210 (0.6u): +1.70 - 0.60.
    assert abs(recap["units"] - 1.10) < 1e-9
    text = "\n".join(last_night.render({"day": None, "lists": [recap]}))
    assert "## Last night" in text
    assert "**Hot List on 2026-10-08**: 1 of 2 hit, +1.10u at the tracked sizes (1 not settled yet)." in text
    assert "Hit: Assist Man (1+ assist, +170)." in text
    assert last_night.list_recap(tmp_path / "hot_list", name="Hot List", today="2026-10-08", logs=LOGS,
                                 games=GAMES, team_names=NAMES) is None


def test_a_list_with_nothing_settled_says_so_and_rides_under_the_best_bets(tmp_path):
    from test_the_drought_forward_record import NAMES, listed

    from nhl_betting_lab import drought_forward

    drought_forward.record_list([listed(1, "Assist Man", "goals", 170)], "2026-12-07", processed_dir=tmp_path)
    recap = last_night.list_recap(tmp_path / "drought_list", name="Due List", today="2026-12-08",
                                  logs=pd.DataFrame(), games=pd.DataFrame(), team_names=NAMES)
    assert recap["settled"] == 0 and recap["pending"] == 1
    payload = last_night.build(CARDS, today="2026-12-08", ledger=LEDGER)
    payload["lists"] = [recap]
    text = "\n".join(last_night.render(payload))
    assert text.index("Season best bets") < text.index("**Due List on 2026-12-07**: 1 listed, none settled yet.")
