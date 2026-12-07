"""Cooper, 2026-12-07: "i want us to start including live-up-to-date lines on
each game preview for the website".

`build_site_json.live_lines` gives each priced game the best price and book
for both sides of the moneyline, the main puck line and the main total, from
the staged featured (bulk) prices, with the newest fetch time. The game page
shows them under "Live lines" with how long ago they were fetched and re-reads
the board every two minutes. Site Odds Watch starts Publish Site from noon to
midnight New York whenever a game is still to face off and the board's newest
lines are 30 minutes old or more.
"""

from __future__ import annotations

import importlib.util
from datetime import datetime, timezone

import yaml

from nhl_betting_lab.config import PROJECT_ROOT


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bsj = _load("bsj_live_lines", "web/build_site_json.py")
soc = _load("soc_live_lines", "scripts/site_odds_check.py")


def _row(market, selection, price, book, line="", when="2026-12-07T18:00:00Z", home="Tampa Bay Lightning"):
    return {"home_team": home, "away_team": "Boston Bruins", "market": market, "selection": selection,
            "line": line, "american_odds": str(price), "book": book, "fetched_at": when}


ROWS = [
    _row("moneyline", "home", 110, "FanDuel"), _row("moneyline", "home", 115, "DraftKings"),
    _row("moneyline", "away", -130, "FanDuel", when="2026-12-07T18:20:00Z"),
    _row("puck_line", "home", -210, "FanDuel", "1.5"), _row("puck_line", "away", 175, "BetMGM", "-1.5"),
    _row("total_goals", "over", -105, "FanDuel", "6.0"), _row("total_goals", "under", -110, "Caesars", "6.0"),
    _row("total_goals", "over", -102, "BetMGM", "6.0"),
    _row("moneyline", "home", 300, "Nowhere", home="Other Team"),
]


def test_each_side_shows_its_best_price_and_book() -> None:
    live = bsj.live_lines(ROWS, "Tampa Bay Lightning", "Boston Bruins")
    assert live["updatedAt"] == "2026-12-07T18:20:00Z"
    assert live["moneyline"] == {"home": {"price": 115, "book": "DraftKings"},
                                 "away": {"price": -130, "book": "FanDuel"}}
    assert live["puckLine"]["home"] == {"price": -210, "book": "FanDuel", "line": 1.5}
    assert live["puckLine"]["away"] == {"price": 175, "book": "BetMGM", "line": -1.5}
    assert live["total"] == {"line": 6.0, "over": {"price": -102, "book": "BetMGM"},
                             "under": {"price": -110, "book": "Caesars"}}


def test_a_game_with_nothing_staged_has_no_live_lines() -> None:
    assert bsj.live_lines(ROWS, "Nobody", "Boston Bruins") is None


NOW = datetime(2026, 12, 7, 19, 0, tzinfo=timezone.utc)  # 2 PM New York


def _board(updated, start="2026-12-08T00:00:00Z"):
    game = {"gameType": 2, "startUtc": start}
    if updated:
        game["liveLines"] = {"updatedAt": updated}
    return {"boardDate": "2026-12-07", "games": [game]}


def test_old_or_missing_lines_ask_for_a_refresh() -> None:
    assert soc.stale_lines(_board("2026-12-07T18:45:00Z"), NOW, 30) == []
    assert soc.stale_lines(_board("2026-12-07T18:00:00Z"), NOW, 30)
    assert soc.stale_lines(_board(None), NOW, 30)


def test_nothing_is_refreshed_once_every_game_has_started() -> None:
    assert soc.stale_lines(_board(None, start="2026-12-07T18:00:00Z"), NOW, 30) == []


def test_the_watch_refreshes_lines_from_noon() -> None:
    workflow = yaml.safe_load((PROJECT_ROOT / ".github" / "workflows" / "site-odds-watch.yml").read_text())
    (step,) = [s for s in workflow["jobs"]["watch"]["steps"] if "run" in s]
    assert "site_odds_check.py fresh" in step["run"] and "--max-minutes 30" in step["run"]


def test_the_game_page_shows_live_lines_and_rereads_the_board() -> None:
    page = (PROJECT_ROOT / "web" / "Game.dc.html").read_text(encoding="utf-8")
    assert "Live lines" in page and "{{ liveNote }}" in page
    assert "g.liveLines" in page and "120000" in page
