"""Cooper, 2026-12-08: "all", on five proposals:

1. A suggested 2-leg points parlay (each night's two highest-chance legs),
   on the card and tracked on the Record page.
2. The site calls a game total only at a 4% edge, from 2026-12-09; earlier
   nights keep their every-game grading.
3. Layer Scoring splits the starting-goalie layer by market, so the totals
   can be read alone.
4. The Record page says what a moved price could have cost the best bets
   (each at its "bet down to" price).
5. Layer Scoring takes a window, for the Dec 21 re-check of the lineup layer.
"""

from __future__ import annotations

import importlib.util
import json
from datetime import date
from pathlib import Path

import pandas as pd

from nhl_betting_lab import layer_scorecard, points_parlay
from nhl_betting_lab.config import PROJECT_ROOT


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bsj = _load("bsj_next_five", "web/build_site_json.py")


# 1 -------------------------------------------------------------------------

def test_the_suggested_parlay_is_the_two_highest_chances():
    assert points_parlay.TWO_LEGS == 2
    legs = [{"player": n, "american_odds": -150, "model_probability": c, "chance": c, "line": 0.5,
             "home_team": "H", "away_team": "A", "book": "X", "why": "likeliest scorer"}
            for n, c in (("A", 0.7), ("B", 0.5), ("C", 0.65), ("D", 0.6))]
    two = points_parlay.short_parlay(legs, points_parlay.TWO_LEGS)
    assert [leg["player"] for leg in two] == ["A", "C"]
    text = "\n".join(points_parlay.render_section(points_parlay.PointsParlay(legs=legs), lambda _l: "7:00 PM"))
    assert "Suggested play, 2 legs" in text and text.index("Suggested play") < text.index("Short version")


def test_the_record_counts_the_two_leg_parlay():
    g = pd.DataFrame([{"date": "2026-12-01", "player": p, "why": "likeliest scorer", "line": 0.5,
                       "american_odds": -150, "model_probability": c, "chance": c, "outcome": out}
                      for p, c, out in (("A", 0.7, "won"), ("B", 0.65, "won"), ("C", 0.6, "lost"))])
    rec = points_parlay.parlay_record(g)
    assert rec["two"]["won"] == 1 and rec["two"]["lost"] == 0 and rec["two"]["units"] > 0
    lines = "\n".join(points_parlay.render_learning(points_parlay.ParlayLearning(record=rec)))
    assert "Suggested play (2 legs" in lines


def test_the_site_tracks_the_two_leg_parlay(tmp_path, monkeypatch):
    folder = tmp_path / "points_parlay"
    folder.mkdir()
    rows = [("A One", 0.7), ("B Two", 0.65), ("C Three", 0.6), ("D Four", 0.5)]
    pd.DataFrame([{"date": "2026-12-01", "home_team": "H", "away_team": "A", "player": p, "why": "likeliest scorer",
                   "model_probability": c, "chance": c, "american_odds": -150, "book": "X", "line": 0.5}
                  for p, c in rows]).to_csv(folder / "2026-12-01.csv", index=False)
    pd.DataFrame([{"snapshot_date": "2026-12-01", "home_team": "H", "away_team": "A", "market": "points",
                   "player": p, "selection": "over", "line": 0.5, "american_odds": -150, "model_probability": c,
                   "outcome": "lost" if p == "C Three" else "won"} for p, c in rows]
                 ).to_csv(tmp_path / "forward_evidence.csv", index=False)
    monkeypatch.setattr(points_parlay.load_legs, "__defaults__", (tmp_path / "none.csv", tmp_path / "none.csv"))
    groups = {r["group"]: r for r in bsj.parlay_tracker_rows(tmp_path)}
    assert groups["parlay2"]["result"] == "win" and groups["parlay3"]["result"] == "loss"
    assert groups["parlay2"]["players"] == ["A One", "B Two"]
    assert bsj.TRACKER_GROUPS["parlay2"] == "2-leg points parlay"
    page = (PROJECT_ROOT / "web" / "Record.dc.html").read_text(encoding="utf-8")
    assert '["parlay2", "2-leg parlay"]' in page and 'r.group !== "parlay2"' in page


