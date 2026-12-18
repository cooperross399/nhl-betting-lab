"""A cached client for the official NHL API at `api-web.nhle.com`.

Public, keyless, no quota. Everything the models are fitted on comes from
here, and every response is written to `data/raw/nhl/` before it is parsed.

**Caching is a correctness rule, not an optimisation.** A completed game's
boxscore never changes, so it is fetched once and never again. Refetching
would make the dataset silently depend on when it was built, which is exactly
the kind of dependency that turns an unreproducible number into an argument.

The rule has one exception and it is explicit: a schedule day, or a boxscore
for a game that is not final, is *incomplete evidence*. A schedule is cached
but always refetched when asked to refresh; a boxscore that is not final is
returned and never cached at all, so a later run fetches it again. A cache
that cannot tell "finished" from "in progress" would freeze a game at the
second period forever. The player registry of a season that has not
closed is incomplete evidence in the same way (`registry_is_settled`), and
a club schedule that lists no regular-season game yet is not cached at all
(`schedule_lists_the_season`).

Nothing here needs a credential, so nothing here can leak one.
"""

from __future__ import annotations

import json
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

from nhl_betting_lab.config import (
    RAW_DIR,
    REGULAR_SEASON_GAME_TYPE,
    SEASON_ROLLOVER_MONTH,
)


API_BASE_URL = "https://api-web.nhle.com"
STATS_BASE_URL = "https://api.nhle.com/stats/rest/en"

#: Game states the API uses for a game whose result is settled. `OFF` is the
#: usual terminal state; `FINAL` appears briefly between the final horn and
#: the official close.
FINAL_GAME_STATES = frozenset({"OFF", "FINAL"})

#: HTTP statuses worth retrying. 429 is the NHL API asking for a slower pace,
#: and a cold cache makes about four thousand requests — enough to earn one.
#: The first workflow run to fetch from scratch was rate-limited into
#: near-total failure and the reports downstream simply had less data, with
#: nothing saying so.
RETRYABLE_STATUSES = frozenset({429, 500, 502, 503, 504})

#: Attempts per request, including the first. Backoff doubles each time.
MAX_ATTEMPTS = 4

#: Seconds before the first retry. Deliberately generous: being asked to slow
#: down and then retrying immediately is how a client earns a longer ban.
INITIAL_BACKOFF_SECONDS = 2.0

