"""Cooper, 2026-12-08: "all 6". Six improvements to the model and the site:

1. A 3-leg points parlay (each night's three highest-chance legs) tracked
   beside the full one, on the card and on the Record page.
2. The starting-goalie layer comes off the team prices (Layer Scoring run
   48080447467); the starter still decides the strong-defence check.
3. Totals: checked, no change (recorded in CLAUDE.md).
4. Game pages say who each club is missing and what the model did about it.
5. A game whose lines or starting goalie changed since the morning is flagged.
6. The Record page carries the best bets' closing-line record.
"""

from __future__ import annotations

import csv
import importlib.util
import json
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

from nhl_betting_lab import clv_staking, points_parlay
from nhl_betting_lab.config import PROJECT_ROOT
from nhl_betting_lab.models import team_ratings


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bsj = _load("bsj_all_six", "web/build_site_json.py")


def _legs(day, rows):
    return pd.DataFrame([{"date": day, "player": p, "why": "likeliest scorer", "line": 0.5,
                          "american_odds": o, "model_probability": c, "chance": c, "outcome": out}
                         for p, o, c, out in rows])


# 1 -------------------------------------------------------------------------

def test_the_short_parlay_is_the_three_highest_chances_each_night():
    g = pd.concat([
        _legs("2026-12-01", [("A", -200, 0.70, "won"), ("B", -150, 0.62, "won"),
                             ("C", -180, 0.66, "won"), ("D", -120, 0.55, "lost")]),
        # Three legs: no short version that night.
        _legs("2026-12-02", [("E", -150, 0.6, "won"), ("F", -150, 0.6, "won"), ("G", -150, 0.6, "won")]),
    ])
    short = points_parlay.short_legs(g)
    assert sorted(short["player"]) == ["A", "B", "C"]
    rec = points_parlay.parlay_record(g)
    assert rec["parlays_lost"] == 1 and rec["short"]["won"] == 1 and rec["short"]["lost"] == 0
    assert rec["short"]["units"] > 0


def test_the_card_names_the_short_version():
    legs = [{"player": n, "american_odds": -150, "model_probability": c, "chance": c, "line": 0.5,
             "home_team": "H", "away_team": "A", "book": "X", "why": "likeliest scorer"}
            for n, c in (("A", 0.7), ("B", 0.5), ("C", 0.65), ("D", 0.6))]
    short = points_parlay.short_parlay(legs)
    assert [leg["player"] for leg in short] == ["A", "C", "D"]
    assert points_parlay.short_parlay(legs[:3]) == []
    text = "\n".join(points_parlay.render_section(points_parlay.PointsParlay(legs=legs), lambda _l: "7:00 PM"))
    assert "Short version, 3 legs" in text


def test_the_site_tracks_the_short_parlay_in_its_own_group(tmp_path, monkeypatch):
    folder = tmp_path / "points_parlay"
    folder.mkdir()
    rows = [("A One", 0.7), ("B Two", 0.65), ("C Three", 0.6), ("D Four", 0.5)]
    pd.DataFrame([{"date": "2026-12-01", "home_team": "H", "away_team": "A", "player": p, "why": "likeliest scorer",
                   "model_probability": c, "chance": c, "american_odds": -150, "book": "X", "line": 0.5}
                  for p, c in rows]).to_csv(folder / "2026-12-01.csv", index=False)
    pd.DataFrame([{"snapshot_date": "2026-12-01", "home_team": "H", "away_team": "A", "market": "points",
                   "player": p, "selection": "over", "line": 0.5, "american_odds": -150, "model_probability": c,
                   "outcome": "lost" if p == "D Four" else "won"} for p, c in rows]
                 ).to_csv(tmp_path / "forward_evidence.csv", index=False)
    monkeypatch.setattr(points_parlay.load_legs, "__defaults__", (tmp_path / "none.csv", tmp_path / "none.csv"))
    out = bsj.parlay_tracker_rows(tmp_path)
    groups = {r["group"]: r for r in out}
    assert groups["parlay"]["result"] == "loss" and groups["parlay3"]["result"] == "win"
    assert "legRows" not in groups["parlay3"]
    assert bsj.TRACKER_GROUPS["parlay3"] == "3-leg points parlay"
    page = (PROJECT_ROOT / "web" / "Record.dc.html").read_text(encoding="utf-8")
    assert '["parlay3", "3-leg parlay"]' in page and 'r.group !== "parlay3"' in page


# 2 -------------------------------------------------------------------------

def test_the_starting_goalie_layer_is_off_the_team_prices():
    assert team_ratings.TEAM_GOALIE_LAYER_ON is False
    text = (PROJECT_ROOT / "scripts" / "run_gameday_card.py").read_text(encoding="utf-8")
    # The strong-defence check reads the starters before the table is restored.
    assert text.index("strong_defence_clubs = strong_defences(goalie_teams)") < text.index(
        "if not TEAM_GOALIE_LAYER_ON")


