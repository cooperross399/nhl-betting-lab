#!/usr/bin/env python3
"""Does today's NHL board carry today's odds?

Cooper, 2026-12-03: "Need to have multiple back up plans each morning before
7am so we make sure odds are up". That morning the site showed today's twelve
games with no prices: the 7 AM publish had gone out at 10:18 PM the night
before (GitHub started its cron early; see `wait_for_round.EARLY_START`), and
the build after a stood-down Gameday Refresh asked no odds because "a run
started by Gameday Refresh already carries that run's prices".

Two checks, each an exit code a workflow step reads:

    python scripts/site_odds_check.py staged --staging data/staging
        0 when the staged featured (bulk) prices hold a row for a game on
        today's New York league day, 1 when they hold none.

    python scripts/site_odds_check.py live --url https://nhl.maverickhightower.com/data/board.json
        0 when the live board is today's and every regular-season game still
        to face off carries a moneyline; 1 when it is not (each missing game
        is named); 2 when the board could not be read.

    python scripts/site_odds_check.py fresh --url https://nhl.maverickhightower.com/data/board.json --max-minutes 30
        (Cooper, 2026-12-07: "live up-to-date lines on each game preview")
        0 when no game on today's board is still to face off, or the newest
        live lines on the board are under --max-minutes old; 1 when they are
        older, or missing, while a game is still to face off; 2 when the
        board could not be read.

It reads; it fetches no odds, spends no credit and places no bet.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
#: `web/build_site_json.FEATURED_PRICES_FILENAME`, spelled out so this script
#: imports nothing from the site builder.
FEATURED_PRICES_FILENAME = "odds_api_prices_staging.csv"
USER_AGENT = "nhl-betting-lab-site-odds-check"


def league_day(moment: datetime) -> date:
    return moment.astimezone(NEW_YORK).date()


def _instant(value: object) -> datetime | None:
    try:
        moment = datetime.fromisoformat(str(value or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo is not None else None


def staged_rows_today(staging: Path, today: date) -> int:
    path = staging / FEATURED_PRICES_FILENAME
    if not path.is_file():
        return 0
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    count = 0
    for row in rows:
        start = _instant(row.get("commence_time"))
        if start is not None and league_day(start) == today:
            count += 1
    return count


def missing_odds(board: dict, now: datetime) -> list[str]:
    """Why the board fails, one line each; empty when it carries today's odds."""
    today = league_day(now).isoformat()
    if board.get("boardDate") != today:
        return [f"the board is for {board.get('boardDate')!r}, not {today}"]
    problems = []
    for game in board.get("games") or []:
        if int(game.get("gameType") or 0) != 2:
            continue
        start = _instant(game.get("startUtc"))
        if start is not None and start <= now:
            continue
        current = (game.get("moneyline") or {}).get("current") or {}
        if current.get("home") is None or current.get("away") is None:
            away = (game.get("away") or {}).get("abbr", "?")
            home = (game.get("home") or {}).get("abbr", "?")
            problems.append(f"{away} @ {home} has no moneyline")
    return problems


def stale_lines(board: dict, now: datetime, max_minutes: float) -> list[str]:
    """Why the board's live lines need a refresh; empty when they do not."""
    today = league_day(now).isoformat()
    if board.get("boardDate") != today:
        return [f"the board is for {board.get('boardDate')!r}, not {today}"]
    waiting = []
    newest = None
    for game in board.get("games") or []:
        if int(game.get("gameType") or 0) != 2:
            continue
        start = _instant(game.get("startUtc"))
        if start is None or start <= now:
            continue
        waiting.append(game)
        stamp = _instant((game.get("liveLines") or {}).get("updatedAt"))
        if stamp is not None and (newest is None or stamp > newest):
            newest = stamp
    if not waiting:
        return []
    if newest is None:
        return [f"{len(waiting)} game(s) still to face off and no live lines on the board"]
    age = (now - newest).total_seconds() / 60
    if age >= max_minutes:
        return [f"the newest live lines are {age:.0f} minutes old ({len(waiting)} game(s) still to face off)"]
    return []


def read_board(url: str) -> dict:
    request = urllib.request.Request(
        f"{url}{'&' if '?' in url else '?'}t={int(datetime.now(timezone.utc).timestamp())}",
        headers={"User-Agent": USER_AGENT, "Cache-Control": "no-cache"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    staged = sub.add_parser("staged")
    staged.add_argument("--staging", type=Path, default=Path("data/staging"))
    live = sub.add_parser("live")
    live.add_argument("--url", required=True)
    fresh = sub.add_parser("fresh")
    fresh.add_argument("--url", required=True)
    fresh.add_argument("--max-minutes", type=float, default=30.0)
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc)

    if args.mode == "staged":
        count = staged_rows_today(args.staging, league_day(now))
        print(f"Staged featured prices for {league_day(now)}: {count} row(s).")
        return 0 if count else 1

    try:
        board = read_board(args.url)
    except Exception as exc:  # noqa: BLE001 - any failure is "could not read"
        print(f"::warning::The live board could not be read: {exc}")
        return 2
    if args.mode == "fresh":
        stale = stale_lines(board, now, args.max_minutes)
        for line in stale:
            print(f"Stale: {line}")
        if not stale:
            print("The live lines are fresh, or no game is still to face off.")
        return 1 if stale else 0
    problems = missing_odds(board, now)
    if problems:
        for line in problems:
            print(f"Missing: {line}")
        return 1
    games = sum(1 for g in board.get("games") or [] if int(g.get("gameType") or 0) == 2)
    print(f"The live board for {board.get('boardDate')} carries odds for every game still to play ({games} game(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