#: Team abbreviation shape. Used to refuse a path segment that could escape
#: the cache directory or the API's own routing.
TEAM_PATTERN = re.compile(r"^[A-Z]{3}$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

Requester = Callable[..., Any]


class NhlApiError(RuntimeError):
    """The NHL API could not answer, or answered with something unusable."""


def _default_requester(url: str, **kwargs: Any) -> Any:
    return requests.get(url, **kwargs)


#: Consecutive requests that must fail, each after all its retries, before
#: the circuit breaker stops asking. Five: one bad request or a short blip
#: never trips it, and on an API that hangs five requests cost about eleven
#: minutes (4 x 30 s timeouts + 14 s backoff each), inside the 18 minutes
#: Gameday Refresh gives the fetch.
CIRCUIT_BREAKER_THRESHOLD = 5


class CircuitOpenError(NhlApiError):
    """Not asked: the circuit breaker is open after an outage this run."""


class CircuitBreaker:
    """Stops live requests after `threshold` consecutive outage failures.

    An outage failure is a request that could not be reached or answered with
    a retryable status (429 or 5xx) on every attempt. Any answer from the API,
    a 404 included, proves it is up and resets the count. Once open it stays
    open for the run: every later request raises `CircuitOpenError` without
    touching the network, and `skipped` counts them.
    """

    def __init__(self, threshold: int = CIRCUIT_BREAKER_THRESHOLD) -> None:
        if threshold < 1:
            raise ValueError("A circuit breaker needs a threshold of 1 or more.")
        self.threshold = threshold
        self.consecutive_failures = 0
        self.skipped = 0
        self.open = False

    def check(self) -> None:
        if self.open:
            self.skipped += 1
            raise CircuitOpenError(
                "Not asked: the NHL API failed "
                f"{self.threshold} requests in a row this run."
            )

    def record_success(self) -> None:
        self.consecutive_failures = 0

    def record_failure(self) -> None:
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.threshold:
            self.open = True


#: Installed by `fetch_nhl_data.py` for its run; None everywhere else, so no
#: other caller's behaviour changes.
_circuit_breaker: CircuitBreaker | None = None


def install_circuit_breaker(breaker: CircuitBreaker | None) -> None:
    """Make every `_get_json` call consult `breaker` (None removes it)."""
    global _circuit_breaker
    _circuit_breaker = breaker


@dataclass(frozen=True)
class CacheEntry:
    """One cached response and how it got there."""

    path: Path
    payload: Any
    from_cache: bool
    #: True when the payload is settled evidence that will never change.
    complete: bool


def _cache_root(raw_dir: Path | None = None) -> Path:
    return (Path(raw_dir) if raw_dir else Path(RAW_DIR)) / "nhl"


def _read_cache(path: Path) -> Any | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        # A truncated cache file is worse than no cache file: it makes the
        # dataset silently short. Treat it as a miss and refetch.
        return None


def _write_cache(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".partial")
    temporary.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    # Atomic: a run interrupted mid-write must not leave half a boxscore that
    # a later run trusts.
    temporary.replace(path)


def _get_json(
    url: str,
    *,
    requester: Requester,
    params: dict[str, str] | None = None,
    timeout_seconds: float = 30.0,
    sleeper: Callable[[float], None] | None = None,
) -> Any:
    """Fetch and parse, retrying the statuses that mean "try again".

    A cold cache makes about four thousand requests, which is enough to earn a
    429. Without a retry the fetch simply returns less data and every report
    downstream is quietly thinner, with nothing saying so — which is the same
    silent-shortfall failure this repository keeps finding.
    """
    # Resolved at call time rather than bound as a default, so a test that
    # patches `time.sleep` is actually obeyed. A default argument captures the
    # function at import and silently ignores the patch, which is how a suite
    # ends up spending half a minute asleep.
    wait = sleeper if sleeper is not None else time.sleep
    breaker = _circuit_breaker
    if breaker is not None:
        breaker.check()
    delay = INITIAL_BACKOFF_SECONDS
    last: str = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requester(url, params=params or {}, timeout=timeout_seconds)
        except (requests.RequestException, OSError, TimeoutError) as exc:
            last = f"The NHL API could not be reached ({type(exc).__name__})."
            if attempt == MAX_ATTEMPTS:
                if breaker is not None:
                    breaker.record_failure()
                raise NhlApiError(last) from exc
            wait(delay)
            delay *= 2
            continue
        status = int(getattr(response, "status_code", 0) or 0)
        if breaker is not None:
            if status in RETRYABLE_STATUSES:
                if attempt == MAX_ATTEMPTS:
                    breaker.record_failure()
            else:
                # Any other answer, 404 included, means the API is up.
                breaker.record_success()
        if status == 200:
            try:
                return response.json()
            except (AttributeError, TypeError, ValueError) as exc:
                raise NhlApiError("The NHL API returned unreadable JSON.") from exc
        last = f"The NHL API returned HTTP {status or 'unknown'}."
        if status not in RETRYABLE_STATUSES or attempt == MAX_ATTEMPTS:
            raise NhlApiError(last)
        wait(delay)
        delay *= 2
    raise NhlApiError(last or "The NHL API could not be reached.")


def game_is_final(payload: Any) -> bool:
    """Whether a boxscore payload describes a settled result."""
    if not isinstance(payload, dict):
        return False
    return str(payload.get("gameState", "")).strip().upper() in FINAL_GAME_STATES


def fetch_boxscore(
    game_id: int,
    *,
    requester: Requester | None = None,
    raw_dir: Path | None = None,
    refresh: bool = False,
) -> CacheEntry:
    """One game's boxscore, from cache when the result is already settled."""
    identifier = int(game_id)
    if identifier <= 0:
        raise NhlApiError(f"{game_id!r} is not a usable NHL game id.")
    path = _cache_root(raw_dir) / "boxscore" / f"{identifier}.json"

    if not refresh:
        cached = _read_cache(path)
        if cached is not None and game_is_final(cached):
            return CacheEntry(
                path=path, payload=cached, from_cache=True, complete=True
            )

    payload = _get_json(
        f"{API_BASE_URL}/v1/gamecenter/{identifier}/boxscore", requester=requester or _default_requester
    )
    complete = game_is_final(payload)
    if complete:
        _write_cache(path, payload)
    else:
        # Only a final boxscore is cached. A non-final one was written here
        # too, and nothing ever read it back: the cache check above refetches
        # it, and `build_datasets` skips it. What it did do was sit in
        # `data/raw/nhl/boxscore` looking like a game, so the fetch filled
        # the directory with a file per scheduled game and Gameday Refresh's
        # thin-history count read those as history. One an older run left is
        # removed; a final one on disk is never replaced by a non-final
        # answer (a `refresh=True` mid-game must not unsettle a result).
        if not game_is_final(_read_cache(path)):
            path.unlink(missing_ok=True)
    return CacheEntry(path=path, payload=payload, from_cache=False, complete=complete)


def fetch_schedule_day(
    day: date | str,
    *,
    requester: Requester | None = None,
    raw_dir: Path | None = None,
    refresh: bool = False,
) -> CacheEntry:
    """The schedule week anchored on `day`.

    The endpoint answers with a whole `gameWeek`, not a single day. That is the
    provider's shape and it is kept: trimming it here would throw away six days
    of free evidence and make a season build seven times as many requests.
    """
    text = day.isoformat() if isinstance(day, date) else str(day).strip()
    if not DATE_PATTERN.fullmatch(text):
        raise NhlApiError(f"{day!r} is not an ISO date (YYYY-MM-DD).")
    path = _cache_root(raw_dir) / "schedule" / f"{text}.json"

    if not refresh:
        cached = _read_cache(path)
        if cached is not None:
            # A schedule is never "settled": times move and games are added.
            # It is cached so a rebuild is cheap, never so a refresh is
            # skipped when one was asked for.
            return CacheEntry(
                path=path, payload=cached, from_cache=True, complete=False
            )

    payload = _get_json(
        f"{API_BASE_URL}/v1/schedule/{text}", requester=requester or _default_requester
    )
    _write_cache(path, payload)
    return CacheEntry(path=path, payload=payload, from_cache=False, complete=False)


def schedule_lists_the_season(payload: Any) -> bool:
    """Whether a club-schedule payload lists at least one regular-season game.

    The API answers a season it has not published yet with an object whose
    `games` list is empty (or, in late summer, holds exhibitions only). That
    is a true answer about today and a false one about the season, so it is
    never cached and a cached one is never served.
    """
    games = payload.get("games") if isinstance(payload, dict) else None
    for game in games if isinstance(games, list) else []:
        if not isinstance(game, dict):
            continue
        try:
            if int(game.get("gameType", 0) or 0) == REGULAR_SEASON_GAME_TYPE:
                return True
        except (TypeError, ValueError):
            continue
    return False


#: How long a cached club schedule of a season still being played is served
#: before it is asked again. Six hours, so a game postponed on the day
#: (`gameScheduleState` PPD, which `season._is_scheduled` reads) reaches the
#: cache by the next Gameday Refresh slot at most one slot late: the 13:30
#: UTC card refetches what the previous evening wrote, the 20:30 re-price
#: refetches the morning's, and the 15:00 backup and 22:30 pre-game update
#: are served the copy from an hour or two before.
CLUB_SCHEDULE_MAX_AGE = timedelta(hours=6)

#: The key a cached club schedule carries its fetch instant under. Added to
#: the file, never to the payload returned: callers see the API's answer.
SCHEDULE_STAMP = "fetched_at"


def _schedule_fetched_at(cached: Any) -> datetime | None:
    """When a cached club schedule was fetched, or None when it cannot say."""
    if not isinstance(cached, dict):
        return None
    stamp = str(cached.get(SCHEDULE_STAMP) or "").strip()
    if not stamp:
        return None
    try:
        moment = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)


