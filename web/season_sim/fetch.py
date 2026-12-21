"""Inputs for the season simulation, from public endpoints with no credential.

Everything is written under a cache directory so a run can be replayed, and
so one flaky response does not cost the whole build: a file already on disk
is reused for the current-season endpoints only within ``CURRENT_TTL_HOURS``,
and for closed seasons for good.
"""
from __future__ import annotations

import json
import re
import time
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable

import requests

NHL = "https://api-web.nhle.com/v1"
STATS = "https://api.nhle.com/stats/rest/en"
MONEYPUCK = "https://moneypuck.com/moneypuck/playerData/seasonSummary"
USER_AGENT = "nhl-betting-lab-site/1.0 (+https://github.com/cooperross399/nhl-betting-lab)"

#: The season being simulated and the three that feed its priors, as the
#: NHL API spells them and as MoneyPuck spells them (the calendar year the
#: season started).
SEASON = "20262027"
PRIOR_SEASONS = ("20252026", "20242025", "20232024")
MONEYPUCK_YEAR = {"20262027": 2026, "20252026": 2025, "20242025": 2024, "20232024": 2023}

CURRENT_TTL_HOURS = 6
ATTEMPTS = 3
TIMEOUT = 40


class FetchError(RuntimeError):
    """A required endpoint never answered."""


def _get(url: str, dest: Path, *, required: bool, ttl_hours: float | None) -> bool:
    """Download ``url`` to ``dest`` unless a fresh copy is there. Returns
    whether a file is now on disk."""
    if dest.exists() and dest.stat().st_size > 50:
        if ttl_hours is None:
            return True
        age = (time.time() - dest.stat().st_mtime) / 3600
        if age < ttl_hours:
            return True
    last: Exception | None = None
    for attempt in range(ATTEMPTS):
        try:
            resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
            if resp.status_code == 404 and not required:
                return dest.exists()
            resp.raise_for_status()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(resp.content)
            return True
        except requests.RequestException as exc:  # pragma: no cover - network
            last = exc
            time.sleep(2 * (attempt + 1))
    if required:
        raise FetchError(f"{url}: {last}")
    return dest.exists()


def stats_file_complete(path: Path) -> bool:
    """Whether a stats-API summary on disk holds every row it says it has.

    The stats API sometimes answers 200 with a short or empty ``data`` list
    (its ``total`` still names the full count). A closed season's file is kept
    for good, so a short answer would starve every prior built on it; the
    season sim failed on 2026-11-19/20 with "no role prior could be fitted"
    when a short 2025-26 skater list was read as the season.
    """
    try:
        body = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return False
    if not isinstance(body, dict):
        return False
    data = body.get("data")
    if not isinstance(data, list) or not data:
        return False
    total = body.get("total")
    return not isinstance(total, int) or len(data) >= total


STATS_PAGE_SIZE = 100


