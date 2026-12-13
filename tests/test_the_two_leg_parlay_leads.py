"""Cooper, 2026-12-13: lead the points parlay with the 2-leg play ("yes"),
keeping the full parlay ("no i want the full parlay still") and the 3-leg."""

from __future__ import annotations

import pandas as pd

from nhl_betting_lab import points_parlay


def _legs():
    return [{"player": n, "american_odds": -150, "model_probability": c, "chance": c, "line": 0.5,
             "home_team": f"H{n}", "away_team": f"A{n}", "book": "X", "why": "likeliest scorer",
             "commence_time": "2026-12-13T23:00:00Z", "date": "2026-12-13"}
            for n, c in (("A", 0.7), ("B", 0.5), ("C", 0.65), ("D", 0.6))]


def test_the_two_leg_play_comes_before_the_full_parlay_and_the_three_leg():
    text = "\n".join(points_parlay.render_section(points_parlay.PointsParlay(legs=_legs()),
                                                  lambda _l: "7:00 PM"))
    two = text.index("Suggested play, 2 legs")
    full_table = text.index("| Game | Puck drop |")
    full_total = text.index("4 legs. Combined")
    short = text.index("Short version, 3 legs")
    assert two < full_table < full_total < short
    assert "Full parlay, one leg a game" in text


def test_the_learning_leads_with_the_two_leg_record_and_keeps_the_full_one():
    g = pd.DataFrame([{"date": "2026-12-01", "player": p, "why": "likeliest scorer", "line": 0.5,
                       "american_odds": -150, "model_probability": c, "chance": c, "outcome": out}
                      for p, c, out in (("A", 0.7, "won"), ("B", 0.65, "won"), ("C", 0.6, "lost"))])
    rec = points_parlay.parlay_record(g)
    lines = "\n".join(points_parlay.render_learning(points_parlay.ParlayLearning(record=rec)))
    assert lines.index("Suggested play (2 legs") < lines.index("Full parlay so far: 0-1")