def stamped_club_schedule(payload: Any, *, now: datetime | None = None) -> Any:
    """`payload` as the cache writes it: a JSON object gains its fetch
    instant under `SCHEDULE_STAMP`; anything else is returned unchanged."""
    if not isinstance(payload, dict):
        return payload
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    stamped = {k: v for k, v in payload.items() if k != SCHEDULE_STAMP}
    stamped[SCHEDULE_STAMP] = moment.astimezone(timezone.utc).isoformat()
    return stamped


def club_schedule_is_fresh(
    cached: Any, season_id: int, *, now: datetime | None = None
) -> bool:
    """Whether a cached club schedule may be served instead of asked again.

    * A season that had closed when the file was fetched (fetched on or
      after `registry_closes_on`, 1 August of its second year) cannot change
      any more, and is served for good.
    * A season still being played when it was fetched is served only while
      the file is younger than `CLUB_SCHEDULE_MAX_AGE`: postponements and
      reschedules move `gameScheduleState` and start times mid-season, and
      the card's preseason screen and slate read both.
    * A file with no readable fetch instant (every file written before
      2026-11-10, and any copy restored from an older artifact) cannot show
      either, and is asked again once, which stamps it.
    """
    fetched = _schedule_fetched_at(cached)
    if fetched is None:
        return False
    if fetched.date() >= registry_closes_on(season_id):
        return True
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    age = moment.astimezone(timezone.utc) - fetched
    # A stamp in the future (a skewed clock) proves nothing about freshness.
    return timedelta(0) <= age < CLUB_SCHEDULE_MAX_AGE