def _page_stats(url: str) -> tuple[list[dict], int | None]:  # pragma: no cover - network
    """Read a stats-API summary page by page, in ``playerId`` order.

    From 2026-11-20 the API's ``limit=-1`` answer stopped holding every row
    its ``total`` names for 2025-26 skaters, three times running, so the
    single request cannot be trusted. Pages of 100 in a unique order are what
    the lab's own registry fetch reads (``nhl_api.REGISTRY_PAGE_SIZE``).
    """
    base = url.replace("limit=-1", f"limit={STATS_PAGE_SIZE}")
    base = re.sub(r"sort=[^&]*", "sort=playerId", base)
    rows: list[dict] = []
    total: int | None = None
    start = 0
    while start <= 5000:  # a season has about 1,000 players; a runaway guard
        resp = requests.get(f"{base}&start={start}", headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
        resp.raise_for_status()
        body = resp.json()
        page = body.get("data") if isinstance(body, dict) else None
        if not isinstance(page, list):
            raise FetchError(f"{base}: page from row {start} held no list")
        if isinstance(body.get("total"), int):
            total = max(total or 0, body["total"])
        rows.extend(page)
        if len(page) < STATS_PAGE_SIZE:
            break
        start += STATS_PAGE_SIZE
        time.sleep(0.5)
    return rows, total


def _get_stats(url: str, dest: Path, *, closed: bool, ttl_hours: float | None,
               get=None, pages=None) -> bool:
    """``_get`` for a stats-API summary, refusing a short answer: an
    incomplete file is deleted and asked for again, and after ``ATTEMPTS``
    short answers the summary is read page by page (``_page_stats``) and
    written in the same shape. A closed season that still never answers in
    full fails the build here, naming the file, rather than as a model error
    later; the current season keeps whatever it got."""
    get = get or _get
    pages = pages or _page_stats
    why = f"short answers {ATTEMPTS} times"
    for attempt in range(ATTEMPTS):
        try:
            ok = get(url, dest, required=closed, ttl_hours=ttl_hours)
        except FetchError as exc:
            # From 2026-12-17 the API answers the single `limit=-1` request
            # with 400 Bad Request; the paged read still serves the season.
            why = f"the single request failed ({exc})"
            break
        if not ok or not dest.exists():
            why = "the single request returned nothing"
            break
        if stats_file_complete(dest):
            return True
        if attempt < ATTEMPTS - 1:
            dest.unlink()
            time.sleep(2 * (attempt + 1))
    try:
        rows, total = pages(url)
    except (requests.RequestException, ValueError, FetchError) as exc:
        if closed:
            raise FetchError(f"{url}: {why}, and paging failed: {exc}") from exc
        return dest.exists()
    if rows and (total is None or len(rows) >= total):
        dest.write_text(json.dumps({"data": rows, "total": total if total is not None else len(rows)}))
        return True
    if closed:
        raise FetchError(f"{url}: {why}, and the paged read held fewer rows than its total")
    return dest.exists()


def _stats_url(kind: str, season: str, sort: str) -> str:
    return (
        f"{STATS}/{kind}/summary?isAggregate=false&isGame=false&limit=-1&sort={sort}"
        f"&cayenneExp=seasonId={season}%20and%20gameTypeId=2"
    )


# ----------------------------------------------------------------------
# api-web fallback for the stats API's season summaries (2026-12-21)
# ----------------------------------------------------------------------
# From 2026-12-17 the stats API answers every season-filtered summary with
# 400 "Unsupported request (SEASON)", the single request and the paged read
# alike, closed seasons included. Every Season Sim run since failed on the
# 2025-26 skater summary: the bundle's summaries live outside the cached
# history/ folder, so each run asks for all four seasons afresh. api-web's
# per-club season stats need no account and carry what the sim reads; a
# player who changed clubs is summed back into one row, as the summary has
# him.


def _text(value) -> str:
    if isinstance(value, dict):
        value = value.get("default")
    return str(value or "").strip()


def _num(row: dict, *keys: str) -> float | None:
    """The first of ``keys`` that holds a number (``"mm:ss"`` read as seconds)."""
    for key in keys:
        value = row.get(key)
        if value in (None, ""):
            continue
        if isinstance(value, str) and ":" in value:
            try:
                mins, secs = value.split(":", 1)
                return int(mins) * 60 + float(secs)
            except ValueError:
                continue
        try:
            return float(value)
        except (TypeError, ValueError):
            continue
    return None


def _whole(x: float | None) -> int:
    return int(round(x or 0))


def merge_club_stats(by_team: dict[str, dict]) -> dict[str, list[dict]]:
    """Summary-shaped skater and goalie rows from api-web ``club-stats`` answers.

    ``by_team`` maps club abbreviation -> its ``club-stats/{club}/{season}/2``
    answer. Each row takes the stats API summary's field names (the ones the
    sim and the award code read), and a player listed by two clubs is one row:
    counts summed, ice time and faceoff percentage weighted by games, his clubs
    in ``teamAbbrevs`` in the order given.
    """
    skaters: dict[int, dict] = {}
    goalies: dict[int, dict] = {}
    for ab, body in by_team.items():
        if not isinstance(body, dict):
            continue
        for q in body.get("skaters") or []:
            try:
                pid = int(q["playerId"])
            except (KeyError, TypeError, ValueError):
                continue
            gp = _num(q, "gamesPlayed") or 0.0
            toi = _num(q, "avgTimeOnIcePerGame", "timeOnIcePerGame", "avgToi") or 0.0
            fo = _num(q, "faceoffWinPctg", "faceoffWinPct")
            acc = skaters.setdefault(pid, dict(
                playerId=pid, first=_text(q.get("firstName")), last=_text(q.get("lastName")),
                positionCode=str(q.get("positionCode") or "").strip(), teams=[],
                gamesPlayed=0.0, goals=0.0, assists=0.0, points=0.0, plusMinus=0.0, penaltyMinutes=0.0,
                shots=0.0, ppGoals=0.0, shGoals=0.0, gameWinningGoals=0.0, otGoals=0.0,
                toi_sum=0.0, fo_sum=0.0, fo_gp=0.0, pm_seen=False))
            acc["teams"].append(ab)
            acc["gamesPlayed"] += gp
            for field, keys in (("goals", ("goals",)), ("assists", ("assists",)), ("points", ("points",)),
                                ("penaltyMinutes", ("penaltyMinutes", "pim")), ("shots", ("shots",)),
                                ("ppGoals", ("powerPlayGoals", "ppGoals")), ("shGoals", ("shorthandedGoals", "shGoals")),
                                ("gameWinningGoals", ("gameWinningGoals",)), ("otGoals", ("overtimeGoals", "otGoals"))):
                acc[field] += _num(q, *keys) or 0.0
            if _num(q, "points") is None:
                acc["points"] += (_num(q, "goals") or 0.0) + (_num(q, "assists") or 0.0)
            pm = _num(q, "plusMinus")
            if pm is not None:
                acc["plusMinus"] += pm
                acc["pm_seen"] = True
            acc["toi_sum"] += toi * gp
            if fo is not None and gp > 0:
                acc["fo_sum"] += fo * gp
                acc["fo_gp"] += gp
        for q in body.get("goalies") or []:
            try:
                pid = int(q["playerId"])
            except (KeyError, TypeError, ValueError):
                continue
            acc = goalies.setdefault(pid, dict(
                playerId=pid, first=_text(q.get("firstName")), last=_text(q.get("lastName")), teams=[],
                gamesPlayed=0.0, gamesStarted=0.0, wins=0.0, losses=0.0, otLosses=0.0, shotsAgainst=0.0,
                saves=0.0, goalsAgainst=0.0, shutouts=0.0, timeOnIce=0.0, goals=0.0, assists=0.0, points=0.0,
                penaltyMinutes=0.0))
            acc["teams"].append(ab)
            sa = _num(q, "shotsAgainst") or 0.0
            ga = _num(q, "goalsAgainst") or 0.0
            sv = _num(q, "saves")
            for field, keys in (("gamesPlayed", ("gamesPlayed",)), ("gamesStarted", ("gamesStarted",)),
                                ("wins", ("wins",)), ("losses", ("losses",)), ("otLosses", ("overtimeLosses", "otLosses")),
                                ("shutouts", ("shutouts",)), ("timeOnIce", ("timeOnIce",)), ("goals", ("goals",)),
                                ("assists", ("assists",)), ("points", ("points",)),
                                ("penaltyMinutes", ("penaltyMinutes", "pim"))):
                acc[field] += _num(q, *keys) or 0.0
            acc["shotsAgainst"] += sa
            acc["goalsAgainst"] += ga
            acc["saves"] += sv if sv is not None else max(sa - ga, 0.0)

    out_s = []
    for pid in sorted(skaters):
        a = skaters[pid]
        gp = a["gamesPlayed"]
        row = dict(
            playerId=pid, skaterFullName=f"{a['first']} {a['last']}".strip(), lastName=a["last"],
            positionCode=a["positionCode"], teamAbbrevs=",".join(a["teams"]), gamesPlayed=_whole(gp),
            goals=_whole(a["goals"]), assists=_whole(a["assists"]), points=_whole(a["points"]),
            plusMinus=_whole(a["plusMinus"]) if a["pm_seen"] else None,
            penaltyMinutes=_whole(a["penaltyMinutes"]), shots=_whole(a["shots"]),
            ppGoals=_whole(a["ppGoals"]), shGoals=_whole(a["shGoals"]),
            gameWinningGoals=_whole(a["gameWinningGoals"]), otGoals=_whole(a["otGoals"]),
            timeOnIcePerGame=(a["toi_sum"] / gp) if gp > 0 else 0.0,
            faceoffWinPct=(a["fo_sum"] / a["fo_gp"]) if a["fo_gp"] > 0 else None,
            pointsPerGame=(a["points"] / gp) if gp > 0 else 0.0,
            shootingPct=(a["goals"] / a["shots"]) if a["shots"] > 0 else None,
        )
        out_s.append(row)
    out_g = []
    for pid in sorted(goalies):
        a = goalies[pid]
        out_g.append(dict(
            playerId=pid, goalieFullName=f"{a['first']} {a['last']}".strip(), lastName=a["last"],
            teamAbbrevs=",".join(a["teams"]),
            **{k: _whole(a[k]) for k in ("gamesPlayed", "gamesStarted", "wins", "losses", "otLosses", "shotsAgainst",
                                         "saves", "goalsAgainst", "shutouts", "goals", "assists", "points",
                                         "penaltyMinutes")},
            timeOnIce=a["timeOnIce"],
            savePct=(a["saves"] / a["shotsAgainst"]) if a["shotsAgainst"] > 0 else None,
            goalsAgainstAverage=(a["goalsAgainst"] * 3600 / a["timeOnIce"]) if a["timeOnIce"] > 0 else None,
        ))
    return {"skaters": out_s, "goalies": out_g}


CLUB_STATS_POLITE_SECONDS = 0.2


def club_stats_summaries(cache: Path, season: str, teams: list[str], *, closed: bool,
                         ttl_hours: float | None, get=None) -> dict[str, list[dict]]:
    """Skater and goalie summaries for ``season`` from api-web, one request a club.

    A closed season that any club does not answer fails here, naming the
    clubs, as a short stats-API answer does; the current season keeps the
    clubs it got and warns about the rest."""
    get = get or _get
    by_team: dict[str, dict] = {}
    missing: list[str] = []
    for i, ab in enumerate(teams):
        path = Path(cache) / "club_stats" / season / f"{ab}.json"
        try:
            ok = get(f"{NHL}/club-stats/{ab}/{season}/2", path, required=False, ttl_hours=ttl_hours)
            body = json.loads(path.read_text()) if ok and path.exists() else None
        except (FetchError, OSError, ValueError):
            body = None
        if isinstance(body, dict) and (body.get("skaters") or body.get("goalies")):
            by_team[ab] = body
        else:
            missing.append(ab)
        if get is _get and i + 1 < len(teams):  # pragma: no cover - network pacing
            time.sleep(CLUB_STATS_POLITE_SECONDS)
    if missing:
        msg = f"api-web club-stats for {season} did not answer for {len(missing)} of {len(teams)} clubs: {', '.join(missing)}"
        if closed or not by_team:
            raise FetchError(msg)
        print(f"::warning::{msg}; the season so far is read without them")
    if by_team and not getattr(club_stats_summaries, "_shown", False):
        sample = next(iter(by_team.values()))
        for kind in ("skaters", "goalies"):
            rows = sample.get(kind) or []
            if rows:
                print(f"api-web club-stats {kind} fields: {sorted(rows[0])}")
        club_stats_summaries._shown = True
    return merge_club_stats(by_team)


def season_teams(cache: Path, season: str, seasons_meta: dict) -> list[str]:
    """The clubs that played a closed ``season``: those in its final
    standings (ARI before UTA)."""
    end = (seasons_meta.get(season) or {}).get("standingsEnd")
    if not end:
        raise FetchError(f"standings-season does not state when {season} ended")
    path = Path(cache) / f"standings_final_{season}.json"
    _get(f"{NHL}/standings/{end}", path, required=True, ttl_hours=None)
    table = json.loads(path.read_text()).get("standings", [])
    teams = sorted(t["teamAbbrev"]["default"] for t in table)
    if len(teams) < 30:
        raise FetchError(f"final standings for {season} list {len(teams)} teams")
    return teams


def _history_copy(cache: Path, kind: str, season: str, dest: Path) -> bool:
    """A closed season's summary, copied from the award history the workflow
    caches for good (``fetch_history`` asks the same URL), when it is whole."""
    src = Path(cache) / "history" / f"{kind}_{season}.json"
    if not stats_file_complete(src):
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(src.read_bytes())
    return True


def season_summaries(cache: Path, season: str, *, closed: bool, ttl_hours: float | None,
                     teams: Callable[[], list[str]], refused: dict, get_stats=None, club_stats=None) -> dict[str, list[dict]]:
    """Skater and goalie summaries for one season, stats API first.

    When the stats API refuses (``FetchError``, or nothing usable for the
    season being played), the summary comes from the award history's cached
    copy for a closed season, else from api-web's per-club stats, with a
    ``::warning::`` naming the fallback. ``refused`` is shared across a run:
    once the stats API has refused, later seasons skip straight to the
    fallback rather than spend the retries again. ``teams()`` lists the
    season's clubs; it is asked only when api-web is needed."""
    get_stats = get_stats or _get_stats
    club_stats = club_stats or club_stats_summaries
    cache = Path(cache)
    out: dict[str, list[dict]] = {}
    fallback: list[str] = []
    for kind, stat_kind, sort in (("skaters", "skater", "points"), ("goalies", "goalie", "wins")):
        path = cache / f"{kind}_{season}.json"
        if not refused.get("why"):
            try:
                ok = get_stats(_stats_url(stat_kind, season, sort), path, closed=closed, ttl_hours=ttl_hours)
            except FetchError as exc:
                ok = False
                refused["why"] = str(exc)
            if ok and stats_file_complete(path):
                out[kind] = json.loads(path.read_text()).get("data", [])
                continue
            if not ok:
                # Nothing at all (the single request and the pages refused):
                # the API is refusing seasons, so later ones skip it.
                refused.setdefault("why", f"the stats API returned no {kind} summary for {season}")
        if closed and _history_copy(cache, kind, season, path):
            print(f"::warning::The NHL stats API refused the {season} {kind} summary; "
                  f"read from the cached award history instead")
            out[kind] = json.loads(path.read_text()).get("data", [])
            continue
        fallback.append(kind)
    if fallback:
        why = str(refused.get("why") or f"a short {season} summary")
        print(f"::warning::The NHL stats API refused the {season} season summary ({why[:300]}); "
              f"{' and '.join(fallback)} read from api-web club-stats/{{club}}/{season}/2 instead")
        merged = club_stats(cache, season, teams(), closed=closed, ttl_hours=ttl_hours)
        for kind in fallback:
            rows = merged.get(kind) or []
            if closed and not rows:
                raise FetchError(f"api-web club-stats for {season} listed no {kind}")
            (cache / f"{kind}_{season}.json").write_text(
                json.dumps({"data": rows, "total": len(rows), "source": "api-web club-stats"}))
            out[kind] = rows
    return out


def fetch_bundle(cache: Path, *, season: str = SEASON, today: date | None = None,
                 availability: bool = True) -> dict:
    """Fetch every input and return the parsed bundle.

    ``today`` dates the standings request (the league date whose standings are
    wanted); it defaults to the current UTC date. ``availability`` also reads
    who is out right now (``fetch_availability``); it never fails the build.
    """
    today = today or datetime.now(timezone.utc).date()
    cache = Path(cache)
    ttl = CURRENT_TTL_HOURS
    # Standings as of today: the team list, division alignment and the
    # season-to-date record. The previous season's final standings are the
    # top-down prior.
    _get(f"{NHL}/standings/{today.isoformat()}", cache / "standings_now.json", required=True, ttl_hours=ttl)
    # The previous season's final standings are read at its last standings
    # day, which the API states; a date inside the playoffs answers with an
    # empty table rather than an error.
    _get(f"{NHL}/standings-season", cache / "standings_season.json", required=True, ttl_hours=ttl)
    seasons_meta = {str(s["id"]): s for s in json.loads((cache / "standings_season.json").read_text())["seasons"]}
    prior_end = seasons_meta.get(PRIOR_SEASONS[0], {}).get("standingsEnd")
    if not prior_end:
        raise FetchError(f"standings-season does not state when {PRIOR_SEASONS[0]} ended")
    _get(f"{NHL}/standings/{prior_end}", cache / "standings_prior.json", required=True, ttl_hours=None)
    now = json.loads((cache / "standings_now.json").read_text())
    prior = json.loads((cache / "standings_prior.json").read_text())
    if len(prior.get("standings", [])) != 32:
        raise FetchError(f"final standings for {PRIOR_SEASONS[0]} list {len(prior.get('standings', []))} teams")
    teams = sorted(t["teamAbbrev"]["default"] for t in now["standings"])
    if len(teams) != 32:
        raise FetchError(f"standings list {len(teams)} teams, not 32")

    rosters, schedules = {}, {}
    for ab in teams:
        _get(f"{NHL}/roster/{ab}/{season}", cache / "roster" / f"{ab}.json", required=True, ttl_hours=ttl)
        _get(f"{NHL}/club-schedule-season/{ab}/{season}", cache / "sched" / f"{ab}.json", required=True, ttl_hours=ttl)
        rosters[ab] = json.loads((cache / "roster" / f"{ab}.json").read_text())
        schedules[ab] = json.loads((cache / "sched" / f"{ab}.json").read_text())

    skaters, goalies = {}, {}
    refused: dict = {}
    for s in (season, *PRIOR_SEASONS):
        closed = s != season
        got = season_summaries(
            cache, s, closed=closed, ttl_hours=None if closed else ttl, refused=refused,
            teams=lambda s=s: season_teams(cache, s, seasons_meta) if s != season else list(teams))
        skaters[s] = got.get("skaters", [])
        goalies[s] = got.get("goalies", [])

    moneypuck = {}
    for s in (season, *PRIOR_SEASONS):
        year = MONEYPUCK_YEAR[s]
        closed = s != season
        got = {}
        for kind in ("teams", "skaters", "goalies"):
            path = cache / f"mp_{kind}_{year}.csv"
            ok = _get(f"{MONEYPUCK}/{year}/regular/{kind}.csv", path, required=closed, ttl_hours=None if closed else ttl)
            got[kind] = path if ok and path.exists() else None
        moneypuck[s] = got

    return dict(
        today=today, season=season, teams=teams, standings_now=now,
        standings_prior=prior,
        rosters=rosters, schedules=schedules, skaters=skaters, goalies=goalies, moneypuck=moneypuck,
        availability=fetch_availability(cache, teams) if availability else None,
    )


#: Daily Faceoff's pages: each club's line combinations (its injured-reserve
#: group names who is out) and tonight's starting goalies. The lab already
#: reads both (``nhl_betting_lab.data.line_combinations`` and
#: ``.starting_goalies``); the sim reads them for availability only.
DF_TEAM_PAGE = "https://www.dailyfaceoff.com/teams/{slug}/line-combinations"
DF_STARTERS_PAGE = "https://www.dailyfaceoff.com/starting-goalies"
DF_SEED_SLUG = "toronto-maple-leafs"
DF_POLITE_SECONDS = 1.0


def _get_text(url: str) -> str:  # pragma: no cover - network
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.text


def _current_roster(cache: Path, ab: str) -> list[int] | None:  # pragma: no cover - network
    path = cache / "roster_current" / f"{ab}.json"
    ok = _get(f"{NHL}/roster/{ab}/current", path, required=False, ttl_hours=1)
    data = json.loads(path.read_text()) if ok and path.exists() else None
    if not isinstance(data, dict):
        return None
    return [int(p["id"]) for grp in ("forwards", "defensemen", "goalies")
            for p in data.get(grp) or [] if isinstance(p, dict) and "id" in p]


def fetch_availability(cache: Path, teams: list[str], *, get_text=_get_text, current_roster=_current_roster,
                       polite_seconds: float = DF_POLITE_SECONDS) -> dict:
    """Who is out right now, from free sources with no account. Soft: a source
    that does not answer is left out and named in ``said``.

    * ``current``: each club's CURRENT roster ids from the NHL API
      (``roster/{ab}/current``), or None when it did not answer. The bundle's
      season roster keeps a goalie who has since gone to injured reserve, the
      minors or another club; the current one is today's.
    * ``df_players``: Daily Faceoff's line-combination rows, one per player per
      group, with its injured-reserve group and injury status.
    * ``df_starters``: Daily Faceoff's starting-goalie listings for tonight.
    """
    cache = Path(cache)
    said: list[str] = []
    current: dict[str, list[int] | None] = {}
    for ab in teams:
        try:
            current[ab] = current_roster(cache, ab)
        except Exception as exc:  # noqa: BLE001 - one club's roster
            said.append(f"current roster {ab} not read ({type(exc).__name__})")
            current[ab] = None
    missing = [ab for ab, ids in current.items() if ids is None]
    if missing:
        said.append(f"NHL current roster not read for {', '.join(missing)}")
    try:
        from nhl_betting_lab.data.line_combinations import rows_from_page, team_slugs
        from nhl_betting_lab.data.starting_goalies import parse_page
    except ImportError as exc:  # pragma: no cover - PYTHONPATH without src
        said.append(f"Daily Faceoff parsers not importable ({exc})")
        return dict(current=current, df_players=None, df_starters=None, said=said)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    df_players: list[dict] | None = None
    df_starters: list[dict] | None = None
    try:
        seed = get_text(DF_TEAM_PAGE.format(slug=DF_SEED_SLUG))
        slugs = team_slugs(seed)
        df_players, lost = [], []
        for slug in slugs:
            try:
                if slug == DF_SEED_SLUG:
                    html = seed
                else:
                    if polite_seconds > 0:
                        time.sleep(polite_seconds)
                    html = get_text(DF_TEAM_PAGE.format(slug=slug))
                df_players.extend(rows_from_page(html, retrieved_at=stamp))
            except Exception as exc:  # noqa: BLE001 - one club's page
                lost.append(f"{slug} ({type(exc).__name__})")
        if lost:
            said.append(f"Daily Faceoff line combinations not read for {len(lost)} club(s): {', '.join(lost)}")
    except Exception as exc:  # noqa: BLE001 - the site, on a bad day
        said.append(f"Daily Faceoff line combinations not read ({type(exc).__name__}: {exc})")
        df_players = None
    try:
        df_starters = parse_page(get_text(DF_STARTERS_PAGE), retrieved_at=stamp)
    except Exception as exc:  # noqa: BLE001 - the site, on a bad day
        said.append(f"Daily Faceoff starting goalies not read ({type(exc).__name__}: {exc})")
    return dict(current=current, df_players=df_players, df_starters=df_starters, said=said)


#: The first season the award fits rebuild; earlier seasons' games are read
#: only to tell who was still a rookie.
HISTORY_FIRST = "20082009"
ROOKIE_LOOKBACK_FIRST = "20052006"


def _seasons(first: str, last: str) -> list[str]:
    return [f"{y}{y + 1}" for y in range(int(first[:4]), int(last[:4]) + 1)]


def _read_mp_goalies(path: Path | None) -> dict[int, dict]:
    import csv
    if not path or not Path(path).exists():
        return {}
    out = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r.get("situation") != "all":
                continue
            try:
                out[int(r["playerId"])] = dict(xGoals=float(r["xGoals"]), goals=float(r["goals"]), icetime=float(r["icetime"]))
            except (KeyError, ValueError):
                continue
    return out


def fetch_history(cache: Path, seasons: list[str], *, moneypuck_seasons: set[str] | None = None) -> dict[str, dict]:
    """Closed seasons for the award fits: {season: {...}}.

    Each season carries the NHL skater and goalie summaries, birth dates,
    every earlier season's games for each skater (for Calder eligibility),
    which clubs made the playoffs, the season's length, and (for the seasons
    in ``moneypuck_seasons``) MoneyPuck's skater, team and goalie tables.
    Closed seasons never change, so everything is cached for good; nothing
    here is required, and a season whose stats do not arrive is left out.
    """
    cache = Path(cache) / "history"
    moneypuck_seasons = set(moneypuck_seasons or ())
    meta_path = Path(cache).parent / "standings_season.json"
    _get(f"{NHL}/standings-season", meta_path, required=False, ttl_hours=CURRENT_TTL_HOURS)
    try:
        meta = {str(s["id"]): s for s in json.loads(meta_path.read_text())["seasons"]}
    except (OSError, ValueError, KeyError):
        meta = {}
    gp_by: dict[str, dict[int, int]] = {}
    summaries: dict[str, list[dict]] = {}
    for s in _seasons(ROOKIE_LOOKBACK_FIRST, max(seasons)):
        path = cache / f"skaters_{s}.json"
        if _get(_stats_url("skater", s, "points"), path, required=False, ttl_hours=None):
            try:
                summaries[s] = json.loads(path.read_text()).get("data", [])
            except ValueError:
                continue
            gp_by[s] = {int(q["playerId"]): int(q.get("gamesPlayed") or 0) for q in summaries[s]}
    out: dict[str, dict] = {}
    for s in seasons:
        if s not in summaries:
            continue
        goalies_path = cache / f"goalies_{s}.json"
        goalies = []
        if _get(_stats_url("goalie", s, "wins"), goalies_path, required=False, ttl_hours=None):
            try:
                goalies = json.loads(goalies_path.read_text()).get("data", [])
            except ValueError:
                goalies = []
        bios_path = cache / f"bios_{s}.json"
        born: dict[int, str] = {}
        bios_url = (f"{STATS}/skater/bios?isAggregate=false&isGame=false&limit=-1&sort=playerId"
                    f"&cayenneExp=seasonId={s}%20and%20gameTypeId=2")
        if _get(bios_url, bios_path, required=False, ttl_hours=None):
            try:
                born = {int(q["playerId"]): q["birthDate"] for q in json.loads(bios_path.read_text()).get("data", [])
                        if q.get("birthDate")}
            except (ValueError, KeyError, TypeError):
                born = {}
        berths, games, team_pct = {}, 82.0, {}
        end = (meta.get(s) or {}).get("standingsEnd")
        if end:
            st_path = cache / f"standings_{s}.json"
            if _get(f"{NHL}/standings/{end}", st_path, required=False, ttl_hours=None):
                try:
                    table = json.loads(st_path.read_text()).get("standings", [])
                except ValueError:
                    table = []
                flagged = {t["teamAbbrev"]["default"]: (t.get("clinchIndicator") or "") for t in table}
                team_pct = {t["teamAbbrev"]["default"]: float(t.get("pointPctg") or 0) for t in table}
                if any(v and v != "e" for v in flagged.values()):
                    berths = {k: bool(v) and v != "e" for k, v in flagged.items()}
                elif table:
                    ranked = sorted(table, key=lambda t: -float(t.get("pointPctg") or 0))
                    berths = {t["teamAbbrev"]["default"]: i < 16 for i, t in enumerate(ranked)}
                gps = sorted(float(t.get("gamesPlayed") or 0) for t in table)
                if gps:
                    games = gps[len(gps) // 2] or 82.0
        prior = [p for p in summaries if p < s]
        prior_gp: dict[int, list[int]] = {}
        for p in prior:
            for pid, gp in gp_by.get(p, {}).items():
                prior_gp.setdefault(pid, []).append(gp)
        mp = goalie_mp = None
        if s in moneypuck_seasons:
            year = int(s[:4])
            got = {}
            for kind in ("teams", "skaters", "goalies"):
                path = cache / f"mp_{kind}_{year}.csv"
                ok = _get(f"{MONEYPUCK}/{year}/regular/{kind}.csv", path, required=False, ttl_hours=None)
                got[kind] = path if ok and path.exists() else None
            if got["skaters"] and got["teams"]:
                mp = dict(skaters=got["skaters"], teams=got["teams"])
            goalie_mp = _read_mp_goalies(got["goalies"]) or None
        out[s] = dict(season=s, skaters=summaries[s], goalies=goalies, born=born, prior_gp=prior_gp,
                      berths=berths, games=games, team_pct=team_pct, moneypuck=mp, goalie_mp=goalie_mp)
    return out


#: The NHL stats reports a season-to-date Selke field is rebuilt from.
TO_DATE_REPORTS = ("summary", "faceoffwins", "timeonice", "realtime")


def _standings_games(path: Path) -> float | None:
    try:
        table = json.loads(path.read_text()).get("standings", [])
    except (OSError, ValueError):
        return None
    gps = [float(t.get("gamesPlayed") or 0) for t in table]
    return sum(gps) / len(gps) if gps else None


def date_at_games(cache: Path, season: str, target: float, meta: dict) -> str | None:
    """The first date of ``season`` by which its clubs had played ``target`` games on average.

    Searched by halving between the season's first and last standings days,
    each day's standings cached for good (a closed season never changes)."""
    from datetime import timedelta

    m = meta.get(season) or {}
    try:
        lo, hi = date.fromisoformat(m["standingsStart"]), date.fromisoformat(m["standingsEnd"])
    except (KeyError, TypeError, ValueError):
        return None

    def games_on(d: date) -> float | None:
        path = Path(cache) / "history" / "to_date" / f"standings_{d.isoformat()}.json"
        _get(f"{NHL}/standings/{d.isoformat()}", path, required=False, ttl_hours=None)
        return _standings_games(path)

    end_games = games_on(hi)
    if end_games is None or end_games < target:
        return None
    while (hi - lo).days > 1:
        mid = lo + timedelta(days=(hi - lo).days // 2)
        g = games_on(mid)
        if g is None:
            return None
        if g >= target:
            hi = mid
        else:
            lo = mid
    return hi.isoformat()


def fetch_to_date(cache: Path, seasons: list[str], target_games: float) -> dict[str, dict]:
    """Closed seasons' skater stats as they stood ``target_games`` games in.

    {season: {"date": "YYYY-MM-DD", "games": clubs' mean games then,
    "skaters": {playerId: merged row of :data:`TO_DATE_REPORTS`}}}. Nothing
    here is required: a season whose date or reports do not arrive is left
    out."""
    cache = Path(cache)
    meta_path = cache / "standings_season.json"
    _get(f"{NHL}/standings-season", meta_path, required=False, ttl_hours=CURRENT_TTL_HOURS)
    try:
        meta = {str(s["id"]): s for s in json.loads(meta_path.read_text())["seasons"]}
    except (OSError, ValueError, KeyError):
        return {}
    out: dict[str, dict] = {}
    shown = False
    for s in seasons:
        d = date_at_games(cache, s, target_games, meta)
        if not d:
            continue
        rows: dict[int, dict] = {}
        for kind in TO_DATE_REPORTS:
            path = cache / "history" / "to_date" / f"{kind}_{s}_{d}.json"
            url = (f"{STATS}/skater/{kind}?isAggregate=false&isGame=false&limit=-1&sort=playerId"
                   f"&cayenneExp=seasonId={s}%20and%20gameTypeId=2%20and%20gameDate%3C%3D%22{d}%22")
            # The one-request answer can be short; read it in full or page it.
            try:
                if not _get_stats(url, path, closed=False, ttl_hours=None):
                    continue
            except FetchError:
                continue
            if not stats_file_complete(path):
                continue
            try:
                data = json.loads(path.read_text()).get("data", [])
            except ValueError:
                continue
            if data and not shown:
                print(f"to-date {kind} {s}: fields {sorted(data[0])}")
            for q in data:
                try:
                    rows.setdefault(int(q["playerId"]), {}).update(q)
                except (KeyError, TypeError, ValueError):
                    continue
        shown = True
        games = _standings_games(cache / "history" / "to_date" / f"standings_{d}.json")
        if rows:
            out[s] = dict(date=d, games=games or target_games, skaters=rows)
    return out
