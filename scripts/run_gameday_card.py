#!/usr/bin/env python3
"""Build the gated gameday card from staged prices and fitted models.

    PYTHONPATH=src .venv/bin/python scripts/run_gameday_card.py

Reads only what is already on disk: the staged prices, the processed logs, and
the provider policy. It fetches nothing, spends no credits, edits no policy,
and places no bet.

The policy decides what may be priced; the measured bars decide what may be
recommended. A slate where nothing clears them produces a card with no
selections that says why — correct behaviour, not a failure — and a policy
allowlisting nothing produces no card at all, the state this repository
shipped in.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
from datetime import date, datetime, timezone
from collections.abc import Mapping
from typing import Any
from pathlib import Path

import pandas as pd

from nhl_betting_lab.clv_staking import load_table as load_clv_table
from nhl_betting_lab.config import OUTPUTS_DIR, PROCESSED_DIR, STAGING_DIR
from nhl_betting_lab.data.build_datasets import load_player_logs, load_team_games
from nhl_betting_lab.models.saves_context import SavesInputs
from nhl_betting_lab.data.nhl_api import current_birth_dates, current_rosters
from nhl_betting_lab.data.starting_goalies import load_starters
from nhl_betting_lab.layer_scorecard import load_scorecard as load_layer_scorecard
from nhl_betting_lab.layer_scorecard import render_scorecard as render_layer_scorecard
from nhl_betting_lab.drought_forward import build_scorecard, load_ledger, record_list, render_scorecard
from nhl_betting_lab.drought_rule import (
    SITE_LIST_FILENAME,
    backtest_headline,
    build_drought_list,
    cell_records,
    save_site_list,
    site_payload,
)
from nhl_betting_lab.market_eligibility import (
    assess_markets,
    slate_games_with_schedule,
)
from nhl_betting_lab.models.player_props import PlayerPropsModel, player_key
from nhl_betting_lab.models.toi_corrections import load_current_corrections
from nhl_betting_lab.models.team_model import TeamModel
from nhl_betting_lab.models.team_ratings import (
    TEAM_FORM_LAYER_ON,
    TEAM_GOALIE_LAYER_ON,
    apply_starters,
    apply_xg_ratings,
)
from nhl_betting_lab.providers import odds_api
from nhl_betting_lab.providers.team_names import (
    TEAM_NAMES_FILENAME,
    boxscore_dir,
    build_team_name_map,
    cache_derived_spellings,
    resolve_team,
    save_team_name_map,
    saved_team_name_map,
)
from nhl_betting_lab.puck_drop import parse_commence_time
from nhl_betting_lab.due_context import annotate as annotate_due_list
from nhl_betting_lab.hot_list import SITE_LIST_FILENAME as HOT_SITE_LIST_FILENAME
from nhl_betting_lab.hot_list import build_hot_list
from nhl_betting_lab.hot_list import save_site_list as save_hot_list
from nhl_betting_lab.hot_list import site_payload as hot_site_payload
from nhl_betting_lab.lineups import TEAM_LINEUP_LAYER_ON, TonightLineups, tonight_lineups
from nhl_betting_lab.reports.card_pricing import (
    price_props,
    price_team_markets,
    selection_key,
)
from nhl_betting_lab.reports.gameday_card import (
    GAME_BY_GAME_MARKETS,
    build_card,
    save_card,
)
from nhl_betting_lab.dfs_hits_lines import build_hits_lines, load_lines as load_hits_lines
from nhl_betting_lab.dfs_hits_lines import pricing_frame as hits_pricing_frame
from nhl_betting_lab.stat_sides import build_stat_sides
from nhl_betting_lab.points_parlay import (
    build_points_parlay, learn as learn_parlay, parlay_featured, pointless_streaks, record_legs,
    reported_out_aliases, tonight_availability,
)
from nhl_betting_lab.forward_evidence import LEDGER_FILENAME, write_snapshot
from nhl_betting_lab.forward_evidence import load_ledger as load_forward_ledger
from nhl_betting_lab import pick_timing
from nhl_betting_lab.late_scratches import find as find_late_scratches
from nhl_betting_lab.late_scratches import render as render_late_scratches
from nhl_betting_lab.last_night import build as build_last_night
from nhl_betting_lab.last_night import list_recap as last_night_list
from nhl_betting_lab.last_night import parlay_recap as last_night_parlay
from nhl_betting_lab.last_night import render as render_last_night
from nhl_betting_lab.points_parlay import load_legs as load_parlay_legs
from nhl_betting_lab.price_movement import apply_movement, movement, opening_snapshot
from nhl_betting_lab.self_learning import (
    apply_trust,
    fit_trust,
    load_ledger_for_learning,
    save_report as save_learning_report,
)
from nhl_betting_lab.referees import tonight_factors
from nhl_betting_lab import posthockey
from nhl_betting_lab import scoring_env
from nhl_betting_lab.factor_breakdown import ratings_form, slate_breakdowns
from nhl_betting_lab.season import (
    EXPECTED_CLUBS,
    LEAGUE_TIMEZONE,
    known_regular_season_games,
    row_game_date,
    schedule_cache_is_complete,
    scheduled_regular_season_starts,
    season_id,
)
from nhl_betting_lab.staging_provider_policy import (
    load_policy,
    staged_prices_are_fresh,
)
from nhl_betting_lab.verdicts import (
    VERDICT_FILES,
    describe as describe_verdicts,
    ships,
    source as verdict_source,
)


def _staged_prices(staging_dir: Path) -> pd.DataFrame:
    frames = []
    for name in (
        odds_api.STAGING_PRICES_FILENAME,
        odds_api.STAGING_PROPS_FILENAME,
    ):
        path = staging_dir / name
        if path.is_file():
            try:
                frames.append(pd.read_csv(path))
            except (OSError, pd.errors.EmptyDataError, pd.errors.ParserError):
                continue
    if not frames:
        return pd.DataFrame(columns=list(odds_api.PRICE_COLUMNS))
    return pd.concat(frames, ignore_index=True)


def _failed_per_event_requests(
    staging_dir: Path, prices: pd.DataFrame
) -> list[dict]:
    """The per-event requests the fetch behind these prices recorded as
    failed, from the staging provenance it wrote beside them.

    Until 2026-09-26 the card never read them. When a run's three per-event
    requests all answered HTTP 503, the Gameday comment said under "What
    went wrong" that the per-event fetch had failed. Under "Excluded
    markets" it gave nine markets as "The provider returned no rows for this
    market ... Check per-bookmaker coverage including alternate lines before
    concluding it is not offered". The two now agree.

    They are used only when the provenance and the prices come from one
    run: every staged row carries the `fetched_at` stamp the provenance
    records as `generated_at`. Otherwise the card cannot tie another run's
    failures to these prices. It says so, and judges every market on its
    rows alone, as it did before.
    """
    path = staging_dir / odds_api.PROVENANCE_FILENAME
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(payload, dict):
        return []
    recorded = payload.get("failed_events")
    if not isinstance(recorded, list):
        return []
    failed = [item for item in recorded if isinstance(item, dict)]
    if not failed:
        return []
    stamp = str(payload.get("generated_at", "") or "").strip()
    staged = (
        set(prices["fetched_at"].astype(str).str.strip())
        if "fetched_at" in prices.columns
        else set()
    )
    if not stamp or staged != {stamp}:
        print(
            f"The staging provenance records {len(failed)} failed per-event "
            f"request(s) from the fetch at {stamp or 'an unrecorded time'}, "
            "but the staged prices are not all from that fetch "
            f"({len(staged)} fetch stamp(s) among them), so the card cannot "
            "tie those failures to these prices and judges every market on "
            "its rows alone."
        )
        return []
    print(
        f"{len(failed)} per-event request(s) failed in the fetch behind these "
        "prices; a market missing games for that reason says so rather than "
        "reading as a market no book quotes."
    )
    return failed


def _dated_before(frame: pd.DataFrame, day: date) -> pd.DataFrame:
    """The rows of a processed table whose league game date is before `day`.

    Both tables carry the NHL's own game date (`gameDate`), the league day,
    which is what `day` is. A row whose date cannot be read cannot be shown
    to precede `day`, so it is left out rather than guessed in. The
    walk-forward samplers drop such rows too.
    """

    def _precedes(value: object) -> bool:
        try:
            return date.fromisoformat(str(value)[:10]) < day
        except ValueError:
            return False

    keep = frame["date"].map(_precedes).astype(bool)
    return frame[keep].reset_index(drop=True)


def _under_way(start: str, moment: datetime) -> bool:
    """A scheduled game that has faced off. An unreadable start has not, as
    in `slate_games_with_schedule`: ambiguity counts as a game to card."""
    begins = parse_commence_time(start)
    return begins is not None and begins <= moment


def strong_defences(teams: Mapping[str, Any]) -> set[str]:
    """The clubs whose defence factor (goals against, tonight's starter in
    it; lower is better) is at or below the league median."""
    values = {
        club: float(getattr(rate, "defence"))
        for club, rate in teams.items()
        if getattr(rate, "defence", None) is not None
    }
    if not values:
        return set()
    ordered = sorted(values.values())
    middle = len(ordered) // 2
    median = ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
    return {club for club, value in values.items() if value <= median}


def _listed_starters(
    processed: Path, moment: datetime, team_names: dict[str, str], logs: pd.DataFrame
) -> dict[str, int | None]:
    """{club: listed starter's NHL id, or None when the logs hold no such goalie}."""
    listing = load_starters(processed, now=moment)
    if listing.unknown:
        print(f"Starting goalies for team markets: none ({listing.unknown})")
        return {}
    ids: dict[str, int] = {}
    if not logs.empty and {"role", "player", "player_id"} <= set(logs.columns):
        goalies = logs[logs["role"].astype(str) == "goalie"]
        for row in goalies.drop_duplicates("player_id").itertuples():
            ids[player_key(str(row.player))] = int(row.player_id)
    day = moment.astimezone(LEAGUE_TIMEZONE).date().isoformat()
    out: dict[str, int | None] = {}
    for (listed_day, team), (goalie, _strength) in listing.listings.items():
        club = team_names.get(team)
        if listed_day == day and club and goalie:
            out[club] = ids.get(player_key(goalie))
    print(f"Starting goalies for team markets: {len(out)} club(s) listed.")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staging-dir", default=str(STAGING_DIR))
    parser.add_argument("--processed-dir", default=str(PROCESSED_DIR))
    parser.add_argument("--output-dir", default=str(OUTPUTS_DIR))
    parser.add_argument(
        "--card-feed",
        default="origin/card-feed",
        help="The ref holding the card history, for the 'Last night' recap (soft: none skips it).",
    )
    parser.add_argument(
        "--raw-dir",
        default="",
        help=(
            "The NHL cache every raw read comes from: the boxscores the "
            "team-name map is built from, the club schedules the preseason "
            "screen uses, and the rosters. Defaults to data/raw."
        ),
    )
    parser.add_argument(
        "--now",
        default="",
        help=(
            "ISO instant to treat as now, for reproducing a past card. The "
            "processed tables are cut to games dated before its league day, "
            "so the models and the back-to-back flags see only what a run "
            "that morning could have seen."
        ),
    )
    parser.add_argument(
        "--archive-dir",
        default="",
        help=(
            "Where priced snapshots are frozen. Defaults to the real "
            "evidence archive, EXCEPT when --output-dir is not the default, "
            "in which case it follows that instead."
        ),
    )
    args = parser.parse_args(argv)

    moment = (
        datetime.fromisoformat(args.now)
        if args.now
        else datetime.now(timezone.utc)
    )
    if moment.tzinfo is None:
        parser.error("--now must carry a timezone; the puck-drop guard needs one.")

    staging = Path(args.staging_dir)
    processed = Path(args.processed_dir)
    outputs = Path(args.output_dir)
    # Every read of the raw cache goes here; None is each reader's own
    # default, data/raw. The card used to have no such flag and read the
    # default for all of it, whatever --processed-dir it was given.
    raw = Path(args.raw_dir) if args.raw_dir else None

    # A run pointed at a scratch output directory must not write into the
    # real evidence archive. It did once, in testing: a synthetic card
    # dated to opening night froze a snapshot there, and because the first
    # opinion of a day stands and is never repriced, the real opening-night
    # card would have been unable to freeze its own. Test rows would have
    # become the season's first forward evidence.
    #
    # So the archive follows a non-default output directory unless one is
    # named explicitly, and the run says out loud which archive it is
    # writing to whenever that is not the real one.
    archive_dir: Path | None = Path(args.archive_dir) if args.archive_dir else None
    if archive_dir is None and outputs.resolve() != OUTPUTS_DIR.resolve():
        archive_dir = outputs / "archive"
    if archive_dir is not None:
        print(
            f"Snapshots are frozen under {archive_dir}, not the real "
            "evidence archive, because this run is not writing to the "
            "default output directory."
        )

    policy = load_policy()
    print(f"Provider policy: {policy.status}")
    print(f"Recorded policy verdicts: {describe_verdicts(output_dir=outputs)}.")
    if outputs.resolve() != OUTPUTS_DIR.resolve():
        # A verdict the scratch directory records governs this run; one it
        # does not record is the repository's (see verdicts.source). Say
        # which, since the two can now differ within one run.
        read_from = ", ".join(
            f"{policy} {verdict_source(policy, output_dir=outputs)}"
            for policy in sorted(VERDICT_FILES)
        )
        print(f"Verdicts read from: {read_from}.")

    prices = _staged_prices(staging)
    failed_events = _failed_per_event_requests(staging, prices)

    # Freshness, as the policy states it: `max_provider_run_age_hours`, the
    # stricter of the policy-wide limit and the provider entry's (12 and 12
    # as shipped), judged on the oldest staged row at `moment`, so a
    # reproduced card is judged at the instant it reproduces. Until
    # 2026-09-25 the limit was parsed and never applied: a card rendered on
    # Wednesday over prices staged on Monday, 50 hours earlier, staked 0.5u
    # at Monday's price, froze it as the day's first opinion, and said
    # nothing about its age, while docs/provider_allowlist_approval.md
    # promised freshness on every run. Stale prices now block the card and
    # are never frozen, so a later run with fresh prices can still freeze
    # the day. Gameday Refresh fetches in the same job, so in CI this only
    # prints the age.
    stale = ""
    if not prices.empty:
        fresh, age = staged_prices_are_fresh(
            prices["fetched_at"] if "fetched_at" in prices.columns
            else [""] * len(prices),
            max_age_hours=policy.max_run_age_hours(odds_api.PROVIDER_NAME),
            now=moment,
        )
        print(f"Staged prices: {age}")
        if not fresh:
            stale = (
                f"The staged prices are too old to build a card from. {age} "
                "Nothing was priced from them, staked, or frozen; fetch fresh "
                "prices and run the card again."
            )

    # The provider says "Toronto Maple Leafs" and every model here is keyed by
    # "TOR". Without this map every lookup misses and every game is priced
    # league-average against league-average — with no error anywhere.
    #
    # ONE map serves the preseason screen and both pricers: the one the raw
    # cache builds, laid over the `team_names.csv` already in
    # --processed-dir. The cache wins where the two disagree, so a rename
    # still flows in; the file supplies what the cache does not hold. The
    # card used to build from the default raw cache only, twice, and never
    # read that file — the one every other reader of the map reads. Run from
    # a clone, whose data/raw is empty, with --processed-dir holding the real
    # map (101 spellings, 64 of them from the cache), it built the 6-spelling
    # alias map, blocked, and left all 12 team names on a real six-game slate
    # unresolved. And a cache knowing fewer teams than the file overwrote it
    # with the smaller map.
    # Built here, before the preseason screen and the eligibility slate,
    # because both match priced games to the schedule through it.
    from_cache = build_team_name_map(raw) if raw else build_team_name_map()
    team_names = {**saved_team_name_map(processed_dir=processed), **from_cache}

    # Regular season only. The provider does not flag preseason, the models
    # are fitted on regular season only, and exhibition results are never
    # ingested — an unfiltered card would freeze opinions into the forward
    # ledger that can never settle. A game the schedule cache does not know
    # is excluded and counted, never guessed at; with no schedule knowledge
    # at all, nothing is excluded and the run says so loudly. A game the
    # schedule calls off (PPD, CNCL) is not in `schedule` either, so a
    # postponed game the provider still lists is screened here rather than
    # priced, frozen, and left to hold the night's settlement for two weeks.
    schedule = known_regular_season_games(raw)
    # Completeness of THIS slate's season, counted by each club's own file.
    schedule_complete, clubs_cached = schedule_cache_is_complete(
        raw, season=season_id(moment.astimezone(LEAGUE_TIMEZONE).date())
    )
    if not prices.empty and schedule and not schedule_complete:
        # A partial cache screens like a complete one and is wrong in the
        # worst possible direction: every game whose club file never landed
        # reads as "not regular season" and is dropped, the eligibility gate
        # then measures coverage against what survived, and a card built on
        # one eighth of the night reports itself complete and green. So the
        # screen abstains until the cache names every club. A leaked
        # exhibition game is visible in the card and settles as unsettleable;
        # a silently truncated slate is invisible.
        print(
            f"WARNING: the club-schedule cache holds this season's own "
            f"schedule for only {clubs_cached} of {EXPECTED_CLUBS} clubs, so "
            "it cannot say which games are "
            "preseason. The preseason screen is skipped rather than run on a "
            "cache with holes — a hole and an exhibition game look identical "
            "to it, and dropping real games would shrink the slate the "
            "eligibility gate measures against. Nor can the eligibility "
            "slate count a game no cached file names, so for those games "
            "coverage is judged only against what the provider returned. Run "
            "scripts/fetch_nhl_data.py to complete the cache."
        )
    elif not prices.empty and schedule:
        # The screen judges only dates it actually knows. If next season's
        # schedule is not cached yet, every real game would read "unknown"
        # and the screen would exclude the entire opening slate — so outside
        # the known date range it abstains, which lets a stale cache leak a
        # preseason game rather than nuke a real one. The workflow refetches
        # schedules every run, so in production the range always covers the
        # slate.
        known_until = max(day for day, _, _ in schedule)

        def _is_regular(row) -> bool:
            day = row_game_date(row)
            if day > known_until:
                return True  # abstain: the cache cannot judge this date
            return (
                day,
                resolve_team(getattr(row, "home_team", ""), team_names) or "",
                resolve_team(getattr(row, "away_team", ""), team_names) or "",
            ) in schedule

        keep = [_is_regular(row) for row in prices.itertuples()]
        excluded = len(keep) - sum(keep)
        if excluded:
            print(
                f"{excluded} price row(s) are for games the regular-season "
                "schedule does not know — preseason, called off or "
                "unrecognisable — and "
                "were excluded before pricing. They are not passes and no "
                "opinion was frozen for them."
            )
        prices = prices[keep].reset_index(drop=True)
    elif not prices.empty:
        print(
            "WARNING: no regular-season schedule is cached, so nothing could "
            "be screened for preseason, and the eligibility gate can judge "
            "each market only against the games the provider returned — a "
            "game it priced in no market cannot count against any. Run "
            "scripts/fetch_nhl_data.py first."
        )

    # The slate is every game the prices cover PLUS every scheduled
    # regular-season game on the same league dates that no row prices. It
    # used to be `slate_games_from(prices)` — the distinct games of the very
    # frame the gate then judged — so a game the provider priced in no market
    # was missing from the slate and could never make any market INCOMPLETE.
    # Found by the failure-shape audit, reproduced on the real 2026-27
    # schedule: 8 games on 2026-10-01, 5 of them staged, and the gate printed
    # "1 of 12 markets eligible across 5 game(s): moneyline", "priced for all
    # 5 game(s) in the slate", while the same prices judged against the 8
    # read "Priced for 5 of 8 games". An allowlisted card then picked only
    # where prices happened to exist — the selection effect
    # `require_full_slate` exists to block — and never mentioned the three
    # games it had not seen. The screen above no longer shrinks the slate on
    # a partial cache; this closes the other door, the provider's.
    starts = scheduled_regular_season_starts(raw)
    slate, unpriced = slate_games_with_schedule(
        prices,
        starts,
        resolve=lambda name: resolve_team(name, team_names),
        now=moment,
    )
    if unpriced:
        print(
            f"{len(unpriced)} scheduled regular-season game(s) not yet under "
            "way match no priced game — the provider priced them in no "
            "market, or its rows could not be matched to the schedule — so "
            f"every market is judged against them too: {', '.join(unpriced)}."
        )
    eligibility = assess_markets(
        prices,
        slate_games=slate,
        policy=policy,
        provider_name=odds_api.PROVIDER_NAME,
        failed_events=failed_events,
        game_by_game=GAME_BY_GAME_MARKETS,
    )
    print(eligibility.summary_line())

    blockers: list[str] = [stale] if stale else []
    # The eligibility report above describes what is staged, stale or not.
    # Opinions are another matter: stale rows reach no pricer, and the
    # snapshot below freezes only rows that carry an opinion, so nothing is
    # frozen from them and the day stays open for a run with fresh prices.
    priceable = prices.iloc[0:0] if stale else prices
    hits_lines_frame = load_hits_lines(staging)
    hits_lines_probabilities: dict[tuple, float] = {}
    probabilities: dict[tuple, float] = {}
    unresolved_names: set[str] = set()
    lineups = TonightLineups()

    # Not `if not team_names`: the builder always adds the Utah and Arizona
    # aliases, so with no boxscores it returns six entries and that check
    # never fired — and the six-entry map was then saved as team_names.csv,
    # where every later reader preferred it to a rebuild.
    if not cache_derived_spellings(team_names):
        blockers.append(
            "No team-name map could be built, because no boxscores are "
            f"cached: the map holds only its {len(team_names)} built-in "
            "alias spelling(s). Without it the provider's team names cannot "
            "be matched to the model, and every game would be priced "
            "league-average against league-average with nothing to show it. "
            f"Looked for boxscores under {boxscore_dir(raw)} and for a "
            f"{TEAM_NAMES_FILENAME} built from them under {processed}, and "
            "found neither: point --raw-dir at a boxscore cache or "
            f"--processed-dir at a directory holding {TEAM_NAMES_FILENAME}."
        )
    else:
        if cache_derived_spellings(from_cache):
            # Saved only when the cache supplied something, and saved as the
            # merged map, so a smaller cache never shrinks the file.
            save_team_name_map(team_names, processed_dir=processed)
        else:
            print(
                f"No boxscore under {boxscore_dir(raw)}: the team-name map is "
                f"the {TEAM_NAMES_FILENAME} in {processed}, read and left as "
                "it is."
            )
        print(
            f"Team-name map: {len(set(team_names.values()))} franchises, "
            f"{len(team_names)} spellings."
        )

    logs = load_player_logs(processed)
    games = load_team_games(processed)
    if args.now:
        # A reproduction reads the tables as they stood on the day it
        # reproduces. Until 2026-09-25 `--now` moved the clock and nothing
        # else, and both tables were read whole. Both models were fitted on
        # the reproduced night's own results and everything after it. The
        # whole table was also the back-to-back history, where each team's
        # last game is on or after any past night, so no side was ever on a
        # back-to-back, while the run printed both rest adjustments "in
        # force". Measured on the real tables: cut at each day, 1,187 of
        # 7,872 team-sides are tired; read whole, 0. On 2026-01-10, cut at
        # the day, the tables flag CHI, LAK and STL. The rest history alone
        # moved each of those moneylines by about 4 points and flipped 3 of
        # the card's 4 best bets. The fit read 3,936 games where the day
        # held 3,320, and the card read 4 best bets and 1 unit where the
        # tables cut at the day give 1 and 0.25 (finding f3).
        #
        # The cut is by league date, the day the walk-forward samplers cut
        # their fits on and the day `rest` counts in, so every game dated
        # before the reproduced day is kept and nothing from that day or
        # later is. The one thing it cannot do is keep a game of the same
        # league day that had finished by the instant, such as a matinee
        # before a late run: the tables carry no completion time.
        #
        # The live card is not cut. Its tables hold only games completed
        # before its own clock, so there is nothing to take out, and a cut
        # by league day would take out a same-day matinee that a delayed run
        # fetched. That game is the one that makes the next day's matinee a
        # back-to-back.
        #
        # A table with no date column at all is not one build_datasets
        # writes, and the cut cannot read it. It is read whole and the line
        # below says so, rather than emptied into a "no games on disk"
        # blocker that would be false.
        reproduced_day = moment.astimezone(LEAGUE_TIMEZONE).date()
        read: list[str] = []
        cut: list[pd.DataFrame] = []
        for label, table in (
            ("team game(s)", games),
            ("player-log row(s)", logs),
        ):
            if "date" in table.columns:
                kept = _dated_before(table, reproduced_day)
                read.append(
                    f"{len(kept)} of {len(table)} {label} kept, and "
                    f"{len(table) - len(kept)} dated on or after it or "
                    "undated set aside"
                )
                cut.append(kept)
            else:
                read.append(
                    f"all {len(table)} {label} read uncut, because that "
                    "table has no date column, so this reproduction may see "
                    "games after the day"
                )
                cut.append(table)
        games, logs = cut
        print(
            f"Reproducing {reproduced_day.isoformat()}: the models and the "
            "back-to-back history read only games dated before it, which is "
            f"what a run that morning could have seen: {'; '.join(read)}."
        )
    # Tonight's referee crews (Cooper, 2026-10-21), from
    # scripts/fetch_referees.py; a game with no crew posted moves nothing.
    crews = tonight_factors(
        processed, moment.astimezone(LEAGUE_TIMEZONE).date().isoformat(), games
    )
    print(f"Referee crews: {len(crews)} game(s) moved by tonight's crew.")
    # The league's scoring environment (Cooper, 2026-11-10, "All"): the last
    # three weeks' scoring against the games the models are fitted on,
    # shrunk, moves the scoring props and the team total (`scoring_env`).
    # A table it cannot read moves nothing and never blocks the card.
    try:
        environment = scoring_env.reading(
            scoring_env.league_game_table(logs, games),
            moment.astimezone(LEAGUE_TIMEZONE).date().isoformat(),
        )
    except (KeyError, ValueError, TypeError) as exc:
        print(f"::warning::The scoring environment could not be read ({exc}); it moves nothing.")
        environment = scoring_env.EnvReading()
    print(f"Scoring environment: {environment.describe()}.")
    environment_report: dict = {"reading": dataclasses.asdict(environment), "active": environment.active}
    if logs.empty:
        blockers.append(
            "No player logs on disk, so no prop can be priced. Run "
            "scripts/fetch_nhl_data.py then scripts/build_datasets.py."
        )
    else:
        try:
            props_model = PlayerPropsModel().fit(logs)
            print(props_model.report.summary_line())
            # The by-TOI correction is applied only because — and only while
            # — the recorded experiment verdict says it won the price-based
            # backtest on both measured windows. The pooled correction
            # improved calibration and lost the backtest, so it is not here.
            # The decision is read from disk rather than asserted in code, so
            # the card's configuration is auditable against the experiment
            # that made it.
            corrections = None
            if ships("by_toi", output_dir=outputs):
                corrections = load_current_corrections(processed_dir=processed)
                print(f"Corrections in force: {corrections.describe()}.")
            else:
                print(
                    "No correction is in force: the recorded experiment "
                    "verdict does not ship one."
                )
            # Schedule history reaches the props pricer only while the
            # recorded experiment verdict ships the adjustment. Without it,
            # every side prices as rested — the un-tested policy is the one
            # that never moves a price.
            props_history = (
                games if ships("props_b2b", output_dir=outputs) else None
            )
            rosters = current_rosters(raw_dir=raw)
            if rosters:
                print(
                    f"Rosters: {len(rosters)} players across "
                    f"{len(set(rosters.values()))} clubs decide which side "
                    "each player is on."
                )
            else:
                print(
                    "No rosters are cached, so each player's side comes from "
                    "his last cached game. In October that is last season's "
                    "club for everyone who moved, and those props produce no "
                    "opinion. Run scripts/fetch_nhl_data.py."
                )
            # Goalie saves on the game-context model (Cooper, 2026-10-20):
            # tonight's two teams' shot rates, home ice and the rink, read
            # from the completed games.
            saves_inputs = SavesInputs.for_card(games, logs)
            if saves_inputs is None:
                print(
                    "::warning::The completed games carry no shot counts, so "
                    "goalie saves are priced on the props model's own mean."
                )
            else:
                print(
                    "Goalie saves: priced on the game-context model "
                    f"({len(saves_inputs.rates.shots_against)} teams' shot rates)."
                )
            # Tonight's posted lines (Cooper, 2026-10-21): who is out, each
            # skater's line and unit, and the hole an absence leaves.
            lineups = tonight_lineups(
                processed, moment.astimezone(LEAGUE_TIMEZONE).date().isoformat(), logs,
                birth_dates=current_birth_dates(raw_dir=raw),
                # Players Cooper reports out tonight (2026-12-07) leave the
                # posted lines, so they count in the team layer too.
                reported_out=set(reported_out_aliases(
                    moment.astimezone(LEAGUE_TIMEZONE).date().isoformat()
                )),
            )
            print(f"Lineups: {lineups.describe()}.")
            props_model.game_factors = crews
            props_model.scoring_env = scoring_env.props_multipliers(
                environment, getattr(props_model, "team_form", None)
            )
            environment_report["props"] = dict(props_model.scoring_env)
            if props_model.scoring_env:
                print(
                    "Scoring environment on props: "
                    + ", ".join(f"{s} x{f:.3f}" for s, f in sorted(props_model.scoring_env.items()))
                    + "."
                )
            prop_probabilities, unresolved = price_props(
                priceable,
                props_model,
                corrections=corrections,
                team_names=team_names,
                history=props_history,
                rosters=rosters,
                saves=saves_inputs,
                lineups=lineups,
            )
            probabilities.update(prop_probabilities)
            unresolved_names.update(unresolved)
            if lineups.out_tonight:
                preview = ", ".join(sorted(lineups.out_tonight)[:12])
                print(
                    f"{len(lineups.out_tonight)} priced player(s) are not in "
                    f"their club's posted lines tonight and get no opinion: {preview}"
                    + (" ..." if len(lineups.out_tonight) > 12 else "")
                )
            if props_model.ambiguous_names:
                print(
                    f"{len(props_model.ambiguous_names)} name(s) are shared by "
                    "two priced players and resolve to neither."
                )
            # PrizePicks hits lines (Cooper, 2026-11-04, "Add as lines
            # only"): priced into a map of their own that is never merged
            # into `probabilities`, so no PrizePicks line can become a
            # selection, a stake or a frozen opinion.
            # A failure here is the list's alone: it never blocks the card.
            if hits_lines_frame is not None:
                try:
                    hits_lines_probabilities, _ = price_props(
                        hits_pricing_frame(
                            hits_lines_frame,
                            day=moment.astimezone(LEAGUE_TIMEZONE).date().isoformat(),
                        ),
                        props_model,
                        corrections=corrections,
                        team_names=team_names,
                        history=props_history,
                        rosters=rosters,
                        saves=saves_inputs,
                        lineups=lineups,
                    )
                except Exception as exc:  # noqa: BLE001 — a list, never a blocker
                    print(f"::warning::The PrizePicks hits lines could not be priced: {exc}")
        except (KeyError, ValueError) as exc:
            blockers.append(f"The props model could not be fitted: {exc}")

    team_ratings, ratings_detail = "", ""
    # Cooper, 2026-11-11: "focus on games with elite goalies/great defenses".
    # Filled once tonight's starters are in the team table; empty, a
    # game-total under is not listed (gameday_card.STRONG_DEFENCE_REASON).
    strong_defence_clubs: set[str] = set()
    team_factors: list[dict] = []
    team_lineups: list[dict] = []
    if games.empty:
        blockers.append(
            "No team games on disk, so no team market can be priced."
        )
    else:
        try:
            team_model = TeamModel().fit(games)
            team_model_games = games
            print(team_model.report.summary_line())
            # Cooper's decision of 2026-10-05: the team markets are priced on
            # the site's xG ratings. A missing or stale ratings file falls
            # back to goals, which Gameday Refresh records as a degraded run.
            team_ratings, ratings_detail = apply_xg_ratings(team_model, games, processed)
            if team_ratings == "xg":
                print(f"Team ratings: {ratings_detail}.")
            else:
                print(f"::warning::{ratings_detail}; the team markets are priced on goals.")
            # Schedule history reaches the team pricer only while the
            # recorded verdict ships the adjustment — the same door the props
            # side reads, because a policy the verdict file has withdrawn
            # must actually be withdrawn, not merely reported as off while
            # the factors keep applying.
            team_history = (
                games if ships("team_b2b", output_dir=outputs) else None
            )
            # The team table at each layer, for the game pages' breakdown
            # (factor_breakdown, 2026-10-26): rated, then tonight's lineup,
            # then tonight's starters.
            rated_teams = dict(getattr(team_model, "teams", {}))
            # Tonight's dressed skaters against the club's usual eighteen,
            # on each skater's offensive rating (`lineups`, 2026-10-25): a
            # missing star takes attack off, one back puts it on.
            # Off from 2026-11-09 to 2026-12-07 (`lineups.TEAM_LINEUP_LAYER_ON`);
            # back on at Cooper's word. When off, the factors are still printed.
            if not TEAM_LINEUP_LAYER_ON:
                for club, factor in sorted(lineups.attack_factors.items()):
                    if factor != 1.0:
                        print(f"{club}: lineup attack x{factor:.3f} not applied (layer off).")
                for club, factor in sorted(lineups.defence_factors.items()):
                    if factor != 1.0:
                        print(f"{club}: lineup defence x{factor:.3f} not applied (layer off).")
            for club, factor in sorted(lineups.attack_factors.items()):
                rate = team_model.teams.get(club)
                if not TEAM_LINEUP_LAYER_ON or rate is None or factor == 1.0:
                    continue
                team_model.teams[club] = dataclasses.replace(rate, attack=rate.attack * factor)
                out = ", ".join(lineups.absent.get(club, [])) or "nobody usual"
                print(f"{club}: attack x{factor:.3f} for tonight's lineup ({out} out).")
            # The defensive half (2026-10-26): each dressed skater's on-ice xG
            # against relative to his team, from the shift charts.
            for club, factor in sorted(lineups.defence_factors.items()):
                rate = team_model.teams.get(club)
                if not TEAM_LINEUP_LAYER_ON or rate is None or factor == 1.0:
                    continue
                team_model.teams[club] = dataclasses.replace(rate, defence=rate.defence * factor)
                print(f"{club}: defence x{factor:.3f} for tonight's lineup.")
            lineup_teams = dict(getattr(team_model, "teams", {}))
            # For the game pages (2026-12-08): who each club is missing and
            # what the layer did, as applied (1.0 when the layer is off).
            for club in sorted(set(lineups.attack_factors) | set(lineups.defence_factors) | set(lineups.absent)):
                team_lineups.append({
                    "club": club,
                    "attack": round(lineups.attack_factors.get(club, 1.0), 4) if TEAM_LINEUP_LAYER_ON else 1.0,
                    "defence": round(lineups.defence_factors.get(club, 1.0), 4) if TEAM_LINEUP_LAYER_ON else 1.0,
                    "absent": list(lineups.absent.get(club, [])),
                })
            # Tonight's listed starter in place of the team's goalies
            # together (Cooper, 2026-10-25), from Daily Faceoff's listing.
            for line in apply_starters(
                team_model, processed,
                _listed_starters(processed, moment, team_names, logs),
                birth_dates=current_birth_dates(raw_dir=raw),
                day=moment.astimezone(LEAGUE_TIMEZONE).date().isoformat(),
            ):
                print(line)
            goalie_teams = dict(getattr(team_model, "teams", {}))
            strong_defence_clubs = strong_defences(goalie_teams)
            if not TEAM_GOALIE_LAYER_ON and hasattr(team_model, "teams"):
                # Off from 2026-12-08 (`team_ratings.TEAM_GOALIE_LAYER_ON`):
                # the starter still picks the strong defences above, but the
                # team prices go back to the table before the starters.
                team_model.teams.clear()
                team_model.teams.update(lineup_teams)
                goalie_teams = dict(lineup_teams)
                print("Starting goalies: not applied to team prices (layer off since 2026-12-08).")
            print(
                "Defences in the league's better half tonight (starter included): "
                + (", ".join(sorted(strong_defence_clubs)) or "none")
            )
            team_model.game_factors = crews
            # PostHockey's pre-game win probability (Cooper, 2026-10-25),
            # from scripts/fetch_posthockey_pregame.py: the moneyline moves
            # half way to it, the total stays. A game it has not priced
            # moves nothing.
            team_model.pregame_targets = posthockey.tonight_targets(
                processed, moment.astimezone(LEAGUE_TIMEZONE).date().isoformat()
            )
            # The weight is refitted every card on the blended games that
            # have settled (Cooper, 2026-11-10, "All"), shrunk toward 0.5.
            try:
                blend_fit = posthockey.fit_blend_weight(
                    processed, games, team_names,
                    before=moment.astimezone(LEAGUE_TIMEZONE).date().isoformat(),
                )
            except Exception as exc:  # noqa: BLE001 - the prior stands, never a blocker
                print(f"::warning::The PostHockey blend weight could not be fitted ({exc}).")
                blend_fit = posthockey.fit_blend_weight(
                    processed, games.iloc[0:0], {}, before="", ledger=pd.DataFrame()
                )
            team_model.pregame_weight = blend_fit["weight"]
            outputs.mkdir(parents=True, exist_ok=True)
            (outputs / posthockey.BLEND_REPORT_JSON).write_text(
                json.dumps(blend_fit, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
            (outputs / posthockey.BLEND_REPORT_MD).write_text(
                posthockey.render_blend_report(blend_fit), encoding="utf-8"
            )
            print(
                f"PostHockey pre-game: {len(team_model.pregame_targets)} game(s) "
                f"blended {team_model.pregame_weight:.1%} toward its win probability "
                f"(fitted on {blend_fit['games']} settled game(s), best {blend_fit['raw']:.2f}, "
                f"shrunk toward {posthockey.BLEND_WEIGHT})."
            )
            # The league's scoring environment on the expected total.
            team_model.environment = scoring_env.team_multiplier(environment, team_model)
            environment_report["team_total"] = team_model.environment
            print(f"Scoring environment on team totals: x{team_model.environment:.3f}.")
            team_probabilities, unresolved = price_team_markets(
                priceable, team_model, team_names=team_names,
                history=team_history,
                # Rest and travel are not the back-to-back verdict's: they
                # read every completed game (Cooper, 2026-10-21).
                schedule_history=team_model_games,
            )
            probabilities.update(team_probabilities)
            unresolved_names.update(unresolved)
            # Where each game's number comes from, layer by layer, for the
            # public game pages. Reads the model; changes no price.
            # A breakdown that cannot be built leaves the pages without it
            # and never costs the card.
            try:
                team_factors = slate_breakdowns(
                    priceable, team_model, team_names=team_names,
                    rated=rated_teams, lineup=lineup_teams, goalies=goalie_teams,
                    # Form is already divided out when the layer is off.
                    form=ratings_form(processed) if TEAM_FORM_LAYER_ON else {},
                    history=team_history, schedule_history=team_model_games,
                )
            except Exception as exc:  # noqa: BLE001 - descriptive only
                print(f"::warning::The game-page breakdown was not built: {exc}")
                team_factors = []
            # Each blended game's own number and target, for the next
            # cards' weight fit. A reproduction records nothing.
            if not args.now:
                recorded = posthockey.record_blend(
                    processed, team_factors, team_model.pregame_targets,
                    team_model.pregame_weight, moment.isoformat(),
                )
                print(f"PostHockey blend record: {recorded} new game(s).")
        except (KeyError, ValueError) as exc:
            blockers.append(f"The team model could not be fitted: {exc}")

    outputs.mkdir(parents=True, exist_ok=True)
    (outputs / scoring_env.REPORT_JSON).write_text(
        json.dumps(environment_report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    (outputs / scoring_env.REPORT_MD).write_text(
        scoring_env.render_card_report(environment_report), encoding="utf-8"
    )

    if unresolved_names:
        preview = ", ".join(sorted(unresolved_names)[:8])
        print(
            f"{len(unresolved_names)} name(s) could not be resolved and "
            f"produced no selection: {preview}"
            + (" ..." if len(unresolved_names) > 8 else "")
        )
        print(
            "A fuzzy match would produce a confident price for a bet nobody "
            "placed, on a row that looks exactly like a correct one."
        )

    # Freeze today's opinions before anything else can reprice them. The
    # forward ledger settles these rows against the boxscore later; a
    # snapshot that already exists for today stands untouched, because the
    # card's first opinion of the day is the one that counts.
    snapshot_day = moment.astimezone(LEAGUE_TIMEZONE).date().isoformat()
    # Line movement since the day's first card (Cooper, 2026-10-21): a
    # later run moves each opinion half way with the books, at most five
    # points. The first card of the day has nothing to compare with.
    moves = movement(opening_snapshot(archive_dir, snapshot_day), prices, selection_key)
    probabilities, moved = apply_movement(probabilities, moves)
    print(f"Line movement since the first card: {moved} opinion(s) moved with the books.")
    frozen: dict[str, object] = {}
    written = write_snapshot(
        prices,
        probabilities,
        key_for=selection_key,
        verdicts_line=describe_verdicts(output_dir=outputs),
        snapshot_date=snapshot_day,
        now=moment,
        archive_dir=archive_dir,
        tally=frozen,
        late_markets=GAME_BY_GAME_MARKETS,
    )
    withheld = (
        f"{frozen['started']} priced row(s) for games already under way and "
        f"{frozen['unconfirmed']} with an unconfirmable start were not frozen"
    )
    if frozen.get("state") == "frozen":
        print(f"Priced snapshot frozen: {written} ({frozen['frozen']} row(s)); {withheld}.")
    elif frozen.get("state") == "added":
        print(
            f"A priced snapshot for {snapshot_day} already stands; "
            f"{frozen['frozen']} row(s) added to it for late markets "
            f"({', '.join(sorted(GAME_BY_GAME_MARKETS))}) in games it held "
            f"none of that market for; {withheld}."
        )
    elif frozen.get("state") == "nothing_to_freeze" and stale:
        print(
            f"No snapshot was frozen for {snapshot_day}: the staged prices "
            "are too old to use, so none was priced. A later run today with "
            "fresh prices can still freeze the day's first opinion."
        )
    elif frozen.get("state") == "nothing_to_freeze" and prices.empty:
        print(
            f"No snapshot was frozen for {snapshot_day}: there were no prices. "
            "A later run today can still freeze the day's first opinion."
        )
    elif frozen.get("state") == "nothing_to_freeze":
        print(
            f"No snapshot was frozen for {snapshot_day}: the slate has prices "
            f"and no priced row could be frozen ({withheld}). A later run "
            "today can still freeze the day's first opinion."
        )
    else:
        print(
            f"A priced snapshot for {snapshot_day} already stands; the first "
            "opinion of the day is the one that settles."
        )

    # The card learns from its own results (Cooper, 2026-10-28), after the
    # snapshot is frozen so the ledger keeps the model's own opinions:
    # each market's settled opinions say how far its disagreement with the
    # book has been worth trusting (`self_learning`).
    trust = fit_trust(load_ledger_for_learning(processed / LEDGER_FILENAME))
    # The points parlay learns on the model's own chances (as the ledger
    # froze them), so it keeps them before the trust is applied.
    model_probabilities = dict(probabilities)
    probabilities, learned = apply_trust(probabilities, prices, trust, key_for=selection_key)
    save_learning_report(trust, outputs, generated_at=moment.isoformat())
    print(
        f"Learned from settled results: {learned} opinion(s) adjusted across "
        f"{sum(':' not in m for m in trust)} market(s), each side apart"
        + "".join(f"; {m} w={t.w:.2f} a={t.a:+.2f}" for m, t in sorted(trust.items()))
        + "."
    )

    # What tells a blocked card that is a fault from one that is not
    # (`why_nothing_to_card`): what the policy allowlists, and how many
    # regular-season games are still to be played on this league day.
    # Gameday Refresh used to read only this script's exit, 0 on every
    # blocked card, so a card blocked because the board priced 7 of 8 games
    # published a clean status and the 15:00 backup stood down. A policy that
    # did not load, or a schedule cache with holes, cannot vouch for anything,
    # so each is passed as None and the block stays a fault.
    allowlisted = (
        None if policy.blockers
        else policy.allowed_markets(odds_api.PROVIDER_NAME)
    )
    still_to_play: int | None = None
    if schedule_complete:
        still_to_play = sum(
            1
            for (day, _home, _away), start in starts.items()
            if day == snapshot_day and not _under_way(start, moment)
        )
    # A saves stake goes only on tonight's listed starter (2026-10-14: the
    # card staked Jake Oettinger the night Casey DeSmith was confirmed).
    starters = load_starters(processed, now=moment)
    if starters.unknown:
        print(f"Starting goalies: {starters.unknown} Every saves stake is withheld.")
    else:
        print(
            f"Starting goalies: {len(starters.listings)} team listing(s), "
            f"fetched {starters.retrieved_at}."
        )
    # Stakes sized by each market's measured closing-line value (Cooper,
    # 2026-11-10). The table is aggregate only, written by the last run's
    # CLV step; a missing or stale one moves no stake.
    clv_table, clv_note = load_clv_table(processed, now=moment)
    print(
        f"Closing-line staking: {len(clv_table['markets'])} market(s) measured."
        if clv_table else f"Closing-line staking: {clv_note}"
    )
    card = build_card(
        prices,
        probabilities,
        eligibility=eligibility,
        blockers=blockers,
        now=moment,
        unresolved_names=sorted(unresolved_names),
        allowlisted_markets=allowlisted,
        scheduled_games=still_to_play,
        goalie_starters=starters,
        clv_table=clv_table,
        clv_note=clv_note,
        strong_defence=lambda home, away: all(
            resolve_team(team, team_names) in strong_defence_clubs for team in (home, away)
        ),
    )
    card.team_ratings = team_ratings
    card.team_factors = team_factors
    card.team_lineups = team_lineups
    if team_ratings == "goals":
        # The reason (a path, a date) is printed above, not carried on the
        # card, so a reproduced card stays byte-identical.
        card.notes.append(
            "Team markets were priced on the goals ratings: the xG ratings "
            "file was missing or not built through the latest game."
        )
    # Stat sides (Cooper, 2026-10-10): who the model expects to win each
    # game, read off the same probability map the card priced from. A list
    # beside the card, never a selection: nothing above is touched by it.
    sides = build_stat_sides(
        priceable, probabilities, now=moment, best_bets=card.best_bets, day=snapshot_day,
    )
    card.stat_sides_built = True
    card.stat_sides = sides.rows
    card.stat_sides_removed_by_guard = sides.removed_by_guard
    card.stat_sides_without_opinion = sides.without_opinion
    hits = build_hits_lines(
        hits_lines_frame, hits_lines_probabilities, now=moment, day=snapshot_day,
    )
    card.hits_lines_built = True
    card.hits_lines_fetched = hits.fetched
    card.hits_lines = hits.rows
    card.hits_lines_removed_by_guard = hits.removed_by_guard
    card.hits_lines_without_opinion = hits.without_opinion
    print(
        f"PrizePicks hits lines for {snapshot_day}: {len(hits.rows)} listed, "
        f"{hits.removed_by_guard} under way or unconfirmed, "
        f"{hits.without_opinion} without an opinion"
        + ("" if hits.fetched else " (no lines file this run)") + "."
    )
    print(
        f"Stat sides for {snapshot_day}: {len(sides.rows)} game(s), "
        f"{sides.removed_by_guard} under way or unconfirmed, "
        f"{sides.without_opinion} without a two-sided opinion."
    )
    # Cooper's Due List: an unstaked list he picks from, built every game
    # day from the logs, the rosters and the schedule alone, so it publishes
    # with "not posted" prices on a night the card is blocked for prices. It
    # touches no best bet, stake, verdict or frozen opinion above. Each row
    # carries its band's measured record, read from the committed backtest.
    card.drought_built = True
    card.drought_headline = backtest_headline(outputs, fallback=OUTPUTS_DIR)
    try:
        drought = build_drought_list(
            logs=logs,
            rosters=current_rosters(raw_dir=raw),
            starts=starts,
            prices=priceable,
            team_names=team_names,
            day=snapshot_day,
            now=moment,
            records=cell_records(outputs, fallback=OUTPUTS_DIR),
            probabilities=probabilities,
        )
    except (KeyError, ValueError) as exc:
        from nhl_betting_lab.drought_rule import DroughtList

        drought = DroughtList(day=snapshot_day, notes=[f"The Due List could not be built: {exc}"])
        print(f"::warning::The Due List could not be built: {exc}")
    # Tonight's context on each row (Cooper, 2026-10-31): his posted line and
    # power-play unit and how they moved, the goalie he faces, and a player his
    # club's posted lines leave out taken off the list and named.
    try:
        drought.rows, not_dressing = annotate_due_list(
            drought.rows, processed=processed, day=snapshot_day, now=moment,
            logs=logs, team_names=team_names,
        )
        drought.notes.extend(not_dressing)
    except (KeyError, ValueError, OSError) as exc:
        print(f"::warning::The Due List's lines and goalies could not be read: {exc}")
    card.drought_rows = drought.rows
    card.drought_unresolved = drought.unresolved
    card.drought_notes = list(drought.notes)
    # The Monday scorecard (Cooper, 2026-10-31): last week's and the season's
    # record, read from the settled ledger, on the card every Monday.
    if datetime.fromisoformat(snapshot_day).weekday() == 0:
        try:
            card.due_scorecard = render_scorecard(
                build_scorecard(load_ledger(processed), snapshot_day)
            )
        except (KeyError, ValueError, OSError) as exc:
            print(f"::warning::The Due List scorecard could not be built: {exc}")
        # The layer scorecard (Cooper, 2026-11-10): the weekly Layer Scoring
        # run's verdict on each model layer, restored by Gameday Refresh.
        try:
            card.layer_scorecard = render_layer_scorecard(load_layer_scorecard(outputs), snapshot_day)
        except (KeyError, ValueError, TypeError, OSError) as exc:
            print(f"::warning::The layer scorecard could not be rendered: {exc}")
    # Last night's best bets and the season line, at the top of the card
    # (Cooper, 2026-12-08). Soft: no card history means no recap.
    try:
        cards = pick_timing.card_history(Path("."), args.card_feed) if args.card_feed else []
        forward = load_forward_ledger(processed)
        recap = build_last_night(
            cards, today=snapshot_day, ledger=forward,
            logs=logs, games=games, team_names=team_names,
        )
        try:
            recap["parlay"] = last_night_parlay(
                load_parlay_legs(processed), today=snapshot_day, ledger=forward,
                logs=logs, games=games, team_names=team_names,
            )
        except Exception as exc:  # noqa: BLE001 - the parlay recap is a report
            print(f"::warning::Last night's parlay recap could not be built: {exc}")
        # Last night's Due List and Hot List (Cooper, 2026-12-09, "all 4").
        lists = []
        for name, dirname, bars in (("Due List", "drought_list", True), ("Hot List", "hot_list", False)):
            try:
                found = last_night_list(processed / dirname, name=name, today=snapshot_day, logs=logs,
                                        games=games, team_names=team_names, current_bars=bars)
            except Exception as exc:  # noqa: BLE001 - a list recap is a report
                print(f"::warning::Last night's {name} recap could not be built: {exc}")
                found = None
            if found:
                lists.append(found)
        recap["lists"] = lists
        card.last_night = render_last_night(recap)
    except Exception as exc:  # noqa: BLE001 - a report must never stop the card
        print(f"::warning::Last night's recap could not be built: {exc}")
    # Late scratches (Cooper, 2026-12-09, "all 4"): a prop best bet an
    # earlier card today listed whose player is now out. Soft: a report.
    try:
        history = pick_timing.card_history(Path("."), args.card_feed) if args.card_feed else []
        tonight_keys = [
            pick_timing.pick_key(snapshot_day, {
                "home_team": c.home_team, "away_team": c.away_team, "market": c.market,
                "player": c.player, "selection": c.selection, "line": c.line,
            })
            for c in card.best_bets
        ]
        scratched = find_late_scratches(
            history, today=snapshot_day, lineups=lineups, team_names=team_names,
            reported_out=reported_out_aliases(snapshot_day), still_listed=tonight_keys,
        )
        card.late_scratches = render_late_scratches(scratched)
        if scratched:
            print(f"Late scratches: {', '.join(r['player'] for r in scratched)}.")
    except Exception as exc:  # noqa: BLE001 - a report must never stop the card
        print(f"::warning::Late scratches could not be checked: {exc}")
    if drought.removed_by_guard:
        card.drought_notes.append(
            f"{drought.removed_by_guard} qualifier(s) are not listed: their game has started or "
            "its start could not be confirmed."
        )
    print(
        f"Due List for {snapshot_day}: {len(drought.rows)} row(s), "
        f"{sum(1 for r in drought.rows if r['american_odds'] is None)} with no price posted, "
        f"{len(drought.unresolved)} unresolved name(s)."
    )
    save_site_list(
        outputs / SITE_LIST_FILENAME,
        site_payload(drought, card.drought_headline, card.generated_at),
    )
    # Cooper's Hot List (2026-11-19): the Due List's opposite, unstaked, on
    # the same logs, rosters, schedule and staged prices.
    card.hot_built = True
    try:
        hot = build_hot_list(logs=logs, rosters=current_rosters(raw_dir=raw), starts=starts, prices=priceable,
                             team_names=team_names, day=snapshot_day, now=moment, probabilities=probabilities)
    except (KeyError, ValueError) as exc:
        from nhl_betting_lab.drought_rule import DroughtList

        hot = DroughtList(day=snapshot_day, notes=[f"The Hot List could not be built: {exc}"])
        print(f"::warning::The Hot List could not be built: {exc}")
    card.hot_rows, card.hot_unresolved, card.hot_notes = hot.rows, hot.unresolved, list(hot.notes)
    if hot.removed_by_guard:
        card.hot_notes.append(f"{hot.removed_by_guard} qualifier(s) are not listed: their game has started or "
                              "its start could not be confirmed.")
    print(f"Hot List for {snapshot_day}: {len(hot.rows)} row(s), "
          f"{sum(1 for r in hot.rows if r['american_odds'] is None)} with no price posted.")
    save_hot_list(outputs / HOT_SITE_LIST_FILENAME, hot_site_payload(hot, card.generated_at))
    # Cooper's daily points parlay (2026-11-27): one player per game, the
    # best model chance of a point. A list; it changes nothing above.
    # Cooper, 2026-11-28: "if someone is due or you just have a feeling" --
    # a Due or Hot List player with a real chance is preferred in his game.
    # Cooper, 2026-12-01: "make sure the points parlay is learning from past
    # results and adjusting" -- recalibrated on the settled ledger and on its
    # own graded legs, every card.
    parlay_learning = learn_parlay(load_ledger_for_learning(processed / LEDGER_FILENAME), processed, before=snapshot_day)
    parlay = build_points_parlay(
        priceable, model_probabilities, now=moment, day=snapshot_day, stat_sides=sides.rows,
        featured=parlay_featured(drought.rows, hot.rows), learning=parlay_learning,
        # Cooper, 2026-12-03: "bo horvat isnt playing" -- nobody listed out,
        # injured or a game-time decision, or missing from posted lines.
        availability=tonight_availability(processed, snapshot_day),
        # Cooper, 2026-12-22: every top-six or PP1 skater without a point in
        # his last 3 games for his club goes in the parlay too.
        slumping=pointless_streaks(logs, snapshot_day),
    )
    card.points_parlay_legs = parlay.legs
    card.points_parlay_learning = parlay_learning.payload()
    if not (args.now and processed.resolve() == PROCESSED_DIR.resolve()):
        record_legs(processed, snapshot_day, parlay.legs, ruled_out=parlay.ruled_out)
    card.points_parlay_missing = parlay.missing_games
    card.points_parlay_removed_by_guard = parlay.removed_by_guard
    print(f"Points parlay for {snapshot_day}: {len(parlay.legs)} leg(s), "
          f"{len(parlay.missing_games)} game(s) without one.")
    if args.now and processed.resolve() == PROCESSED_DIR.resolve():
        # The real ledger's own rule (see the archive above): a reproduction
        # of a past night must not write a dated list into the real record.
        print("A reproduction records no Due List in the real processed directory: it is not tonight's.")
    else:
        print(f"Due List: {record_list(drought.rows, snapshot_day, processed_dir=processed)}")
        # The Hot List is recorded the same way (Cooper, 2026-12-09, "all 4"),
        # so the next morning's card can say how it did. It has no ledger.
        print("Hot List: " + record_list(hot.rows, snapshot_day, processed_dir=processed,
                                         dirname="hot_list", ledger_filename=None))
    paths = save_card(card, output_dir=outputs)
    print(card.summary_line())
    if not card.card_generated:
        print(
            f"Not a fault: {card.nothing_to_card}"
            if card.nothing_to_card
            else "This block is a fault, not the policy's decision or an "
            "empty day: Gameday Refresh records the run as degraded, and the "
            "15:00 backup does not stand down for it."
        )
    if card.quarantined:
        print(
            f"Puck-drop guard removed {len(card.quarantined)} selection(s) "
            f"and {card.stake_removed_by_guard:g} unit(s) of stake."
        )
    for name, path in paths.items():
        print(f"  {name}: {path}")
    print(
        "No bet was placed, no policy was edited, no market was allowlisted, "
        "and no price was invented."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