def fetch_club_season_schedule(
    team: str,
    season_id: int,
    *,
    requester: Requester | None = None,
    raw_dir: Path | None = None,
    refresh: bool = False,
    now: datetime | None = None,
) -> CacheEntry:
    """Every game one club plays in one season, scheduled or completed.

    Only a JSON object is a schedule; the API's own "no games" answer is an
    object with an empty `games` list. This used to serve any cached body
    that parsed and to cache any HTTP 200 body as it came, so a `[]` stored
    once was served on every later run: `fetch_nhl_data` never refreshes a
    club schedule. That file stopped every card until
    `season.known_regular_season_games` learned to skip it, and after that
    the card's partial-cache warning would have sent the operator to run the
    one script that could not replace it. Now a cached non-object is a miss
    and is fetched again, and a fetched one is a failed request: nothing is
    cached, and `fetch_nhl_data` counts and names it as failed, not ok.

    **An object listing no regular-season game is today's answer, not the
    season's, and is never written** (`schedule_lists_the_season`). The API
    answers a season it has not published with `{"games": []}`, which used
    to be cached and then served on every later run, for the same reason a
    non-object was: `fetch_nhl_data` never refreshes. A club asked too early
    had no games all season, no boxscore of its was ever fetched, and the
    card's partial-cache warning pointed at the one script that would serve
    the empty file again. It is the club-schedule twin of the player
    registry's empty answer (`fetch_player_registry`), handled the same way:

    * a cached file listing no regular-season game is a cache miss, and is
      asked again on every call until the season is published;
    * a fetched one is returned (counted ok: the API did answer) and never
      written, so it cannot replace a schedule already cached, even on a
      refresh, and cannot become the file every later run is served.

    **A cached schedule is served only while it is fresh**
    (`club_schedule_is_fresh`, since 2026-11-10). It used to be served for
    good, which was harmless only because CI never kept one: gameday-state
    did not carry `data/raw/nhl/club_schedule`, so every Gameday Refresh run
    asked all 32 clubs for all four seasons, 128 requests. Now the cache is
    carried, a closed season is served for good, and the season being played
    is asked again once its copy is `CLUB_SCHEDULE_MAX_AGE` old, so a
    postponement still reaches the screen. The file carries its fetch
    instant under `fetched_at`; the returned payload never does.
    """
    abbrev = str(team).strip().upper()
    if not TEAM_PATTERN.fullmatch(abbrev):
        raise NhlApiError(f"{team!r} is not a three-letter NHL team abbreviation.")
    season = int(season_id)
    if len(str(season)) != 8:
        raise NhlApiError(f"{season_id!r} is not an eight-digit NHL season id.")
    path = _cache_root(raw_dir) / "club_schedule" / f"{abbrev}_{season}.json"

    moment = now or datetime.now(timezone.utc)
    if not refresh:
        cached = _read_cache(path)
        if schedule_lists_the_season(cached) and club_schedule_is_fresh(
            cached, season, now=moment
        ):
            served = {k: v for k, v in cached.items() if k != SCHEDULE_STAMP}
            return CacheEntry(
                path=path, payload=served, from_cache=True, complete=False
            )

    payload = _get_json(
        f"{API_BASE_URL}/v1/club-schedule-season/{abbrev}/{season}",
        requester=requester or _default_requester,
    )
    if not isinstance(payload, dict):
        raise NhlApiError(
            f"The NHL API answered {abbrev}'s {season} schedule with "
            f"{json.dumps(payload)[:40]}, not a JSON object; nothing was cached."
        )
    if not schedule_lists_the_season(payload):
        # The answer, returned and never written: no season, not the season.
        return CacheEntry(path=path, payload=payload, from_cache=False, complete=False)
    _write_cache(path, stamped_club_schedule(payload, now=moment))
    return CacheEntry(path=path, payload=payload, from_cache=False, complete=False)


