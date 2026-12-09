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
