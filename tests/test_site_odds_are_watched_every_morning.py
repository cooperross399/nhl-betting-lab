"""Cooper, 2026-12-03: "Need to have multiple back up plans each morning
before 7am so we make sure odds are up". That morning the site showed today's
games with no prices. `scripts/site_odds_check.py` says whether the live
board (or the staged prices) carry today's odds, and Site Odds Watch reads the
live board every half hour from 3 AM to noon New York and starts Publish Site
when they do not."""

from __future__ import annotations

import importlib.util
from datetime import datetime, timezone

import yaml

from nhl_betting_lab.config import PROJECT_ROOT


def _script():
    path = PROJECT_ROOT / "scripts" / "site_odds_check.py"
    spec = importlib.util.spec_from_file_location("_site_odds_check_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


soc = _script()
NOW = datetime(2026, 12, 3, 11, 50, tzinfo=timezone.utc)  # 6:50 AM New York


def _game(away, home, start, *, ml=True, game_type=2):
    return {"gameType": game_type, "startUtc": start, "away": {"abbr": away}, "home": {"abbr": home},
            "moneyline": {"current": {"away": 120, "home": -140}} if ml else {"current": None}}


def test_a_board_with_todays_odds_passes() -> None:
    board = {"boardDate": "2026-12-03", "games": [_game("TOR", "BOS", "2026-12-04T00:00:00Z")]}
    assert soc.missing_odds(board, NOW) == []


def test_the_board_of_2026_12_03_fails_naming_each_game() -> None:
    board = {"boardDate": "2026-12-03", "games": [
        _game("TOR", "BOS", "2026-12-04T00:00:00Z", ml=False),
        _game("EDM", "VAN", "2026-12-04T03:00:00Z", ml=False),
    ]}
    assert soc.missing_odds(board, NOW) == ["TOR @ BOS has no moneyline", "EDM @ VAN has no moneyline"]


def test_yesterdays_board_fails() -> None:
    board = {"boardDate": "2026-12-02", "games": [_game("TOR", "BOS", "2026-12-03T00:00:00Z")]}
    assert soc.missing_odds(board, NOW) == ["the board is for '2026-12-02', not 2026-12-03"]


def test_started_and_exhibition_games_need_no_odds() -> None:
    board = {"boardDate": "2026-12-03", "games": [
        _game("TOR", "BOS", "2026-12-03T11:00:00Z", ml=False),
        _game("TOR", "BOS", "2026-12-04T00:00:00Z", ml=False, game_type=1),
    ]}
    assert soc.missing_odds(board, NOW) == []


def test_staged_prices_count_only_todays_games(tmp_path) -> None:
    (tmp_path / soc.FEATURED_PRICES_FILENAME).write_text(
        "commence_time,market\n2026-12-03T00:00:00Z,moneyline\n2026-12-04T00:00:00Z,moneyline\n",
        encoding="utf-8")
    today = soc.league_day(NOW)
    assert soc.staged_rows_today(tmp_path, today) == 1  # the 7 PM Dec 2 game is yesterday's
    assert soc.staged_rows_today(tmp_path / "missing", today) == 0


def test_the_watch_runs_every_half_hour_and_dispatches_publish_site() -> None:
    workflow = yaml.safe_load((PROJECT_ROOT / ".github" / "workflows" / "site-odds-watch.yml").read_text())
    on = workflow.get("on", workflow.get(True))
    assert [c["cron"] for c in on["schedule"]] == ["5,35 * * * *"]
    assert workflow["permissions"] == {"contents": "read", "actions": "write"}
    (step,) = [s for s in workflow["jobs"]["watch"]["steps"] if "run" in s]
    assert "site_odds_check.py live" in step["run"]
    assert "actions/workflows/publish-site.yml/dispatches" in step["run"]
    assert "secrets." not in yaml.safe_dump(workflow)