def fetch_club_roster(
    team: str,
    season_id: int,
    *,
    requester: Requester | None = None,
    raw_dir: Path | None = None,
    refresh: bool = False,
) -> CacheEntry:
    """Who is on one club's roster right now.

    The models learn a player's *rates* from his game logs, which is right:
    shooting travels with the player. They also read his *team* from the last
    game in those logs, which is right during a season and wrong every
    October — a summer of trades and free agency leaves every mover pointing
    at the club he left. The card needs the team only to decide which side of
    tonight's game he is on, so it asks the roster instead of the history.

    Fetched fresh rather than served from cache when asked to refresh:
    rosters change on waiver claims and call-ups, and a cached one is a
    guess about today.
    """
    abbrev = str(team).strip().upper()
    if not TEAM_PATTERN.fullmatch(abbrev):
        raise NhlApiError(f"{team!r} is not a three-letter NHL team abbreviation.")
    season = int(season_id)
    if len(str(season)) != 8:
        raise NhlApiError(f"{season_id!r} is not an eight-digit NHL season id.")
    path = _cache_root(raw_dir) / "roster" / f"{abbrev}_{season}.json"

    if not refresh:
        cached = _read_cache(path)
        if cached is not None:
            return CacheEntry(
                path=path, payload=cached, from_cache=True, complete=False
            )

    payload = _get_json(
        f"{API_BASE_URL}/v1/roster/{abbrev}/{season}",
        requester=requester or _default_requester,
    )
    _write_cache(path, payload)
    return CacheEntry(path=path, payload=payload, from_cache=False, complete=False)


#: The roster payload's player groups.
ROSTER_GROUPS = ("forwards", "defensemen", "goalies")


def current_rosters(
    season_id: int | None = None, *, raw_dir: Path | None = None
) -> dict[int, str]:
    """{player id: team} from the cached rosters, newest season cached.

    Empty when nothing is cached, and every caller treats empty as "fall back
    to the logs" rather than "nobody is on a team" — a missing roster must
    never be able to unresolve a player who would otherwise price.
    """
    directory = _cache_root(raw_dir) / "roster"
    if not directory.is_dir():
        return {}
    files = sorted(directory.glob("*.json"))
    if season_id is not None:
        files = [path for path in files if path.stem.endswith(str(int(season_id)))]
    elif files:
        newest = max(path.stem.rsplit("_", 1)[-1] for path in files)
        files = [path for path in files if path.stem.endswith(newest)]
    rosters: dict[int, str] = {}
    for path in files:
        team = path.stem.split("_", 1)[0].upper()
        payload = _read_cache(path)
        if not isinstance(payload, dict):
            continue
        for group in ROSTER_GROUPS:
            for player in payload.get(group) or []:
                if not isinstance(player, dict):
                    continue
                try:
                    player_id = int(player.get("id"))
                except (TypeError, ValueError):
                    continue
                rosters[player_id] = team
    return rosters


def current_birth_dates(*, raw_dir: Path | None = None) -> dict[int, str]:
    """{player id: "YYYY-MM-DD"} from every cached roster, for aging.

    Empty when nothing is cached; a player with no birth date is simply not
    aged.
    """
    directory = _cache_root(raw_dir) / "roster"
    if not directory.is_dir():
        return {}
    out: dict[int, str] = {}
    for path in sorted(directory.glob("*.json")):
        payload = _read_cache(path)
        if not isinstance(payload, dict):
            continue
        for group in ROSTER_GROUPS:
            for player in payload.get(group) or []:
                if not isinstance(player, dict):
                    continue
                born = str(player.get("birthDate") or "")[:10]
                try:
                    out[int(player.get("id"))] = born
                except (TypeError, ValueError):
                    continue
    return {player: born for player, born in out.items() if len(born) == 10}


#: The registry's two lists, the stats-API endpoint each is read from, and
#: the field that endpoint spells the full name in.
REGISTRY_ENDPOINTS = (
    ("skaters", "skater/summary", "skaterFullName"),
    ("goalies", "goalie/summary", "goalieFullName"),
)

#: Rows per stats-API page.
REGISTRY_PAGE_SIZE = 100

#: The order the registry's pages are asked for in. The stats API pages with
#: `start`/`limit`, and without a sort each page is its own query in its own
#: order, so pages overlap and players fall between them. The cached 2025-26
#: registry, paged that way, holds 918 distinct players where a fetch sorted
#: on playerId returns 940, and 2024-25 holds 899 of 924 (measured against
#: the live API on 2026-09-26: the sort is honoured, pages come back in
#: ascending playerId, and 977 rows is 940 players because each traded
#: player's playoff row is listed a second time).
REGISTRY_SORT = json.dumps([{"property": "playerId", "direction": "ASC"}])


