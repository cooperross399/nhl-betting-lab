"""Team ratings on expected goals and goaltending, read from a file.

Cooper decided on 2026-10-05 that the card's team markets are priced on the
same model as the public site: the fitted goals `TeamModel` keeps its league
rate, home advantage, overtime rate and back-to-back factors, and its attack
and defence become recent xG for and against, times a finishing factor and a
goaltending (GSAx) factor. That is the `xg_luck` stack of the shadow
measurement, which beat the goals ratings on every outcome column of the
first walk-forward run.

The ratings are built by `scripts/run_shadow_stats.py --tables-only` into
`data/processed/shadow_team_ratings.json` (`shadow.measurement.xg_team_ratings`).
This module only reads that file, so nothing on the card's path imports the
shadow package (tests/test_the_shadow_model_cannot_reach_the_card.py). Props
are untouched.

Since 2026-10-21 (Cooper: "i want it to affect the model") the file is built
on PostHockey's shooter-adjusted xG with GSAx(sh) (`xg_shooter_gsax`) and
carries each team's own home ice (`home_ice`, a log deviation from the
league's), which this module sets as `TeamModel.home_ice`. Priced on the
bought team markets the same day it did not pass the switch rule written
before the test (docs/team_variants_decision_rule.md); it ships on his word.
From the same date each team's attack and defence also carry its last-five
form (Cooper, 2026-10-21: factored in, not relied on), already multiplied in
by the builder and published beside them as `form`.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

from nhl_betting_lab.models.team_model import TeamModel, TeamRates

#: Beside the processed tables.
RATINGS_FILE = "shadow_team_ratings.json"

#: The first league day whose frozen team-market opinions were priced on these
#: ratings. Team-market ledger rows frozen before it were priced on goals, and
#: the forward report sets them aside (Cooper's "full switch", 2026-10-05:
#: the 2027-04-25 verdict on team markets covers xG games only).
XG_RATINGS_FROM = "2026-10-06"

#: The first league day whose frozen team-market opinions were priced on
#: PostHockey's shooter-adjusted xG with GSAx(sh) and each team's own home ice
#: (Cooper, 2026-10-21: "i want it to affect the model"). The 2027-04-25
#: verdict on team markets covers these games only; rows frozen earlier are
#: set aside, as the xG switch set aside the goals rows.
TEAM_RATINGS_FROM = "2026-10-22"


def apply_xg_ratings(model: TeamModel, games: pd.DataFrame, processed: Path) -> tuple[str, str]:
    """Rate `model`'s teams on the xG ratings file, in place.

    Returns ("xg", detail) when applied, or ("goals", reason) when the file
    is missing, unreadable, or was not built through the latest
    regular-season game `games` holds; the model then keeps its goals
    ratings. A team the file does not rate keeps its goals rating.
    """
    path = Path(processed) / RATINGS_FILE
    try:
        ratings = json.loads(path.read_text(encoding="utf-8"))
        teams = ratings["teams"]
        through = str(ratings["last_game_date"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return "goals", f"{RATINGS_FILE} could not be read ({exc})"
    regular = games[pd.to_numeric(games["game_type"], errors="coerce") == 2]
    latest = str(regular["date"].max())[:10] if not regular.empty else ""
    if through != latest:
        return "goals", f"{RATINGS_FILE} runs through {through}, the game history through {latest}"
    try:
        home_ice = {str(t): float(v) for t, v in (ratings.get("home_ice") or {}).items()}
    except (AttributeError, TypeError, ValueError) as exc:
        return "goals", f"{RATINGS_FILE} carries an unreadable home_ice ({exc})"
    form = ratings.get("form") if isinstance(ratings.get("form"), dict) else {}
    for team, rate in teams.items():
        current = model.teams.get(team)
        attack, defence = float(rate["attack"]), float(rate["defence"])
        if not TEAM_FORM_LAYER_ON:
            # The builder multiplied last-five form in; divide it back out.
            f = form.get(team) or {}
            attack /= float(f.get("attack", 1.0) or 1.0)
            defence /= float(f.get("defence", 1.0) or 1.0)
        model.teams[team] = TeamRates(
            team=team,
            games=current.games if current else 0,
            attack=attack,
            defence=defence,
        )
    model.home_ice = home_ice
    variant = str(ratings.get("variant", ""))
    stat = (
        "shooter-adjusted expected goals plus goaltending"
        if variant == "xg_shooter_gsax"
        else "expected goals plus goaltending and finishing"
    )
    home = f", each team's own home ice ({len(home_ice)} teams)" if home_ice else ""
    if form and TEAM_FORM_LAYER_ON:
        home += f", last-{ratings.get('form_games', 5)} form ({len(form)} teams)"
    elif form:
        home += ", last-five form off (2026-12-08)"
    return "xg", f"{stat}{home}, {len(teams)} teams, through {through}"


#: A starter's goaltending factor is read inside this range, so one hot or
#: cold record cannot dominate a team's defence.
STARTER_FACTOR_RANGE = (0.85, 1.15)

#: PostHockey's goalie age curve (its goalie-forecast writeup, read
#: 2026-10-25): the expected save talent at an age, in logits, positive the
#: better, read off its published points and joined by straight lines;
#: ages outside 20-40 read as the nearest end. A goalie gets it in
#: proportion to how much of his factor is his own record.
GOALIE_AGE_CURVE = (
    (20.0, -0.037), (24.0, 0.031), (28.0, -0.001), (31.0, -0.006), (35.0, -0.040), (40.0, -0.094),
)


def goalie_age_term(age: float) -> float:
    points = GOALIE_AGE_CURVE
    if age <= points[0][0]:
        return points[0][1]
    for (a0, t0), (a1, t1) in zip(points, points[1:]):
        if age <= a1:
            return t0 + (t1 - t0) * (age - a0) / (a1 - a0)
    return points[-1][1]


def _age_on(born: str, day: str) -> float | None:
    try:
        b = [int(x) for x in str(born)[:10].split("-")]
        d = [int(x) for x in str(day)[:10].split("-")]
    except (TypeError, ValueError):
        return None
    return (d[0] - b[0]) + ((d[1] - b[1]) * 30.5 + (d[2] - b[2])) / 365.25


#: Whether tonight's listed starter replaces a club's goaltending in the TEAM
#: markets' prices. Off from 2026-12-08 (Cooper: "all 6", on a proposal that
#: said a layer that keeps losing comes off): NOT a defect fix. Layer Scoring
#: run 48080447467 (settled live picks, 2026-10-22 to 2026-12-06) had it cost
#: population B -35.3u over the 336 wagers it changed (halves +2.9u / -38.2u)
#: and the staked bets -6.4u; the 2026-11-09 run had -29.6u (+2.9 / -32.6).
#: Every interval spans zero: no demonstrated edge either way. The starter is
#: still applied where the card reads defences (the game-total under's
#: strong-defence check) and still decides the saves stake; only the team
#: prices stop moving on it. Flip to True to restore it.
TEAM_GOALIE_LAYER_ON = False

#: Last-five team form on the team markets: off from 2026-12-08 (Cooper,
#: "all 5": a layer that keeps losing comes off). Layer Scoring on the PR's
#: run 48089744832, settled live picks 2026-10-22 to 12-06, population B:
#: full form -6.7u over 615, half strength +5.3u over 535, a quarter -5.7u
#: over 555, none +19.7u over 594; taking it out gains 26.5u over the 513
#: wagers it changed (halves +10.6 / -37.1) and 4.9u on the staked bets.
#: Every interval spans zero: no demonstrated edge either way. The ratings
#: file still carries `form`; `apply_xg_ratings` divides it back out. Props
#: keep their own last-five form (+21.0u on the staked bets in that run).
TEAM_FORM_LAYER_ON = False


def apply_starters(
    model: TeamModel,
    processed: Path,
    starters: dict[str, int | None],
    *,
    birth_dates: dict[int, str] | None = None,
    day: str = "",
) -> list[str]:
    """Swap each team's goaltending for tonight's starter's, in place.

    Cooper, 2026-10-25 (PostHockey prices the listed goalie, not the
    team's goalies together). `starters` maps a club to its listed starter's
    NHL id, or None for a listed goalie this lab has no id for. The ratings
    file's `team_goalie` is the goaltending inside each team's defence; it is
    divided out and the starter's own factor (`goalies`, his GSAx(sh) record
    regressed toward `unseen_goalie`) multiplied in. A goalie with no record
    gets `unseen_goalie`, a little below average. With `birth_dates` and
    `day`, a goalie's age moves his factor along `GOALIE_AGE_CURVE`, by the
    share of it that is his own record (`goalie_games` against
    `goalie_shrinkage_games`); a logit of save talent is read as the same
    proportion of goals. A club with no listing, or a file without the goalie
    tables, is left as it was. Returns one line per club moved.
    """
    try:
        ratings = json.loads((Path(processed) / RATINGS_FILE).read_text(encoding="utf-8"))
        team_goalie = {str(k): float(v) for k, v in (ratings.get("team_goalie") or {}).items()}
        goalies = {str(k): float(v) for k, v in (ratings.get("goalies") or {}).items()}
        unseen = float(ratings.get("unseen_goalie", 1.0))
        evidence = {str(k): float(v) for k, v in (ratings.get("goalie_games") or {}).items()}
        shrinkage = float(ratings.get("goalie_shrinkage_games", 100.0))
    except (OSError, ValueError, TypeError, AttributeError):
        return []
    if not team_goalie or not goalies:
        return []
    low, high = STARTER_FACTOR_RANGE
    moved = []
    for club, goalie in sorted(starters.items()):
        rate = model.teams.get(club)
        inside = team_goalie.get(club)
        if rate is None or not inside or inside <= 0:
            continue
        own = goalies.get(str(goalie), unseen) if goalie is not None else unseen
        aged = ""
        born = (birth_dates or {}).get(goalie) if goalie is not None else None
        age = _age_on(born, day) if born and day else None
        if age is not None:
            games = evidence.get(str(goalie), 0.0)
            term = goalie_age_term(age) * games / (games + shrinkage)
            own *= math.exp(-term)
            aged = f", age {age:.0f}"
        own = min(high, max(low, own))
        model.teams[club] = TeamRates(
            team=rate.team, games=rate.games, attack=rate.attack,
            defence=rate.defence / inside * own,
        )
        moved.append(f"{club}: goaltending x{own / inside:.3f} for tonight's starter{aged}")
    return moved
