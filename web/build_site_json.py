#!/usr/bin/env python3
"""Build the JSON the NHL Projections site reads, from the lab's own outputs.

    PYTHONPATH=src python web/build_site_json.py --out dist/data

Writes `board.json` (today's slate) and `results.json` (yesterday, settled),
and keeps one frozen copy of each board under `history/YYYY-MM-DD.json` so
tomorrow's settlement reads the opinion that was actually published.

Sources, in order of trust:
  * NHL API schedule (free, keyless): slate, start times, venues, TV,
    game type, records, finals. Works in preseason, when nothing else does.
  * data/outputs/gameday_card.json: the card's selections and passes, which
    carry the model probability, edge and best price for every team market.
  * data/staging/*.csv: current prices, the total's line read from the bulk
    file's featured rows alone; data/processed/line_movement/<day>.csv: each
    game's market at the first capture that held it, used as the open. The
    capture's rounds hold the bulk moneyline beside the per-event markets, so
    a moneyline opens at the first round that priced it; every open total and
    puck line is missing, because those rows mix the featured line with the
    ladder's rungs (LADDER_ONLY_IN_CAPTURE).
    Publish Site restores the staged prices: the gameday-state artifact
    carries the data/staging of the Gameday Refresh run it came from. Until
    2026-09-29 it did not, and every regular-season game was published
    unpriced (`priced: false`, no line, no pick). Only the rows for the
    board's own league day are read (todays_rows): the state restored can
    be an earlier day's, and its rows must not price today's games. It still
    restores no line_movement, so there every open is missing. A game this
    build holds no price for says so rather than reading as a pass, and so
    does the next morning's Results page, which grades no game that carried
    no pick. (web/lib/sports.js still says, twice, that Publish Site
    restores none: that file is byte-identical across four repos and is
    revised only in a coordinated drop, so the statement is stale there
    until the next one.)
  * data/processed/team_games.csv + TeamModel: expected goals per side,
    with the back-to-back adjustment only while the recorded `team_b2b`
    verdict ships it — the same verdict, read the same way, as the card.
    Nothing is projected from a table holding fewer games than
    `config.THIN_HISTORY_GAMES`, the line below which Gameday Refresh calls
    its own run degraded (load_model).
  * data/outputs/forward_evidence.json: the forward ledger's SIZE, in wagers.
    Never its return. The page does not show it (owner's call, 2026-10-05).
  * history/settled/YYYY-MM-DD.json: each night's settlement, kept so the
    season record sums every frozen board without re-fetching old finals
    (season_record).
  * data/processed/player_game_logs.csv: the box-score logs, one row per
    player per game. Read for the Due List (grade_due_list): each listed
    player's goals and assists in the game the frozen board listed him for;
    and for the player props (build_props, grade_props): each card player's
    id, club and position from his newest row, and the next morning his
    line in the game the frozen board published him for. Never a price.
  * The card's player props (gameday_card.json's prop best bets and leans)
    are published as `props` exactly as the card priced them (build_props):
    price, book, model probability, edge, tier and units are the card's.

Preseason (gameType 1) is published as schedule only. The models are fitted
on regular-season games and the card excludes exhibitions, so no projection
or pick is invented for them — the page says so instead. That holds per game,
not per night: an exhibition on a night that also holds a regular-season game
(2026-09-29) is published, frozen and settled as schedule only too.

Nothing here fetches odds, spends a credit, or places a bet.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
NHL = "https://api-web.nhle.com/v1"
SEASON_OPENS = date(2026, 9, 29)
#: The NHL API's gameType for a regular-season game (1 is preseason, 3 the
#: playoffs). The lab's own `config.REGULAR_SEASON_GAME_TYPE`, spelled out
#: for the reason USER_AGENT gives.
REGULAR_SEASON_GAME_TYPE = 2

TEAMS = {
    "ANA": ("Anaheim Ducks", "Ducks", "#F47A38", "#000000"),
    "BOS": ("Boston Bruins", "Bruins", "#FFB81C", "#000000"),
    "BUF": ("Buffalo Sabres", "Sabres", "#003087", "#FFFFFF"),
    "CAR": ("Carolina Hurricanes", "Hurricanes", "#CC0000", "#FFFFFF"),
    "CBJ": ("Columbus Blue Jackets", "Blue Jackets", "#002654", "#FFFFFF"),
    "CGY": ("Calgary Flames", "Flames", "#C8102E", "#FFFFFF"),
    "CHI": ("Chicago Blackhawks", "Blackhawks", "#CF0A2C", "#FFFFFF"),
    "COL": ("Colorado Avalanche", "Avalanche", "#6F263D", "#FFFFFF"),
    "DAL": ("Dallas Stars", "Stars", "#006847", "#FFFFFF"),
    "DET": ("Detroit Red Wings", "Red Wings", "#CE1126", "#FFFFFF"),
    "EDM": ("Edmonton Oilers", "Oilers", "#FF4C00", "#FFFFFF"),
    "FLA": ("Florida Panthers", "Panthers", "#C8102E", "#FFFFFF"),
    "LAK": ("Los Angeles Kings", "Kings", "#111111", "#FFFFFF"),
    "MIN": ("Minnesota Wild", "Wild", "#154734", "#FFFFFF"),
    "MTL": ("Montréal Canadiens", "Canadiens", "#AF1E2D", "#FFFFFF"),
    "NJD": ("New Jersey Devils", "Devils", "#CE0E2D", "#FFFFFF"),
    "NSH": ("Nashville Predators", "Predators", "#FFB81C", "#000000"),
    "NYI": ("New York Islanders", "Islanders", "#00539B", "#FFFFFF"),
    "NYR": ("New York Rangers", "Rangers", "#0038A8", "#FFFFFF"),
    "OTT": ("Ottawa Senators", "Senators", "#C52032", "#FFFFFF"),
    "PHI": ("Philadelphia Flyers", "Flyers", "#F74902", "#FFFFFF"),
    "PIT": ("Pittsburgh Penguins", "Penguins", "#FCB514", "#000000"),
    "SEA": ("Seattle Kraken", "Kraken", "#001628", "#FFFFFF"),
    "SJS": ("San Jose Sharks", "Sharks", "#006D75", "#FFFFFF"),
    "STL": ("St. Louis Blues", "Blues", "#002F87", "#FFFFFF"),
    "TBL": ("Tampa Bay Lightning", "Lightning", "#002868", "#FFFFFF"),
    "TOR": ("Toronto Maple Leafs", "Maple Leafs", "#00205B", "#FFFFFF"),
    "UTA": ("Utah Mammoth", "Mammoth", "#6CACE4", "#000000"),
    "VAN": ("Vancouver Canucks", "Canucks", "#00205B", "#FFFFFF"),
    "VGK": ("Vegas Golden Knights", "Golden Knights", "#B4975A", "#000000"),
    "WPG": ("Winnipeg Jets", "Jets", "#041E42", "#FFFFFF"),
    "WSH": ("Washington Capitals", "Capitals", "#041E42", "#FFFFFF"),
}
MARKET_LABEL = {"moneyline": "Moneyline", "puck_line": "Puck line", "total_goals": "Total", "regulation_3_way": "Regulation"}


#: Team logos filled by web/fetch_logos.py; `logo` is written only for a file that exists at build time.
LOGOS = Path(__file__).resolve().with_name("logos")


def team_entry(abbr: str) -> dict:
    name, short, color, fg = TEAMS.get(abbr, (abbr, abbr, "#14151a", "#FFFFFF"))
    entry = {"name": name, "short": short, "color": color, "fg": fg}
    if (LOGOS / f"{abbr}.png").is_file():
        entry["logo"] = f"./logos/{abbr}.png"
    return entry


#: Daily Faceoff's starting-goalies file, which Gameday Refresh writes on
#: every pass (`scripts/fetch_starting_goalies.py`, columns in
#: `nhl_betting_lab.data.starting_goalies.COLUMNS`) and which reaches Publish
#: Site in the `gameday-state` artifact. The fetch deletes the file when it
#: fails, so a missing file is "no listing", never yesterday's.
STARTING_GOALIES = "starting_goalies.csv"


def _team_key(name: object) -> str:
    """A team name with accents, case and punctuation folded away."""
    import unicodedata

    text = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "", text.casefold())


def goalie_status(strength: object) -> str:
    """Daily Faceoff's strength label as the board's two words.

    "Confirmed" is "confirmed"; every other label on a named goalie (Likely,
    Expected, Unconfirmed, a label the site adds later) is "projected".
    """
    return "confirmed" if str(strength or "").strip().casefold() == "confirmed" else "projected"


def read_starting_goalies(processed: Path, day: date) -> dict[str, dict]:
    """`{board abbreviation: {name, status}}` for the slate day, from the file
    Gameday Refresh fetched; `{}` when there is no file, it cannot be read, or
    it lists another date. Never a guess: a team with no named goalie on the
    slate day's listing is simply absent, and its key is left off the board.
    """
    path = Path(processed) / STARTING_GOALIES
    if not path.is_file():
        return {}
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
    except (OSError, UnicodeDecodeError, csv.Error):
        return {}
    by_name: dict[str, str] = {_team_key("Utah Hockey Club"): "UTA"}
    for abbr, (full, short, *_rest) in TEAMS.items():
        by_name[_team_key(full)] = abbr
        by_name.setdefault(_team_key(short), abbr)
    out: dict[str, dict] = {}
    for row in rows:
        if str(row.get("date") or "").strip() != day.isoformat():
            continue
        name = str(row.get("goalie") or "").strip()
        abbr = by_name.get(_team_key(row.get("team")))
        if not name or not abbr:
            continue
        out[abbr] = {"name": name, "status": goalie_status(row.get("strength"))}
    return out


#: api-web.nhle.com answers `User-Agent: Python-urllib/3.12` with **403
#: Forbidden**. Any other agent gets a 200 — this is not authentication, a
#: rate limit, or an outage, and the first deployment failed on it with a
#: traceback that looked like a network problem and was not.
#:
#: The lab's own client (`nhl_betting_lab.data.nhl_api`) never hit this
#: because it uses `requests`, which sends its own agent. This script stays
#: stdlib-only on purpose — it builds a static site and must run without
#: pandas or the lab's dependency tree — so it sets the header itself rather
#: than growing an import. That is the whole reason for the duplication, and
#: it is written down here so the next person does not resolve it by
#: importing the lab.
USER_AGENT = "nhl-betting-lab-site/1.0 (+https://github.com/cooperross399/nhl-betting-lab)"


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as resp:  # noqa: S310 - fixed host
        return json.load(resp)


def schedule_for(day: date) -> list[dict]:
    payload = fetch_json(f"{NHL}/schedule/{day.isoformat()}")
    for entry in payload.get("gameWeek", []):
        if entry.get("date") == day.isoformat():
            return entry.get("games", []) or []
    return []


def implied(american: float) -> float:
    return 100 / (american + 100) if american > 0 else -american / (-american + 100)


def to_american(p: float) -> int:
    p = min(max(p, 1e-4), 1 - 1e-4)
    return round(-100 * p / (1 - p)) if p >= 0.5 else round(100 * (1 - p) / p)


def league_day(commence_time: object) -> str:
    """The NHL game date of a provider timestamp, as `YYYY-MM-DD`, or "".

    The league's calendar runs on Eastern time whatever the venue's: a 22:00
    Eastern face-off (19:00 Pacific) is 02:00 UTC the next day and still
    that day's game. The staged rows' `date` column is the UTC date of
    `commence_time` and is NOT this — on opening night 286 of the 486 team
    rows carried the next day's date — so the day a row belongs to is read
    from `commence_time` itself. A value with no
    timezone, or none at all, belongs to no day: the row is dropped rather
    than guessed at, because a wrong day here prices a game the row is not
    about.

    A copy of `nhl_betting_lab.season.game_date`, for the reason USER_AGENT
    gives, differing only in that the lab answers a naive or unreadable
    value with its first ten characters (a best guess, for grading) and this
    answers "". tests/test_the_board_prices_only_todays_games.py holds the
    two to each other on every value they read alike.
    """
    text = str(commence_time or "").strip()
    if not text:
        return ""
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return ""
    if moment.tzinfo is None:
        return ""
    return moment.astimezone(ET).date().isoformat()


def todays_rows(rows: list[dict], day: date) -> list[dict]:
    """The staged rows for `day`'s games and no other day's.

    Until 2026-09-29 Publish Site restored no staged prices; since then it
    does, and that opened this shape (found in review, reproduced through
    main(), never seen live): its 14:45 UTC cron fires before a late
    Gameday run has finished and restores the previous run's state — the
    previous day's card AND the previous day's staging. Joined by team alone
    (build_board looks up the home and the away side independently),
    yesterday's rows priced today's games: a repeat pairing published
    yesterday's moneyline and total as today's, and a team in the same role
    two nights running read `priced: true` with no line and "No market
    clears the edge bar", a model judgement nobody made. The freeze was
    guarded (site_history.built_on_stale_state); the live page was not.
    """
    wanted = day.isoformat()
    return [r for r in rows if league_day(r.get("commence_time")) == wanted]


#: The staged file holding the bulk endpoint's featured lines and nothing
#: else: `run_provider_shadow.py` writes `fetch_team_markets` here, and the
#: per-event fetch, alternate ladders included, to `player_props_staging.csv`.
#: Spelled out rather than imported for the reason USER_AGENT gives; the
#: tests stage through `odds_api.write_staging` under the provider's own
#: constant, so a rename there leaves this board with no line and fails them.
FEATURED_PRICES_FILENAME = "odds_api_prices_staging.csv"

#: Where `scripts/capture_line_movement.py::capture_path` writes a day's
#: captures: `line_movement/<day>.csv`, every capture of the day appended to
#: one file, each row stamped with its `captured_at`.
MOVEMENT_DIRNAME = "line_movement"

#: Markets whose line-movement rows hold alternate rungs, so none is read as
#: an open. A capture's puck_line rows include `alternate_spreads` and its
#: total_goals rows `alternate_totals`, and since the bulk `spreads` and
#: `totals` joined each round they sit beside the featured line under the
#: same market, captured_at and spelling. The row does not say which is the
#: featured line (only its `fetched_at` tells the two requests apart, see
#: `closing_lines.team_market_rows`), and this page does not read it: the
#: mode over rungs published 4.5 as the open total against a line of 6.0.
#: The moneyline has no ladder, and its open is read.
LADDER_ONLY_IN_CAPTURE = frozenset({"puck_line", "total_goals"})


def read_prices(staging: Path, *, featured_only: bool = False) -> list[dict]:
    """Staged team-market rows. `featured_only` reads the bulk file alone.

    Every staged file used to be pooled for everything, including the line a
    total is published at. `player_props_staging.csv` holds the per-event
    fetch, `alternate_totals` staged as `total_goals`, so the most common
    staged line was whichever rung the ladders repeated: 4.5 (over -350,
    under +295) against a bulk main line of 6.0. The prices at a line stay
    pooled (a quote at 6.0 is the same bet in either market); which line is
    THE line is read from the featured rows alone.
    """
    paths = [staging / FEATURED_PRICES_FILENAME] if featured_only else sorted(staging.glob("*.csv"))
    rows: list[dict] = []
    for path in paths:
        if not path.is_file():
            continue
        with path.open(newline="", encoding="utf-8") as fh:
            rows.extend(csv.DictReader(fh))
    return [r for r in rows if r.get("market") in MARKET_LABEL]


def _moment(value: object) -> datetime | None:
    """A capture's `captured_at`, or None when it cannot be placed in time."""
    try:
        moment = datetime.fromisoformat(str(value or "").strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return moment if moment.tzinfo is not None else None


def earliest_capture(processed: Path, day: date) -> list[dict]:
    """Each game's market as the first capture that held it saw it: the open.

    This globbed `line_movement/<day>*.csv` and returned every row of the
    first file. The capture writes one file per day and appends every capture
    to it, so the "open" was the whole day pooled, and each later capture
    moved it: a 14:00 total of 6.5 read 5.5 once an 18:00 capture was
    appended, and a captured moneyline opening at +110 read +135, the best
    price of the day. The only test of the open read `<day>_1300.csv`, a name
    no writer produces. Now the file is the one `capture_path` names, and a
    row is kept only if its `captured_at` is the first moment its game and
    market were captured. A row that cannot be placed in time is no capture's
    and is dropped: missing stays missing.

    The ladder markets are dropped too (LADDER_ONLY_IN_CAPTURE). The most
    common line among them published a rung as the open total, 4.5 against a
    current line of 6.0. Until a capture records which of its rows is the
    featured line, it has no open total to give.

    The moneyline open is the bulk `h2h` the capture has asked for in every
    round since it added the team markets; a day captured before that, or a
    game whose first rounds' bulk request failed, opens at the first round
    that holds it, or prints a dash when none does.
    """
    path = processed / MOVEMENT_DIRNAME / f"{day.isoformat()}.csv"
    if not path.is_file():
        return []
    stamped: list[tuple[datetime, dict]] = []
    with path.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("market") not in MARKET_LABEL or r.get("market") in LADDER_ONLY_IN_CAPTURE:
                continue
            moment = _moment(r.get("captured_at"))
            if moment is not None:
                stamped.append((moment, r))

    def key(r: dict) -> tuple:
        return r.get("home_team"), r.get("away_team"), r.get("market")

    first: dict[tuple, datetime] = {}
    for moment, r in stamped:
        if key(r) not in first or moment < first[key(r)]:
            first[key(r)] = moment
    return [r for moment, r in stamped if moment == first[key(r)]]


#: Where `scripts/capture_line_combinations.py` writes tonight's Daily Faceoff
#: lines (`nhl_betting_lab.lineups.LINES_DIRNAME`), one file per league day.
LINE_COMBINATIONS = "line_combinations"
#: Players Cooper reports not playing (`data/points_parlay/out.csv`).
REPORTED_OUT = Path("data") / "points_parlay" / "out.csv"
#: Left to right within a line, so a line reads LW - C - RW and a pair LD - RD.
_SLOT = {"lw": 0, "c": 1, "rw": 2, "ld": 0, "rd": 1}


def _name_key(name: object) -> str:
    import unicodedata
    folded = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", folded.casefold())


def reported_out_names(lab: Path, day: date) -> set[str]:
    """Name keys of the players Cooper reports out on `day`; empty without the file."""
    path = Path(lab) / REPORTED_OUT
    if not path.is_file():
        return set()
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
    except (OSError, UnicodeDecodeError, csv.Error):
        return set()
    return {_name_key(r.get("player")) for r in rows
            if str(r.get("date") or "").strip() == day.isoformat() and str(r.get("player") or "").strip()}


def read_lineups(processed: Path, day: date, reported_out: set[str] | frozenset[str] = frozenset()) -> dict[str, dict]:
    """`{board abbreviation: lineup}` from tonight's newest Daily Faceoff capture.

    Each lineup is `{updatedAt, forwards: [[names] x4], defence: [[names] x3],
    powerPlay: [[names] x2], out: [{name, status}]}`, every line left to right.
    A player Cooper reports out is taken off the lines and listed as out.
    `{}` when there is no capture for the day or it cannot be read; a club
    whose page listed no forward line is left off.
    """
    path = Path(processed) / LINE_COMBINATIONS / f"{day.isoformat()}.csv"
    if not path.is_file():
        return {}
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
    except (OSError, UnicodeDecodeError, csv.Error):
        return {}
    by_name: dict[str, str] = {_team_key("Utah Hockey Club"): "UTA"}
    for abbr, (full, short, *_rest) in TEAMS.items():
        by_name[_team_key(full)] = abbr
        by_name.setdefault(_team_key(short), abbr)
    clubs: dict[str, list[tuple[int, dict]]] = {}
    for i, r in enumerate(rows):
        abbr = str(r.get("team_abbreviation") or "").strip().upper()
        if abbr not in TEAMS:
            abbr = by_name.get(_team_key(r.get("team_name")), "")
        if abbr and str(r.get("retrieved_at") or "").strip():
            clubs.setdefault(abbr, []).append((i, r))
    out: dict[str, dict] = {}
    for abbr, all_items in clubs.items():
        stamps = sorted({str(r.get("retrieved_at")).strip() for _i, r in all_items})
        lineup = _lineup_at(all_items, stamps[-1], reported_out)
        if lineup is None:
            continue
        # What changed since the day's first read (Cooper, 2026-12-08, item 5).
        first = _lineup_at(all_items, stamps[0], reported_out) if len(stamps) > 1 else None
        lineup["changes"] = lineup_changes(first, lineup) if first else []
        out[abbr] = lineup
    return out


def _slots(lineup: dict) -> dict[str, str]:
    """{player: slot} for one lineup, even strength first (L1-L4, D1-D3)."""
    slots: dict[str, str] = {}
    for prefix, key in (("L", "forwards"), ("D", "defence")):
        for n, names in enumerate(lineup.get(key) or [], start=1):
            for name in names:
                slots.setdefault(name, f"{prefix}{n}")
    return slots


def lineup_changes(first: dict, now: dict, limit: int = 6) -> list[str]:
    """Plain lines saying how a club's lines moved since the day's first read:
    a skater moving between lines or pairs, one newly out, one back in, and
    who joined or left the top power-play unit."""
    before, after = _slots(first), _slots(now)
    out_before = {o["name"] for o in first.get("out") or []}
    out_now = {o["name"]: o.get("status") or "Out" for o in now.get("out") or []}
    notes: list[str] = []
    for name, slot in after.items():
        was = before.get(name)
        if was and was != slot:
            notes.append(f"{name} {was} to {slot}")
        elif not was and name in out_before:
            notes.append(f"{name} back in at {slot}")
    for name, status in out_now.items():
        if name not in out_before and status != "Game-time decision":
            notes.append(f"{name} now out")
    pp1_before = set((first.get("powerPlay") or [[]])[0] if first.get("powerPlay") else [])
    pp1_now = set((now.get("powerPlay") or [[]])[0] if now.get("powerPlay") else [])
    for name in sorted(pp1_now - pp1_before):
        if pp1_before:
            notes.append(f"{name} up to PP1")
    for name in sorted(pp1_before - pp1_now):
        if pp1_now and name not in out_now:
            notes.append(f"{name} off PP1")
    return notes[:limit]


def _lineup_at(items: list, stamp: str, reported_out) -> dict | None:
    """One club's lineup as read at `stamp`, or None when it lists no forward line."""
    newest = stamp
    items = [(i, r) for i, r in items if str(r.get("retrieved_at")).strip() == newest]
    groups: dict[str, list[tuple[int, int, str]]] = {}
    hurt: dict[str, str] = {}
    for i, r in items:
        name = str(r.get("player") or "").strip()
        if not name:
            continue
        status = str(r.get("injury_status") or "").strip()
        gtd = str(r.get("game_time_decision") or "").strip().casefold() in {"true", "1", "yes"}
        if _name_key(name) in reported_out:
            hurt.setdefault(name, "Out")
            continue
        if status:
            hurt.setdefault(name, status.upper() if len(status) <= 4 else status.title())
            continue
        if gtd:
            hurt.setdefault(name, "Game-time decision")
        slot = _SLOT.get(str(r.get("position_identifier") or "").strip().casefold(), 9)
        groups.setdefault(str(r.get("group_identifier") or "").strip().casefold(), []).append((slot, i, name))

    def line(group: str) -> list[str]:
        seen: list[str] = []
        for _slot, _i, name in sorted(groups.get(group, [])):
            if name not in seen:
                seen.append(name)
        return seen

    forwards = [line(f"f{n}") for n in range(1, 5)]
    if not any(forwards):
        return None
    return {
        "updatedAt": newest,
        "forwards": [f for f in forwards if f],
        "defence": [d for d in (line(f"d{n}") for n in range(1, 4)) if d],
        "powerPlay": [p for p in (line(f"pp{n}") for n in range(1, 3)) if p],
        "out": [{"name": n, "status": s} for n, s in hurt.items()],
    }


def live_lines(featured: list[dict], home: str, away: str) -> dict | None:
    """The game's live lines for its preview page (Cooper, 2026-12-07: "live
    up-to-date lines on each game preview").

    The best price and the book offering it for each side of the moneyline,
    the main puck line and the main total, from this build's staged featured
    (bulk) prices alone, so a ladder rung is never shown as the line, with
    `updatedAt` the newest `fetched_at` among them. The card's
    best price and book, as the board already publishes for its picks: no
    line history, no other book's price, no capture. None when nothing is
    staged for the game.
    """
    mine = [r for r in featured if r.get("home_team") == home and r.get("away_team") == away]
    if not mine:
        return None

    def best(market: str, selection: str, line: float | None = None) -> dict | None:
        top = None
        for r in mine:
            if r.get("market") != market or str(r.get("selection", "")).lower() != selection:
                continue
            if line is not None:
                try:
                    if abs(float(r.get("line") or 0) - line) > 1e-6:
                        continue
                except ValueError:
                    continue
            try:
                price = float(r["american_odds"])
            except (KeyError, ValueError, TypeError):
                continue
            if top is None or price > top[0]:
                top = (price, str(r.get("book") or "").strip() or None)
        return {"price": int(top[0]), "book": top[1]} if top else None

    stamps = [m for m in (_moment(r.get("fetched_at")) for r in mine) if m is not None]
    out: dict = {
        "updatedAt": max(stamps).astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z") if stamps else None,
        "moneyline": {"home": best("moneyline", "home"), "away": best("moneyline", "away")},
    }
    pl = {}
    for side in ("home", "away"):
        lines = [r.get("line") for r in mine if r.get("market") == "puck_line" and str(r.get("selection", "")).lower() == side]
        try:
            common = max(set(lines), key=lines.count) if lines else None
            line = float(common) if common not in (None, "") else None
        except ValueError:
            line = None
        quote = best("puck_line", side, line) if line is not None else None
        if quote:
            pl[side] = {**quote, "line": line}
    if pl:
        out["puckLine"] = pl
    total = headline_line(mine, home, away, "total_goals")
    if total is not None:
        out["total"] = {"line": total, "over": best("total_goals", "over", total), "under": best("total_goals", "under", total)}
    if not any(v for v in out["moneyline"].values()) and "puckLine" not in out and "total" not in out:
        return None
    return out


def best_price(rows: list[dict], home: str, away: str, market: str, selection: str, line: float | None = None) -> float | None:
    best = None
    for r in rows:
        if r.get("home_team") != home or r.get("away_team") != away or r.get("market") != market:
            continue
        if str(r.get("selection", "")).lower() != selection:
            continue
        if line is not None:
            try:
                if abs(float(r.get("line") or 0) - line) > 1e-6:
                    continue
            except ValueError:
                continue
        try:
            price = float(r["american_odds"])
        except (KeyError, ValueError):
            continue
        best = price if best is None or price > best else best
    return best


def _price_rank(american: float) -> float:
    """A price as decimal odds, so -110 ranks below +100 as a bettor sees it."""
    return 1 + (american / 100 if american > 0 else 100 / -american)


def pick_price_now(featured: list[dict], home: str, away: str, pick: dict) -> int | None:
    """The best price the staged featured (bulk) lines offer now on a pick's
    own market, side and line (Cooper, 2026-12-09, "all 4": flag a best bet
    whose price has moved past "bet down to"). The site rebuilds every half
    hour before puck drop with fresh bulk lines, so this is the price a
    reader could take now. Moneyline, puck line and game total only, the
    markets the bulk lines carry; None for anything else or when no book
    quotes it."""
    market, sel = pick.get("market"), str(pick.get("selection", "")).lower()
    if market not in ("moneyline", "puck_line", "total_goals"):
        return None
    want = None
    if market != "moneyline":
        try:
            want = float(pick.get("line"))
        except (TypeError, ValueError):
            return None
    top = None
    for r in featured:
        if r.get("home_team") != home or r.get("away_team") != away:
            continue
        if r.get("market") != market or str(r.get("selection", "")).lower() != sel:
            continue
        if want is not None:
            try:
                if abs(float(r.get("line")) - want) > 1e-6:
                    continue
            except (TypeError, ValueError):
                continue
        try:
            price = float(r["american_odds"])
        except (KeyError, TypeError, ValueError):
            continue
        if top is None or _price_rank(price) > _price_rank(top):
            top = price
    return int(top) if top is not None else None


#: The staged per-event file: props and their alternate ladders, as the
#: latest Gameday Refresh (morning card, 20:30 or 22:30 UTC re-price) fetched
#: them. Spelled out for the reason FEATURED_PRICES_FILENAME gives.
PROPS_PRICES_FILENAME = "player_props_staging.csv"


def read_prop_prices(staging: Path) -> list[dict]:
    """The staged prop rows, or none when the file is missing or unreadable."""
    path = Path(staging) / PROPS_PRICES_FILENAME
    if not path.is_file():
        return []
    try:
        with path.open(newline="", encoding="utf-8") as fh:
            return [r for r in csv.DictReader(fh) if r.get("player")]
    except (OSError, UnicodeDecodeError, csv.Error):
        return []


def prop_price_now(staged: list[dict], pick: dict, aliases=None) -> int | None:
    """The best price the staged per-event prices offer now on a prop best
    bet's own game, player, market, side and line (Cooper, 2026-12-09, "all
    4": "price gone" for props). The props are fetched by the morning card
    and re-fetched by the 20:30 and 22:30 UTC re-prices, so this is the
    latest of those, never a capture store. None when no book quotes it."""
    names = aliases or _aliases()
    want_names = set(names(pick.get("player")))
    sel = str(pick.get("selection", "")).lower()
    try:
        want = float(pick.get("line"))
    except (TypeError, ValueError):
        return None
    top = None
    for r in staged:
        if r.get("home_team") != pick.get("home_team") or r.get("away_team") != pick.get("away_team"):
            continue
        if r.get("market") != pick.get("market") or str(r.get("selection", "")).lower() != sel:
            continue
        try:
            if abs(float(r.get("line")) - want) > 1e-6:
                continue
            price = float(r["american_odds"])
        except (KeyError, TypeError, ValueError):
            continue
        if not want_names.intersection(names(r.get("player"))):
            continue
        if top is None or _price_rank(price) > _price_rank(top):
            top = price
    return int(top) if top is not None else None


def price_gone(now: int | None, floor: int | None) -> bool:
    """True when the best price now is worse than the worst price the pick
    still clears its bar at."""
    if now is None or floor is None:
        return False
    return _price_rank(float(now)) < _price_rank(float(floor)) - 1e-9


def headline_line(rows: list[dict], home: str, away: str, market: str) -> float | None:
    lines = []
    for r in rows:
        if r.get("home_team") == home and r.get("away_team") == away and r.get("market") == market:
            try:
                lines.append(float(r["line"]))
            except (KeyError, ValueError):
                pass
    if not lines:
        return None
    return max(set(lines), key=lines.count)


def ml_pair(rows, home, away):
    h, a = best_price(rows, home, away, "moneyline", "home"), best_price(rows, home, away, "moneyline", "away")
    return {"home": h, "away": a} if h is not None and a is not None else None


class ThinHistory(Exception):
    """The game history on disk is below the floor the lab calls thin."""


def load_model(processed: Path, outputs: Path):
    """The fitted team model, the team-name resolver, the schedule's rest
    fact, and whether that fact may move a price.

    ## A thin history projects nothing

    Raises `ThinHistory` when `team_games.csv` holds fewer games than
    `config.THIN_HISTORY_GAMES`, the line below which Gameday Refresh calls
    its own run degraded ("the models are fitted on a thin history").

    This refused only an empty table. Publish Site restores the newest
    Gameday run that carries the state, whatever its conclusion, and lays
    nothing underneath (`--no-merge`), so after a Gameday run that started
    cold — its restore found nothing, and the fetch caches the 600 oldest
    game ids — the board fitted the model on 600 games from 2023-10-10 to
    2024-01-04, published every projection from it, froze that as the day's
    opinion and graded straight up on it the next morning. Measured on the
    real tables against all 3,936 games: VAN @ EDM home win 0.447 against
    0.623, LAK @ COL 0.495 against 0.601, CAR @ PHI 0.512 against 0.410 and
    BOS @ MIN 0.432 against 0.531, every projected winner flipped. A history
    the lab will not stand behind for its own run is not a public opinion,
    so the board shows the schedule and says why, as it already did for a
    missing history. The restore is unchanged: the state and the reports
    still come from one run
    (tests/test_the_board_refuses_a_thin_history.py).

    ## Rest moves a price only while its verdict ships

    `b2b` is the schedule fact — the side played the previous league day —
    and the board publishes it as the chip whatever any verdict says. `rest`
    is whether the fact reaches the model, and it is the recorded `team_b2b`
    verdict, read through `verdicts.ships` from the lab's own `data/outputs`
    (falling back to the recorded directory exactly as the card's does).

    This used to feed the fact into every price unconditionally. The card
    applies rest only while `ships("team_b2b", output_dir=outputs)` is true
    (`scripts/run_gameday_card.py`), so once Experiment Refresh's drift PR
    withdrew the policy the card would price every side rested while the
    board kept publishing the adjusted winProb, projGoals, fair odds,
    coverProb, overProb and regulation split, froze them as the day's first
    opinion, and graded straight up on them. Measured on the real history
    with the verdict withdrawn: on 2025-03-02 the card priced Pittsburgh (at
    home, the night after playing) at 0.4370 and the board published 0.4141,
    fair +142; over the 2025-26 regular season, refitted each day as the
    board fits, the flag moved the published winProb by a median 3.6 points
    (max 4.6) in the 358 of 1,312 games with a tired side and flipped the
    projected winner in 39. A withdrawn policy is withdrawn from the public
    page as well, or the page shows a policy nobody stands behind beside a
    pick priced without it.
    """
    try:
        from nhl_betting_lab.config import THIN_HISTORY_GAMES
        from nhl_betting_lab.data.build_datasets import load_team_games
        from nhl_betting_lab.models.team_model import TeamModel
        from nhl_betting_lab.providers.team_names import build_team_name_map, resolve_team
        from nhl_betting_lab.rest import (
            last_played_dates,
            last_played_rinks,
            played_previous_day,
            schedule_state,
        )
        from nhl_betting_lab.verdicts import ships, source
    except ImportError:
        return None
    games = load_team_games(processed)
    if games.empty:
        return None
    if len(games) < THIN_HISTORY_GAMES:
        print(
            f"The game history holds {len(games)} games, fewer than the "
            f"{THIN_HISTORY_GAMES} below which Gameday Refresh calls its run "
            "degraded, so the board projects nothing from it."
        )
        raise ThinHistory(len(games))
    model = TeamModel().fit(games)
    ratings = rate_on_xg(model, games, processed)
    names = build_team_name_map()
    last = last_played_dates(games)
    rinks = last_played_rinks(games)
    rest = ships("team_b2b", output_dir=outputs)
    print(
        f"Back-to-back adjustment on the board: team_b2b={'in force' if rest else 'off'} "
        f"(verdict read from {source('team_b2b', output_dir=outputs)})."
    )
    return {
        "model": model,
        "resolve": lambda label: resolve_team(label, names),
        "b2b": lambda team, day: played_previous_day(last, team, day),
        # Rest and travel, as the card prices them (Cooper, 2026-10-21).
        "schedule": lambda home, away, day: {
            team: schedule_state(rinks.get(team), day, home) for team in (home, away)
        },
        "rest": rest,
        "ratings": ratings,
    }


#: The team ratings Publish Site writes in the run that builds the board
#: (`scripts/run_shadow_stats.py --tables-only`), relative to the processed
#: directory. Read as a file, so this builder imports nothing from the shadow
#: package.
SHADOW_RATINGS = "shadow_team_ratings.json"


def rate_on_xg(model, games, processed: Path) -> str:
    """Rate the board's teams on expected goals and goaltending, as Cooper
    asked on 2026-10-05: built into the site's numbers, not shown beside them.

    The same ratings the card's team markets are priced on
    (`models.team_ratings.apply_xg_ratings`), so the board's probabilities and
    the card's picks come from one model. Returns "xg", or "goals" with a
    `::warning::` when the ratings file is missing, unreadable or stale; then
    the board publishes the goals ratings rather than nothing.
    """
    from nhl_betting_lab.models.team_ratings import apply_xg_ratings

    ratings, detail = apply_xg_ratings(model, games, processed)
    if ratings == "xg":
        print(f"Board ratings: {detail}.")
    else:
        print(f"::warning::{detail}; the board is rated on goals.")
    return ratings


def read_team_table(processed: Path) -> dict:
    """The ratings file the card and the board are rated on, or {} without it."""
    try:
        return json.loads((processed / SHADOW_RATINGS).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _board_abbr(code: object) -> str:
    """A club code or name (the card's, Daily Faceoff's) as the board's abbreviation, or ""."""
    text = str(code or "").strip()
    if text.upper() in TEAMS:
        return text.upper()
    key = _team_key(text)
    if key == _team_key("Utah Hockey Club"):
        return "UTA"
    for abbr, (full, short, *_rest) in TEAMS.items():
        if key in (_team_key(full), _team_key(short)):
            return abbr
    return ""


def card_lineup_impact(card: dict, away: str, home: str) -> dict | None:
    """What tonight's missing players do to each club (Cooper, 2026-12-08,
    item 4), from the card's `team_lineups`: who is missing and how much the
    card moved the club's scoring (attack) and goals allowed (defence), as
    percent changes. None when neither club has an entry."""
    by_abbr: dict[str, dict] = {}
    for entry in card.get("team_lineups") or []:
        abbr = _board_abbr(entry.get("club"))
        if abbr:
            by_abbr[abbr] = entry
    out: dict[str, dict] = {}
    for side, abbr in (("away", away), ("home", home)):
        entry = by_abbr.get(abbr)
        if not entry:
            continue
        attack, defence = _real(entry.get("attack")), _real(entry.get("defence"))
        names = [str(n) for n in entry.get("absent") or [] if str(n).strip()]
        if not names and attack in (None, 1.0) and defence in (None, 1.0):
            continue
        out[side] = {"absent": names,
                     "attackPct": None if attack is None else round((attack - 1.0) * 100, 1),
                     "defencePct": None if defence is None else round((defence - 1.0) * 100, 1)}
    return out or None


def flag_changes(games: list[dict], frozen_path: Path, now: datetime) -> int:
    """Mark each game still to face off whose lines or starting goalie changed
    since the morning (Cooper, 2026-12-08, item 5): `changes`, plain lines
    naming the club. Lines are compared with the day's first Daily Faceoff
    read (`lineup.<side>.changes`); goalies with the goalie the day's frozen
    board listed. Returns how many games were flagged."""
    frozen: dict[str, dict] = {}
    if frozen_path.is_file():
        try:
            frozen = {str(g.get("id")): g for g in (json.loads(frozen_path.read_text(encoding="utf-8")).get("games") or [])
                      if isinstance(g, dict)}
        except (OSError, ValueError, AttributeError):
            frozen = {}
    flagged = 0
    for row in games:
        start = _moment(row.get("startUtc"))
        if start is not None and start <= now:
            continue
        notes: list[str] = []
        old = frozen.get(str(row.get("id"))) or {}
        for side in ("away", "home"):
            abbr = (row.get(side) or {}).get("abbr") or ""
            was = ((old.get(side) or {}).get("goalie") or {}).get("name")
            now_goalie = ((row.get(side) or {}).get("goalie") or {}).get("name")
            if was and now_goalie and _name_key(was) != _name_key(now_goalie):
                notes.append(f"{abbr}: {now_goalie} now starting in net, not {was}")
            lineup = (row.get("lineup") or {}).get(side) or {}
            notes += [f"{abbr}: {c}" for c in lineup.get("changes") or []]
        if notes:
            row["changes"] = notes
            flagged += 1
    return flagged


def card_factors(card: dict, provider: tuple[str, str] | None) -> list[dict] | None:
    """The card's own layer-by-layer home win chance for one game
    (`factor_breakdown.slate_breakdowns`, gameday_card.json's `team_factors`)."""
    if not provider:
        return None
    for entry in card.get("team_factors") or []:
        if (entry.get("home_team"), entry.get("away_team")) == tuple(provider):
            steps = []
            for step in entry.get("steps") or []:
                win = _real(step.get("homeWin"))
                if win is None:
                    return None
                steps.append({"key": str(step.get("key", "")), "label": str(step.get("label", "")),
                              "homeWin": win, "delta": _real(step.get("delta")) or 0.0,
                              "homeGoals": _real(step.get("homeGoals")), "awayGoals": _real(step.get("awayGoals"))})
            return steps or None
    return None


def team_comparison(table: dict, home: str, away: str, home_key: str, away_key: str) -> dict | None:
    """Each side's attack, defence, form, home ice and goaltending from the
    ratings file: multipliers on the league average (1.00), so 1.08 attack
    scores 8% more and 0.92 defence allows 8% fewer."""
    teams = table.get("teams") or {}
    out = {}
    for side, abbr, key in (("home", home, home_key), ("away", away, away_key)):
        rate = teams.get(key) or teams.get(abbr)
        if not isinstance(rate, dict):
            return None
        club = key if key in teams else abbr
        form = (table.get("form") or {}).get(club) or {}
        out[side] = {
            "attack": _real(rate.get("attack")), "defence": _real(rate.get("defence")),
            "formAttack": _real(form.get("attack")), "formDefence": _real(form.get("defence")),
            "homeIce": _real((table.get("home_ice") or {}).get(club)),
            "goaltending": _real((table.get("team_goalie") or {}).get(club)),
        }
    return out


def ratings_page(lab: Path) -> dict:
    """ratings.json: every team's ratings and the skaters whose defence moves a
    lineup most, for the Methods page. Multipliers on the league average
    (1.00); goals prevented a game for skaters. Empty lists without the file."""
    processed = lab / "data" / "processed"
    table = read_team_table(processed)
    teams = []
    for club, rate in sorted((table.get("teams") or {}).items()):
        if not isinstance(rate, dict):
            continue
        form = (table.get("form") or {}).get(club) or {}
        abbr = club if club in TEAMS else next((k for k, v in TEAMS.items() if v[0] == club), club)
        teams.append({"abbr": abbr, "name": TEAMS.get(abbr, (club,))[0],
                      "attack": _real(rate.get("attack")), "defence": _real(rate.get("defence")),
                      "formAttack": _real(form.get("attack")), "formDefence": _real(form.get("defence")),
                      "homeIce": _real((table.get("home_ice") or {}).get(club)),
                      "goaltending": _real((table.get("team_goalie") or {}).get(club))})
    names: dict[str, tuple[str, str]] = {}
    path = processed / PLAYER_LOGS_FILENAME
    defence = {str(k): _real(v) for k, v in (table.get("skater_defence") or {}).items()}
    if defence and path.is_file():
        try:
            with path.open(newline="", encoding="utf-8") as fh:
                for r in csv.DictReader(fh):
                    pid = str(r.get("player_id") or "").strip()
                    if pid in defence:
                        names[pid] = (str(r.get("player") or ""), str(r.get("team") or "").strip().upper())
        except (OSError, UnicodeDecodeError, csv.Error):
            names = {}
    rated = sorted(((v, k) for k, v in defence.items() if v is not None and k in names), reverse=True)
    row = lambda v, k: {"player": names[k][0], "team": names[k][1], "goalsPrevented": v}  # noqa: E731
    return {
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "through": table.get("last_game_date"),
        "teams": teams,
        "unseenGoalie": _real(table.get("unseen_goalie")),
        # None until the shift charts are cached and a skater is rated; the
        # page says the ratings appear once they are.
        "defence": {"best": [row(v, k) for v, k in rated[:10]], "worst": [row(v, k) for v, k in rated[-10:][::-1]],
                    "rated": len(defence), "games": table.get("skater_defence_games")} if rated else None,
    }


#: Calibration buckets for the favoured side's published win chance.
RECORD_BUCKETS = ((0.50, 0.55), (0.55, 0.60), (0.60, 0.65), (0.65, 0.70), (0.70, 1.01))


def _wilson(wins: int, n: int) -> tuple[float, float] | None:
    if n <= 0:
        return None
    z, p = 1.96, wins / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return round(centre - half, 4), round(centre + half, 4)


def _no_vig_home(moneyline: dict | None) -> float | None:
    cur = (moneyline or {}).get("current") or {}
    h, a = _real(cur.get("home")), _real(cur.get("away"))
    if h is None or a is None or h == 0 or a == 0:
        return None
    ph, pa = implied(h), implied(a)
    return ph / (ph + pa) if ph + pa > 0 else None


def finals_for(day: date, history_dir: Path) -> dict[str, tuple[int, int]] | None:
    """{game id: (home goals, away goals)} for a played night, kept under
    history/finals/ once every game on it is final; None when the schedule
    cannot be read."""
    kept = history_dir / "finals" / f"{day.isoformat()}.json"
    if kept.is_file():
        try:
            return {k: (int(v[0]), int(v[1])) for k, v in json.loads(kept.read_text(encoding="utf-8")).items()}
        except (OSError, ValueError, TypeError, IndexError):
            pass
    try:
        games = schedule_for(day)
    except Exception:  # noqa: BLE001 - a schedule outage leaves the night out
        return None
    out, done = {}, True
    for g in games:
        if g.get("gameState") in {"OFF", "FINAL"}:
            out[str(g["id"])] = (int(g["homeTeam"].get("score", 0)), int(g["awayTeam"].get("score", 0)))
        elif int(g.get("gameType", 2)) == REGULAR_SEASON_GAME_TYPE:
            done = False
    if done and out:
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_text(json.dumps({k: list(v) for k, v in out.items()}), encoding="utf-8")
    return out


#: Totals and puck-line calibration (record.json `markets`): 5-point bands,
#: merged until each holds at least this many games.
MARKET_BUCKET_WIDTH = 0.05
MARKET_BUCKET_MIN_GAMES = 10

#: The Due List's calibration block counts priced entries from this night on.
DUE_LIST_TRACKED_FROM = "2026-10-09"


def _market_buckets(rows: list[tuple[float, bool]]) -> dict | None:
    """{games, buckets} for (published chance, came in) pairs: 5-point bands
    by the published chance, each merged into its neighbour toward the middle
    until it holds MARKET_BUCKET_MIN_GAMES (a lone thin band stays), with a
    95% Wilson interval on how often the side came in."""
    if not rows:
        return None
    bands: dict[int, list] = {}
    for p, hit in rows:
        bands.setdefault(min(int(p / MARKET_BUCKET_WIDTH), int(1 / MARKET_BUCKET_WIDTH) - 1), []).append((p, hit))
    spans = [[k, k, v] for k, v in sorted(bands.items())]
    while len(spans) > 1:
        thin = [i for i, s in enumerate(spans) if len(s[2]) < MARKET_BUCKET_MIN_GAMES]
        if not thin:
            break
        # The thinnest tail first: the outermost thin band folds inward.
        i = thin[0] if thin[0] == 0 or thin[-1] != len(spans) - 1 else thin[-1]
        j = i + 1 if i < len(spans) - 1 and (i == 0 or len(spans[i + 1][2]) <= len(spans[i - 1][2])) else i - 1
        a, b = sorted((i, j))
        spans[a:b + 1] = [[spans[a][0], spans[b][1], spans[a][2] + spans[b][2]]]
    buckets = []
    for lo, hi, members in spans:
        n, hits = len(members), sum(1 for _, h in members if h)
        buckets.append({"low": round(lo * MARKET_BUCKET_WIDTH, 2), "high": round(min((hi + 1) * MARKET_BUCKET_WIDTH, 1.0), 2),
                        "games": n, "predicted": round(sum(p for p, _ in members) / n, 4),
                        "actual": round(hits / n, 4), "interval": _wilson(hits, n)})
    return {"games": len(rows), "buckets": buckets}


def _total_row(g: dict, final: tuple[int, int]) -> tuple[float, bool] | None:
    tot = g.get("total") or {}
    p, line = _real(tot.get("overProb")), _real(tot.get("current"))
    if p is None or line is None or not 0 <= p <= 1:
        return None
    goals = final[0] + final[1]
    return None if goals == line else (p, goals > line)


def _puck_line_row(g: dict, final: tuple[int, int]) -> tuple[float, bool] | None:
    pl = g.get("puckLine") or {}
    p, line, fav = _real(pl.get("coverProb")), _real(pl.get("line")), pl.get("favorite")
    if p is None or line is None or not 0 <= p <= 1:
        return None
    home, away = (g.get("home") or {}).get("abbr"), (g.get("away") or {}).get("abbr")
    if fav == home:
        margin = final[0] - final[1]
    elif fav == away:
        margin = final[1] - final[0]
    else:
        return None
    return None if margin + line == 0 else (p, margin + line > 0)


def due_list_record(rows: list[dict]) -> dict | None:
    """record.json `dueList`: the Due List on calibration terms. Priced,
    graded entries since DUE_LIST_TRACKED_FROM: how many, how often they hit
    (pushes left out), the American price of their mean decimal odds, and the
    hit rate that price breaks even at (1 / mean decimal odds, which is the
    flat-stake break-even). No units and no return; those are on All results."""
    due = [r for r in rows if r.get("group") == "due" and (r.get("date") or "") >= DUE_LIST_TRACKED_FROM
           and r.get("result") in ("win", "loss") and _real(r.get("price"))]
    if not due:
        return None
    decimal = sum(1 + win_profit(float(r["price"])) for r in due) / len(due)
    avg = (decimal - 1) * 100 if decimal >= 2 else -100 / (decimal - 1)
    return {"entries": len(due), "hitRate": round(sum(r["result"] == "win" for r in due) / len(due), 4),
            "avgPrice": round(avg), "breakEven": round(1 / decimal, 4)}


def track_record(today: date, history_dir: Path, tracked: list[dict] | None = None) -> dict:
    """record.json: how the published win chances held up, and which way the
    market moved after each moneyline pick was published.

    Every frozen board before `today`: each regular-season game with a
    published win chance and a final is one game. Calibration buckets the
    favoured side's chance and counts how often it won (95% Wilson interval);
    the market's no-vig chance at the time of the freeze is scored beside the
    model's (Brier, lower is better) on the games that carried both. Movement
    reads the board's own line series (history/lines/<day>.json, the prices
    the board published through the day): for a moneyline pick, whether the
    home price at the day's last build moved toward the picked side. Nothing
    here is a return: units live on All results (tracker.json).

    `markets` scores the totals (by the over's published chance, against the
    over coming in) and the puck line (by the favourite's cover chance), each
    absent until a game has settled; `dueList` reads the tracked rows.
    """
    games = []
    totals: list[tuple[float, bool]] = []
    puck: list[tuple[float, bool]] = []
    moves = {"toward": 0, "against": 0, "flat": 0}
    nights = 0
    for path in sorted(history_dir.glob("*.json")):
        m = FROZEN_BOARD.match(path.name)
        if not m or m.group(1) >= today.isoformat():
            continue
        try:
            board = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if board.get("phase") == "preseason":
            continue
        shown = [g for g in board.get("games") or [] if isinstance(g, dict)
                 and isinstance((g.get("home") or {}).get("winProb"), (int, float))]
        if not shown:
            continue
        finals = finals_for(date.fromisoformat(m.group(1)), history_dir)
        if finals is None:
            continue
        nights += 1
        try:
            series = json.loads((history_dir / "lines" / path.name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            series = {}
        for g in shown:
            final = finals.get(str(g.get("id")))
            if not final or final[0] == final[1]:
                continue
            for rows, row in ((totals, _total_row(g, final)), (puck, _puck_line_row(g, final))):
                if row:
                    rows.append(row)
            p = float(g["home"]["winProb"])
            games.append({"p": p, "won": final[0] > final[1], "market": _no_vig_home(g.get("moneyline"))})
            pick = g.get("pick") or {}
            points = ((series.get(str(g.get("id"))) or {}).get("ml_home")) or []
            if pick.get("market") == "Moneyline" and len(points) >= 1:
                first = _real(((g.get("moneyline") or {}).get("current") or {}).get("home"))
                last = _real(points[-1].get("v"))
                if first is None or last is None:
                    continue
                change = implied(last) - implied(first)
                if pick.get("side") not in ("home", "away"):
                    continue
                home_pick = pick.get("side") == "home"
                if abs(change) < 0.005:
                    moves["flat"] += 1
                elif (change > 0) == home_pick:
                    moves["toward"] += 1
                else:
                    moves["against"] += 1
    buckets = []
    for low, high in RECORD_BUCKETS:
        rows = [(max(r["p"], 1 - r["p"]), r["won"] == (r["p"] >= 0.5)) for r in games
                if low <= max(r["p"], 1 - r["p"]) < high]
        n, wins = len(rows), sum(1 for _, w in rows if w)
        buckets.append({"low": low, "high": min(high, 1.0), "games": n,
                        "predicted": round(sum(p for p, _ in rows) / n, 4) if n else None,
                        "actual": round(wins / n, 4) if n else None, "interval": _wilson(wins, n)})
    both = [r for r in games if r["market"] is not None]
    brier = (lambda key: round(sum((r[key] - r["won"]) ** 2 for r in both) / len(both), 4)) if both else None
    if not games:
        # Opening day: nothing settled, so no bucket to draw.
        buckets = []
    return {
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "nights": nights, "games": len(games), "buckets": buckets,
        "brier": {"games": len(both), "model": brier("p"), "market": brier("market")} if both else None,
        "movement": dict(moves, picks=sum(moves.values())),
        **({"markets": markets} if (markets := {k: v for k, v in (("total", _market_buckets(totals)),
                                                                   ("puckLine", _market_buckets(puck))) if v}) else {}),
        **({"dueList": due} if (due := due_list_record(tracked or [])) else {}),
    }


def _site_history():
    """`web/site_history.py`, loaded from beside this file. It owns the rule
    for when a board may be frozen, and freezes the same file after this
    script does: one copy of the rule, so the two freezes cannot disagree."""
    path = Path(__file__).resolve().with_name("site_history.py")
    spec = importlib.util.spec_from_file_location("_nhl_site_history", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _prop_leans_module():
    """`web/prop_leans.py`, loaded from beside this file."""
    path = Path(__file__).resolve().with_name("prop_leans.py")
    spec = importlib.util.spec_from_file_location("_nhl_prop_leans", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lean_season_line(leans: dict | None) -> dict | None:
    """The prop leans' season line for board.json `record.propLeans` and
    results.json `props.seasonLeans`, from prop_leans.json's graded season:
    w, l, p, nights, and units and staked at LEAN stakes (1u a lean, prop_leans.stake). None when the
    record was not built."""
    s = (leans or {}).get("season")
    if not isinstance(s, dict):
        return None
    line = {k: s[k] for k in ("w", "l", "p", "void", "units", "staked") if k in s}
    line["nights"] = int(leans.get("nights") or 0)
    line["stake"] = RECORD_STAKE
    return line


def prop_leans_page(lab: Path, ref: str, today: date) -> dict:
    """prop_leans.json: the card's prop leans graded at 1u (to win 1u on a minus price;
    +200 and longer smaller, prop_leans.stake), season long
    (web/prop_leans.py). A card-feed ref this checkout cannot read writes a
    file that says so, with no record, never an empty one."""
    module = _prop_leans_module()
    by_key = {_team_key(name): abbr for abbr, (name, *_rest) in TEAMS.items()}
    by_key.update({"stlouisblues": "STL", "montrealcanadiens": "MTL", "utahhockeyclub": "UTA"})
    cache: dict = {}

    def directory(name, home, away):
        if not home or not away:
            return None, None
        if not cache:  # read once, and only when a lean is graded
            cache["players"] = read_player_directory(lab / "data" / "processed")
            cache["aliases"] = _aliases()
        pid, team, _position = _prop_player(cache["players"], name, home, away, cache["aliases"])
        return pid, team

    try:
        return module.build(lab, ref, today=today, directory=directory, abbr=lambda n: by_key.get(_team_key(n)))
    except Exception as exc:  # a missing ref, an unreadable history
        return {"status": "unavailable", "stake": module.LEAN_STAKE, "rows": [],
                "note": f"The prop leans record could not be read from card-feed this run ({type(exc).__name__})."}


#: What a started game keeps from the day's frozen board when this build
#: could not price it. The prices are staged for games still to face off, so
#: a build after puck drop holds no line for a game under way and used to
#: drop its total, its lines and its pick (Cooper, 2026-11-22: "once games
#: have started/ended on the website they need to still show what our
#: projected total and the projected winner were").
STARTED_GAME_KEYS = ("priced", "moneyline", "puckLine", "total", "regulation", "pick", "factors")
STARTED_SIDE_KEYS = ("projGoals", "winProb", "b2b")


def keep_started_projections(games: list[dict], frozen_path: Path, now: datetime) -> int:
    """Give each game that has started, and that this build did not price,
    the projection, lines and pick the day's frozen board published for it.

    A game this build priced keeps its own figures, and so does a game the
    frozen board did not project. A side's projected goals and win chance
    are filled only where this build has none. Returns how many games were
    filled. Nothing is repriced: these are the figures already published.
    """
    if not frozen_path.is_file():
        return 0
    try:
        frozen = json.loads(frozen_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    by_id = {str(g.get("id")): g for g in (frozen.get("games") or []) if isinstance(g, dict)}
    filled = 0
    for row in games:
        start = _moment(row.get("startUtc"))
        if start is None or start > now:
            continue
        old = by_id.get(str(row.get("id")))
        if not old or not isinstance((old.get("home") or {}).get("winProb"), (int, float)):
            continue
        for side in ("away", "home"):
            mine, theirs = row.setdefault(side, {}), old.get(side) or {}
            for key in STARTED_SIDE_KEYS:
                if mine.get(key) is None and theirs.get(key) is not None:
                    mine[key] = theirs[key]
        if row.get("priced"):
            continue
        for key in STARTED_GAME_KEYS:
            if key in old:
                row[key] = old[key]
        filled += 1
    return filled


def build_board(day: date, lab: Path, history_dir: Path) -> dict:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    games = schedule_for(day)
    preseason = all(int(g.get("gameType", 1)) == 1 for g in games) if games else day < SEASON_OPENS
    teams: dict[str, dict] = {}
    out_games: list[dict] = []
    #: (provider home, provider away) -> (game id, home abbr, away abbr), for
    #: every game this build matched to the staged prices. The props join
    #: through it exactly as the team pick does (build_props).
    matched: dict[tuple[str, str], tuple[str, str, str]] = {}

    card = {}
    card_path = lab / "data" / "outputs" / "gameday_card.json"
    if card_path.is_file():
        card = json.loads(card_path.read_text(encoding="utf-8"))
    candidates = [r for r in card.get("best_bets", []) + card.get("leans", []) + card.get("passes", []) if r.get("market") in MARKET_LABEL]
    drought_listed = read_drought_list(lab, day) if not preseason else None
    hot_listed = read_hot_list(lab, day) if not preseason else None
    prices = todays_rows(read_prices(lab / "data" / "staging"), day) if not preseason else []
    featured = todays_rows(read_prices(lab / "data" / "staging", featured_only=True), day) if not preseason else []
    opens = earliest_capture(lab / "data" / "processed", day) if not preseason else []
    # Tonight's starters as Daily Faceoff lists them, re-read on every build so
    # an afternoon confirmation replaces the morning's projection.
    starters = read_starting_goalies(lab / "data" / "processed", day)
    # Tonight's lines, D pairs and power-play units (Cooper, 2026-12-08), re-read
    # on every build so the game pages follow Daily Faceoff until puck drop.
    lineups = read_lineups(lab / "data" / "processed", day, reported_out_names(lab, day)) if not preseason else {}
    lab_model, thin = None, False
    team_table = read_team_table(lab / "data" / "processed")
    home_key = away_key = ""
    if not preseason:
        try:
            lab_model = load_model(lab / "data" / "processed", lab / "data" / "outputs")
        except ThinHistory:
            thin = True

    for g in games:
        away, home = g["awayTeam"], g["homeTeam"]
        a, h = away["abbrev"], home["abbrev"]
        teams.setdefault(a, team_entry(a))
        teams.setdefault(h, team_entry(h))
        venue = g.get("venue", {}).get("default", "")
        tv = " / ".join(sorted({b.get("network", "") for b in g.get("tvBroadcasts", []) if b.get("network")})) or "Local / ESPN+"
        row = {
            "id": str(g["id"]), "startUtc": g["startTimeUTC"], "venue": venue,
            "city": g.get("venueLocation", {}).get("default", ""), "tv": tv,
            "away": {"abbr": a, "record": away.get("record", "")}, "home": {"abbr": h, "record": home.get("record", "")},
            "pick": None,
            # Whether this build attached market prices to the game. A null
            # pick used to be the whole story, and the page read every null
            # as "No market clears the edge bar" — including games this build
            # held no price for. Until 2026-09-29 Publish Site restored no
            # staged prices, so from opening night that would have been every
            # regular-season game: 5 of 5 published as edge-bar passes while
            # the card held a best bet (MTL @ TOR moneyline home +112, edge
            # 0.110), and the history froze 0 bets for the day. A game nobody
            # priced is not a pass — and a build holding another day's rows
            # (todays_rows) has priced nobody either.
            "priced": False,
            # Whether this game is anything but a regular-season game. The
            # night used to be judged once, `preseason` above, and this loop
            # never read the game's own gameType: on a mixed night (one
            # regular-season game and one exhibition, 2026-09-29) the board
            # read "regular", projected and priced BOTH, froze both, and
            # settle() graded both the next morning. The models are fitted on
            # regular-season games and the card never prices an exhibition,
            # so an exhibition is published as schedule only, whatever else
            # is on the night — no projection, no line, no pick — and with no
            # projGoals, settle() and site_history's bet count pass it by.
            # The game type is published so the page can say why the game
            # carries nothing, which "Not priced" would misstate. A game with
            # no type reads as preseason, as `preseason` above reads it.
            "gameType": int(g.get("gameType", 1)),
        }
        if row["gameType"] == REGULAR_SEASON_GAME_TYPE:
            # Every regular-season game carries the list, empty when nobody
            # qualifies or the game has started. It needs the card's list
            # and nothing of the model, so it is written even on a board
            # that could not project.
            begun = (_moment(g["startTimeUTC"]) or datetime.min.replace(tzinfo=timezone.utc)) <= datetime.now(timezone.utc)
            row["drought"] = drought_for_game(drought_listed, h, a, begun)
            if hot_listed is not None:
                row["hot"] = hot_for_game(hot_listed, h, a, begun)
            if h in lineups or a in lineups:
                row["lineup"] = {"away": lineups.get(a), "home": lineups.get(h)}
        if not preseason and lab_model and row["gameType"] == REGULAR_SEASON_GAME_TYPE:
            home_key = lab_model["resolve"](f"{home.get('placeName', {}).get('default', '')} {home.get('commonName', {}).get('default', '')}".strip()) or h
            away_key = lab_model["resolve"](f"{away.get('placeName', {}).get('default', '')} {away.get('commonName', {}).get('default', '')}".strip()) or a
            hb, ab = lab_model["b2b"](home_key, day.isoformat()), lab_model["b2b"](away_key, day.isoformat())
            # The chip publishes the schedule fact; the prices see it only
            # while the team_b2b verdict ships (see load_model). This passed
            # hb/ab straight through, so a withdrawn policy kept moving
            # every figure below.
            rest = {"home_b2b": hb and lab_model["rest"], "away_b2b": ab and lab_model["rest"]}
            m = lab_model["model"]
            if "schedule" in lab_model:
                m.schedule_state = lab_model["schedule"](home_key, away_key, day.isoformat())
            eh, ea = m.expected_goals(home_key, away_key, **rest)
            ml = m.moneyline_probabilities(home_key, away_key, **rest)
            reg = m.regulation_3_way_probabilities(home_key, away_key, **rest)
            row["home"].update({"projGoals": round(eh, 2), "winProb": round(ml["home"], 4), "b2b": hb})
            row["away"].update({"projGoals": round(ea, 2), "winProb": round(ml["away"], 4), "b2b": ab})
            # Provider rows are keyed by the provider's team strings; match on either.
            provider_home = next((r["home_team"] for r in prices if lab_model["resolve"](r.get("home_team", "")) == home_key), None)
            provider_away = next((r["away_team"] for r in prices if lab_model["resolve"](r.get("away_team", "")) == away_key), None)
            if provider_home and provider_away:
                row["priced"] = True
                row["_provider"] = (provider_home, provider_away)
                matched[(provider_home, provider_away)] = (row["id"], h, a)
                cur, opn = ml_pair(prices, provider_home, provider_away), ml_pair(opens, provider_home, provider_away)
                # The open is the game's first line-movement capture
                # (earliest_capture), or it is missing. It used to fall back
                # to the current price, and
                # Publish Site restores no capture, so every "Open" it could
                # publish was the current price under another name: a line
                # that never moved because it was only ever read once.
                row["moneyline"] = {"open": opn, "current": cur, "fair": {"home": to_american(ml["home"]), "away": to_american(ml["away"])}}
                live = live_lines(featured, provider_home, provider_away)
                if live:
                    row["liveLines"] = live
                fav_home = ml["home"] >= ml["away"]
                pl = m.puck_line_probabilities(home_key, away_key, line=1.5, **rest)
                row["puckLine"] = {
                    "favorite": h if fav_home else a, "line": -1.5,
                    "price": best_price(prices, provider_home, provider_away, "puck_line", "home" if fav_home else "away", -1.5),
                    "coverProb": round(pl["home_minus" if fav_home else "away_minus"], 4),
                }
                # The line from the featured rows only; a ladder rung is not
                # the line (read_prices). The open total is None while the
                # capture holds nothing but rungs (earliest_capture).
                line = headline_line(featured, provider_home, provider_away, "total_goals")
                if line is not None:
                    tot = m.total_probabilities(home_key, away_key, line=line, **rest)
                    row["total"] = {
                        "open": headline_line(opens, provider_home, provider_away, "total_goals"), "current": line,
                        "overPrice": best_price(prices, provider_home, provider_away, "total_goals", "over", line),
                        "underPrice": best_price(prices, provider_home, provider_away, "total_goals", "under", line),
                        "proj": round(eh + ea + m.overtime_rate, 2), "overProb": round(tot["over"], 4),
                    }
                    side = total_side(row["total"], day=day.isoformat())
                    if side:
                        row["total"]["side"] = side
                row["regulation"] = {
                    "home": round(reg["home"], 4), "draw": round(reg["draw"], 4), "away": round(reg["away"], 4),
                    "prices": {s: best_price(prices, provider_home, provider_away, "regulation_3_way", s) for s in ("home", "draw", "away")},
                }
                # A best bet first, and a lean only on a game with none; the
                # pick says which it is. This took the highest edge among
                # every row but the passes and set no `kind`, and the page
                # reads a pick without one as a bet. So a lean was headed
                # "Best bet", counted in the strip and in history/index.json's
                # `bets`, and graded into the Results record. A lean's edge
                # can be the game's largest precisely because what stopped it
                # was not the edge (a stake-excluded market, a rung that
                # one-stake-per-outcome demoted), so it also displaced the
                # game's real best bet. Pinned by
                # tests/test_a_lean_is_never_published_as_a_best_bet.py.
                mine = [c for c in candidates if c.get("home_team") == provider_home and c.get("away_team") == provider_away]
                for section, kind in (("Best bets", "bet"), ("Leans", "lean")):
                    rows = [c for c in mine if c.get("section") == section]
                    if rows:
                        top = max(rows, key=lambda c: float(c.get("edge", 0)))
                        row["pick"] = {
                            "kind": kind, "market": MARKET_LABEL[top["market"]], "label": pick_label(top, h, a),
                            "price": int(float(top["american_odds"])), "edgePct": round(float(top["edge"]) * 100, 1),
                            **pick_side_and_line(top),
                        }
                        # Cooper, 2026-11-01: the worst price the pick still
                        # clears its bar at, as the card wrote it. Absent on a
                        # card written before the field, never computed here.
                        floor = _int_price(top.get("bet_down_to"))
                        if floor is not None:
                            row["pick"]["betDownTo"] = floor
                        # Cooper, 2026-12-09: the price a reader can take now,
                        # and whether it has moved past "bet down to".
                        now_price = pick_price_now(featured, provider_home, provider_away, top)
                        if now_price is not None:
                            row["pick"]["priceNow"] = now_price
                            row["pick"]["priceGone"] = price_gone(now_price, floor)
                        # The card's stake, for the results tracker
                        # (Tracker.dc.html). A lean carries none.
                        stake = _real(top.get("suggested_units")) if kind == "bet" else None
                        if stake:
                            row["pick"]["units"] = stake
                        break
        for side, abbr in (("away", a), ("home", h)):
            if abbr in starters:
                row[side]["goalie"] = dict(starters[abbr])
        if row["gameType"] == REGULAR_SEASON_GAME_TYPE and lab_model:
            # The game page (Game.dc.html): where the card's number comes from,
            # and the two teams' ratings side by side.
            steps = card_factors(card, row.get("_provider"))
            if steps:
                row["factors"] = steps
            missing = card_lineup_impact(card, a, h)
            if missing:
                row["missing"] = missing
            compare = team_comparison(team_table, h, a, home_key, away_key)
            if compare:
                row["ratings"] = compare
        row.pop("_provider", None)
        out_games.append(row)

    keep_started_projections(out_games, history_dir / f"{day.isoformat()}.json", datetime.now(timezone.utc))
    flag_changes(out_games, history_dir / f"{day.isoformat()}.json", datetime.now(timezone.utc))
    record = load_record(lab / "data" / "outputs" / "forward_evidence.json")
    # Published so the page can name the gate that ACTUALLY stopped a pick.
    # With nothing allowlisted the card never reaches the edge bar, so saying
    # it failed the bar reports a model judgement where a permission gate is
    # what happened. With markets allowlisted the bar is exactly what stopped
    # it. The page cannot tell which without being told.
    allowlisted = allowlisted_markets(lab)
    notice = None
    if preseason:
        # "and picks" used to be in this sentence and was not true, because
        # the card selects only from allowlisted markets. The allowlist is no
        # longer empty, so the clause is read rather than asserted — and
        # "no demonstrated edge" is NOT read, because approving a market says
        # its prices may be used and says nothing about whether the model
        # beats them.
        gate = (
            f"{len(allowlisted)} market(s) are allowlisted"
            if allowlisted
            else "No market is allowlisted"
        )
        notice = ("Exhibition slate. The model is fitted on regular-season games only and prices nothing before opening night on "
                  "September 29. Tonight shows the schedule; projections and market lines arrive with the first regular-season "
                  f"card. {gate}, and the model has no demonstrated edge.")
    elif thin:
        # The history was there, and too thin to stand behind (load_model):
        # "not available" would misstate why nothing is projected.
        notice = ("The model's game history on this run is too thin to project from, so the board shows the schedule only: "
                  "no projection, no market line and no pick.")
    elif not lab_model:
        # This said "the schedule and market lines only". The lines are
        # attached inside the model's branch above, so a board without the
        # model carries none, and the sentence promised what was not there.
        notice = ("The model's game history was not available to this run, so the board shows the schedule only: "
                  "no projection, no market line and no pick.")
    elif out_games and not any(g["priced"] for g in out_games):
        # Said nothing before, while the page printed "No market clears the
        # edge bar" under every game. Cause-neutral on purpose: the prices
        # may be absent (a failed fetch; until 2026-09-29 Publish Site
        # restored none), present and unmatched (a team-name map that
        # resolves nothing), or present and another league day's
        # (todays_rows). Either way this build priced no game for this day,
        # and that is all it can truthfully say — "reached this build" alone
        # was untrue on the build todays_rows was written for, where
        # hundreds of yesterday's rows had.
        notice = ("No market price for this league day reached this build, so no game on the board shows a line or a pick. "
                  "A game here without a pick was not priced, which is not the same as the model passing on it.")
    board = {
        "generatedAt": now, "season": "2026–27", "phase": "preseason" if preseason else "regular",
        "boardDate": day.isoformat(), "droughtNote": drought_note(lab, drought_listed is not None), "droughtWindow": drought_window(lab),
        "notice": notice, "record": record, "teams": teams, "games": out_games,
        "allowlistedMarkets": allowlisted,
        # What the projections are rated on (rate_on_xg): "xg", "goals" when
        # the play-by-play table was not usable, None when nothing was projected.
        "ratings": lab_model["ratings"] if lab_model else None,
        # When the Gameday card this board was built from was generated; None
        # when no card was restored. A board built on an earlier day's card is
        # shown but not frozen (web/site_history.py::built_on_stale_state).
        "cardGeneratedAt": card.get("generated_at") or None,
        "props": build_props(day, card, matched, lab, allowlisted, preseason=preseason, priced_any=bool(matched),
                             staged_props=todays_rows(read_prop_prices(lab / "data" / "staging"), day) if not preseason else []),
    }
    history_dir.mkdir(parents=True, exist_ok=True)
    frozen = history_dir / f"{day.isoformat()}.json"
    if _site_history().built_on_stale_state(board):
        print(f"history/{frozen.name}: not frozen; this board was built on a card generated "
              f"{board['cardGeneratedAt'] or 'never'}, not today.")
    elif not frozen.exists():  # the day's first published opinion stands
        frozen.write_text(json.dumps(board, indent=1), encoding="utf-8")
    return board


#: The rule in one sentence (Cooper, 2026-10-07 evening; it replaces the flat
#: 5-game rule shipped in #307). Two bars, and a drought at EITHER lists him.
DROUGHT_RULE_SENTENCE = ("Cooper's Due List, an unstaked list he picks from: a skater with 60+ points, 25+ goals or 60+ assists "
                         "last regular season whose drought in that category has reached its bar (points 60+ → 2 games, "
                         "priced +120 to +200; goals 40+ → 4, 25-39 → 8; assists 60+ → 1 game, priced +100 or longer); "
                         "and, for the big games, a 40+ goal scorer 25 games without 2+ goals, a 40+ "
                         "goal scorer 50 without a hat trick, a 100+ point scorer 3 games without 2+ points, or a goalie "
                         "with 4+ shutouts 12 starts without one.")

#: What a listed row carries beyond the #307 fields, as the card's
#: drought_list.json spells it -> as this board spells it. Each is read, never
#: computed here, and is null when the row lacks it (a list written by the
#: flat-rule card, or a field the lab could not fill).
DROUGHT_BAR_FIELDS = (("tier_bar", "tierBar"), ("surprise_bar", "surpriseBar"), ("one_in", "oneIn"))
DROUGHT_RATE_FIELDS = (("hit_rate", "hitRate"), ("rarity", "rarity"),
                       # 2026-10-31: shots on goal a game during the drought and
                       # before it, and the card's own chance of the over and its
                       # gap to the price (information, never a stake).
                       ("drought_sog", "droughtShots"), ("usual_sog", "usualShots"),
                       ("model_probability", "modelChance"), ("model_edge", "modelEdge"))
DROUGHT_RULES = frozenset({"tier", "surprise", "both", "breakout"})
#: 2026-12-09: a breakout row's pace this season, his usual pace over the two
#: seasons before, ice time up (seconds a game) and shots on goal up (ratio).
DROUGHT_BREAKOUT_FIELDS = (("pace", "pace"), ("base_pace", "basePace"), ("toi_up", "toiUp"))
#: 2026-10-31 (round two): his posted line and power-play unit tonight and the
#: latest earlier capture's, Daily Faceoff's injury or game-time note, and the
#: goalie he faces (src/nhl_betting_lab/due_context.py). Text or null.
DROUGHT_TEXT_FIELDS = (("line_tonight", "lineTonight"), ("pp_tonight", "ppTonight"), ("line_before", "lineBefore"),
                       ("pp_before", "ppBefore"), ("status", "status"),
                       ("opp_goalie", "oppGoalie"), ("opp_goalie_status", "oppGoalieStatus"))
DROUGHT_LINE_MOVES = frozenset({"up", "down", "same", "mixed"})


def _whole(value: object) -> int | None:
    """An integer field, or None: a blank, NaN, infinite or unreadable value is nothing."""
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or not number.is_integer():
        return None
    return int(number)


def _real(value: object) -> float | None:
    """A float field, or None: a blank, NaN, infinite or unreadable value is nothing.

    An infinity is refused because json.dumps would write it as `Infinity`,
    which the browser's JSON.parse rejects, and the board would not load.
    """
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def cell_record(source: object) -> dict | None:
    """The band's measured record in percent, or None when the lab gave none.

    The card writes `cell_record` as {wagers, roi, ci_low, ci_high} (fractions,
    from data/outputs/drought_rule_backtest.json, card window, both seasons)
    or null when that file lacks the cell. Here it is {wagers, returnPct,
    lowPct, highPct}, the three figures as percents rounded to one place, and
    a record missing any of the four is None rather than a half-record.

    The keys are not spelled roiPct / ciLowPct / ciHighPct, which is how the
    FORWARD ledger's return would be spelled on the page, and
    a seal on the forward test kept those spellings off Board.dc.html until
    Cooper lifted it on 2026-10-26 (units and return now live on All results).
    That seal was on the pre-registered forward test; this cell is the
    historical backtest's, the same measurement `droughtNote` already prints,
    and its keys say so rather than borrowing the sealed ones.
    """
    if not isinstance(source, dict):
        return None
    wagers = _whole(source.get("wagers"))
    figures = [_real(source.get(key)) for key in ("roi", "ci_low", "ci_high")]
    if wagers is None or any(figure is None for figure in figures):
        return None
    pct = [round(figure * 100, 1) for figure in figures]
    return {"wagers": wagers, "returnPct": pct[0], "lowPct": pct[1], "highPct": pct[2]}


def read_drought_list(lab: Path, day: date) -> dict | None:
    """The card's Due List for `day`, or None when this build holds none for it.

    The card writes it (data/outputs/drought_list.json) and Publish Site restores
    it with the rest of `gameday-reports`; the site imports nothing from the card.
    A list built for another day is never shown on this one.
    """
    path = lab / "data" / "outputs" / "drought_list.json"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict) or payload.get("day") != day.isoformat() or not isinstance(payload.get("rows"), list):
        return None
    return payload


def read_hot_list(lab: Path, day: date) -> dict | None:
    """The card's Hot List for `day` (data/outputs/hot_list.json), or None.

    Written by the card beside drought_list.json (nhl_betting_lab.hot_list,
    Cooper 2026-11-19) and restored with the rest of `gameday-reports`. A list
    built for another day is never shown on this one.
    """
    path = lab / "data" / "outputs" / "hot_list.json"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(payload, dict) or payload.get("day") != day.isoformat() or not isinstance(payload.get("rows"), list):
        return None
    return payload


#: The Hot List's forms (nhl_betting_lab.hot_list.HOT_RULES kinds).
HOT_RULE_KINDS = ("last5", "streak")


def hot_for_game(listed: dict | None, home: str, away: str, started: bool) -> list[dict]:
    """The Hot List players of one game, in the card's order (web/SCHEMA.md games[].hot).

    A game that has started lists nobody. A price the card did not stage stays
    null; every figure is the card's, never computed here.
    """
    if not listed or started:
        return []
    out = []
    for r in listed["rows"]:
        if not isinstance(r, dict) or r.get("home_team") != home or r.get("away_team") != away:
            continue
        odds = r.get("american_odds")
        priced = _is_number(odds)
        out.append({
            "player": r.get("player"), "playerId": r.get("player_id"), "team": r.get("team"),
            "market": r.get("market"), "line": r.get("line"), "lastSeason": _whole(r.get("last_season")),
            "last5": _whole(r.get("last5")), "streak": _whole(r.get("streak")), "bar": _whole(r.get("bar")),
            "rule": r.get("rule") if r.get("rule") in HOT_RULE_KINDS else None,
            "price": (int(odds) if float(odds).is_integer() else float(odds)) if priced else None,
            "book": (r.get("book") or None) if priced else None,
            "heavyJuice": bool(r.get("heavy_juice")),
            "stake": prop_stake(odds) if priced else None,
            "modelChance": _real(r.get("model_probability")),
            "modelEdge": _real(r.get("model_edge")),
        })
    return out


def drought_window(lab: Path) -> str | None:
    """The seasons the cell records were measured on, as the page's label ("2024-26"), read from the backtest file.

    The label spans the first season start to the last season's end, taken
    from the card-window buckets of data/outputs/drought_rule_backtest.json
    (their `season` is the start year; "both" is the pooled bucket). None when
    the file is missing, unreadable or names no season; the page then prints
    the cell record with no window named rather than a season it was not
    measured on.
    """
    path = lab / "data" / "outputs" / "drought_rule_backtest.json"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        starts = sorted({int(b["season"]) for b in payload["buckets"]
                         if b.get("window") == "card" and str(b.get("season")).isdigit()})
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not starts:
        return None
    return f"{starts[0]}-{str(starts[-1] + 1)[-2:]}"


def drought_note(lab: Path, listed: bool) -> str:
    """One sentence above each game's list: the rule and the backtest headline, read from its file."""
    try:
        from nhl_betting_lab.drought_rule import BIG_GAMES_HEADLINE, BREAKOUT_HEADLINE, backtest_headline
        headline = f"{backtest_headline(lab / 'data' / 'outputs')} {BREAKOUT_HEADLINE} {BIG_GAMES_HEADLINE}"
    except ImportError:
        headline = "Backtest headline unavailable: the lab's package could not be imported."
    note = f"{DROUGHT_RULE_SENTENCE} {headline}"
    if not listed:
        note += " The card's list for this day did not reach this build, so no game shows one."
    return note


def lost_in_testing(record: dict | None) -> bool:
    """True when a published cell record's 95% interval sits wholly below zero
    (highPct under 0): the band lost in testing. The lab's own rule
    (drought_rule.lost_in_testing), read off the site's percent form."""
    if not isinstance(record, dict) or not _is_number(record.get("highPct")):
        return False
    return float(record["highPct"]) < 0


def drought_for_game(listed: dict | None, home: str, away: str, started: bool) -> list[dict]:
    """The listed players of one game, in the card's order, in the shape web/SCHEMA.md names.

    A game that has started lists nobody (the puck-drop guard). A price the card
    did not stage stays null; nothing is filled in. The same holds for the bars,
    the hit rate, the rarity, the rule, the band and the cell record: each is
    the card's figure or null, never computed or guessed here, so a list the
    flat-rule card wrote (no such fields) still publishes, with nulls.
    """
    if not listed or started:
        return []
    out = []
    for r in listed["rows"]:
        if r.get("home_team") != home or r.get("away_team") != away:
            continue
        odds = r.get("american_odds")
        rule, band = r.get("rule"), r.get("band")
        out.append({
            "player": r.get("player"), "playerId": r.get("player_id"), "team": r.get("team"),
            "market": r.get("market"), "line": r.get("line"), "lastSeason": r.get("last_season"),
            "drought": r.get("drought"),
            "price": None if odds is None else (int(odds) if float(odds).is_integer() else float(odds)),
            "book": (r.get("book") or None) if odds is not None else None,
            "heavyJuice": bool(r.get("heavy_juice")),
            **{site: _whole(r.get(card)) for card, site in DROUGHT_BAR_FIELDS},
            **{site: _real(r.get(card)) for card, site in DROUGHT_RATE_FIELDS},
            "rule": rule if isinstance(rule, str) and rule in DROUGHT_RULES else None,
            **({**{site: _whole(r.get(card)) for card, site in DROUGHT_BREAKOUT_FIELDS},
                "shotsUp": _real(r.get("shots_up"))} if rule == "breakout" else {}),
            "band": band if isinstance(band, str) and band else None,
            "cellRecord": cell_record(r.get("cell_record")),
            # What the season record tracks it at, and a band that lost in
            # testing (Cooper, 2026-11-10: "All three"). Information only.
            "stake": prop_stake(odds) if _is_number(odds) else None,
            "lostInTesting": lost_in_testing(cell_record(r.get("cell_record"))),
            **{site: _text(r.get(card)) for card, site in DROUGHT_TEXT_FIELDS},
            "lineMove": r.get("line_move") if r.get("line_move") in DROUGHT_LINE_MOVES else None,
            "oppGoalieBackup": r.get("opp_goalie_backup") if isinstance(r.get("opp_goalie_backup"), bool) else None,
            "oppGoalieVsExpected": _real(r.get("opp_goalie_vs_expected")),
        })
    return out


def _text(value: object) -> str | None:
    """A text field, or None: anything not a non-empty string is nothing."""
    return value.strip() if isinstance(value, str) and value.strip() else None


def pick_side_and_line(c: dict) -> dict:
    """What the page's live status needs to judge a pick against the score.

    `side` is the candidate's own selection (home, away, over, under; a
    regulation draw has none) and `line` the total's or puck line's number.
    Without them the live status reads "unavailable" (web/lib/live.js
    `pickStatus`). Nothing is inferred from the label.
    """
    sel = str(c.get("selection", "")).lower()
    line = c.get("line")
    try:
        line = float(line) if c.get("market") in ("total_goals", "puck_line") and line not in (None, "") else None
    except (TypeError, ValueError):
        line = None
    if line is not None and line != line:  # NaN from a CSV-borne blank
        line = None
    return {"side": sel if sel in ("home", "away", "over", "under") else None, "line": line}


def pick_label(c: dict, home: str, away: str) -> str:
    sel, mk = str(c.get("selection", "")).lower(), c.get("market")
    price = int(float(c["american_odds"]))
    ptxt = f"{price:+d}".replace("-", "−")
    team = home if sel == "home" else away
    if mk == "moneyline":
        return f"{team} {ptxt}"
    if mk == "puck_line":
        line = float(c.get("line") or 0)
        return f"{team} {line:+.1f} {ptxt}".replace("-", "−")
    if mk == "total_goals":
        return f"{sel.capitalize()} {float(c.get('line') or 0):g}"
    if mk == "regulation_3_way":
        return f"{'Draw' if sel == 'draw' else team} in regulation {ptxt}"
    return f"{sel} {ptxt}"


#: The date the forward test is decided (docs/when_this_ends.md). Until
#: then the ledger's return is not published, here or anywhere.
FORWARD_DECISION_DATE = "2027-04-25"


#: The player-prop markets the card prices, each with the box-score column
#: it settles on (`nhl_betting_lab.markets`' `settles_on`, spelled out for the
#: reason USER_AGENT gives). Points are goals plus assists in the logs too.
PROP_MARKETS = {
    "shots_on_goal": "shots_on_goal",
    "points": "points",
    "goals": "goals",
    "assists": "assists",
    "goalie_saves": "saves",
    "blocked_shots": "blocked_shots",
    "hits": "hits",
}

#: A saves prop on a goalie under this much ice time is void, the forward
#: ledger's and the backtest's rule (`walk_forward.GOALIE_START_SECONDS`).
GOALIE_START_SECONDS = 2400

#: One short line per market whose card row the visitor should read with a
#: caveat. Each is the card's own rule restated, never a new judgement:
#: `points` is in STAKE_EXCLUDED_MARKETS (measured as a loss that survives
#: correction, so the card records it as a lean and never stakes it), and
#: `goalie_saves` is priced on the goalie the books post (no confirmed
#: starter when the card is built; a goalie who does not play is void).
PROP_MARKET_NOTES = {
    "points": "Never staked: measured as a loss over two seasons, so the card records it as a lean only",
    "goalie_saves": "Priced on the goalie the books post; no confirmed starter when the card is built, and a goalie who does not play is void",
}

#: The card's sections, as gameday_card writes them, and the page's kind.
PROP_KINDS = (("Best bets", "bet"), ("Leans", "lean"))


def _aliases():
    """The lab's player-name aliases (the forward ledger's join), or a plain
    lowercase match when the lab cannot be imported."""
    try:
        from nhl_betting_lab.models.player_props import player_name_aliases
    except ImportError:
        return lambda name: (" ".join(str(name or "").lower().split()),)
    return player_name_aliases


def read_player_directory(processed: Path) -> dict:
    """alias -> {player id: (team, position, last date)} from the box-score
    logs, each player's newest row. Empty when the logs are missing."""
    path = Path(processed) / PLAYER_LOGS_FILENAME
    latest: dict[str, tuple[str, str, str, str]] = {}
    if not path.is_file():
        return {}
    try:
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                pid = str(r.get("player_id") or "").strip()
                when = str(r.get("date") or "")
                if not pid or (pid in latest and latest[pid][3] >= when):
                    continue
                latest[pid] = (str(r.get("player") or ""), str(r.get("team") or "").strip().upper(),
                               str(r.get("position") or "").strip(), when)
    except (OSError, UnicodeDecodeError, csv.Error):
        return {}
    aliases = _aliases()
    directory: dict[str, dict] = {}
    for pid, (name, team, position, when) in latest.items():
        for alias in aliases(name):
            directory.setdefault(alias, {})[pid] = (team, position, when)
    return directory


def _prop_player(directory: dict, name: str, home: str, away: str, aliases) -> tuple[str | None, str | None, str]:
    """(player id, team, position) for a card's player on this game, or
    (None, None, "") when the logs name no one player on either club. A
    player whose newest log is for another club (a move, before his first
    game for the new one) is left without a team rather than guessed."""
    found: dict[str, tuple] = {}
    for alias in aliases(name):
        found.update(directory.get(alias, {}))
    here = {pid: entry for pid, entry in found.items() if entry[0] in (home, away)}
    if len(here) == 1:
        pid, (team, position, _) = next(iter(here.items()))
        return pid, team, position
    return None, None, ""


def _int_price(value: object) -> int | None:
    number = _real(value)
    return None if number is None else int(number)


def build_props(day: date, card: dict, matched: dict, lab: Path, allowlisted: list[str], *,
                preseason: bool, priced_any: bool, staged_props: list[dict] | None = None) -> dict:
    """board.json's `props`: tonight's player-prop best bets from the card
    (web/SCHEMA.md, props.rows[]). Leans and passes are counted, not listed.

    Read straight off `gameday_card.json`, as the team pick is: the card's
    own price, book, model probability, edge, fair price, tier and units.
    Nothing is priced here. A row joins a game through the same provider
    team names the team pick joins through (`matched`), and only on the
    board's own league day. Leans and passes are counted in the note, never
    listed (Cooper, 2026-10-09: best bets only).
    A market the card excluded (priced for fewer than every game, not
    allowlisted) is named as excluded, never as a pass.
    """
    if preseason:
        return {"status": "abstain", "note": "The props model prices regular-season games only.", "marketNotes": {}, "rows": []}
    notes = {m: t for m, t in PROP_MARKET_NOTES.items()}
    if not card:
        return {"status": "ok", "note": "No card for this day reached this build, so no player prop is shown.",
                "marketNotes": notes, "rows": []}
    directory = read_player_directory(lab / "data" / "processed")
    aliases = _aliases()
    rows: list[dict] = []
    passes = 0
    for section_rows, kind in ((card.get("best_bets") or [], "bet"), (card.get("leans") or [], "lean"), (card.get("passes") or [], "pass")):
        for c in section_rows:
            if not isinstance(c, dict) or c.get("market") not in PROP_MARKETS or not c.get("player"):
                continue
            if league_day(c.get("commence_time")) != day.isoformat():
                continue
            game = matched.get((c.get("home_team"), c.get("away_team")))
            if game is None:
                continue
            market = c["market"]
            goalie = market == "goalie_saves"
            bet = kind == "bet"
            # Cooper, 2026-10-09: "Only show the best bets, not the leans for
            # player props". A lean is counted with the passes, never listed.
            if not bet:
                passes += 1
                continue
            game_id, home, away = game
            pid, team, position = _prop_player(directory, str(c["player"]), home, away, aliases)
            edge = _real(c.get("edge"))
            prob = _real(c.get("model_probability"))
            down = _int_price(c.get("bet_down_to"))
            now = prop_price_now(staged_props or [], c, aliases)
            rows.append({
                "gameId": game_id, "player": str(c["player"]), "playerId": pid, "team": team,
                "opp": (away if team == home else home) if team else None, "position": position,
                "market": market, "line": _real(c.get("line")), "side": str(c.get("selection") or "").lower(),
                "price": _int_price(c.get("american_odds")), "book": c.get("book") or None,
                "betDownTo": down,
                # The best staged price now (prop_price_now) and whether it is
                # past "bet down to" (Cooper, 2026-12-09).
                "priceNow": now, "priceGone": price_gone(now, down),
                "projection": None, "modelProb": round(prob, 4) if prob is not None else None,
                "fairPrice": _int_price(c.get("fair_american")),
                "edgePct": round(edge * 100, 1) if edge is not None else None,
                "kind": "bet" if bet else "lean",
                "tier": (c.get("tier") if c.get("tier") in ("A", "B") else None) if bet else None,
                "units": (_real(c.get("suggested_units")) if bet else None),
                "allowlisted": market in allowlisted,
                # Since 2026-10-12 the card stakes a saves prop on the goalie
                # the books post; nothing here confirms he starts.
                "starterConfirmed": False if goalie else None,
            })
    rows.sort(key=lambda r: (r["kind"] != "bet", -(r["edgePct"] or 0)))
    excluded = {m: why for m, why in (card.get("excluded_markets") or {}).items() if m in PROP_MARKETS}
    parts = []
    if not priced_any:
        parts.append("No market price for this league day reached this build, so no player prop is shown.")
    elif not rows:
        parts.append("No player prop was a best bet tonight." if not excluded or len(excluded) < len(PROP_MARKETS)
                     else "Player props were left off tonight's card.")
    if passes:
        parts.append(f"Only best bets are listed; {passes:,} other priced prop{'s' if passes != 1 else ''} (leans and passes) {'are' if passes != 1 else 'is'} not.")
    for market, why in sorted(excluded.items()):
        notes[market] = f"Excluded tonight, not a pass: {why}"
    return {"status": "ok", "note": " ".join(parts), "marketNotes": notes, "rows": rows}


def read_box_scores(processed: Path | None, game_ids: set[str]) -> tuple[dict, dict, set[str]]:
    """Every player row of the named games in the box-score logs.

    Returns (by_id, by_alias, boxed): `by_id` maps (game id, player id) to the
    row, `by_alias` (game id, alias) to the player ids it can name, and
    `boxed` the game ids the logs hold. Missing logs hold no game, which
    grade_props reads as a box score that has not arrived, never a scratch.
    """
    by_id: dict[tuple[str, str], dict] = {}
    by_alias: dict[tuple[str, str], set[str]] = {}
    boxed: set[str] = set()
    if processed is None or not game_ids:
        return by_id, by_alias, boxed
    path = Path(processed) / PLAYER_LOGS_FILENAME
    if not path.is_file():
        return by_id, by_alias, boxed
    aliases = _aliases()
    try:
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                game_id = str(r.get("game_id") or "").strip()
                if game_id not in game_ids:
                    continue
                boxed.add(game_id)
                pid = str(r.get("player_id") or "").strip()
                if not pid:
                    continue
                by_id[(game_id, pid)] = r
                for alias in aliases(r.get("player")):
                    by_alias.setdefault((game_id, alias), set()).add(pid)
    except (OSError, UnicodeDecodeError, csv.Error):
        return {}, {}, set()
    return by_id, by_alias, boxed


def grade_props(board: dict, finals: dict, processed: Path | None) -> dict:
    """results.json's `props` for one frozen board: each published prop row
    graded on the player's box-score line, by the forward ledger's rules.

    Over wins above the line, under below it, level is a push. A player with
    no row in a game the logs hold did not play: void, stake returned. A
    saves prop on a goalie under GOALIE_START_SECONDS is void. A game not
    final, or final with no box score in the logs yet, is ungraded (result
    null) and season_record settles the night again (props_tallies'
    `pending`). A name that matches two players in the game is ungraded,
    never guessed. Only best bets carry profit, in units at the published
    price; leans are graded and kept out of the record.
    """
    props = board.get("props")
    out = {"status": props.get("status", "ok"), "note": props.get("note") or ""}
    rows_in = [r for r in props.get("rows") or [] if isinstance(r, dict)]
    game_ids = {str(r.get("gameId")) for r in rows_in if str(r.get("gameId")) in finals}
    by_id, by_alias, boxed = read_box_scores(processed, game_ids)
    aliases = _aliases()
    summary = {"w": 0, "l": 0, "p": 0, "units": 0.0, "ungraded": 0}
    rows: list[dict] = []
    for entry in rows_in:
        game_id = str(entry.get("gameId"))
        row = {k: entry.get(k) for k in ("gameId", "player", "playerId", "team", "opp", "position", "market", "line",
                                         "side", "price", "betDownTo", "book", "kind", "tier", "units")}
        row.update(actual=None, result=None)
        column = PROP_MARKETS.get(entry.get("market"))
        if game_id in finals and game_id in boxed and column:
            box = by_id.get((game_id, str(entry.get("playerId")))) if entry.get("playerId") else None
            if box is None:
                ids: set[str] = set()
                for alias in aliases(entry.get("player")):
                    ids |= by_alias.get((game_id, alias), set())
                team = str(entry.get("team") or "").upper()
                if team:
                    ids = {pid for pid in ids if str(by_id[(game_id, pid)].get("team") or "").upper() == team}
                if len(ids) == 1:
                    box = by_id[(game_id, next(iter(ids)))]
                elif not ids:
                    row["result"] = "void"
            if box is not None:
                toi = _real(box.get("toi_seconds"))
                line = _real(entry.get("line"))
                side = entry.get("side")
                if column == "saves" and (toi is None or toi < GOALIE_START_SECONDS):
                    row["result"] = "void" if toi is not None else None
                elif line is not None and side in ("over", "under"):
                    actual = _count(box.get(column)) if column != "points" else _count(box.get("goals")) + _count(box.get("assists"))
                    result = "push" if actual == line else "win" if (actual > line) == (side == "over") else "loss"
                    row.update(actual=actual, result=result)
        if row["kind"] == "bet":
            # Tracked at RECORD_STAKE to win it on a minus price (Cooper,
            # 2026-11-04), whatever the card staked; `units` stays the card's.
            price = _real(row.get("price"))
            result = row["result"]
            got = record_units(price, result, stake=prop_stake(price)) if result in ("win", "loss") else None
            if got is not None:
                row["profitUnits"] = round(got[0], 2)
            elif result in ("push", "void"):
                row["profitUnits"] = 0.0
            if result in ("win", "loss", "push"):
                summary["w" if result == "win" else "l" if result == "loss" else "p"] += 1
                summary["units"] += row.get("profitUnits") or 0.0
            elif result is None:
                summary["ungraded"] += 1
        rows.append(row)
    summary["units"] = round(summary["units"], 2)
    out.update(summary=summary, rows=rows)
    return out


def allowlisted_markets(lab: Path) -> list[str]:
    """What the card may actually select from, read rather than asserted.

    The notice below used to state "no market is allowlisted" as a constant.
    That is a fact about data/manual/staging_provider_policy.json, which
    Cooper changes by signing a receipt, and a page stating it from a string
    keeps stating it afterwards.

    Failure resolves to the empty list, which is the same direction the
    policy loader fails in: every unreadable state there allowlists nothing,
    and the restrictive sentence is the safe one to print when the answer is
    unavailable.
    """
    try:
        from nhl_betting_lab.staging_provider_policy import (
            POLICY_FILENAME,
            load_policy,
        )
    except Exception:
        return []
    try:
        # `load_policy` takes the POLICY FILE, not the directory holding it.
        # Passing the directory returns an invalid policy rather than raising,
        # so the board silently said nothing was allowlisted while twelve
        # markets were — the exact failure this function exists to prevent,
        # arrived at from the other side.
        policy = load_policy(Path(lab) / "data" / "manual" / POLICY_FILENAME)
    except Exception as exc:
        print(f"policy unreadable, board will say nothing is allowlisted: {exc}")
        return []
    return sorted(
        market
        for entry in policy.entries.values()
        for market in entry.required_markets
    ) if policy.allowed_provider_names else []


def load_record(path: Path) -> dict:
    """The forward ledger's SIZE, never its return.

    The site used to read `overall.roi` / `roi_low` / `roi_high` / `clv`.
    None of those keys exist. `forward_evidence.build_forward_report` writes
    `generated_at`, `rows`, `markets`, `unsettleable` and `void`, and each
    entry under `markets` carries its own `roi` / `low` / `high` — the site
    reads no pooled figure, and inventing one here would have shown a
    permanently zeroed record instead.

    Publishing a pooled ROI is the thing this function deliberately will not
    do. That number is the pre-registered test decided on 2027-04-25
    (`docs/when_this_ends.md`), and a test whose running total is on a public
    page every morning is a test someone is watching — which is the exact
    dynamic the registration exists to prevent. Its own words: "If a
    mid-season result looks strong, the correct action is nothing."

    So the site reports how far the experiment has got and not how it is
    going: opinions accumulated, markets covered, the span of dates. Those
    are facts about the ledger's size, and none of them is the answer.

    ## The count is wagers, not ledger rows

    The page printed `rows` as "{rows} opinions frozen". A ledger row is one
    BOOK'S QUOTE — the snapshot freezes one row per book — so one selection
    at three books was "3 opinions": about 3.7 rows per opinion on the
    bought card window (2,544,921 quotes over 685,746 wagers), and 180 rows
    from 18 opinions on one real slate. `wagers` is the report's own count
    of one per selection at the best price, the unit docs/when_this_ends.md
    registers. The ledger holds only slates whose games have all finished,
    so it counts opinions on SETTLED slates, never everything frozen, and
    the page says so. `rows` stays in the payload as the per-quote size it
    is; the page does not show it.

    A report written before the wager count existed carries `rows` only.
    Zero rows is zero wagers; any other row count cannot be turned into
    wagers, so `wagers` is None and the page shows no number.

    ## No season record

    `straightUp`, `puckLine` and `totals` were the constants 0–0, 0–0–0 and
    0–0–0 on every path: nothing tallies a season, and nothing grades a puck
    line at all. After 55 settled games (28–27 straight up) the strip still
    read "Straight up 0–0". They are None until something keeps a tally,
    and the page renders None as an absence. Publishing a real tally would
    be a new figure on a public page, which is the owner's decision.
    """
    sealed = {
        "sealed": True,
        "decisionDate": FORWARD_DECISION_DATE,
        "rows": 0,
        "wagers": 0,
        "markets": 0,
        "firstDate": None,
        "lastDate": None,
        "unsettleable": 0,
    }
    empty = {
        "straightUp": None,
        "puckLine": None,
        "totals": None,
        "forward": sealed,
    }
    # No readable report is not an empty ledger. Publish Site restores
    # forward_evidence.json with the run's reports, so a board built without
    # it knows nothing about the ledger, and "No slate settled yet" would be
    # false from the first settled night on. The count is unknown, so none
    # is published: the page reads "Ledger size not reported". (`rows`
    # stays 0: the page never shows it.)
    unknown = {**empty, "forward": {**sealed, "wagers": None}}
    if not path.is_file():
        return unknown
    try:
        fe = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return unknown
    if not isinstance(fe, dict):
        return unknown

    markets = fe.get("markets")
    markets = markets if isinstance(markets, dict) else {}
    firsts = sorted(
        str(entry["first_date"])
        for entry in markets.values()
        if isinstance(entry, dict) and entry.get("first_date")
    )
    lasts = sorted(
        str(entry["last_date"])
        for entry in markets.values()
        if isinstance(entry, dict) and entry.get("last_date")
    )
    rows = int(fe.get("rows", 0) or 0)
    try:
        wagers = int(fe["wagers"])
    except (KeyError, TypeError, ValueError):
        wagers = 0 if rows == 0 else None
    sealed.update(
        rows=rows,
        wagers=wagers,
        markets=len(markets),
        firstDate=firsts[0] if firsts else None,
        lastDate=lasts[-1] if lasts else None,
        unsettleable=int(fe.get("unsettleable", 0) or 0),
    )
    return empty


#: The board's totals side where the model sides with an under the card
#: would not list: no call, and nothing graded into the Totals record.
NO_TOTAL_CALL = "none"
#: The card's rule for a game-total under (gameday_card.TOTAL_UNDER_LINES and
#: TOTAL_UNDER_MIN_EDGE), copied here because the site imports nothing from
#: the lab; tests/test_leans_and_totals_turnaround.py holds the two equal.
TOTAL_UNDER_LINES = (5.5, 6.5)
TOTAL_UNDER_MIN_EDGE = 0.06


#: The board calls a total only when the better side's expected return at the
#: best price is at least this (Cooper, 2026-12-08, "all": "call an over or
#: under only when the model's edge is 4% or more, and show no call
#: otherwise"). Replayed on the forward ledger's main lines, 2026-10-22 to
#: 12-06, 1u: every game -12.6u over 332 (+0.7u / -13.3u by half, split at
#: 11-15); a 4% floor -0.8u over 164 (+0.4u / -1.2u). No demonstrated edge.
#: Applies to boards from TOTAL_CALL_FROM; earlier nights keep their grading
#: (every game, Cooper's 2026-11-25 rule).
TOTAL_CALL_MIN_EDGE = 0.04
TOTAL_CALL_FROM = "2026-12-09"

#: From this board on the site calls every game's total, over or under, on
#: the side the books price shorter at the main line: the market's own lean
#: (2026-12-18, Cooper: "i still want us to predict every total just like
#: were predicting every winner, just reevalutae our system so we can profit
#: on unders and overs"). Replayed on the forward ledger's main lines
#: (the line priced nearest even, best frozen price, 1u, 558 games from
#: 2026-09-29 to 12-16): the market's side +11.6u (overs +11.1u over 310,
#: unders +0.5u over 248), against -21.8u for the model's better-return side
#: (unders -13.9u over 170), -3.7u for every over and -30.1u for every under.
#: By stretch +17.2u to 10-21, then -2.6u, -0.7u and -2.2u: the least bad of
#: every rule tried since 10-22, and the only one whose unders did not lose.
#: Chosen on the games it is scored on: no demonstrated edge. Equal prices
#: fall back to the model's better-return side. Earlier boards keep their
#: grading.
TOTAL_MARKET_SIDE_FROM = "2026-12-19"


def market_total_side(total: dict) -> str | None:
    """The side of the total the books price shorter (the higher implied
    chance), or None without both prices; equal prices give None."""
    over, under = total.get("overPrice"), total.get("underPrice")
    if not all(isinstance(x, (int, float)) and abs(x) >= 100 for x in (over, under)):
        return None

    def implied(american: float) -> float:
        return 100.0 / (american + 100.0) if american > 0 else abs(american) / (abs(american) + 100.0)

    io, iu = implied(over), implied(under)
    if io == iu:
        return None
    return "over" if io > iu else "under"


def total_side(
    total: dict, min_edge: float | None = TOTAL_CALL_MIN_EDGE, day: str | None = None
) -> str | None:
    """The side of the total the board calls: the one whose price the
    model's chance beats by more (expected return per unit at the best
    price), or None without both prices and a chance.

    It used to be the projected total against the line, a mean against a
    line set near the median. Goal counts lean right, so the mean sits above
    the median, and the projection called the over on 79% of boards while
    the model's own chance of the over averaged 52%. On the 235 graded
    boards from 2026-09-30 to 2026-11-04 that rule went 107-125-3, -8.07u at
    0.25u; this one, replayed on the same frozen boards, 108-124-3, -5.89u.
    Neither shows an edge: the model's totals have never beaten the price.
    Boards frozen before this carry no `side` and settle as they were.
    """
    if day is not None and str(day) >= TOTAL_MARKET_SIDE_FROM:
        side = market_total_side(total)
        if side is not None:
            return side
        min_edge = None
    p = total.get("overProb")
    over, under = total.get("overPrice"), total.get("underPrice")
    if not isinstance(p, (int, float)) or not all(isinstance(x, (int, float)) and abs(x) >= 100 for x in (over, under)):
        return None

    def ret(prob: float, american: float) -> float:
        return prob * (1 + (american / 100.0 if american > 0 else 100.0 / abs(american))) - 1

    best = max(ret(p, over), ret(1 - p, under))
    if min_edge is not None and best < min_edge:
        return NO_TOTAL_CALL
    if ret(p, over) >= ret(1 - p, under):
        return "over"
    # Every game gets a call (Cooper, 2026-11-25: "i want the model to have
    # graded the total for every game of the season"): the under whenever it
    # is the better return. From 2026-11-11 to 2026-11-25 the board called
    # the under only where the card would list it (a 5.5 or 6.5 line, a 6%
    # edge) and otherwise made no call (NO_TOTAL_CALL), which left those
    # games ungraded; graded_total_side grades them too. Replayed on the
    # ledger's main lines at 0.25u (2026-09-29 to 11-09, 285 games): every
    # call 143-142, -1.56u; the over calls alone 101-93, +0.90u. No
    # demonstrated edge either way.
    return "under"


def graded_total_side(total: dict, day: str | None = None) -> str | None:
    """The side a settled board's total is graded on: the model's
    better-return side at the frozen prices (total_side), so every game of
    the season is graded by one rule, the boards frozen with no call
    ("none", 2026-11-11 to 11-25) and those frozen before `side` existed
    (to 2026-11-05) included. A board without both prices and a chance falls
    back to its frozen side, then to the projection against the line."""
    if day is not None and str(day) >= TOTAL_CALL_FROM:
        side = total_side(total, day=str(day))
        return side if side in ("over", "under") else None
    side = total_side(total, min_edge=None)
    if side in ("over", "under"):
        return side
    if total.get("side") in ("over", "under"):
        return total["side"]
    proj, line = total.get("proj"), total.get("current")
    if isinstance(proj, (int, float)) and isinstance(line, (int, float)):
        return "over" if proj > line else "under"
    return None


#: Today's rules for listing a team lean, the lab's
#: `reports.gameday_card` constants spelled here because the site imports
#: nothing from the card (pinned equal by
#: tests/test_past_leans_meet_todays_lean_rules.py). Keyed by the board's
#: market label and the pick's side. Regulation three-way is never a lean
#: (LEAN_ONLY_EXCLUDED_MARKETS); a moneyline lean and a total-over lean need
#: a 6% edge (LEAN_MIN_EDGE); a total-under lean is listed only at 5.5 or
#: 6.5 with a 6% edge (TOTAL_UNDER_LINES, TOTAL_UNDER_MIN_EDGE).
LEAN_EXCLUDED_MARKETS = ("Regulation",)
LEAN_MIN_EDGE_PCT: dict[tuple[str, str], float] = {
    ("Moneyline", "home"): 6.0, ("Moneyline", "away"): 6.0, ("Total", "over"): 6.0}
TOTAL_UNDER_LINES = (5.5, 6.5)
TOTAL_UNDER_MIN_EDGE_PCT = 6.0

#: How a kept night's leans were graded. 1: only leans that today's lean
#: rules would list count (2026-11-27, Cooper: "we need the regraded due
#: list/leans/totals/etc all updated on the website with correct profits").
#: A night kept under another rule is settled again once.
LEANS_GRADING = 1


def meets_lean_rules(pick: dict) -> bool:
    """Whether a frozen board's lean would be listed under today's lean rules.

    A best bet always counts. A lean whose edge or line the board did not
    record is kept rather than guessed away."""
    if not isinstance(pick, dict) or pick.get("kind", "bet") == "bet":
        return True
    market, side = str(pick.get("market") or ""), str(pick.get("side") or "")
    if market in LEAN_EXCLUDED_MARKETS:
        return False
    edge = _real(pick.get("edgePct"))
    if market == "Total" and side == "under":
        line = _real(pick.get("line"))
        if line is not None and not any(abs(line - x) < 1e-9 for x in TOTAL_UNDER_LINES):
            return False
        return edge is None or edge >= TOTAL_UNDER_MIN_EDGE_PCT - 1e-9
    floor = LEAN_MIN_EDGE_PCT.get((market, side))
    return floor is None or edge is None or edge >= floor - 1e-9


def settle(day: date, history_dir: Path, *, processed: Path | None = None) -> dict:
    """Yesterday's frozen board, graded: results.json.

    `processed` is the lab's data/processed, read only for the Due List's
    box-score counts (grade_due_list); without it every listed player waits
    for a box score, and none is voided.
    """
    now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    frozen = history_dir / f"{day.isoformat()}.json"
    base = {"generatedAt": now, "season": "2026–27", "resultsDate": day.isoformat(), "teams": {}, "games": [],
            "summary": {"straightUp": {"w": 0, "l": 0}, "picks": {"w": 0, "l": 0, "p": 0},
                        "leans": {"w": 0, "l": 0, "p": 0}, "totals": {"w": 0, "l": 0, "p": 0},
                        "money": {key: {"units": 0.0, "staked": 0.0, "stake": RECORD_STAKE} for key in SEASON_KEYS}}}
    if not frozen.exists():
        base["notice"] = "No board was published for this date, so there is nothing to settle."
        return base
    board = json.loads(frozen.read_text(encoding="utf-8"))
    if board.get("phase") == "preseason":
        base.update(phase="preseason", notice="No projections were published for the exhibition games, so there is nothing to settle. "
                    "The first results page lands the morning after opening night, September 30.")
        return base
    shown = board.get("games") or []
    schedule_only = bool(shown) and not any("projGoals" in (g.get("home") or {}) for g in shown)
    # The Due List needs the card's list and nothing of the model, so a board
    # that carried it is graded on it even where the model projected nothing.
    carries_list = any("drought" in g or "hot" in g for g in shown if isinstance(g, dict))
    if schedule_only:
        # A regular-season board frozen without the model (build_board's
        # schedule-only notice) grades nothing below, and this set no notice,
        # so the page fell back to "No games were settled for this date."
        # with Straight up 0–0 about a slate that was played to a final: in
        # the failure-shape audit's replay, 0 of 10 finals on 2026-10-08
        # after one failed state listing froze the schedule alone. What was
        # published had nothing to settle, and that is what the page says.
        base["notice"] = ("The board published for this date showed the schedule only, with no projection, "
                          "so there is nothing to settle.")
        if not carries_list:
            return base
    finals = {str(g["id"]): g for g in schedule_for(day) if g.get("gameState") in {"OFF", "FINAL"}}
    if carries_list:
        base["dueList"] = grade_due_list(board, finals, processed, due_ledger_prices(read_due_ledger(processed)[0], day))
    if any("hot" in g for g in shown if isinstance(g, dict)):
        base["hotList"] = grade_due_list(board, finals, processed, field="hot")
    if isinstance(board.get("props"), dict):
        base["props"] = grade_props(board, finals, processed)
    if schedule_only:
        return base
    s = base["summary"]
    for g in board["games"]:
        f = finals.get(g["id"])
        if not f or "projGoals" not in g["home"]:
            continue
        ha, aa = g["home"]["abbr"], g["away"]["abbr"]
        hs, as_ = int(f["homeTeam"].get("score", 0)), int(f["awayTeam"].get("score", 0))
        finish = (f.get("gameOutcome") or {}).get("lastPeriodType", "REG")
        winner = ha if hs > as_ else aa
        proj_winner = ha if g["home"]["projGoals"] >= g["away"]["projGoals"] else aa
        s["straightUp"]["w" if winner == proj_winner else "l"] += 1
        ml_now = ((g.get("moneyline") or {}).get("current") or {})
        _add_units(s["money"]["straightUp"], ml_now.get("home" if proj_winner == ha else "away"), "win" if winner == proj_winner else "loss")
        base["teams"].setdefault(ha, team_entry(ha)); base["teams"].setdefault(aa, team_entry(aa))
        row = {"id": g["id"], "startUtc": g["startUtc"], "finish": finish, "projWinner": proj_winner,
               "away": {"abbr": aa, "projGoals": g["away"]["projGoals"], "final": as_},
               "home": {"abbr": ha, "projGoals": g["home"]["projGoals"], "final": hs}}
        tot = g.get("total")
        proj_side = graded_total_side(tot, day.isoformat()) if tot and isinstance(tot.get("current"), (int, float)) else None
        if proj_side:
            total_goals = hs + as_
            res = "push" if total_goals == tot["current"] else "over" if total_goals > tot["current"] else "under"
            s["totals"]["p" if res == "push" else "w" if res == proj_side else "l"] += 1
            _add_units(s["money"]["totals"], tot.get("overPrice" if proj_side == "over" else "underPrice"),
                       "push" if res == "push" else "win" if res == proj_side else "loss")
            row["total"] = {"line": tot["current"], "proj": tot["proj"], "side": proj_side, "result": res}
        # What the frozen board said about this game's prices, carried onto
        # the results row so the page can say it. A board frozen before the
        # flag existed carries none. Every version of build_board attached
        # `moneyline` under exactly the condition that now sets `priced`
        # (both provider team strings matched), so its line answers the
        # question for those boards.
        row["priced"] = bool(g["priced"] if "priced" in g else "moneyline" in g)
        pick = g.get("pick")
        if pick:
            outcome = grade_pick(pick, ha, aa, hs, as_, finish)
            # The record is the best bets'. A lean is judged on its own row
            # and kept out of it: it was recorded, not staked. A pick frozen
            # before `kind` existed reads as a bet, as site_history.py and
            # the page read it.
            # Leans keep their own tally, so the season can show how the
            # recorded-not-staked calls did without mixing them into it.
            # A lean today's lean rules would not list is shown with its
            # result and left out of the record (meets_lean_rules).
            counted = meets_lean_rules(pick)
            if counted:
                tally = s["picks"] if pick.get("kind", "bet") == "bet" else s["leans"]
                tally["w" if outcome == "win" else "l" if outcome == "loss" else "p"] += 1
                _add_units(s["money"]["picks" if tally is s["picks"] else "leans"], pick.get("price"), outcome)
            row["pick"] = {**pick, "result": outcome, **({} if counted else {"onRecord": False})}
        else:
            # A game with no pick settles with no pick. This used to write
            # {"market": "—", "label": "No play", "price": 0, "result":
            # "push"} for every such game, without reading `priced`. Until
            # 2026-09-29 Publish Site restored no staged prices, so from
            # opening night that would have been every regular-season game: 2 of 2 in
            # tests/test_results_never_grade_an_unpriced_game.py, and 5 of 5
            # on the real 2026-09-29 slate. The Results page showed each one
            # under "Model pick" as "No play · — · −0 · Push". That called a
            # game no price reached a model pass, graded a pass that was
            # never a bet, and printed a price nobody quoted. The page reads
            # `priced` and says "Not priced" or "No play". It grades
            # neither.
            row["pick"] = None
        # The game page's "After the game" (Game.dc.html?id=&date=).
        row["final"] = {"away": as_, "home": hs, "finish": finish,
                        "pickResult": (row["pick"] or {}).get("result")}
        base["games"].append(row)
    return base


def stamp_finals(history_dir: Path, day: date, results: dict) -> bool:
    """Keep each settled game's `final` beside the frozen board it was graded from.

    The game page (Game.dc.html?id=&date=) opens a past game from the archive,
    not from results.json, so it reads the finals from
    `history/graded/<day>.json` ({game id: final}). The frozen board itself is
    never rewritten (Publish Site refuses a rewritten restored board: the
    day's first published opinion stands). True when the file was written.
    """
    finals = {str(r["id"]): r["final"] for r in results.get("games") or [] if isinstance(r, dict) and r.get("final")}
    if not finals or not (history_dir / f"{day.isoformat()}.json").is_file():
        return False
    path = history_dir / "graded" / f"{day.isoformat()}.json"
    try:
        kept = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kept = {}
    merged = {**finals, **(kept if isinstance(kept, dict) else {})}
    if merged == kept:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(merged, indent=1), encoding="utf-8")
    return True


#: The box-score table `build_datasets` writes, one row per player per game
#: (`PLAYER_LOGS_FILENAME` there, spelled out for the reason USER_AGENT
#: gives). Publish Site restores it with the rest of data/processed in
#: gameday-state. Read for the Due List and the player props.
PLAYER_LOGS_FILENAME = "player_game_logs.csv"

#: The Due List's categories (web/SCHEMA.md, games[].drought). Points are goals
#: plus assists. Since 2026-11-04 the big games too: 2+ goals and hat tricks
#: (goals over 1.5 / 2.5) and shutouts (goals against 0 on a start).
DUE_LIST_MARKETS = ("points", "goals", "assists", "two_goals", "hat_trick", "two_points", "shutout")
#: A goalie start and a shutout, as the lab's drought_rule counts them
#: (`GOALIE_START_SECONDS`, `SHUTOUT_SECONDS`), spelled out for the reason
#: USER_AGENT gives.
DUE_LIST_START_SECONDS = 2400
DUE_LIST_SHUTOUT_SECONDS = 59 * 60

#: The line a Due List entry is graded against when the frozen entry carries
#: none: the rule's own, over 0.5.
DUE_LIST_LINE = 0.5

#: The Due List is tracked as if this were bet on every priced entry, every
#: night (Cooper, 2026-10-09: "as if we bet .25u on each one every night").
#: Nothing is bet. It is the lab's `drought_forward.TRACKED_STAKE`, spelled
#: out here for the reason USER_AGENT gives. 1u since 2026-11-21 (Cooper:
#: "use the due list ladder style pricing but with 1u as the main instead of
#: .25u"), every past entry restated.
DUE_LIST_STAKE = 1.0
#: Plus-money props are tracked at a smaller stake, by price (Cooper,
#: 2026-11-10: "goal scorers/props +200 to +500 are going to be .15u wagers
#: and go back and edit any previous wagers also. Anything +501 to +1500 is
#: .1u and +1500 or greater is .05u", then ".25u for the others like usual").
#: Each pair is (longest price in the bracket, stake); +1500 itself reads
#: 0.1u, the range he named first. Longer than +1500 is PROP_STAKE_LONGEST.
#: It replaces the hat-trick 0.1u of 2026-11-09 and applies to every
#: tracked prop (Due List entries, prop best bets, prop leans), past ones
#: included. The lab's `drought_forward.TRACKED_STAKE_BRACKETS` is the same.
#: Since 2026-11-21 the whole ladder is four times its old size, so 1u is the
#: main stake: +200 to +500 0.6u, +501 to +1500 0.4u, longer 0.2u.
PROP_STAKE_BRACKETS = ((199, None), (500, 0.6), (1500, 0.4))
PROP_STAKE_LONGEST = 0.2
#: Kept for readers of the old name: no category has its own stake now.
DUE_LIST_STAKES: dict = {}


def prop_stake(price: object) -> float:
    """The notional stake one tracked prop at `price` is tracked at: 1u
    (to win it on a minus price) up to +199, then by PROP_STAKE_BRACKETS."""
    if not _is_number(price) or float(price) < 200:
        return DUE_LIST_STAKE
    for longest, stake in PROP_STAKE_BRACKETS:
        if float(price) <= longest:
            return DUE_LIST_STAKE if stake is None else stake
    return PROP_STAKE_LONGEST


def prop_stake_rule() -> list[dict]:
    """PROP_STAKE_BRACKETS as published: [{from, to, stake}], to None for the longest."""
    out, low = [], None
    for longest, stake in PROP_STAKE_BRACKETS:
        out.append({"from": low, "to": longest, "stake": DUE_LIST_STAKE if stake is None else stake})
        low = longest + 1
    out.append({"from": low, "to": None, "stake": PROP_STAKE_LONGEST})
    return out


def due_stake(market: object = None, price: object = None) -> float:
    """The notional stake one Due List entry is tracked at: by its price
    (prop_stake); `market` no longer changes it."""
    return prop_stake(price)

#: The lab's own Due List ledger and its sources (nhl_betting_lab.drought_forward:
#: LEDGER_FILENAME, LIST_DIRNAME/SOURCES_FILENAME), restored with the rest of
#: data/processed in gameday-state.
DUE_LEDGER_FILENAME = "drought_forward.csv"
DUE_SOURCES_PATH = ("drought_list", "sources.json")


def win_profit(american: float) -> float:
    """Profit on one unit won at an American price."""
    return american / 100.0 if american > 0 else 100.0 / -american


def due_units(result: str | None, price: object, market: object = None) -> float | None:
    """One entry's profit at DUE_LIST_STAKE, or None when it was not a wager
    (no price, a void, or not graded yet). A push returns the stake: 0."""
    if result not in ("win", "loss", "push") or not _is_number(price) or float(price) == 0:
        return None
    if result == "push":
        return 0.0
    got = record_units(float(price), result, stake=due_stake(market, price))
    return None if got is None else round(got[0], 4)


def due_risk(price: object, market: object = None) -> float:
    """What one priced Due List entry risks: its stake (due_stake), or what wins it on a minus price."""
    got = record_units(float(price), "push", stake=due_stake(market, price)) if _is_number(price) else None
    return got[1] if got is not None else due_stake(market, price)


def read_due_ledger(processed: Path | None) -> tuple[list[dict], dict]:
    """The lab's settled Due List rows and its sources.json, or ([], {}) without them."""
    if processed is None:
        return [], {}
    rows: list[dict] = []
    path = Path(processed) / DUE_LEDGER_FILENAME
    if path.is_file():
        try:
            with path.open(newline="", encoding="utf-8") as fh:
                rows = [r for r in csv.DictReader(fh)]
        except (OSError, UnicodeDecodeError, csv.Error):
            rows = []
    try:
        sources = json.loads((Path(processed).joinpath(*DUE_SOURCES_PATH)).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        sources = {}
    return rows, sources if isinstance(sources, dict) else {}


def _price(value: object) -> float | None:
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) and x != 0 else None


#: Today's Due List bars for 1+ point and 1+ assist, the lab's
#: `drought_rule.THRESHOLDS`/`TIERS`/`PRICE_WINDOWS` spelled here because the
#: site imports nothing from the package (pinned equal by
#: tests/test_past_due_list_results_meet_todays_bars.py). (base qualifier,
#: drought bar, shortest price, longest price or None.)
DUE_CURRENT_BARS: dict[str, tuple[int, int, int, int | None]] = {
    "points": (60, 2, 120, 200), "assists": (60, 1, 100, None)}

#: How a kept night's Due List rows were filtered. 1: only entries meeting
#: today's bars count (2026-11-25, Cooper: "fix the previous results based on
#: those bars"). A night kept under another rule is settled again once.
DUE_GRADING = 1

#: A breakout entry's own drought bar and price window (`drought_rule.BREAKOUT`,
#: 2026-12-09; pinned equal by tests/test_due_list_breakouts.py). (drought
#: bar, shortest price, longest price or None.)
DUE_BREAKOUT_BARS: dict[str, tuple[int, int, int | None]] = {
    "points": (0, 100, 200), "goals": (4, -130, None), "assists": (1, 120, 200)}


def meets_due_bars(market: object, last_season: object, drought: object, price: object,
                   rule: object = None) -> bool:
    """Whether a recorded Due List entry meets today's bars (DUE_CURRENT_BARS).

    Every category other than 1+ point and 1+ assist always counts. A 1+
    point or 1+ assist entry counts only with last season's total at the
    base qualifier or more, a drought at the bar or longer, and a price
    inside its window; one with no price is kept, as the list keeps one.
    A breakout entry (`rule` "breakout") is judged by DUE_BREAKOUT_BARS.
    """
    if rule == "breakout" and str(market or "") in DUE_BREAKOUT_BARS:
        bar, lo, hi = DUE_BREAKOUT_BARS[str(market)]
        try:
            if float(drought) < bar:
                return False
        except (TypeError, ValueError):
            pass
        odds = _price(price)
        return odds is None or (odds >= lo and (hi is None or odds <= hi))
    bars = DUE_CURRENT_BARS.get(str(market or ""))
    if bars is None:
        return True
    floor, bar, lo, hi = bars
    try:
        prior, streak = float(last_season), float(drought)
    except (TypeError, ValueError):
        # Not recorded: nothing to judge it by, so it is never guessed away.
        return True
    if not (math.isfinite(prior) and math.isfinite(streak)):
        return True
    if prior < floor or streak < bar:
        return False
    odds = _price(price)
    return odds is None or (odds >= lo and (hi is None or odds <= hi))


def closing_line_record(path: Path) -> dict | None:
    """The card's best-bet bar against the closing line (Cooper, 2026-12-08,
    item 6), from the CLV step's aggregate `clv_by_market.json`: wagers,
    games, how often the price beat the close and the mean gain. Counts and
    rates only, never a price, line or book. None without the file."""
    try:
        best = (json.loads(path.read_text(encoding="utf-8")) or {}).get("best_bar") or {}
    except (OSError, ValueError, AttributeError):
        return None
    wagers, rate = best.get("wagers"), _real(best.get("beat_rate"))
    if not wagers or rate is None:
        return None
    out = {"wagers": int(wagers), "games": int(best.get("games") or 0), "beatRate": round(rate, 4)}
    for key, name in (("beat_low", "beatLow"), ("beat_high", "beatHigh")):
        value = _real(best.get(key))
        if value is not None:
            out[name] = round(value, 4)
    for key, name in (("mean_clv", "meanClv"), ("low", "clvLow"), ("high", "clvHigh")):
        value = _real(best.get(key))
        if value is not None:
            out[name] = round(value, 4)
    return out


def parlay_tracker_rows(processed: Path | None) -> list[dict]:
    """The daily points parlay's settled nights (Cooper, 2026-12-07: "start
    keeping track of the points parlay profit/record"), one tracker row a
    night at the combined price of the legs that stood, tracked on the 1u
    ladder like every other entry: a parlay is long, so mostly 0.2u-0.4u.
    Read from the lab (points_parlay.load_legs and grade_legs on the forward
    ledger); none without the lab or its ledger."""
    if processed is None:
        return []
    try:
        import pandas as pd
        from nhl_betting_lab import points_parlay
    except ImportError:  # pragma: no cover - Publish Site always has the package
        return []
    ledger_path = Path(processed) / "forward_evidence.csv"
    try:
        ledger = (pd.read_csv(ledger_path, dtype={"player": str}, low_memory=False)
                  if ledger_path.is_file() else pd.DataFrame())
        graded = points_parlay.grade_legs(points_parlay.load_legs(Path(processed)), ledger)
        nights = points_parlay.parlay_nights(graded)
        short = points_parlay.parlay_nights(points_parlay.short_legs(graded))
        two = points_parlay.parlay_nights(points_parlay.short_legs(graded, points_parlay.TWO_LEGS))
    except (OSError, ValueError, KeyError, pd.errors.ParserError):
        return []
    to_result = {"won": "win", "lost": "loss"}
    out: list[dict] = []
    # The short version (Cooper, 2026-12-08, item 1): each night's three
    # highest-chance legs, its own group, no legRows (a leg is ranked once).
    # The suggested 2-leg play (Cooper, 2026-12-08, "all"): its own group too.
    for n in two:
        result = to_result.get(n.get("result"))
        price = _real(n.get("american_odds"))
        if result is None or not price:
            continue
        settled = n["legs_won"] + n["legs_lost"]
        out.append(restake({"date": n["date"], "group": "parlay2", "market": "points_parlay_2",
                            "propType": "2-leg points parlay",
                            "label": f"2-leg points parlay, {n['legs_won']} of {settled} legs hit",
                            "legs": n["legs"], "legsWon": n["legs_won"], "legsLost": n["legs_lost"],
                            "players": [p.get("player") for p in n.get("players") or []],
                            "price": price, "result": result, "staked": 0.0, "units": 0.0}))
    for n in short:
        result = to_result.get(n.get("result"))
        price = _real(n.get("american_odds"))
        if result is None or not price:
            continue
        settled = n["legs_won"] + n["legs_lost"]
        out.append(restake({"date": n["date"], "group": "parlay3", "market": "points_parlay_3",
                            "propType": "3-leg points parlay",
                            "label": f"3-leg points parlay, {n['legs_won']} of {settled} legs hit",
                            "legs": n["legs"], "legsWon": n["legs_won"], "legsLost": n["legs_lost"],
                            "players": [p.get("player") for p in n.get("players") or []],
                            "price": price, "result": result, "staked": 0.0, "units": 0.0}))
    for n in nights:
        result = to_result.get(n.get("result"))
        price = _real(n.get("american_odds"))
        if result is None or not price:
            continue
        settled = n["legs_won"] + n["legs_lost"]
        out.append(restake({"date": n["date"], "group": "parlay", "market": "points_parlay",
                            "propType": "Points parlay",
                            "label": f"Points parlay, {n['legs_won']} of {settled} legs hit",
                            "legs": n["legs"], "legsWon": n["legs_won"], "legsLost": n["legs_lost"],
                            "players": [p.get("player") for p in n.get("players") or []],
                            "legRows": parlay_leg_rows(n),
                            "price": price, "result": result, "staked": 0.0, "units": 0.0}))
    return out


def parlay_leg_rows(night: dict) -> list[dict]:
    """Each settled leg of one parlay night (Cooper, 2026-12-08: "which
    players are treating us the best in these parlays and vice versa"): the
    player, whether his leg hit, and what the leg alone would have returned
    at its own price on the 1u ladder. A void or pending leg is left out.
    Nothing is bet; the Record page sums these by player."""
    to_result = {"won": "win", "lost": "loss", "push": "push"}
    out: list[dict] = []
    for leg in night.get("players") or []:
        result = to_result.get(str(leg.get("outcome") or ""))
        name = str(leg.get("player") or "").strip()
        price = _real(leg.get("american_odds"))
        if result is None or not name:
            continue
        row = {"group": "parlay", "player": name, "result": result, "staked": 0.0, "units": 0.0}
        if price:
            row = restake({**row, "price": price})
        line = _real(leg.get("line"))
        if line is not None and line != 0.5:
            row["line"] = line
        out.append(row)
    return out


def due_ledger_tracker_rows(rows: list[dict]) -> list[dict]:
    """The tracker's Due List rows from the lab's ledger: every graded,
    priced entry meeting today's bars, one per (night, player, category),
    at its own price. The season's Due List line already reads the ledger
    (due_ledger_season); the tracker read the frozen boards, which carry a
    price only where the board published one, so the two disagreed (on
    2026-11-27, +7.33u against -1.26u). Both now read the ledger."""
    try:
        from nhl_betting_lab.drought_rule import TIERS, band_label
    except ImportError:  # pragma: no cover - Publish Site always has the package
        TIERS, band_label = {}, None
    to_result = {"won": "win", "lost": "loss", "push": "push"}
    out: list[dict] = []
    seen: set[tuple] = set()
    for r in rows:
        result = to_result.get(str(r.get("outcome") or ""))
        price = _price(r.get("american_odds"))
        market = str(r.get("market") or "")
        if result is None or price is None:
            continue
        if not meets_due_bars(market, r.get("last_season"), r.get("drought"), r.get("american_odds"), r.get("rule")):
            continue
        day = str(r.get("date") or "")[:10]
        pid = str(r.get("player_id") or "").split(".")[0] or None
        key = (day, pid or str(r.get("player") or ""), market)
        if key in seen:
            continue
        seen.add(key)
        band = None
        if band_label is not None and market in TIERS:
            try:
                band = band_label(market, float(r.get("last_season")))
            except (TypeError, ValueError):
                band = None
        line = _real(r.get("line"))
        team, opp = (r.get("team") or None), (r.get("opponent") or None)
        out.append(restake({"date": day, "group": "due", "market": market,
                            "propType": PROP_LABEL.get(market, market), "side": "over",
                            "line": line if line is not None else DUE_LIST_LINE, "player": r.get("player"),
                            "playerId": int(pid) if pid and pid.isdigit() else pid, "team": team, "opp": opp,
                            "teams": [t for t in (team, opp) if t], "price": price, "result": result,
                            **({"band": band} if band else {}), "staked": 0.0, "units": 0.0}))
    return out


def due_ledger_prices(rows: list[dict], day: date) -> dict[tuple[str, str], float]:
    """{(player id, market): price} the lab's ledger settled `day`'s entries at."""
    out: dict[tuple[str, str], float] = {}
    for r in rows:
        if str(r.get("date") or "")[:10] != day.isoformat():
            continue
        price = _price(r.get("american_odds"))
        pid = str(r.get("player_id") or "").strip()
        if price is not None and pid:
            out[(pid.split(".")[0], str(r.get("market") or ""))] = price
    return out


def due_ledger_season(rows: list[dict], sources: dict) -> dict | None:
    """The Due List's season record from the lab's ledger, at DUE_LIST_STAKE an entry.

    w/l/p count every graded entry (priced or not), as the nightly grading
    does; `units` and `staked` count only entries with a price, since one
    with none could not have been bet. `unpriced` is how many graded entries
    that leaves out. `backfilledNights` are the nights rebuilt after the fact,
    before the list was first recorded, and `cardPriced` the entries listed
    with no price and graded at the card's frozen price from that morning.
    None when the ledger holds no graded entry.
    """
    out = {"w": 0, "l": 0, "p": 0, "byMarket": {m: {"w": 0, "l": 0, "units": 0.0} for m in DUE_LIST_MARKETS},
           "units": 0.0, "staked": 0.0, "wagers": 0, "unpriced": 0, "void": 0, "impliedSum": 0.0}
    nights: set[str] = set()
    to_result = {"won": "win", "lost": "loss", "push": "push"}
    for r in rows:
        if not meets_due_bars(r.get("market"), r.get("last_season"), r.get("drought"), r.get("american_odds"),
                              r.get("rule")):
            continue
        outcome = str(r.get("outcome") or "")
        day = str(r.get("date") or "")[:10]
        if outcome == "void":
            out["void"] += 1
            continue
        result = to_result.get(outcome)
        if result is None:
            continue
        nights.add(day)
        out["w" if result == "win" else "l" if result == "loss" else "p"] += 1
        market = str(r.get("market") or "")
        if result != "push" and market in out["byMarket"]:
            out["byMarket"][market]["w" if result == "win" else "l"] += 1
        price = _price(r.get("american_odds"))
        if price is None:
            out["unpriced"] += 1
            continue
        units = due_units(result, price, market) or 0.0
        out["units"] += units
        out["staked"] += due_risk(price, market)
        out["wagers"] += 1
        out["impliedSum"] += implied(price)
        if market in out["byMarket"]:
            out["byMarket"][market]["units"] += units
    if not nights:
        return None
    season = {k: out[k] for k in ("w", "l", "p")}
    season.update(
        nights=len(nights), firstDate=min(nights), lastDate=max(nights), stake=DUE_LIST_STAKE, stakes=prop_stake_rule(),
        units=round(out["units"], 2), staked=round(out["staked"], 2), wagers=out["wagers"],
        unpriced=out["unpriced"], void=out["void"],
        byMarket={m: {**v, "units": round(v["units"], 2)} for m, v in out["byMarket"].items()},
        backfilledNights=sorted((sources.get("backfilled") or {}).keys()),
        cardPriced=sum(len(v) for v in (sources.get("filled") or {}).values() if isinstance(v, list)),
        source="ledger",
    )
    if out["wagers"]:
        season["impliedPct"] = round(100 * out["impliedSum"] / out["wagers"], 1)
        season["returnPct"] = round(100 * out["units"] / out["staked"], 1)
    return season


def _count(value: object) -> int:
    """A box-score count as the logs spell it; a blank is nothing scored."""
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def read_player_counts(processed: Path | None, game_ids: set[str]) -> tuple[dict, dict, set[str]]:
    """Each player's goals, assists and points in the games named, from the box-score logs.

    Returns (by_id, by_name, boxed): `by_id` maps (game id, player id) and
    `by_name` (game id, lowercased player name, team) to the player's counts,
    and `boxed` is the set of game ids the logs hold at least one row for. A
    missing or unreadable file holds no game, which grade_due_list reads as a
    box score that has not arrived, never as a scratch.
    """
    by_id: dict[tuple[str, str], dict] = {}
    by_name: dict[tuple[str, str, str], dict] = {}
    boxed: set[str] = set()
    if processed is None or not game_ids:
        return by_id, by_name, boxed
    path = Path(processed) / PLAYER_LOGS_FILENAME
    if not path.is_file():
        return by_id, by_name, boxed
    try:
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                game_id = str(r.get("game_id") or "").strip()
                if game_id not in game_ids:
                    continue
                boxed.add(game_id)
                goals, assists = _count(r.get("goals")), _count(r.get("assists"))
                counts = {"goals": goals, "assists": assists, "points": goals + assists,
                          "two_goals": goals, "hat_trick": goals, "two_points": goals + assists}
                if str(r.get("role") or "").strip() == "goalie":
                    # A shutout entry is graded on the goalie's own start: 1 a
                    # shutout, 0 not, None (void) when he did not start.
                    try:
                        toi, against = float(r.get("toi_seconds") or ""), float(r.get("goals_against") or "")
                    except ValueError:
                        toi, against = None, None
                    counts["shutout"] = (None if toi is None or toi < DUE_LIST_START_SECONDS
                                         else int(against == 0 and toi >= DUE_LIST_SHUTOUT_SECONDS))
                player_id = str(r.get("player_id") or "").strip()
                if player_id:
                    by_id[(game_id, player_id)] = counts
                name = str(r.get("player") or "").strip().lower()
                if name:
                    by_name[(game_id, name, str(r.get("team") or "").strip().upper())] = counts
    except (OSError, UnicodeDecodeError, csv.Error):
        return {}, {}, set()
    return by_id, by_name, boxed


def _due_list_key(entry: dict) -> tuple:
    """One entry per (player, category) a night: the player by id, or by name when the card had none."""
    player_id = entry.get("playerId")
    who = str(player_id) if player_id not in (None, "") else f"name:{str(entry.get('player') or '').strip().lower()}"
    return who, entry.get("market")


def grade_due_list(board: dict, finals: dict, processed: Path | None,
                   ledger_prices: dict[tuple[str, str], float] | None = None, field: str = "drought") -> dict:
    """results.json's `dueList` (its `summary` and `rows`) for one frozen board.

    Every entry the frozen board published is graded, priced or not, against
    the player's final count in his category from the box-score logs: one or
    more over 0.5 wins, none loses (a push cannot happen at 0.5; `p` is kept
    at 0 for shape). The frozen entry is passed through as published, with
    the game's id and the opponent beside it.

    A player with no row in a game the logs hold did not dress: void, no
    count, in neither tally. A game not final, or final but not yet in the
    logs (its box score arrives with the next Gameday Refresh), is result
    null, not counted and not voided, and season_record keeps re-settling
    that night rather than keeping it (due_list_tallies' `pending`), for up
    to DUE_LIST_PATIENCE_DAYS. One entry per (player, category) a night,
    however many times the board lists it.

    Each graded entry carries `units`: its result as if DUE_LIST_STAKE had
    been bet at its price (due_units), None when it was not a wager. An
    entry published with no price takes the price the lab's ledger settled
    it at (`ledger_prices`, the card's frozen price that morning), marked
    `priceSource: "card"`; with neither it is graded and carries no units.
    Nothing is bet. `field` "hot" grades the Hot List (games[].hot) by the
    same rules, its markets being Due List categories.
    """
    games = [g for g in board.get("games") or [] if isinstance(g, dict) and field in g]
    by_id, by_name, boxed = read_player_counts(processed, {str(g.get("id")) for g in games if str(g.get("id")) in finals})
    tally = {"w": 0, "l": 0, "p": 0}
    rows: list[dict] = []
    seen: set[tuple] = set()
    for g in games:
        game_id = str(g.get("id"))
        home, away = (g.get("home") or {}).get("abbr"), (g.get("away") or {}).get("abbr")
        for entry in g.get(field) or []:
            if not isinstance(entry, dict):
                continue
            if field == "drought" and not meets_due_bars(entry.get("market"), entry.get("lastSeason"),
                                                         entry.get("drought"), entry.get("price"), entry.get("rule")):
                continue
            key = _due_list_key(entry)
            if key in seen:
                continue
            seen.add(key)
            row = {"gameId": game_id, **entry}
            if "opp" not in row:
                team = entry.get("team")
                row["opp"] = away if team == home else home if team == away else None
            row.update(actual=None, result=None, units=None)
            if not _is_number(row.get("price")) and ledger_prices:
                borrowed = ledger_prices.get((str(entry.get("playerId")), str(entry.get("market"))))
                if borrowed is not None:
                    row.update(price=int(borrowed) if float(borrowed).is_integer() else borrowed, priceSource="card")
            if game_id in finals and game_id in boxed:
                counts = by_id.get((game_id, str(entry.get("playerId"))))
                if counts is None:
                    counts = by_name.get((game_id, str(entry.get("player") or "").strip().lower(),
                                          str(entry.get("team") or "").strip().upper()))
                if counts is None or (entry.get("market") in DUE_LIST_MARKETS
                                      and counts.get(entry["market"], 0) is None):
                    row["result"] = "void"
                elif entry.get("market") in DUE_LIST_MARKETS and entry["market"] in counts:
                    actual = counts[entry["market"]]
                    try:
                        line = float(entry.get("line") if entry.get("line") is not None else DUE_LIST_LINE)
                    except (TypeError, ValueError):
                        line = DUE_LIST_LINE
                    result = "push" if actual == line else "win" if actual > line else "loss"
                    tally["w" if result == "win" else "l" if result == "loss" else "p"] += 1
                    row.update(actual=actual, result=result, units=due_units(result, row.get("price"), entry.get("market")))
            rows.append(row)
    return {"summary": tally, "rows": rows}


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def due_list_tallies(rows: list[dict]) -> dict:
    """One night's Due List, summed for the season: w, l, p, the split by
    category, the implied probability of every graded entry's posted price
    (summed, with its count, so nights average correctly), and `pending`,
    every entry still unread (result null): its game not final, or final
    with a box score the logs do not hold yet. The night is kept only once
    that is zero, or once DUE_LIST_PATIENCE_DAYS have passed (season_record).

    Until 2026-10-07 `pending` counted only entries on a game in
    results["games"], the team games the night settled. That is empty on a
    schedule-only board (settle grades no team game there) and never holds
    a game that is not yet final, so on both an ungraded entry held nothing:
    the night was kept two days on with it unread, and read back from the
    cache ever after. An entry is pending by its own result, not by its
    game's place in another tally."""
    out = {"w": 0, "l": 0, "p": 0, "byMarket": {m: {"w": 0, "l": 0} for m in DUE_LIST_MARKETS},
           "impliedSum": 0.0, "impliedCount": 0, "pending": 0, "units": 0.0, "staked": 0.0}
    for r in rows:
        if not isinstance(r, dict):
            continue
        result = r.get("result")
        if result in ("win", "loss", "push"):
            out["w" if result == "win" else "l" if result == "loss" else "p"] += 1
            if result != "push" and r.get("market") in out["byMarket"]:
                out["byMarket"][r["market"]]["w" if result == "win" else "l"] += 1
            if _is_number(r.get("price")):
                out["impliedSum"] += implied(float(r["price"]))
                out["impliedCount"] += 1
            if _is_number(r.get("price")) and result in ("win", "loss", "push"):
                units = due_units(result, r["price"], r.get("market"))
                if units is not None:
                    out["units"] += units
                    out["staked"] += due_risk(r["price"], r.get("market"))
        elif result is None:
            out["pending"] += 1
    return out


def props_tallies(rows: list[dict]) -> dict:
    """One night's props, summed for the season, by the row shape web/SCHEMA.md
    names (`props.rows[]`: kind, units, result, profitUnits): best bets with
    their profit in units, and leans apart, with none. A void or ungraded row
    is in neither; a pass is never a record."""
    out = {"bets": {"w": 0, "l": 0, "p": 0, "units": 0.0}, "leans": {"w": 0, "l": 0, "p": 0}, "pending": 0}
    for r in rows:
        if isinstance(r, dict) and r.get("kind") in ("bet", "lean") and r.get("result") is None:
            out["pending"] += 1
        if not isinstance(r, dict) or r.get("result") not in ("win", "loss", "push"):
            continue
        kind = r.get("kind")
        if kind not in ("bet", "lean"):
            continue
        tally = out["bets"] if kind == "bet" else out["leans"]
        tally["w" if r["result"] == "win" else "l" if r["result"] == "loss" else "p"] += 1
        if kind == "bet" and _is_number(r.get("profitUnits")):
            tally["units"] += float(r["profitUnits"])
    return out



# ---------------------------------------------------------------------------
# The results tracker (Tracker.dc.html, Cooper 2026-10-26: "one big page of all
# our results and tracking for each team/player/player prop/market").

#: How each prop market reads on the tracker.
PROP_LABEL = {"shots_on_goal": "Shots on goal", "points": "Points", "goals": "Goals", "assists": "Assists",
              "goalie_saves": "Goalie saves", "blocked_shots": "Blocked shots", "hits": "Hits"}

#: A team pick frozen before the board recorded its stake (2026-10-26) is
#: tracked at this many units, and says so.
TEAM_PICK_DEFAULT_UNITS = 1.0

#: The tracker's groups: the card's team best bets, its prop best bets, and
#: the Due List at its notional DUE_LIST_STAKE. Leans are never tracked.
TRACKER_GROUPS = {"team": "Team picks", "props": "Player props", "due": "Due List", "hot": "Hot List",
                  "parlay": "Points parlay", "parlay3": "3-leg points parlay",
                  "parlay2": "2-leg points parlay"}

#: Price bands, by the American price taken.
PRICE_BANDS = ((-10_000, -151, "−150 and shorter"), (-150, -111, "−149 to −111"), (-110, 110, "−110 to +110"),
               (111, 199, "+111 to +199"), (200, 10_000, "+200 and longer"))


#: How every tracked bet is staked on the site (Cooper, 2026-11-04: "every
#: bet weve tracked on the website in records and stuff is all .25u or to
#: win .25u for -odds"): RECORD_STAKE risked on a plus price, enough to win
#: it on a minus price. The card's own stake stays on the card and the board.
TRACKED_STAKE_RULE = ("1u, to win 1u on a minus price; props +200 to +500 0.6u, "
                      "+501 to +1500 0.4u, longer than +1500 0.2u")


def restake(row: dict) -> dict:
    """One tracker row restated at RECORD_STAKE (to win it on a minus price),
    from its own price and result: a row kept at the card's stake reads the same."""
    stake = prop_stake(row.get("price")) if row.get("group") in ("due", "hot", "props", "leans", "parlay", "parlay3", "parlay2") else RECORD_STAKE
    got = record_units(row.get("price"), row.get("result"), stake=stake)
    if got is None:
        return row
    out = {k: v for k, v in row.items() if k != "stakeAssumed"}
    out.update(staked=round(got[1], 4), units=round(got[0], 2))
    return out


def price_moved_record(rows: list[dict]) -> dict | None:
    """What the price moving costs the best bets (Cooper, 2026-12-08, "all":
    "track 'bet down to' for staked bets"): every graded team or prop best
    bet that carries a bet-down-to price, its units at the card's price
    against the same result at the bet-down-to price (the worst price the
    card would still take), each at the record's stake for its price.
    None when no best bet carries one."""
    at_card = at_floor = 0.0
    bets = 0
    for r in rows:
        if r.get("group") not in ("team", "props") or r.get("result") not in ("win", "loss", "push"):
            continue
        price, floor = r.get("price"), r.get("betDownTo")
        if not isinstance(floor, (int, float)) or isinstance(floor, bool):
            continue
        stake = (lambda p: prop_stake(p) if r.get("group") == "props" else RECORD_STAKE)
        card = record_units(price, r["result"], stake=stake(price))
        worst = record_units(floor, r["result"], stake=stake(floor))
        if card is None or worst is None:
            continue
        bets += 1
        at_card += card[0]
        at_floor += worst[0]
    if not bets:
        return None
    return {"bets": bets, "unitsAtCard": round(at_card, 2), "unitsAtDownTo": round(at_floor, 2),
            "cost": round(at_card - at_floor, 2)}


def tracker_rows(results: dict) -> list[dict]:
    """Every staked result one settled night holds, one flat row each: the
    team best bets (games[].pick, kind bet), the prop best bets
    (props.rows, kind bet) and the priced Due List entries. Each carries
    what was staked and what came back, in units, at the published price.
    Only a win, a loss or a push is a row; a void, a lean, an unpriced Due
    List entry or anything not yet graded is not."""
    day = results.get("resultsDate")
    out: list[dict] = []
    for g in results.get("games") or []:
        pick = g.get("pick") if isinstance(g, dict) else None
        if not isinstance(pick, dict) or pick.get("kind", "bet") != "bet" or pick.get("result") not in ("win", "loss", "push"):
            continue
        price = _real(pick.get("price"))
        if not price:
            continue
        home, away = (g.get("home") or {}).get("abbr"), (g.get("away") or {}).get("abbr")
        label = str(pick.get("label") or "")
        first = label.split()[0] if label else ""
        team = first if first in (home, away) else None
        out.append(restake({"date": day, "group": "team", "market": pick.get("market"), "label": label,
                    "team": team, "opp": (away if team == home else home) if team else None,
                    "teams": [away, home], "price": price, "betDownTo": _int_price(pick.get("betDownTo")),
                    "result": pick["result"], "staked": 0.0, "units": 0.0}))
    for r in ((results.get("props") or {}).get("rows") or []) if isinstance(results.get("props"), dict) else []:
        if not isinstance(r, dict) or r.get("kind") != "bet" or r.get("result") not in ("win", "loss", "push"):
            continue
        price = _real(r.get("price"))
        if not price:
            continue
        market = r.get("market")
        out.append(restake({"date": day, "group": "props", "market": market, "propType": PROP_LABEL.get(market, market),
                    "side": r.get("side"), "line": r.get("line"), "player": r.get("player"),
                    "playerId": r.get("playerId"), "team": r.get("team"), "opp": r.get("opp"), "price": price,
                    "betDownTo": _int_price(r.get("betDownTo")),
                    "result": r["result"], "staked": 0.0, "units": 0.0}))
    for r in ((results.get("dueList") or {}).get("rows") or []) if isinstance(results.get("dueList"), dict) else []:
        if not isinstance(r, dict) or r.get("result") not in ("win", "loss", "push") or not _is_number(r.get("price")):
            continue
        market = r.get("market")
        out.append(restake({"date": day, "group": "due", "market": market, "propType": PROP_LABEL.get(market, market),
                    "side": "over", "line": r.get("line") if r.get("line") is not None else DUE_LIST_LINE,
                    "player": r.get("player"), "playerId": r.get("playerId"), "team": r.get("team"),
                    "opp": r.get("opp"), "price": float(r["price"]), "result": r["result"],
                    **({"band": r["band"]} if isinstance(r.get("band"), str) and r["band"] else {}),
                    "staked": 0.0, "units": 0.0}))
    # Cooper's Hot List (2026-11-19), tracked at the Due List's notional sizes.
    for r in ((results.get("hotList") or {}).get("rows") or []) if isinstance(results.get("hotList"), dict) else []:
        if not isinstance(r, dict) or r.get("result") not in ("win", "loss", "push") or not _is_number(r.get("price")):
            continue
        market = r.get("market")
        out.append(restake({"date": day, "group": "hot", "market": market, "propType": PROP_LABEL.get(market, market),
                    "side": "over", "line": r.get("line") if r.get("line") is not None else DUE_LIST_LINE,
                    "player": r.get("player"), "playerId": r.get("playerId"), "team": r.get("team"),
                    "opp": r.get("opp"), "price": float(r["price"]), "result": r["result"],
                    **({"rule": r["rule"]} if r.get("rule") in HOT_RULE_KINDS else {}),
                    "staked": 0.0, "units": 0.0}))
    return out


def due_group(row: dict) -> str | None:
    """A Due List row's group, "goals:20-24": its category and the band it
    was listed in that night (its last-season total), or None without one."""
    if row.get("group") != "due" or not isinstance(row.get("band"), str) or not row["band"]:
        return None
    return f"{row.get('market')}:{row['band']}"


def due_group_label(row: dict) -> str:
    """"Goals · 20-24 last season"."""
    return f"{row.get('propType') or row.get('market')} · {row.get('band')} last season"


def due_bands(frozen: Path) -> dict[tuple[str, str], str]:
    """{(player id or name, market): band} off a frozen board's Due List, for
    a kept night whose rows were saved before they carried the band
    (2026-11-10). A board that cannot be read gives nothing."""
    try:
        board = json.loads(frozen.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    out: dict[tuple[str, str], str] = {}
    for g in (board.get("games") or []) if isinstance(board, dict) else []:
        for e in (g.get("drought") or []) if isinstance(g, dict) else []:
            if isinstance(e, dict) and isinstance(e.get("band"), str) and e["band"]:
                out.setdefault((_due_who(e), str(e.get("market"))), e["band"])
    return out


def _due_who(entry: dict) -> str:
    player_id = entry.get("playerId")
    return str(player_id) if player_id not in (None, "") else f"name:{str(entry.get('player') or '').strip().lower()}"


def with_due_bands(bets: list, frozen: Path) -> list:
    """A kept night's rows, each Due List row missing its band given the one
    its frozen board listed it in. Nothing else changes."""
    if not any(isinstance(r, dict) and r.get("group") == "due" and not r.get("band") for r in bets):
        return bets
    bands = due_bands(frozen)
    out = []
    for r in bets:
        if isinstance(r, dict) and r.get("group") == "due" and not r.get("band"):
            band = bands.get((_due_who(r), str(r.get("market"))))
            if band:
                r = {**r, "band": band}
        out.append(r)
    return out


def _tally(rows: list[dict]) -> dict:
    w = sum(r["result"] == "win" for r in rows)
    l = sum(r["result"] == "loss" for r in rows)
    p = sum(r["result"] == "push" for r in rows)
    staked = sum(r["staked"] for r in rows)
    units = sum(r["units"] for r in rows)
    return {"w": w, "l": l, "p": p, "bets": len(rows), "staked": round(staked, 2), "units": round(units, 2),
            "returnPct": round(100 * units / staked, 1) if staked else None}


def _grouped(rows: list[dict], key, label=None) -> list[dict]:
    groups: dict = {}
    names: dict = {}
    for r in rows:
        for k in key(r):
            if k is None:
                continue
            groups.setdefault(k, []).append(r)
            if label:
                names.setdefault(k, label(r, k))
    out = [{"key": str(k), "label": names.get(k, str(k)), **_tally(v)} for k, v in groups.items()]
    return sorted(out, key=lambda g: (-g["units"], -g["bets"], g["label"]))


def _price_band(price: float) -> str | None:
    for low, high, name in PRICE_BANDS:
        if low <= price <= high:
            return name
    return None


def tracker(rows: list[dict], *, nights: int, generated_at: str | None = None) -> dict:
    """tracker.json: every settled best bet and Due List entry, and the same
    rows summed by group, market, prop type, team, player, price band and
    month. Every split of the whole adds back to `overall` except by team,
    where a total counts under both clubs and a prop under its player's club."""
    rows = sorted((restake(r) for r in rows), key=lambda r: (r["date"] or "", r["group"]), reverse=True)

    def market_key(r):
        if r["group"] == "team":
            return [f"team:{r['market']}"]
        return [f"{r['group']}:{r['market']}"]

    def market_label(r, k):
        if r["group"] == "team":
            return r["market"]
        return f"{'Due List · ' if r['group'] == 'due' else 'Hot List · ' if r['group'] == 'hot' else ''}{r.get('propType')}"

    def player_key(r):
        if r["group"] in ("team", "parlay", "parlay3", "parlay2"):
            return [None]
        return [str(r.get("playerId") or r.get("player"))]

    def team_key(r):
        if r["group"] == "team" and not r.get("team"):
            return list(dict.fromkeys(t for t in r.get("teams") or [] if t))
        return [r.get("team")]

    def prop_key(r):
        if r["group"] != "props":
            return [None]
        return [f"{r['market']}:{r.get('side')}"]

    return {
        "generatedAt": generated_at or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "nights": nights,
        "firstDate": rows[-1]["date"] if rows else None,
        "lastDate": rows[0]["date"] if rows else None,
        "teamPickDefaultUnits": TEAM_PICK_DEFAULT_UNITS,
        "dueStake": DUE_LIST_STAKE,
        "dueStakes": prop_stake_rule(),
        "propStakes": prop_stake_rule(),
        "stake": RECORD_STAKE,
        "stakeRule": TRACKED_STAKE_RULE,
        "overall": _tally(rows),
        "byGroup": [{"key": k, "label": name, **_tally([r for r in rows if r["group"] == k])}
                    for k, name in TRACKER_GROUPS.items()],
        "byMarket": _grouped(rows, market_key, market_label),
        "byPropType": _grouped(rows, prop_key, lambda r, k: f"{r.get('propType')} {r.get('side') or ''}".strip()),
        "byTeam": _grouped(rows, team_key, lambda r, k: k),
        "byPlayer": _grouped(rows, player_key, lambda r, k: f"{r.get('player')} ({r.get('team') or '—'})"),
        "byPrice": _grouped(rows, lambda r: [_price_band(r["price"])], lambda r, k: k),
        # The Due List by group, live (Cooper, 2026-11-10): category and the
        # band each entry was listed in that night.
        "byDueGroup": _grouped(rows, lambda r: [due_group(r)], lambda r, k: due_group_label(r)),
        "byMonth": sorted(_grouped(rows, lambda r: [(r["date"] or "")[:7] or None], lambda r, k: k),
                          key=lambda g: g["key"]),
        "rows": rows,
    }


def night_record(results: dict) -> dict:
    """What the season keeps of one settled night: its settled game count and
    summary, the Due List's tallies when the frozen board carried the list,
    and the props tallies when the night's props block was published (status
    "ok", as the page reads a block without one)."""
    games = results.get("games") or []
    night = {"games": len(games), "summary": results.get("summary") or {}, "bets": tracker_rows(results),
             "totalsGrading": TOTALS_GRADING, "dueGrading": DUE_GRADING, "leansGrading": LEANS_GRADING}
    due = results.get("dueList")
    if isinstance(due, dict):
        night["dueList"] = due_list_tallies(due.get("rows") or [])
    props = results.get("props")
    # A night counts toward the props season only when it published a row:
    # since 2026-10-09 every regular-season board carries a props block,
    # empty on a night the card listed none, and an empty block is not a
    # night of props.
    if isinstance(props, dict) and props.get("status", "ok") == "ok" and isinstance(props.get("rows"), list) and props["rows"]:
        night["props"] = props_tallies(props["rows"])
    return night


#: How a kept night's Totals were graded. 2: every game on the model's
#: better-return side at the frozen prices (graded_total_side, 2026-11-25).
#: A night kept under another rule is settled again once.
TOTALS_GRADING = 2

#: Where each night's settlement is kept, inside the history Publish Site
#: restores and uploads, so the season record reads an old night once.
SETTLED_DIR = "settled"

#: A frozen board's name: one per league day. Slot copies are not settled.
FROZEN_BOARD = re.compile(r"^(\d{4}-\d{2}-\d{2})\.json$")

SEASON_KEYS = ("straightUp", "picks", "leans", "totals")

#: The first night a season record counts from, by record. Empty: every
#: record counts every night. From 2026-11-25 (Cooper: "i dont want to see
#: the old stuff") Totals counted from 2026-11-05 and Leans from 11-25; the
#: same evening he asked for both back ("can we not re-go through the leans.
#: didnt want that to start fresh", "i want the model to have graded the
#: total for every game of the season"). The mechanism stays for a record
#: that should restart.
CURRENT_RULE_FROM: dict[str, str] = {}

#: The stake the season's four records are tracked at (Cooper, 2026-11-03:
#: "I want a tracked profit/loss for best bets/totals/leans/straight up
#: underneath the record", ".25u per bet. to win .25u for -odds"). On plus
#: odds the stake is risked; on minus odds enough is risked to win it. Nothing
#: is bet; it is how each record would have paid. 0.25u until 2026-11-21,
#: then 1u (Cooper: "Change the record/profit to reflect 1u risk/to win",
#: then "use the due list ladder style pricing but with 1u as the main
#: instead of .25u"); every settled night is restated (`_kept_without_record_units`).
RECORD_STAKE = 1.0
#: The stake a kept night's `summary.money` was written at when it names none.
OLD_RECORD_STAKE = 0.25


def record_units(price, outcome: str, stake: float | None = None) -> tuple[float, float] | None:
    """(profit, risked) of one graded call at RECORD_STAKE, or None without a price.

    A win at +150 pays 1.5u on 1u risked; a win at −150 pays 1u on 1.5u
    risked, and the loss costs the 1.5u. A push returns the stake."""
    if not isinstance(price, (int, float)) or isinstance(price, bool) or not -100000 < price < 100000 or -100 < price < 100:
        return None
    stake = RECORD_STAKE if stake is None else stake
    risk = stake * abs(price) / 100 if price < 0 else stake
    win = stake if price < 0 else stake * price / 100
    profit = win if outcome == "win" else -risk if outcome == "loss" else 0.0
    return profit, risk


def _add_units(tally: dict, price, outcome: str) -> None:
    """Add one call's RECORD_STAKE profit to a night's `summary.money` entry; an unpriced call adds nothing and is counted."""
    tally.setdefault("units", 0.0)
    tally.setdefault("staked", 0.0)
    got = record_units(price, outcome)
    if got is None:
        tally["unpriced"] = tally.get("unpriced", 0) + 1
        return
    tally["units"] = round(tally["units"] + got[0], 4)
    tally["staked"] = round(tally["staked"] + got[1], 4)

#: How long a night with a Due List entry still unread (result null) is
#: settled again each run rather than kept: the forward ledger's rule for a
#: game with no result (`nhl_betting_lab.forward_evidence.PATIENCE_DAYS`,
#: spelled out here for the reason USER_AGENT gives). Past it the night is
#: kept with the entry uncounted, in neither tally, as a void is; so a
#: postponed game, a box score build_datasets dropped, or a category the
#: list does not grade can hold a night out of the cache for two weeks and
#: no longer. While a night is held it is settled through the live schedule,
#: and a day that schedule cannot answer for is that run's `missingNights`,
#: as every night under two days old already is.
DUE_LIST_PATIENCE_DAYS = 14


def _kept_night(path: Path) -> dict | None:
    """A night read from history/settled, or None when none is kept or the file cannot be read."""
    if not path.is_file():
        return None
    try:
        night = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return night if isinstance(night, dict) else None


def _kept_without_record_units(night: dict) -> bool:
    """A night kept before its four records carried profit (2026-11-03), or
    kept at another stake than RECORD_STAKE (before 2026-11-21 every kept
    night was at 0.25u and names no stake).

    Settled again once, so the season's profit counts every night at today's
    stake; if that fails the kept night is read as it was (its money rescaled,
    `restated_money`) or counted in nightsWithoutUnits."""
    summary = night.get("summary") if isinstance(night.get("summary"), dict) else {}
    graded = any(isinstance(summary.get(k), dict) and any(int(summary[k].get(x) or 0) for x in ("w", "l", "p"))
                 for k in SEASON_KEYS)
    if "money" not in summary:
        return graded
    return any(isinstance(m, dict) and m.get("stake", OLD_RECORD_STAKE) != RECORD_STAKE
               for m in summary["money"].values())


def restated_money(night: dict) -> dict:
    """A kept night whose `summary.money` was written at another stake, scaled
    to RECORD_STAKE. Every record was flat at its stake, so the scale is exact."""
    summary = night.get("summary") if isinstance(night.get("summary"), dict) else {}
    money = summary.get("money")
    if not isinstance(money, dict):
        return night
    again = {}
    for key, m in money.items():
        if not isinstance(m, dict):
            continue
        scale = RECORD_STAKE / float(m.get("stake", OLD_RECORD_STAKE) or OLD_RECORD_STAKE)
        again[key] = {**m, "units": round(float(m.get("units") or 0.0) * scale, 4),
                      "staked": round(float(m.get("staked") or 0.0) * scale, 4), "stake": RECORD_STAKE}
    return {**night, "summary": {**summary, "money": again}}


def _kept_before_the_list_was_graded(night: dict, frozen: Path) -> bool:
    """A night kept without a `dueList` while its frozen board carries the list.

    season_record wrote `{resultsDate, games, summary}` until 2026-10-07, and
    boards have carried `games[].drought` since #307 merged that morning, so
    a night cached between the two holds no Due List tallies and, read back
    as is, would keep every entry its board published out of the season for
    good. Such a night is settled again and the cache rewritten.
    """
    if "bets" not in night:
        # Kept before the results tracker (2026-10-26): settled again once
        # so its rows reach tracker.json.
        return True
    if "dueList" in night:
        # Kept before the list was tracked at DUE_LIST_STAKE (2026-10-09):
        # settled again once so its units are counted.
        return not (isinstance(night["dueList"], dict) and "units" in night["dueList"])
    try:
        board = json.loads(frozen.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return False
    if not isinstance(board, dict):
        return False
    return any(isinstance(g, dict) and "drought" in g for g in board.get("games") or [])


def season_record(today: date, history_dir: Path, latest: dict, *, processed: Path | None = None,
                  bets: list | None = None) -> dict:
    """The season so far: every frozen board before `today`, settled and summed.

    `latest` is the night this run just settled (yesterday), used as is. Any
    other night is read from `history/settled/<day>.json` when one is kept,
    and otherwise settled now and kept once it is at least two days old,
    when every game on it has finished. A night whose finals cannot be
    fetched is left out and counted in `missingNights`, never counted as
    0–0, and the next run tries it again.

    Before any night has settled the tallies are left out altogether, not
    published as 0–0. results.json carries this object as `seasonRecord`,
    and on opening morning it read `picks {w:0, l:0, p:0}` with `nights: 0`:
    a record nobody had counted, which the page happened not to show.

    ## The Due List and the props, kept apart

    Each night is kept as `night_record` shapes it. `dueList` sums every
    graded Due List entry on every frozen board that carried the list
    (`dueList {w, l, p, nights, byMarket, impliedPct, stake, units, staked,
    returnPct}`), its units as if DUE_LIST_STAKE had been bet on every priced
    entry (Cooper, 2026-10-09); nothing is bet, and none of it is in the
    picks or props tallies. When Publish Site restored the lab's own Due
    List ledger, that ledger's record (due_ledger_season) replaces it, since
    it also holds the nights before the list was first recorded. A
    night counts toward it when its board carried the list and the night
    settled (a game graded, or an entry graded); a night with an entry still
    unread (its game not final, or final with no box score in the logs yet)
    is settled again next run and kept only once nothing waits, or once it
    is DUE_LIST_PATIENCE_DAYS old, whichever is first. A night kept before
    the list was graded (no `dueList` in the cache, `drought` on its frozen
    board) is settled again once and the cache rewritten, so no night the
    boards have carried the list on is read back without it; a kept night
    that cannot be read is settled again the same way. `props` and `propLeans` sum each
    settled night's published props rows, best bets with their units and
    leans without (`props {w, l, p, units, nights}`, `propLeans {w, l, p,
    nights}`), and a lean is never in `props`. All three are absent until a
    night that carried them has settled, as the four tallies are.
    """
    tally = {key: {"w": 0, "l": 0} if key == "straightUp" else {"w": 0, "l": 0, "p": 0}
             for key in SEASON_KEYS}
    due = {"w": 0, "l": 0, "p": 0, "nights": 0, "byMarket": {m: {"w": 0, "l": 0} for m in DUE_LIST_MARKETS},
           "impliedSum": 0.0, "impliedCount": 0, "units": 0.0, "staked": 0.0}
    props = {"w": 0, "l": 0, "p": 0, "units": 0.0, "nights": 0}
    prop_leans = {"w": 0, "l": 0, "p": 0, "nights": 0}
    money = {key: {"units": 0.0, "staked": 0.0, "unpriced": 0, "nightsWithout": 0} for key in SEASON_KEYS}
    since = {key: {"from": start, "nights": 0} for key, start in CURRENT_RULE_FROM.items()}
    kept = history_dir / SETTLED_DIR
    nights, missing, first, last = 0, 0, None, None
    for path in sorted(history_dir.glob("*.json")):
        m = FROZEN_BOARD.match(path.name)
        if not m:
            continue
        day = date.fromisoformat(m[1])
        if day >= today:
            continue
        cached = kept / path.name
        kept_night = _kept_night(cached)
        stale = None
        if kept_night is not None and _kept_before_the_list_was_graded(kept_night, path):
            # Kept before the tracker and otherwise current: if settling it
            # again fails (an outage), it is still read as kept, without bets.
            if "bets" not in kept_night and not _kept_before_the_list_was_graded({**kept_night, "bets": []}, path):
                stale = kept_night
            kept_night = None
        if kept_night is not None and (kept_night.get("totalsGrading") != TOTALS_GRADING
                                       or kept_night.get("dueGrading") != DUE_GRADING
                                       or kept_night.get("leansGrading") != LEANS_GRADING):
            stale = stale or kept_night
            kept_night = None
        if kept_night is not None and _kept_without_record_units(kept_night):
            stale = stale or kept_night
            kept_night = None
        if day.isoformat() == latest.get("resultsDate"):
            night = night_record(latest)
        elif kept_night is not None:
            night = kept_night
            if isinstance(night.get("bets"), list):
                night["bets"] = with_due_bands(night["bets"], path)
            # Restated at today's stakes (props by price since 2026-11-10,
            # back-dated on Cooper's word): the kept tally's units are
            # recomputed from its own priced rows.
            if isinstance(night.get("dueList"), dict) and isinstance(night.get("bets"), list):
                again = [restake(r) for r in night["bets"] if isinstance(r, dict) and r.get("group") == "due"]
                night["dueList"]["units"] = sum(r["units"] for r in again)
                night["dueList"]["staked"] = sum(r["staked"] for r in again)
        else:
            try:
                settled = settle(day, history_dir, processed=processed)
            except (OSError, ValueError, KeyError):
                if stale is None:
                    missing += 1
                    continue
                settled = None
            if settled is None:
                night = kept_night = restated_money(stale)
            else:
                night = night_record(settled)
        if bets is not None:
            bets.extend(r for r in night.get("bets") or [] if isinstance(r, dict))
        night_due = night.get("dueList") if isinstance(night.get("dueList"), dict) else None
        night_waiting = night_due and night_due.get("pending")
        if isinstance(night.get("props"), dict) and night["props"].get("pending"):
            night_waiting = True
        waiting = bool(night_waiting) and day > today - timedelta(days=DUE_LIST_PATIENCE_DAYS)
        if day <= today - timedelta(days=2) and kept_night is None and not waiting:
            kept.mkdir(parents=True, exist_ok=True)
            cached.write_text(json.dumps({"resultsDate": day.isoformat(), **night}, indent=1), encoding="utf-8")
        graded_due = bool(night_due) and sum(int(night_due.get(k) or 0) for k in ("w", "l", "p")) > 0
        if night_due and (night["games"] or graded_due):
            due["nights"] += 1
            for k in ("w", "l", "p"):
                due[k] += int(night_due.get(k) or 0)
            for market, split in (night_due.get("byMarket") or {}).items():
                if market in due["byMarket"] and isinstance(split, dict):
                    for k in ("w", "l"):
                        due["byMarket"][market][k] += int(split.get(k) or 0)
            due["impliedSum"] += float(night_due.get("impliedSum") or 0.0)
            due["impliedCount"] += int(night_due.get("impliedCount") or 0)
            due_rows = [restake(r) for r in night.get("bets") or [] if isinstance(r, dict) and r.get("group") == "due"]
            due["units"] += sum(r["units"] for r in due_rows)
            due["staked"] += sum(r["staked"] for r in due_rows)
        night_props = night.get("props") if isinstance(night.get("props"), dict) else None
        if night_props:
            props["nights"] += 1
            prop_leans["nights"] += 1
            for k in ("w", "l", "p"):
                props[k] += int((night_props.get("bets") or {}).get(k) or 0)
                prop_leans[k] += int((night_props.get("leans") or {}).get(k) or 0)
            # Summed from the night's tracker rows at RECORD_STAKE, so a
            # night kept at the card's stake reads the same (2026-11-04).
            props["units"] += sum(restake(r)["units"] for r in night.get("bets") or []
                                  if isinstance(r, dict) and r.get("group") == "props")
        if not night["games"]:
            continue
        nights += 1
        first = first or day.isoformat()
        last = day.isoformat()
        for key in SEASON_KEYS:
            if key in since and day.isoformat() < since[key]["from"]:
                continue
            part = night["summary"].get(key) or {}
            for k, v in part.items():
                if k in tally[key]:
                    tally[key][k] += int(v)
            paid = (night["summary"].get("money") or {}).get(key)
            if key in since:
                since[key]["nights"] += 1
            if isinstance(paid, dict):
                money[key]["units"] += float(paid.get("units") or 0.0)
                money[key]["staked"] += float(paid.get("staked") or 0.0)
                money[key]["unpriced"] += int(paid.get("unpriced") or 0)
            elif any(int(part.get(k) or 0) for k in ("w", "l", "p")):
                money[key]["nightsWithout"] += 1
    span = {"nights": nights, "firstDate": first, "lastDate": last, "missingNights": missing}
    season = {**tally, **span} if nights else span
    if nights:
        # Each record's profit at RECORD_STAKE, beside the records, not in
        # them: the w/l/p tallies keep their shape.
        season["money"] = {}
        for key in SEASON_KEYS:
            m = money[key]
            season["money"][key] = {"units": round(m["units"], 2), "staked": round(m["staked"], 2), "stake": RECORD_STAKE}
            if m["unpriced"]:
                season["money"][key]["unpriced"] = m["unpriced"]
            if m["nightsWithout"]:
                season["money"][key]["nightsWithoutUnits"] = m["nightsWithout"]
            if key in since:
                # The record above counts only these nights; the board says so.
                season["money"][key]["since"] = dict(since[key])
    if due["nights"]:
        season["dueList"] = {"w": due["w"], "l": due["l"], "p": due["p"], "nights": due["nights"], "byMarket": due["byMarket"],
                             "stake": DUE_LIST_STAKE, "stakes": prop_stake_rule(), "units": round(due["units"], 2), "staked": round(due["staked"], 2),
                             "source": "boards"}
        if due["impliedCount"]:
            season["dueList"]["impliedPct"] = round(100 * due["impliedSum"] / due["impliedCount"], 1)
        if due["staked"]:
            season["dueList"]["returnPct"] = round(100 * due["units"] / due["staked"], 1)
    # The lab's own ledger, when Publish Site restored it, is the season
    # record: it holds every night from opening night (the nights before the
    # list was first recorded rebuilt by the lab, and named), where the
    # frozen boards hold only the nights the site published the list on.
    ledger_season = due_ledger_season(*read_due_ledger(processed))
    if ledger_season is not None:
        season["dueList"] = ledger_season
    if props["nights"]:
        season["props"] = {**props, "units": round(props["units"], 2)}
        season["propLeans"] = prop_leans
    return season


def grade_pick(pick: dict, home: str, away: str, hs: int, as_: int, finish: str) -> str:
    label, market = pick["label"], pick["market"]
    margin = hs - as_
    if market == "Moneyline":
        team = label.split()[0]
        return "win" if (team == home and margin > 0) or (team == away and margin < 0) else "loss"
    if market == "Puck line":
        team, line = label.split()[0], float(label.split()[1].replace("−", "-"))
        adj = (margin if team == home else -margin) + line
        return "push" if adj == 0 else "win" if adj > 0 else "loss"
    if market == "Total":
        side, line = label.split()[0].lower(), float(label.split()[1])
        total = hs + as_
        return "push" if total == line else "win" if (total > line) == (side == "over") else "loss"
    if market == "Regulation":
        if finish != "REG":
            return "win" if label.startswith("Draw") else "loss"
        team = label.split()[0]
        return "win" if (team == home and margin > 0) or (team == away and margin < 0) else "loss"
    return "push"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lab", default=".", help="Root of the nhl-betting-lab checkout.")
    ap.add_argument("--out", default="dist/data", help="Where board.json / results.json / history/ are written.")
    ap.add_argument("--date", default="", help="League date to build (default: today in New York).")
    ap.add_argument("--card-feed", default="",
                    help="Git ref of the card-feed branch, read for prop_leans.json (web/prop_leans.py). "
                         "Left out, prop_leans.json is not written: walking card-feed's history is slow, "
                         "so only Publish Site asks for it.")
    args = ap.parse_args(argv)
    today = date.fromisoformat(args.date) if args.date else datetime.now(ET).date()
    out = Path(args.out)
    history = out / "history"
    out.mkdir(parents=True, exist_ok=True)
    board = build_board(today, Path(args.lab), history)
    processed = Path(args.lab) / "data" / "processed"
    results = settle(today - timedelta(days=1), history, processed=processed)
    stamp_finals(history, today - timedelta(days=1), results)
    tracked: list[dict] = []
    season = season_record(today, history, results, processed=processed, bets=tracked)
    results["seasonRecord"] = season
    # The board's record is the season's. Untallied (no settled night yet)
    # stays None, which the page renders as an absence, never 0–0.
    if season["nights"]:
        board["record"].update({key: season[key] for key in SEASON_KEYS}, season=season)
    # The Due List's and the props' season lines, absent until a night that
    # carried them has settled (season_record). The Due List's units are
    # notional, DUE_LIST_STAKE on every priced entry; nothing is bet.
    if "dueList" in season:
        board["record"]["dueList"] = {k: season["dueList"][k] for k in ("w", "l", "p", "nights", "stake", "units", "staked")
                                      if k in season["dueList"]}
        if isinstance(results.get("dueList"), dict):
            results["dueList"]["season"] = season["dueList"]
    if "props" in season:
        board["record"]["props"] = season["props"]
        board["record"]["propLeans"] = season["propLeans"]
        if isinstance(results.get("props"), dict):
            results["props"]["seasonLeans"] = season["propLeans"]
            results["props"].setdefault("season", season["props"])
    # The prop leans' season line on the Props tab and the Results strip
    # reads the graded record (prop_leans.json, 1u a lean, to win 1u
    # on a minus price), not the nightly boards, which list best bets only
    # since 2026-10-09 and so never carried the leans (Cooper, 2026-11-08:
    # "The website isnt showing the prop lean record/profit").
    leans = prop_leans_page(Path(args.lab), args.card_feed, today) if args.card_feed else None
    leans_line = lean_season_line(leans)
    if leans_line is not None:
        board["record"]["propLeans"] = leans_line
        if isinstance(results.get("props"), dict):
            results["props"]["seasonLeans"] = leans_line
    (out / "board.json").write_text(json.dumps(board, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "ratings.json").write_text(json.dumps(ratings_page(Path(args.lab)), indent=1, ensure_ascii=False), encoding="utf-8")
    # The Due List's tracked rows from the lab's ledger, the same source as
    # its season line, when the ledger holds any (due_ledger_tracker_rows).
    ledger_due = due_ledger_tracker_rows(read_due_ledger(processed)[0])
    if ledger_due:
        tracked[:] = [r for r in tracked if r.get("group") != "due"] + ledger_due
    # The daily points parlay, one row a settled night (parlay_tracker_rows).
    tracked[:] = [r for r in tracked if r.get("group") not in ("parlay", "parlay3", "parlay2")] + parlay_tracker_rows(processed)
    tracked_page = tracker(tracked, nights=season["nights"])
    closing = closing_line_record(Path(args.lab) / "data" / "outputs" / "clv_by_market.json")
    if closing:
        tracked_page["closingLine"] = closing
    moved = price_moved_record(tracked)
    if moved:
        tracked_page["priceMoved"] = moved
    (out / "tracker.json").write_text(json.dumps(tracked_page, indent=1, ensure_ascii=False), encoding="utf-8")
    # Every season record's units and what it risked, at the stake in force,
    # in the run log (so a change of stake can be read off a run).
    for key, m in (season.get("money") or {}).items():
        print(f"record {key}: {m['units']:+.2f}u on {m['staked']:.2f}u risked at {m['stake']:g}u a bet")
    for g in [tracked_page["overall"] | {"key": "all", "label": "all results"}] + tracked_page["byGroup"]:
        if g.get("bets"):
            print(f"tracker {g['key']}: {g['w']}-{g['l']}-{g['p']}, {g['units']:+.2f}u on {g['staked']:.2f}u risked")
    if isinstance(season.get("dueList"), dict) and "units" in season["dueList"]:
        d = season["dueList"]
        print(f"record dueList ({d.get('source')}): {float(d['units']):+.2f}u on {float(d.get('staked') or 0):.2f}u risked")
    (out / "record.json").write_text(json.dumps(track_record(today, history, tracked), indent=1, ensure_ascii=False), encoding="utf-8")
    if leans is not None:
        (out / "prop_leans.json").write_text(json.dumps(leans, indent=1, ensure_ascii=False), encoding="utf-8")
    if leans is None:
        pass
    elif leans.get("season"):
        s = leans["season"]
        print(f"prop leans: {s['w']}-{s['l']}-{s['p']} ({s['void']} void, {s['pending']} pending, "
              f"{s['unmatched']} unmatched) over {leans['nights']} nights, {s['units']:+.2f}u at 1u (to win 1u on minus prices; +200 and longer smaller); "
              f"{leans.get('leftOutByTodaysRules', 0)} lean(s) today's card would not list left out.")
    else:
        print(f"::warning::prop leans not built: {leans.get('note')}")
    print(f"board {today}: {len(board['games'])} games ({board['phase']}); results {today - timedelta(days=1)}: {len(results['games'])} settled.")
    print("No odds were fetched, no credit was spent, and no bet was placed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