def _utc_now() -> datetime:
    """The moment a fetched registry is stamped with; a seam a test can fix."""
    return datetime.now(timezone.utc)


def registry_closes_on(season_id: int) -> date:
    """The first day a season's registry can no longer change.

    The rollover month of the season's second year: the same boundary
    `config.current_season_id` uses to stop calling it the season being
    played. 20252026 closes on 2026-08-01.
    """
    text = str(int(season_id))
    if len(text) != 8:
        raise NhlApiError(f"{season_id!r} is not an eight-digit NHL season id.")
    return date(int(text[4:]), SEASON_ROLLOVER_MONTH, 1)


def _registry_names(payload: Any) -> dict[str, dict[int, dict[str, Any]]]:
    """{role: {player id: row}} for every row that carries an id and a name."""
    named: dict[str, dict[int, dict[str, Any]]] = {}
    for role, _, _ in REGISTRY_ENDPOINTS:
        rows = payload.get(role) if isinstance(payload, dict) else None
        named[role] = {}
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict) or not str(row.get("fullName", "")).strip():
                continue
            try:
                player_id = int(row.get("playerId"))
            except (TypeError, ValueError):
                continue
            named[role].setdefault(player_id, row)
    return named


def registry_is_settled(payload: Any, season_id: int) -> bool:
    """Whether a cached registry is the season's final answer.

    Only when it names at least one player AND was fetched on or after the
    day the season closed. A registry fetched while its season is still being
    played is a snapshot of who had played by that day, as an unfinished
    boxscore is a snapshot of the second period, and it is fetched again.
    A missing or unreadable `fetched_at` cannot show it was fetched late
    enough, so it is not settled either.
    """
    if not any(_registry_names(payload).values()):
        return False
    stamp = str(payload.get("fetched_at") or "").strip()
    try:
        fetched = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError:
        return False
    if fetched.tzinfo is None:
        fetched = fetched.replace(tzinfo=timezone.utc)
    return fetched.astimezone(timezone.utc).date() >= registry_closes_on(season_id)


def _registry_pages(
    season: int, request: Requester, polite_seconds: float
) -> dict[str, list[dict[str, Any]]]:
    """Every row the stats API lists for one season, in playerId order.

    Raises rather than returning a short list. A page that is not a data
    list used to end the list as if it were the last page, and whatever had
    been gathered was cached as the season: a truncated registry is worse
    than none, because nothing downstream can tell it is short.
    """
    combined: dict[str, list[dict[str, Any]]] = {"skaters": [], "goalies": []}
    asked = 0
    for role, endpoint, name_field in REGISTRY_ENDPOINTS:
        start = 0
        received = 0
        counted: int | None = None
        while True:
            # Paced like every other live request `fetch_nhl_data` makes: the
            # season being played is asked on every run now, about a dozen
            # pages, and run 32909961346 lost 2026-27's registry to a 429.
            if asked and polite_seconds > 0:
                time.sleep(polite_seconds)
            asked += 1
            payload = _get_json(
                f"{STATS_BASE_URL}/{endpoint}",
                requester=request,
                params={
                    "limit": str(REGISTRY_PAGE_SIZE),
                    "start": str(start),
                    "cayenneExp": f"seasonId={season}",
                    "sort": REGISTRY_SORT,
                },
            )
            rows = payload.get("data") if isinstance(payload, dict) else None
            if not isinstance(rows, list):
                raise NhlApiError(
                    f"The stats API answered {season} {role} from row {start} "
                    "with no list of players; the registry was not cached."
                )
            total = payload.get("total")
            if isinstance(total, int) and not isinstance(total, bool):
                counted = total if counted is None else max(counted, total)
            received += len(rows)
            for row in rows:
                if not isinstance(row, dict):
                    continue
                player_id = row.get("playerId")
                full_name = str(row.get(name_field, "")).strip()
                if player_id is None or not full_name:
                    continue
                combined[role].append(
                    {
                        "playerId": int(player_id),
                        "fullName": full_name,
                        "positionCode": str(row.get("positionCode", "")).strip()
                        or ("G" if role == "goalies" else ""),
                        "teamAbbrevs": str(row.get("teamAbbrevs", "")).strip(),
                    }
                )
            if len(rows) < REGISTRY_PAGE_SIZE:
                break
            start += REGISTRY_PAGE_SIZE
            if start > 5000:  # a season has ~1,000 players; this is a runaway guard
                break
        if counted is not None and received < counted:
            raise NhlApiError(
                f"The stats API counts {counted} {role} rows for {season} and "
                f"its pages returned {received}; a short registry was not cached."
            )
    return combined