# 4 -------------------------------------------------------------------------

def test_the_card_lineup_impact_reads_as_percent_changes():
    card = {"team_lineups": [{"club": "TBL", "attack": 0.92, "defence": 1.04, "absent": ["Nikita Kucherov"]},
                             {"club": "NYR", "attack": 1.0, "defence": 1.0, "absent": []}]}
    got = bsj.card_lineup_impact(card, "NYR", "TBL")
    assert got == {"home": {"absent": ["Nikita Kucherov"], "attackPct": -8.0, "defencePct": 4.0}}
    page = (PROJECT_ROOT / "web" / "Game.dc.html").read_text(encoding="utf-8")
    assert "Who's missing, and what it does" in page and "missingNet" in page


# 5 -------------------------------------------------------------------------

FIELDS = ("team_abbreviation", "team_name", "player", "group_identifier", "position_identifier",
          "injury_status", "game_time_decision", "retrieved_at")


def _capture(tmp: Path, day: date, rows: list[tuple]) -> None:
    path = tmp / "line_combinations" / f"{day.isoformat()}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(FIELDS)
        for r in rows:
            w.writerow(r)


def test_lines_and_goalies_changed_since_the_morning_are_flagged(tmp_path):
    day = date(2026, 12, 8)
    am, pm = "2026-12-08T12:00:00+00:00", "2026-12-08T20:00:00+00:00"
    base = [("TBL", "Tampa Bay Lightning", "Brayden Point", "f2", "c"),
            ("TBL", "Tampa Bay Lightning", "Jake Guentzel", "f1", "lw"),
            ("TBL", "Tampa Bay Lightning", "Brandon Hagel", "f1", "rw")]
    rows = [(*r, "", "false", am) for r in base]
    rows += [("TBL", "Tampa Bay Lightning", "Brayden Point", "f1", "c", "", "false", pm),
             ("TBL", "Tampa Bay Lightning", "Jake Guentzel", "f1", "lw", "", "false", pm),
             ("TBL", "Tampa Bay Lightning", "Brandon Hagel", "f1", "rw", "IR", "false", pm)]
    _capture(tmp_path, day, rows)
    lineups = bsj.read_lineups(tmp_path, day)
    changes = lineups["TBL"]["changes"]
    assert "Brayden Point L2 to L1" in changes and "Brandon Hagel now out" in changes

    frozen = tmp_path / "frozen.json"
    frozen.write_text(json.dumps({"games": [{"id": 1, "home": {"goalie": {"name": "Jonas Johansson"}}}]}))
    games = [{"id": 1, "startUtc": "2026-12-09T00:00:00Z",
              "away": {"abbr": "NYR"}, "home": {"abbr": "TBL", "goalie": {"name": "Andrei Vasilevskiy"}},
              "lineup": {"home": lineups["TBL"]}}]
    assert bsj.flag_changes(games, frozen, datetime(2026, 12, 8, 21, tzinfo=timezone.utc)) == 1
    assert games[0]["changes"][0] == "TBL: Andrei Vasilevskiy now starting in net, not Jonas Johansson"
    # A game under way is never flagged.
    games[0].pop("changes")
    assert bsj.flag_changes(games, frozen, datetime(2026, 12, 9, 1, tzinfo=timezone.utc)) == 0


def test_the_board_tags_a_changed_game():
    from importlib import import_module
    import sys
    sys.path.insert(0, str(PROJECT_ROOT / "web"))
    smooth = import_module("smooth_pages")
    text = json.dumps(smooth.PATCHES)
    assert "Lines changed" in text


# 6 -------------------------------------------------------------------------

def test_the_record_page_carries_the_closing_line_record(tmp_path):
    report = {"overall": {"best_bar": {"bets": 409, "games": 183, "beat_rate": 0.708, "beat_low": 0.632,
                                       "beat_high": 0.773, "mean_clv_pct": 0.041, "clv_low": 0.014,
                                       "clv_high": 0.068}}, "markets": {}}
    table = clv_staking.market_table(report, generated="2026-12-08")
    path = tmp_path / "clv_by_market.json"
    path.write_text(json.dumps(table))
    got = bsj.closing_line_record(path)
    assert got["wagers"] == 409 and got["beatRate"] == 0.708 and got["meanClv"] == 0.041
    assert set(got) <= {"wagers", "games", "beatRate", "beatLow", "beatHigh", "meanClv", "clvLow", "clvHigh"}
    assert bsj.closing_line_record(tmp_path / "missing.json") is None
    page = (PROJECT_ROOT / "web" / "Record.dc.html").read_text(encoding="utf-8")
    assert "d.closingLine" in page and "{{ clvLine }}" in page