# 2 -------------------------------------------------------------------------

def test_a_total_is_called_only_at_a_four_point_edge():
    assert bsj.TOTAL_CALL_MIN_EDGE == 0.04 and bsj.TOTAL_CALL_FROM == "2026-12-09"
    thin = {"current": 6.5, "overProb": 0.53, "overPrice": -110, "underPrice": -110}  # +1.2% on the over
    strong = {**thin, "overProb": 0.56}  # +6.9%
    assert bsj.total_side(thin) == bsj.NO_TOTAL_CALL
    assert bsj.total_side(strong) == "over"
    assert bsj.total_side(thin, min_edge=None) == "over"
    # Graded: before the rule every game; from it, only a call at the edge.
    assert bsj.graded_total_side(thin, "2026-12-08") == "over"
    assert bsj.graded_total_side(thin, "2026-12-09") is None
    assert bsj.graded_total_side(strong, "2026-12-09") == "over"


def test_a_night_from_the_rule_grades_only_called_totals(tmp_path, monkeypatch):
    day = date(2026, 12, 9)
    game = {"id": "1", "startUtc": "2026-12-10T00:00:00Z",
            "home": {"abbr": "TOR", "projGoals": 3.0}, "away": {"abbr": "NYR", "projGoals": 3.2},
            "total": {"current": 6.5, "proj": 6.2, "overProb": 0.53, "overPrice": -110, "underPrice": -110}}
    (tmp_path / f"{day.isoformat()}.json").write_text(json.dumps({"phase": "regular", "games": [game]}))
    final = {"id": 1, "gameState": "OFF", "homeTeam": {"score": 2}, "awayTeam": {"score": 3}}
    monkeypatch.setattr(bsj, "schedule_for", lambda d: [final])
    results = bsj.settle(day, tmp_path)
    assert results["summary"]["totals"] == {"w": 0, "l": 0, "p": 0}


# 3 and 5 -------------------------------------------------------------------

def test_layer_scoring_splits_the_goalie_layer_and_takes_a_window():
    text = (PROJECT_ROOT / "scripts" / "run_layer_scoring.py").read_text(encoding="utf-8")
    assert 'results[f"goalies|{market}"]' in text and "--window-from" in text
    assert "goalies|total_goals" in layer_scorecard.LAYER_LABELS
    workflow = (PROJECT_ROOT / ".github" / "workflows" / "layer-scoring.yml").read_text(encoding="utf-8")
    assert "window_from:" in workflow and '--window-from "$WINDOW_FROM"' in workflow


# 4 -------------------------------------------------------------------------

def test_the_record_says_what_a_moved_price_could_cost():
    rows = [
        {"group": "team", "result": "win", "price": 120, "betDownTo": 105},
        {"group": "team", "result": "loss", "price": -110, "betDownTo": -125},
        {"group": "props", "result": "win", "price": 150, "betDownTo": 130},
        {"group": "team", "result": "win", "price": 110},  # no bet-down-to price: not counted
        {"group": "due", "result": "win", "price": 300, "betDownTo": 200},  # not a best bet
    ]
    moved = bsj.price_moved_record(rows)
    assert moved["bets"] == 3
    # 1.2 - 1.1 + 1.5 at the card; 1.05 - 1.25 + 1.3 at the floors.
    assert moved["unitsAtCard"] == 1.6 and moved["unitsAtDownTo"] == 1.1 and moved["cost"] == 0.5
    assert bsj.price_moved_record([]) is None
    page = (PROJECT_ROOT / "web" / "Record.dc.html").read_text(encoding="utf-8")
    assert "{{ movedLine }}" in page and "d.priceMoved" in page


def test_nothing_here_names_a_book_or_a_line_on_the_record():
    moved = bsj.price_moved_record([{"group": "team", "result": "win", "price": 120, "betDownTo": 105}])
    assert set(moved) == {"bets", "unitsAtCard", "unitsAtDownTo", "cost"}
    assert Path(PROJECT_ROOT / "web" / "SCHEMA.md").read_text(encoding="utf-8").count("parlay2") >= 1