def fetch_player_registry(
    season_id: int,
    *,
    requester: Requester | None = None,
    raw_dir: Path | None = None,
    refresh: bool = False,
    polite_seconds: float = 0.0,
) -> CacheEntry:
    """`playerId` -> full name, for one season, from the stats API.

    The boxscore abbreviates first names (`"S. Noesen"`); the odds provider
    spells them out (`"Stefan Noesen"`). Joining prop prices to results needs
    the full form, and this is the only thing the stats API is used for.

    It is deliberately not a model input: its per-player endpoints return
    season-to-date totals with no as-of date, so feeding them to a walk-forward
    fit would leak the rest of the season into a game being priced. Names
    cannot leak anything.

    **The cache is read only when the registry is settled.** This used to
    serve any cached file that parsed, and `fetch_nhl_data` never asked for a
    refresh, so a season's first answer stood as its answer. 2026-27's first
    answer came in August, before a game had been played: the stats API lists
    nobody for a season that has not started (`{"data": [], "total": 0}`),
    Gameday Refresh cached that on 2026-08-26 and served it on every run
    after, and every player whose first NHL game falls in 2026-27 would have
    had no name all season. His props land under "Names that could not be
    matched": no opinion, no card, no forward-ledger row. On the 2025-26
    analog that is 160 players, 58 of them past the model's 15-game minimum,
    3,033 of 52,478 player-game rows. Now a registry fetched before its
    season closed is asked again on every call (`registry_is_settled`), as
    an unfinished boxscore is, and a closed season's is read from cache.

    What an answer may do to the cached file:

    * one naming nobody is never written. It is today's answer (the season
      has not started, or the API blinked), not the season's: it leaves any
      cached file as it was, and it cannot stamp a stale file with a time
      late enough to settle it;
    * one naming players is merged with the cached file by playerId, the
      fresh spelling winning. A refresh never unnames a player it had named;
    * one that is short or malformed raises `NhlApiError` and writes nothing
      (`_registry_pages`), so the caller counts a failed request, not a
      registry.
    """
    season = int(season_id)
    if len(str(season)) != 8:
        raise NhlApiError(f"{season_id!r} is not an eight-digit NHL season id.")
    path = _cache_root(raw_dir) / "registry" / f"{season}.json"

    cached = _read_cache(path)
    if not refresh and registry_is_settled(cached, season):
        return CacheEntry(path=path, payload=cached, from_cache=True, complete=True)

    request = requester or _default_requester
    source = "stats"
    try:
        fresh = _registry_pages(season, request, polite_seconds)
    except NhlApiError as exc:
        # From 2026-12-17 the stats API answers the season being played with
        # 400 "Unsupported request (SEASON)", and every Gameday Refresh run
        # was degraded for it although rosters and boxscores came back. The
        # names come from api-web instead, which needs no account: today's
        # rosters, then each player's own page for anyone this season's
        # boxscores name that the rosters and the cache do not.
        fresh = _registry_from_api_web(
            season,
            request,
            raw_dir=raw_dir,
            known=_registry_names(cached),
            polite_seconds=polite_seconds,
        )
        if not any(fresh.values()):
            raise exc
        source = "api-web"
    stamp = _utc_now().astimezone(timezone.utc).isoformat(timespec="seconds")
    if not any(fresh.values()):
        # The answer, returned and never written: no names, not the season.
        answer = {"seasonId": season, "fetched_at": stamp, "skaters": [], "goalies": []}
        return CacheEntry(path=path, payload=answer, from_cache=False, complete=False)

    fresh_named = _registry_names(fresh)
    cached_named = _registry_names(cached)
    merged: dict[str, list[dict[str, Any]]] = {}
    for role, _, _ in REGISTRY_ENDPOINTS:
        rows = {**cached_named[role], **fresh_named[role]}
        merged[role] = [rows[player_id] for player_id in sorted(rows)]
    payload = {"seasonId": season, "fetched_at": stamp, "source": source, **merged}
    _write_cache(path, payload)
    return CacheEntry(
        path=path,
        payload=payload,
        from_cache=False,
        complete=registry_is_settled(payload, season),
    )



#: How many unnamed players one fallback may look up one by one. A season
#: being played adds a few dozen; the cap keeps a cold cache from asking for
#: a thousand player pages in one run.
REGISTRY_FALLBACK_LOOKUPS = 150


def _full_name(row: dict[str, Any]) -> str:
    def text(value: Any) -> str:
        if isinstance(value, dict):
            value = value.get("default")
        return str(value or "").strip()

    return f"{text(row.get('firstName'))} {text(row.get('lastName'))}".strip()


def _season_boxscore_players(season: int, raw_dir: Path | None) -> dict[int, str]:
    """{player id: "G" or ""} for everyone a cached boxscore of the season lists."""
    directory = _cache_root(raw_dir) / "boxscore"
    found: dict[int, str] = {}
    if not directory.is_dir():
        return found
    for path in sorted(directory.glob(f"{str(season)[:4]}*.json")):
        payload = _read_cache(path)
        stats = payload.get("playerByGameStats") if isinstance(payload, dict) else None
        if not isinstance(stats, dict):
            continue
        for side in ("homeTeam", "awayTeam"):
            block = stats.get(side)
            if not isinstance(block, dict):
                continue
            for group in ("forwards", "defense", "goalies"):
                for player in block.get(group) or []:
                    try:
                        player_id = int(player.get("playerId"))
                    except (AttributeError, TypeError, ValueError):
                        continue
                    found[player_id] = "G" if group == "goalies" else found.get(player_id, "")
    return found


def _registry_from_api_web(
    season: int,
    request: Requester,
    *,
    raw_dir: Path | None,
    known: dict[str, dict[int, dict[str, Any]]],
    polite_seconds: float,
) -> dict[str, list[dict[str, Any]]]:
    """Registry rows from api-web, for when the stats API refuses a season.

    The season's cached rosters name everyone on a club today (the fetch
    refreshes them before the registry). A player a boxscore of the season
    lists who is on no roster and not already named (waived, traded to the
    minors, retired mid-season) is looked up on his own player page. A page
    that fails is skipped: he keeps whatever name he had, and the next run
    asks again.
    """
    combined: dict[str, list[dict[str, Any]]] = {"skaters": [], "goalies": []}
    named: set[int] = set()
    for path in sorted((_cache_root(raw_dir) / "roster").glob(f"*_{season}.json")):
        payload = _read_cache(path)
        if not isinstance(payload, dict):
            continue
        team = path.stem.split("_", 1)[0].upper()
        for group in ROSTER_GROUPS:
            for player in payload.get(group) or []:
                if not isinstance(player, dict):
                    continue
                try:
                    player_id = int(player.get("id"))
                except (TypeError, ValueError):
                    continue
                name = _full_name(player)
                if not name or player_id in named:
                    continue
                named.add(player_id)
                role = "goalies" if group == "goalies" else "skaters"
                combined[role].append(
                    {
                        "playerId": player_id,
                        "fullName": name,
                        "positionCode": str(player.get("positionCode", "")).strip()
                        or ("G" if role == "goalies" else ""),
                        "teamAbbrevs": team,
                    }
                )
    if not named:
        # No roster for the season: the fallback has nothing to stand on.
        return combined
    already = set(known.get("skaters", {})) | set(known.get("goalies", {}))
    missing = [
        (player_id, position)
        for player_id, position in sorted(_season_boxscore_players(season, raw_dir).items())
        if player_id not in named and player_id not in already
    ]
    for asked, (player_id, position) in enumerate(missing[:REGISTRY_FALLBACK_LOOKUPS]):
        if asked and polite_seconds > 0:
            time.sleep(polite_seconds)
        try:
            page = _get_json(f"{API_BASE_URL}/v1/player/{player_id}/landing", requester=request)
        except NhlApiError:
            continue
        name = _full_name(page) if isinstance(page, dict) else ""
        if not name:
            continue
        code = str(page.get("position", "")).strip() or position
        role = "goalies" if code == "G" else "skaters"
        combined[role].append(
            {
                "playerId": player_id,
                "fullName": name,
                "positionCode": code,
                "teamAbbrevs": str(page.get("currentTeamAbbrev", "")).strip(),
            }
        )
    return combined


def cached_boxscore_ids(raw_dir: Path | None = None) -> list[int]:
    """Every game id already on disk, so a rebuild needs no network at all."""
    directory = _cache_root(raw_dir) / "boxscore"
    if not directory.is_dir():
        return []
    ids: list[int] = []
    for path in directory.glob("*.json"):
        try:
            ids.append(int(path.stem))
        except ValueError:
            continue
    return sorted(ids)
