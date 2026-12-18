"""The gated gameday card.

The card is the only thing in this repository that recommends a bet, so it is
the thing with the most gates in front of it. In order:

1. **Policy.** Only markets a reviewed human approval allowlists can produce a
   selection. The repository ships allowlisting nothing, so by default this
   card produces nothing — and says so, rather than producing something.
2. **Eligibility.** A market must be priced for the whole slate. An
   `incomplete` market is excluded rather than half-used: picking only where
   prices happen to exist is a selection effect, not an edge. The three
   props in `GAME_BY_GAME_MARKETS` are the exception, by Cooper's decision
   of 2026-10-12: they are picked in the games a book has posted them.
3. **Model opinion.** No opinion, no selection. There is no fallback to a
   league-average price.
4. **Market-specific gates.** `HARD_GATED_MARKETS`, empty since 2026-10-12.
   `goalie_saves` was gated there for want of a confirmed starter; since
   2026-10-14 a saves stake needs the goalie Daily Faceoff lists as tonight's
   confirmed or likely starter (`data.starting_goalies`; see the dict's
   comment and `docs/goalie_props_need_a_confirmed_starter.md`).
5. **Edge and juice.** A prop must clear a higher edge bar than a team market,
   and nothing worse than the configured juice limit is selected.
6. **The puck-drop guard.** Anything whose game has started, or whose start
   cannot be confirmed, is quarantined and its stake removed.

## Why edges are computed against the vigged price, on every market

`devig_two_way` exists and is deliberately not used here. On a two-sided team
market both sides are quoted, so the vig *could* be split out; on a prop it
usually cannot, because books quote the Over alone.

Devigging only where it is possible would make the two thresholds in
`config.py` mean different things — a 3.5% team edge measured without vig and
a 6% prop edge measured with it are not on one scale, and the card ranks them
against each other. So both are computed the same way, against the price as
sold. Every edge on this card is therefore **understated**, uniformly, and
being wrong in the conservative direction on both is better than being right
on one and incomparable across the two.

## Why one outcome gets one stake, whatever the ladder quotes

`selection_key` carries the line, and `markets.ALTERNATE_PROVIDER_KEYS` maps
every alternate ladder back onto the project market it is a ladder *of*. So a
single player's points ladder arrives as `over 0.5`, `over 1.5`, `over 2.5` —
three rows, three keys, three model opinions, and, before this, three staked
selections on **one** outcome. A player who records a point settles all three
together; they are not three positions, they are one position sized three
times, at three prices, without anything on the staking path noticing.

That is the same shape `selection_key`'s own docstring already records and
already fixed once — two book spellings of one player, and "the card listed
one outcome twice" — and the same reason anytime-scorer is collapsed into
`goals` over 0.5 rather than carried as a second market.

So among the rows that would be staked, one rung per outcome keeps the stake
and the rest become leans at zero units, each naming the rung that kept it.
The grouping is every component of `selection_key` **except** the line, which
is deliberately narrow:

* On a prop the side rides in `selection` (`over`/`under`), so rungs of one
  side collapse and the two sides do not.
* On `team_total` the side rides in `selection` too (`home_over` …
  `away_under`), so a home total and an away total in one game stay two
  outcomes. `puck_line`, `total_goals`, `regulation_3_way` and `moneyline`
  keep their sides apart the same way.
* `over` against `under` is a *contradiction*, not a duplication, and
  `ladder_coherence.py` is the tool for that. Collapsing them here would hide
  it.

It caps nothing else. There is no per-game, per-slate, cross-market or
bankroll cap here, because those would be new staking policy rather than a
count of one outcome. **Nothing is hidden by it**: a demoted rung is still a
lean on the card with its reason, and the forward snapshot freezes off the
unfiltered priced frame before the card is built, so every priced opinion
still reaches the ledger exactly as before. This reduces stakes, never
opinions.

Two rules run through all of it:

**A blocked card produces no selections, not placeholder ones.** An empty card
that explains itself is useful. A card with invented content is worse than no
card.

**An excluded market is never a pass, an avoid, or a no-value call.** Passes
are genuine model judgements about markets that were priced and modelled. A
market the provider could not supply, or that policy does not allow, is a
different thing, and the two appear in different sections with different
headings.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping, Sequence
from types import SimpleNamespace
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from nhl_betting_lab.config import (
    BANKROLL_UNIT_DOLLARS,
    MAX_DEFAULT_JUICE,
    MAX_DEFAULT_PRICE,
    MIN_EDGE,
    MIN_PROP_EDGE,
    OUTPUTS_DIR,
)
from nhl_betting_lab.data.starting_goalies import GoalieStarters
from nhl_betting_lab.data.starting_goalies import PREFIX as STARTER_PREFIX
from nhl_betting_lab.drought_rule import BIG_GAMES_HEADLINE, BREAKOUT_HEADLINE, SECTION_TITLE, fingerprint as drought_fingerprint_of
from nhl_betting_lab.drought_rule import category_label as drought_category_label
from nhl_betting_lab.drought_rule import bar_text as drought_bar_text
from nhl_betting_lab.drought_rule import bars_text as drought_bars_text
from nhl_betting_lab.drought_rule import price_text as drought_price_text
from nhl_betting_lab.drought_rule import rarity_text as drought_rarity_text
from nhl_betting_lab.drought_rule import model_text as drought_model_text
from nhl_betting_lab.drought_rule import record_text as drought_record_text
from nhl_betting_lab.drought_rule import LOST_IN_TESTING_FLAG, lost_in_testing as drought_lost_in_testing
from nhl_betting_lab.drought_rule import shots_text as drought_shots_text
from nhl_betting_lab.due_context import goalie_text as drought_goalie_text
from nhl_betting_lab.due_context import line_text as drought_line_text
from nhl_betting_lab.clv_staking import note_lines as clv_note_lines
from nhl_betting_lab.clv_staking import round_stake, stake_multiplier
from nhl_betting_lab.market_eligibility import EligibilityReport
from nhl_betting_lab.markets import MARKETS_BY_KEY
from nhl_betting_lab.models.player_props import player_key
from nhl_betting_lab.reports.card_pricing import selection_key
from nhl_betting_lab.season import clean_text
from nhl_betting_lab.dfs_hits_lines import HitsLines, render_section as render_hits_lines
from nhl_betting_lab.stat_sides import STAT_SIDE_MIN_WIN, StatSides, render_section as render_stat_sides
from nhl_betting_lab.models.value import (
    OddsError,
    american_to_implied,
    implied_to_american,
    is_heavy_juice,
)
from nhl_betting_lab.puck_drop import (
    QUARANTINE_SECTION,
    QuarantineResult,
    apply_puck_drop_guard,
    render_quarantine_section,
)


CARD_MARKDOWN_FILENAME = "gameday_card.md"
CARD_JSON_FILENAME = "gameday_card.json"

BEST_BETS_SECTION = "Best bets"
LEANS_SECTION = "Leans"
PASSES_SECTION = "Passes / notable avoids"

#: Edge at which a selection is a best bet rather than a lean. Leans are
#: recorded and not staked: in the EPL lab the smallest-edge bets lost, which
#: is the expected shape when an edge is mostly estimation error.
BEST_BET_EDGE = 0.09
#: 0.10 since 2026-11-19, Cooper's word ("10%"), after four days with no
#: prop best bet on the card: it was 0.12. The odds-bracket floor
#: (`prop_confidence_floor`) and the tiers read this bar too. The forward
#: ledger, population B and every backtest keep `MIN_PROP_EDGE`.
BEST_BET_PROP_EDGE = 0.10

#: Lower lean bars for one market and side, by Cooper's decision on
#: 2026-11-04 ("Lean points overs more often", after "i like taking points
#: overs"). A points over whose edge clears this bar, and not the usual prop
#: bar, is listed as a lean. It is never staked (`points` is in
#: `STAKE_EXCLUDED_MARKETS`), and the forward ledger, its report and every
#: backtest keep `MIN_PROP_EDGE`, so nothing measured moves. No measurement
#: supports it: every points over 0.5 at the best price since 2026-10-19
#: lost or broke even, the model's 6%+ overs at about -11%.
#: 2026-12-18 (Cooper: "reevaluate every part of the model and website and
#: every market"): the points-over override is gone, so a points over leans
#: from the usual 6% again. On the self-learned edge, 2026-10-06 to 12-17,
#: one wager at the best frozen price, 1u, -160 to +200, points overs between
#: 3% and 6% lost -22.5u over 466 wagers in 273 games, -4.8% [-14.8%, +6.1%]
#: by game, in each of three stretches (-8.6u to 11-09, -5.4u to 11-30,
#: -8.6u since), while those from 6% made +4.9u over 150. No demonstrated
#: edge either way.
LEAN_BAR_OVERRIDES: dict[tuple[str, str], float] = {
    # Cooper, 2026-12-09 ("all 4": shots-on-goal unders as more leans). On
    # the self-learned edge, 2026-10-06 to 12-07, one wager at the best frozen
    # price, 1u: shots unders between 5% and 6% made +38.1u over 326 (227
    # games; +11.7u, then +26.4u, split at 11-06; +12.7u over 62 since
    # 11-23). The 3-5% band did not hold (4-5% lost in both halves). Listed,
    # never staked below the best-bet bar.
    ("shots_on_goal", "under"): 0.05,
}


#: Sides of a market never listed as a lean, with the measurement that says
#: why (2026-11-05, Cooper: "reevaluate our leans and totals ... I want to
#: see that record start to turn around"). They are priced, frozen into the
#: snapshot and settled in the forward ledger as before; the card lists them
#: with the passes instead of the leans, so the site's leans record stops
#: carrying them. Points unders: `points` is the one market here measured as
#: a loss that survives correction (-4.2% over 6,140 card-window wagers,
#: nine in ten of them unders), and as leans they went 247-315, -22.0u at
#: 0.25u on the cards of 2026-09-29 to 11-04, the whole of the prop leans'
#: loss (every other prop lean together: +10.2u).
LEAN_EXCLUDED_SIDES: dict[tuple[str, str], str] = {
    ("points", "under"): (
        "points unders are not listed as leans: measured as a loss on two "
        "seasons of bought prices (-4.2% over 6,140 wagers) and 247-315 as "
        "leans this season"
    ),
    # Cooper's decision of 2026-11-09 ("Yes do all 4"): assists unders join
    # points unders. On the settled forward ledger (2026-09-29 to 11-08) the
    # model held them about ten points likelier than they landed (0.722
    # against 0.617 in population B, where the price said 0.633), population
    # B's assists unders returned -3.6% over 663, and the leans the card
    # listed, replayed with its self-learning, -12.0% over 130, losing in
    # both halves of the season (-6.9% to 10-21, -21.9% from 10-22). Unlike
    # the lean bar, this also withholds a best bet's stake.
    ("assists", "under"): (
        "assists unders are neither listed nor staked: the model has held "
        "them about ten points likelier than they landed this season "
        "(population B -3.6% over 663; as listed leans -12.0% over 130)"
    ),
    # The 72-hour upgrade of 2026-12-10 (Cooper's standing authorization of
    # 2026-11-29): home team-total overs, already off the leans since 11-25,
    # are not staked either. On the self-learned edge (3.5% bar, -160 to
    # +600, one wager at the best frozen price, 1u, 2026-10-13 to 12-08,
    # split at 11-06) they went -28.6u over 137, -20.8% [-51.2%, +14.6%] by
    # game, losing in both halves (-8.2u, -20.4u); at the best-bet bar (9%+)
    # 0-13, -13.0u (-7.0u, -6.0u). Away team-total overs made +51.0u over 90
    # in the same window. No demonstrated edge.
    ("team_total", "home_over"): (
        "home team-total overs are neither listed nor staked: on the "
        "self-learned edge they went -28.6u over 137 at 1u this season, "
        "losing in both halves, and 0-13 at the best-bet bar"
    ),
}


#: Markets never listed as a lean, though a best bet in them is still staked
#: (2026-11-21, Cooper: "reevaluate totals, leans, the due list, and the hot
#: list so we can begin to try and turn that profit into a positive soon").
#: Regulation three-way leans were the site's team-lean record's loss: read
#: off card-feed's cards and forward ledger, 2026-10-06 to 11-20, best price,
#: 1u, they were 105 of the 221 board leans and -10.0u of its -11.2u, and the
#: ledger's 3.5%+ regulation opinions lost in both halves of the season
#: (-12.0u over 233). Its best bets (+8.6u over 25) keep their stake. No
#: demonstrated edge either way.
LEAN_ONLY_EXCLUDED_MARKETS: dict[str, str] = {
    "regulation_3_way": (
        "regulation three-way is not listed as a lean: as leans this season "
        "it went -10.0u over 105 at 1u, losing in both halves"
    ),
}


#: Sides never listed as a lean, though a best bet on them is still staked
#: (2026-11-25, Cooper: "We have to improve our totals and leans in our
#: model and on the website. Find a way"). Read off card-feed's first card
#: of each day and the forward ledger, 2026-09-29 to 11-23, the card's price,
#: the 1u ladder: home team-total leans went -41.6u over 216 (overs -27.0u
#: over 167, unders -14.1u over 49), losing in each of three periods
#: (to 10-21, 10-22 to 11-04, from 11-05) both ways, while away team-total
#: leans made +38.5u over 174. The ledger says why: on every settled
#: team-total opinion from 10-22 the model held the home over at 46.2%
#: where 44.7% landed and the away over at 44.7% where 47.0% landed (about
#: 2,400 opinions each over 231 games), and home teams have won 49.4% of
#: those games against the model's 53.7%. No demonstrated edge either way.
LEAN_ONLY_EXCLUDED_SIDES: dict[tuple[str, str], str] = {
    ("team_total", "home_over"): (
        "home team totals are not listed as leans: as leans this season "
        "they went -41.6u over 216 at 1u, losing in every stretch both ways"
    ),
    ("team_total", "home_under"): (
        "home team totals are not listed as leans: as leans this season "
        "they went -41.6u over 216 at 1u, losing in every stretch both ways"
    ),
}


#: The edge a side needs to be listed as a lean, above the market's own bar
#: (2026-11-25, the same request). A game-total over joins the under at
#: `TOTAL_UNDER_MIN_EDGE`: the card's total-over leans with an edge of 6% or
#: more made +39.9u over 146 at 1u (+14.1u, +9.7u, +16.1u in the three
#: stretches above), those between 3.5% and 6% -10.2u over 328 (losing in two
#: of the three, -18.6u and -17.4u over 116 since 11-05). Listed one rung after
#: another on a game, the thin ones were six long overs on one outcome. The
#: ledger's one-wager-per-side view does not show the split (3.5-6% +31.6u
#: over 213), so this is a judgement on what the card listed, not a
#: demonstrated edge.
#: Then (2026-11-25, Cooper: "also find more winning numbers for the
#: totals/leans"): moneyline leans and away team-total under leans need 6%
#: too. Regraded the same way, 2026-09-29 to 11-23, moneyline leans under 6%
#: went -23.9u over 84 (both sides, losing in each of the three stretches)
#: and those from 6% +8.1u over 34; away team-total under leans under 6%
#: -13.6u over 36 (losing in each stretch), from 6% +8.0u over 13. Small
#: samples, chosen on the weeks they are scored on: no demonstrated edge.
LEAN_MIN_EDGE: dict[tuple[str, str], float] = {
    ("total_goals", "over"): 0.06,
    ("moneyline", "home"): 0.06,
    ("moneyline", "away"): 0.06,
    ("team_total", "away_under"): 0.06,
}
LEAN_MIN_EDGE_REASONS: dict[tuple[str, str], str] = {
    ("total_goals", "over"): (
        "this season the thinner ones lost (-10.2u over 328 at 1u) while "
        "those from 6% made +39.9u over 146"
    ),
    ("moneyline", "home"): (
        "this season moneyline leans under 6% lost (-23.9u over 84 at 1u, in "
        "every stretch) while those from 6% made +8.1u over 34"
    ),
    ("moneyline", "away"): (
        "this season moneyline leans under 6% lost (-23.9u over 84 at 1u, in "
        "every stretch) while those from 6% made +8.1u over 34"
    ),
    ("team_total", "away_under"): (
        "this season the thinner ones lost (-13.6u over 36 at 1u, in every "
        "stretch) while those from 6% made +8.0u over 13"
    ),
}

#: The longest price a side is listed at as a LEAN (a best bet is still
#: staked), 2026-11-25, the same request: goals over leans priced longer
#: than +150 went -16.3u over 135 at 1u (31-104), losing in each of the
#: three stretches, while +150 or shorter made +0.3u over 11. The Due List's
#: goals rows are a separate list and unchanged. No demonstrated edge.
LEAN_ONLY_MAX_PRICE: dict[tuple[str, str], float] = {("goals", "over"): 150.0}
LEAN_ONLY_MAX_PRICE_REASONS: dict[tuple[str, str], str] = {
    ("goals", "over"): (
        "as leans this season they went -16.3u over 135 at 1u, losing in "
        "every stretch"
    ),
}


def lean_only_reason(market_key: str, selection: str, edge: Any = None, price: Any = None) -> str | None:
    """Why a lean (never a best bet) in this market and side is not listed."""
    side = (market_key, str(selection).strip().lower())
    reason = LEAN_ONLY_EXCLUDED_MARKETS.get(market_key) or LEAN_ONLY_EXCLUDED_SIDES.get(side)
    if reason:
        return reason
    cap = LEAN_ONLY_MAX_PRICE.get(side)
    try:
        longer = cap is not None and price is not None and float(price) > cap
    except (TypeError, ValueError):
        longer = False
    if longer:
        return (
            f"{side[0]} {side[1]}s priced longer than +{cap:.0f} are not listed "
            f"as leans: {LEAN_ONLY_MAX_PRICE_REASONS.get(side, 'they lost this season')}"
        )
    floor = LEAN_MIN_EDGE.get(side)
    try:
        short = floor is not None and edge is not None and float(edge) < floor
    except (TypeError, ValueError):
        short = False
    if short:
        return (
            f"{side[0]} {side[1]}s need a {floor:.0%} edge to be listed as leans: "
            + LEAN_MIN_EDGE_REASONS.get(side, "this season the thinner ones lost")
        )
    return None


#: The longest price at which a market and side is listed, by Cooper's
#: decision of 2026-11-09 ("Yes do all 4"). Points overs listed from the 3%
#: lean bar (`LEAN_BAR_OVERRIDES`) and priced longer than +200 lost in both
#: halves of the season, replayed with the card's self-learning: -54.3u
#: over 317 at 1u (-13.2% to 10-21, -24.0% from 10-22), while those at +200
#: or shorter made +13.2u over 456. Long overs are where the favourite-
#: longshot bias and a count model's overstated tails meet, which is why
#: the card already passes anything past +600.
#: Then the weekly upgrade of 2026-11-24 (Cooper's standing authorization of
#: 2026-11-12): goalie saves overs priced longer than +110 are neither listed
#: nor staked. On the self-learned edge (6% bar, -160 to +600, one wager at
#: the best frozen price, 1u, 2026-10-06 to 11-22) saves overs were the
#: card's largest leak, -40.7u over 167 in 35 games (-24.4%, 95% by game
#: -61.5% to +21.1%; +12.8u then -53.5u by half), and its saves-over best
#: bets went 0-4. The plus-money ones carried all of it, -42.1u over 123
#: (+111 to +150 -9.5u over 23, +151 to +200 -8.7u over 30, +201 to +300
#: -11.1u over 35, +301 to +600 -12.8u over 35), while -160 to +110 made
#: +1.4u over 44. Over all frozen saves opinions from 2026-10-21 the over is
#: calibrated (33.9% landed, 34.8% modelled, 5,723), so the loss is
#: selection: a long saves over clears the bar where the model disagrees
#: most, and those landed 20% against a 36% price at a 12%+ raw edge (47).
#: Chosen on the weeks it is scored on, every interval spans zero: no
#: demonstrated edge. The snapshot is frozen before the card, so the forward
#: ledger is unchanged.
#: Then the 72-hour upgrade of 2026-12-04 (Cooper's standing authorization of
#: 2026-11-29): blocked-shots unders priced longer than +100 are neither
#: listed nor staked. On the self-learned edge (6% bar, -160 to +600, one
#: wager at the best frozen price, 1u, 2026-10-13 to 12-02, split at 11-03)
#: blocks unders were flagged losing in both halves for a fourth review,
#: -8.4u over 118; the plus-money ones carried it, -12.1u over 45 in 31
#: games (-26.9%, 95% by game -53.0% to -0.0%; -7.1u over 31 then -5.0u
#: over 14), while +100 and shorter made +3.7u over 73 (+5.0%, -15.6% to
#: +24.9%). Chosen on the weeks it is scored on: no demonstrated edge.
LEAN_MAX_PRICE: dict[tuple[str, str], float] = {
    ("points", "over"): 200.0,
    ("goalie_saves", "over"): 110.0,
    ("blocked_shots", "under"): 100.0,
}
LEAN_MAX_PRICE_REASONS: dict[tuple[str, str], str] = {
    ("points", "over"): (
        "as leans this season they lost in both halves (-54.3u over 317 at "
        "1u) while the shorter ones made +13.2u over 456"
    ),
    ("goalie_saves", "over"): (
        "this season they lost -42.1u over 123 at 1u on the self-learned "
        "edge, and the saves-over best bets went 0-4, while the shorter ones "
        "made +1.4u over 44"
    ),
    ("blocked_shots", "under"): (
        "this season they lost in both halves, -12.1u over 45 at 1u on the "
        "self-learned edge, while +100 and shorter made +3.7u over 73"
    ),
}


#: Game-total unders, by Cooper's decision of 2026-11-11 ("the totals portion
#: of the model needs to be reevaluated. it loses the most", then "i dont
#: want unders completely gone just reevaluate when we select them and at
#: what number (6.5, 6, or 5.5)"). Read off card-feed's cards and forward
#: ledger, 2026-09-29 to 11-09, best price, 1u: the total unders the card
#: listed went 22-47-4, -10.2u over 73, while its overs went 161-195-22,
#: +54.2u over 378. By line: 6 was the worst (3-10-3, -6.3u; population B
#: 2-14), 5.5 went 5-12 (-4.3u) and 6.5 7-12 (-4.7u); the alternate rungs
#: (3.5 to 5 and 7) were long prices that mostly missed. In 18 games the card
#: listed two unders on one total. By edge the unders under 6% went 19-37-4
#: (-3.5u) and those at 6% or more 3-10 (-6.7u): no edge band won. They broke
#: when scoring rose (main-line unders landed about 52% through 10-18, about
#: 42% after, at 6.5 to 6.7 goals a game), which the scoring-environment
#: layer of 2026-11-10 now prices: scaling the model's totals by 1.03 leaves
#: 10 of the 73. So an under is listed only on a half-goal line, 5.5 or 6.5
#: (never 6, where a push is a third outcome the losses sat on), only with
#: an edge of 6% or more (twice the team lean bar), and at most one per game
#: (`_one_under_per_game`). Chosen on the weeks it is scored on, and every
#: interval spans zero: no demonstrated edge.
#: Then (Cooper, 2026-11-11: "focus on games with elite goalies/great
#: defenses") an under is listed only where both teams' defence, with
#: tonight's listed starter in it, rates in the better half of the league
#: (`strong_defence`, built by the card from the team model). Measured on
#: goals against to date, it points the other way: the card's unders in games
#: between two above-median defences went 0-20 over 6 games (-20.0u at 1u),
#: the others 20-26 (+8.2u), and on the main line those games' unders landed
#: 44% (45 games) against 46% elsewhere, because the market had already set
#: their totals lower (6.03 against 6.32). Wired in on Cooper's word; no
#: demonstrated edge either way.
TOTAL_UNDER_LINES: tuple[float, ...] = (5.5, 6.5)
TOTAL_UNDER_MIN_EDGE = 0.06
ONE_UNDER_PER_GAME = (
    "one game-total under per game: a higher-edge under on this game's "
    "total took the place"
)


STRONG_DEFENCE_REASON = (
    "game-total unders are listed only where both teams' defence, with "
    "tonight's starting goalie, rates in the better half of the league"
)


def total_under_reason(line: Any, edge: Any, strong_defences: bool | None = None) -> str | None:
    """Why a game-total under at this line and edge is not listed, or None.

    `strong_defences` False (the card could not show both defences in the
    better half) withholds it; None applies no defence test."""
    try:
        value = float(line)
    except (TypeError, ValueError):
        value = float("nan")
    if not any(abs(value - allowed) < 1e-9 for allowed in TOTAL_UNDER_LINES):
        return (
            "game-total unders are listed only at 5.5 or 6.5: as leans this "
            "season the 6 went 3-10-3 and the alternate lines mostly missed"
        )
    try:
        short = edge is not None and float(edge) < TOTAL_UNDER_MIN_EDGE
    except (TypeError, ValueError):
        short = False
    if short:
        return (
            f"game-total unders need a {TOTAL_UNDER_MIN_EDGE:.0%} edge to be "
            "listed: the card's unders went 22-47-4 this season (-10.2u at "
            "1u) while scoring ran above the market"
        )
    if strong_defences is False:
        return STRONG_DEFENCE_REASON
    return None


def lean_excluded_reason(
    market_key: str,
    selection: str,
    price: float | None = None,
    *,
    line: Any = None,
    edge: Any = None,
    strong_defences: bool | None = None,
) -> str | None:
    """Why this market and side (at this price) is never listed, or None.

    A side in `LEAN_EXCLUDED_SIDES` is never listed and never staked; a side
    in `LEAN_MAX_PRICE` is not listed above its cap; a game-total under is
    listed only at `TOTAL_UNDER_LINES` with `TOTAL_UNDER_MIN_EDGE`."""
    side = (market_key, str(selection).strip().lower())
    reason = LEAN_EXCLUDED_SIDES.get(side)
    if reason:
        return reason
    if side == ("total_goals", "under"):
        return total_under_reason(line, edge, strong_defences)
    cap = LEAN_MAX_PRICE.get(side)
    try:
        longer = cap is not None and price is not None and float(price) > cap
    except (TypeError, ValueError):
        longer = False
    if longer:
        return (
            f"{side[0]} {side[1]}s priced longer than +{cap:.0f} are neither "
            f"listed nor staked: {LEAN_MAX_PRICE_REASONS.get(side, 'they lost this season')}"
        )
    return None


def lean_bar(market_key: str, selection: str, default: float) -> float:
    """The edge a selection needs to be listed: `default`, or the lower bar
    `LEAN_BAR_OVERRIDES` gives that market and side."""
    side = (market_key, str(selection).strip().lower())
    override = LEAN_BAR_OVERRIDES.get(side)
    bar = min(default, override) if override is not None else default
    return max(bar, LEAN_MIN_EDGE.get(side, bar))

#: Flat stakes by tier, in units. Small on purpose: these are positions whose
#: expected value is genuinely uncertain, and the sizing should say so.
#: The opening words of every reason `_one_stake_per_outcome` writes. Single
#: sourced so the pass that WRITES the reason and the check that READS it can
#: never drift apart, and so a rung demoted for any other cause is never
#: mistaken for a collapsed ladder rung.
LADDER_DEMOTION_PREFIX = "One stake per outcome:"


#: A best bet's stake by tier, before the CLV multiplier. 1u is the main
#: stake since 2026-11-21 (Cooper: "use the due list ladder style pricing but
#: with 1u as the main instead of .25u"): the tiers keep their proportions,
#: four times the old 0.5 / 0.25 / 0.1.
TIER_UNITS = {"A": 2.0, "B": 1.0, "C": 0.4}

#: Away team best bets are staked half again (Cooper, 2026-12-09, "all 4":
#: "lean harder on away teams"). Team best bets on the self-learned edge
#: (9%+, -160 to +600, one wager at the best frozen price, 1u), 2026-10-06 to
#: 12-07: away sides +21.6u over 24 in 15 games, +89.8% [+49.6%, +122.2%]
#: game-clustered and uncorrected (+6.0u over 5, then +15.5u over 19, split
#: at 11-06); home sides -9.1u over 27. Found by slicing after looking, so a
#: lead and not a demonstrated edge. It multiplies the CLV multiplier; the
#: product is held to AWAY_STAKE_CAP.
AWAY_STAKE_MULTIPLIER = 1.5
AWAY_STAKE_MARKETS = frozenset({"moneyline", "puck_line", "team_total"})
AWAY_STAKE_CAP = 2.0


def away_multiplier(market_key: str, selection: str) -> float:
    """1.5 for an away side of a team market, else 1."""
    side = str(selection or "").strip().lower()
    if market_key in AWAY_STAKE_MARKETS and side.startswith("away"):
        return AWAY_STAKE_MULTIPLIER
    return 1.0

#: Markets that cannot produce a selection without information this lab does
#: not have, whatever the policy says. Stated as data so the card can name the
#: reason rather than silently dropping the market.
#:
#: Empty since 2026-10-12. `goalie_saves` sat here because the card is built
#: before starters are confirmed. Cooper asked for saves on the card, and the
#: gate is lifted on the reasoning CLAUDE.md already records: books post a
#: saves line only for the goalie they expect to start, so a priced goalie is
#: the books' starter, and a goalie who does not play has his saves bet voided
#: by the book. The model prices him as the walk-forward backtest did, which
#: measured only real starts (`walk_forward.GOALIE_START_SECONDS`).
#:
#: 2026-10-14: "books post only the starter" was wrong. The card staked Jake
#: Oettinger over 24.5 saves the night Casey DeSmith had been confirmed two
#: hours before it, and the same card priced both Colorado goalies. So a saves
#: stake now needs Daily Faceoff's listed starter, confirmed or likely
#: (`data.starting_goalies`, `build_candidates(goalie_starters=...)`); any
#: other saves best bet is a lean at zero units naming why.
HARD_GATED_MARKETS: dict[str, str] = {}


#: Props judged game by game rather than against the whole slate (Cooper,
#: 2026-10-12). Books post these three late: on the 9:40 AM ET card they were
#: priced for 0-3 games of most slates (the operating-home cards of
#: 2026-09-29 to 2026-10-12), so `require_full_slate` kept all three off every
#: card. Each is picked only in the games a book has posted it, and the card
#: names the games it is missing. Whether the posted games differ from the
#: rest has not been measured; this is Cooper's call, not a finding.
GAME_BY_GAME_MARKETS: frozenset[str] = frozenset(
    {"blocked_shots", "goalie_saves", "hits"}
)


#: Markets the CARD does not stake, on measured return, whatever the policy
#: allows and whatever the model says tonight.
#:
#: Deliberately NOT HARD_GATED_MARKETS. That dict is about information this
#: lab does not have, and says so: "This is not a judgement that the market
#: has no value." This one is exactly that judgement, and it is reversible by
#: deleting an entry.
#:
#: A market named here stays allowlisted, stays eligible, stays priced, and
#: keeps every opinion it produces. `write_snapshot` runs on the unfiltered
#: price frame before `build_card` is called at all, so the forward ledger
#: accumulates these rows identically either way. `docs/when_this_ends.md` is
#: explicit that the forward test measures opinions rather than bets -- "the
#: card is dark and places none, but a frozen opinion scored against the price
#: it was frozen at is the same test" -- so NOTHING measurable is given up by
#: declining to stake a market. What is given up is the recommendation.
#:
#: Each figure names the window it was measured in, because the backtest
#: prices at two distances from face-off and they are two different
#: questions. The card window (9.6 hours out) is
#: `data/outputs/player_props_backtest_card.md`; the late window (4.1 hours
#: out) is `player_props_backtest.md`, and `replication.md`'s per-season split
#: and the evidence bundle's verdict are both cut from the late one (2,726 +
#: 3,468 = its 6,194 bets). This text once ran the two together as one
#: measurement; tests/test_the_points_stake_reason_names_the_window_of_every_figure.py
#: reads the figures back out of those reports. The correction count is
#: phrased as `stats.correction_family` phrases it: the card window's family
#: is its 7 markets plus the overall figure, which the committed report still
#: calls "8 markets tested".
STAKE_EXCLUDED_MARKETS: dict[str, str] = {
    "points": (
        "`points` is the one market this lab has measured as a loss that "
        "survives correction, and it does so in both windows the backtest "
        "prices. In the card window, 9.6 hours before face-off: -4.2% over "
        "6,140 wagers, 95% interval -6.7% to -1.7%, -7.6% to -0.7% after "
        "correcting for the 8 figures measured on the same data (7 markets "
        "and the overall figure), and -256.8 units realised. "
        "In the late window, 4.1 hours before face-off: -4.4% over 6,194 "
        "wagers, 95% interval -6.9% to -2.0%, and it holds within that "
        "window's 2025-26 season alone "
        "(-5.4% over 3,468). On the late window the evidence bundle's "
        "verdict is that \"a loss that survives the correction still argues "
        "against enabling this market, not for it\". The opinion is still "
        "recorded and still settles into the forward ledger; only the stake "
        "is withheld."
    )
}


def selection_fingerprint_of(best_bets: Sequence[Mapping[str, Any]]) -> str:
    """The selections fingerprint of a list of best-bet rows.

    The player is keyed as a bet is written (`player_key`), not as the
    best-price book spells him. Books spell players differently — "Alexis
    Lafrenière" at most, "Alexis Lafreniere" at one — and the card already
    groups both as one selection, showing whichever book holds the best
    price. Keyed on that display name, a best price moving from one book to
    the other changed the fingerprint and posted "Selections changed" when
    nothing had: exactly the price-driven email the fingerprint exists to
    prevent.

    A module function rather than only a method so that a card saved to JSON
    can be re-fingerprinted from its own rows: the next run compares against
    it, and a stored string written under an older rule would otherwise read
    as a change the first time the rule moved.
    """
    keys = sorted(
        f"{row.get('market')}|{player_key(row.get('player') or '')}|"
        f"{row.get('home_team')}|{row.get('away_team')}|"
        f"{row.get('selection')}|{row.get('line')}|{row.get('date')}"
        for row in best_bets
    )
    return "\n".join(keys)


@dataclass
class Candidate:
    """One priced selection with a model opinion behind it."""

    date: str
    commence_time: str
    home_team: str
    away_team: str
    market: str
    selection: str
    player: str
    line: float | None
    american_odds: float
    book: str
    model_probability: float
    implied_probability: float
    edge: float
    fair_american: int
    tier: str
    suggested_units: float
    section: str
    #: Why this rung is a lean rather than a stake, when the stake went to
    #: another rung of the same ladder. Empty on every other candidate. It is
    #: carried on the candidate rather than computed at render time so that
    #: the card, the JSON and any reader downstream see the same sentence.
    demotion_reason: str = ""
    #: Cooper, 2026-11-01: "always include a bet down to number". The worst
    #: American price at which this selection still clears the bar its
    #: section was decided on (`bet_down_to`): the best-bet bar for a best
    #: bet, the card's edge bar for a lean. None on a pass, and when no price
    #: the card would take clears. Display only: nothing reads it to decide.
    bet_down_to: int | None = None
    #: How closing-line value sized this best bet's stake, when it moved it
    #: (`clv_staking.stake_multiplier`, Cooper 2026-11-10). Empty otherwise.
    stake_reason: str = ""

    def as_row(self) -> dict[str, Any]:
        return dict(self.__dict__)


@dataclass
class GamedayCard:
    """Everything the card knows, in a shape a report and a test can read."""

    generated_at: str
    card_generated: bool = False
    slate_games: int = 0
    included_markets: tuple[str, ...] = ()
    excluded_markets: dict[str, str] = field(default_factory=dict)
    #: Included markets priced for only some of the slate, judged game by
    #: game (`GAME_BY_GAME_MARKETS`), each with the reason naming the games
    #: it is missing in. Shown on the card so a missing game is never read
    #: as a pass.
    partial_markets: dict[str, str] = field(default_factory=dict)
    best_bets: list[dict[str, Any]] = field(default_factory=list)
    leans: list[dict[str, Any]] = field(default_factory=list)
    passes: list[dict[str, Any]] = field(default_factory=list)
    quarantined: list[dict[str, Any]] = field(default_factory=list)
    stake_removed_by_guard: float = 0.0
    #: Provider names that could not be matched to a modelled team or player.
    #: Recorded on the card because "why is my player not here" is the first
    #: question a reader asks, and the answer must not be buried in a log.
    unresolved_names: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)
    #: Why a card that was not built is NOT a fault, when it is not; empty
    #: otherwise (see `why_nothing_to_card`). Gameday Refresh reads this: a
    #: blocked card with it empty is a degraded run.
    nothing_to_card: str = ""
    #: What the team markets were priced on: "xg" (the site's ratings,
    #: `models.team_ratings`), "goals" (the ratings file was missing or
    #: stale, a degraded run), or "" when no team model was fitted.
    team_ratings: str = ""
    #: Each priced game's home win chance layer by layer
    #: (`factor_breakdown.slate_breakdowns`), for the public game pages. A
    #: description of the team model, never a selection or a stake.
    team_factors: list[dict[str, Any]] = field(default_factory=list)
    #: Each club's lineup layer tonight (Cooper, 2026-12-08): `club`, the
    #: attack and defence multipliers applied and the recent regulars not on
    #: tonight's lines, for the game pages. A description, never a stake.
    team_lineups: list[dict[str, Any]] = field(default_factory=list)
    #: Cooper's Due List (2026-10-07): an UNSTAKED list he picks from.
    #: `drought_built` tells a card that built the list (possibly empty) from
    #: one that never asked, which renders no section. Nothing here is a best
    #: bet, a lean or a pass, and nothing here is in the selection
    #: fingerprint, the units or the forward ledger.
    drought_built: bool = False
    drought_rows: list[dict[str, Any]] = field(default_factory=list)
    drought_unresolved: list[str] = field(default_factory=list)
    drought_notes: list[str] = field(default_factory=list)
    drought_headline: str = ""
    #: Cooper's Hot List (2026-11-19, `nhl_betting_lab.hot_list`): unstaked,
    #: like the Due List, and in none of the selections, stakes or ledgers.
    hot_built: bool = False
    hot_rows: list[dict[str, Any]] = field(default_factory=list)
    hot_unresolved: list[str] = field(default_factory=list)
    hot_notes: list[str] = field(default_factory=list)
    #: Cooper's daily points parlay (2026-11-27, `nhl_betting_lab.points_parlay`):
    #: one player per game, points over 0.5. A list, in none of the
    #: selections, stakes, fingerprint or ledgers. None: not built.
    points_parlay_legs: list[dict[str, Any]] | None = None
    points_parlay_missing: list[str] = field(default_factory=list)
    points_parlay_removed_by_guard: int = 0
    #: What the parlay learned from past results (`points_parlay.ParlayLearning.payload`).
    points_parlay_learning: dict[str, Any] | None = None
    #: The Due List scorecard, as markdown lines, on Mondays only (2026-10-31).
    due_scorecard: list[str] = field(default_factory=list)
    #: The layer scorecard (`nhl_betting_lab.layer_scorecard`), as markdown
    #: lines, on Mondays only (2026-11-10). Reports what each model layer did
    #: on settled picks; it changes no price, selection or stake.
    layer_scorecard: list[str] = field(default_factory=list)
    #: Last night's best bets and their results, as markdown lines
    #: (`nhl_betting_lab.last_night`, 2026-12-08). A report only.
    last_night: list[str] = field(default_factory=list)
    #: Late scratches (`nhl_betting_lab.late_scratches`, Cooper 2026-12-09):
    #: a prop best bet an earlier card today listed whose player is now off
    #: his club's posted lines or reported out. Markdown lines; a report only.
    late_scratches: list[str] = field(default_factory=list)
    #: Stat sides (Cooper, 2026-10-10): each priced game's model-favoured
    #: moneyline side and its win chance (`nhl_betting_lab.stat_sides`). A
    #: LIST like the Due List: nothing here is a best bet, a lean, a pass, a
    #: stake, or in the fingerprint or the forward ledger. `stat_sides_built`
    #: tells a card that built it (possibly empty) from one that never asked.
    stat_sides_built: bool = False
    stat_sides: list[dict[str, Any]] = field(default_factory=list)
    stat_sides_removed_by_guard: int = 0
    stat_sides_without_opinion: int = 0
    #: PrizePicks hits lines (Cooper, 2026-11-04, "Add as lines only"): each
    #: posted hits line with the model's chance of the over and the under
    #: (`nhl_betting_lab.dfs_hits_lines`). A LIST: no stake, no odds, nothing
    #: in the fingerprint, the snapshot or the forward ledger.
    hits_lines_built: bool = False
    hits_lines_fetched: bool = False
    hits_lines: list[dict[str, Any]] = field(default_factory=list)
    hits_lines_removed_by_guard: int = 0
    hits_lines_without_opinion: int = 0
    notes: list[str] = field(default_factory=list)
    safety: dict[str, bool] = field(
        default_factory=lambda: {
            "odds_fabricated": False,
            "bets_placed": False,
            "policy_edited": False,
            "excluded_market_shown_as_a_pass": False,
            "started_game_offered_as_a_play": False,
        }
    )

    @property
    def total_units(self) -> float:
        return sum(
            float(row.get("suggested_units", 0.0) or 0.0) for row in self.best_bets
        )

    def selection_fingerprint(self) -> str:
        """A stable key for "did the selections change since last time".

        Deliberately excludes prices and probabilities. A card whose only
        difference is that a line moved half a cent has not changed its
        selections, and treating it as changed would send an email a day until
        nobody read them.
        """
        return selection_fingerprint_of(self.best_bets)

    def drought_fingerprint(self) -> str:
        """Who is on Cooper's Due List tonight, never at what price."""
        return drought_fingerprint_of(self.drought_rows)

    def summary_line(self) -> str:
        if not self.card_generated:
            return (
                f"No card. {len(self.blockers)} blocker(s); no selection, "
                "lean, pass, or stake was produced."
            )
        return (
            f"{len(self.best_bets)} best bet(s), {len(self.leans)} lean(s), "
            f"{len(self.passes)} pass(es) across {self.slate_games} game(s); "
            f"{self.total_units:g} unit(s) staked."
        )


def bet_down_to(
    probability: object,
    bar: float,
    *,
    juice_limit: int = MAX_DEFAULT_JUICE,
) -> int | None:
    """The worst American price at which `probability` still clears `bar`.

    Cooper's "bet down to" number (2026-11-01). The card's edge is
    `probability - implied(price)` against the vigged price, so the bar
    clears while `implied(price) <= probability - bar`: the price is read
    off that implied chance and rounded to the whole American price that
    still clears (up for a plus price, toward zero for a minus price), then
    checked in the same floating-point arithmetic `build_candidates` uses.

    Floored at the juice limit, because the card never takes a price heavier
    than it whatever the edge says. None when there is no probability or no
    price can clear. It restates a bar already read and decides nothing.
    """
    try:
        p = float(probability)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    if not 0.0 < p < 1.0:
        return None
    room = p - float(bar)
    if room <= 0.0:
        return None
    if room >= 1.0:
        return int(juice_limit)
    if room >= 0.5:
        american = -math.floor(round(100.0 * room / (1.0 - room), 9))
        if american == -100:
            american = 100
    else:
        american = math.ceil(round(100.0 * (1.0 - room) / room, 9))
    for _ in range(3):
        if p - american_to_implied(american) >= float(bar):
            break
        american = 101 if american == -101 else american + 1
    if p - american_to_implied(american) < float(bar):
        return None
    if american < 0 and american < int(juice_limit):
        return int(juice_limit)
    return int(american)


def _tier_for(edge: float, is_prop: bool) -> str:
    best_bar = BEST_BET_PROP_EDGE if is_prop else BEST_BET_EDGE
    if edge >= best_bar * 1.5:
        return "A"
    if edge >= best_bar:
        return "B"
    return "C"


def outcome_group(key: tuple) -> tuple:
    """The tuple a stake is unique within: `selection_key` minus the line.

    Built by unpacking the real key rather than by re-deriving its parts, for
    the same reason `selection_key` itself is one function: two hand-built
    copies of a key disagree silently, and a key mismatch is indistinguishable
    from "no modelled opinion".

    `selection` stays in, which is the whole reason this is safe. It is what
    keeps `home_over` and `away_over` on one game's `team_total` apart, what
    keeps the two sides of a puck line apart, and what keeps an `over` from
    being collapsed against its own `under` — that last one is a
    contradiction for `ladder_coherence.py`, not a duplicate for this.
    """
    market, player, home, away, selection, _line, day = key
    return (market, player, home, away, selection, day)


def _rung_order(item: tuple[tuple, Candidate]) -> tuple:
    """Which rung of one outcome keeps the stake: highest edge, then fixed.

    Every component after the edge exists only to make a tie resolve the same
    way twice. Two rungs of one ladder can price to the same edge exactly —
    the model's distribution and the book's ladder are both coarse — and a
    card that staked whichever one `dict` happened to yield first would
    change its selections between two runs over identical inputs, which reads
    as a live line move and is not one. Better price next, then the lower
    line; within a group the line is unique, so this is a total order.
    """
    key, candidate = item
    line = key[5]
    return (
        -float(candidate.edge),
        -float(candidate.american_odds),
        float("inf") if line is None else float(line),
    )


def _demotion_reason(keeper: Candidate) -> str:
    """The sentence a demoted rung carries, naming the rung that kept the stake."""
    return (
        f"{LADDER_DEMOTION_PREFIX} the stake went to "
        f"{_label(keeper.as_row())} at {_price(keeper.american_odds)} "
        f"(edge {keeper.edge:+.1%}, {keeper.suggested_units:g} unit(s)). "
        "This rung is the same opinion at another line, so it is recorded as "
        "a lean and staked at zero."
    )


def _one_stake_per_outcome(staked: Sequence[tuple[tuple, Candidate]]) -> None:
    """Leave one staked rung per outcome; demote the rest to leans in place.

    Mutates the candidates it is given, because they are already in the
    caller's `selections` list and the demoted ones must stay there. A
    dropped rung would be a hidden opinion; a demoted one is a visible lean.
    """
    groups: dict[tuple, list[tuple[tuple, Candidate]]] = {}
    for item in staked:
        groups.setdefault(outcome_group(item[0]), []).append(item)

    for rungs in groups.values():
        if len(rungs) < 2:
            continue
        rungs.sort(key=_rung_order)
        keeper = rungs[0][1]
        reason = _demotion_reason(keeper)
        for _key, candidate in rungs[1:]:
            candidate.section = LEANS_SECTION
            candidate.suggested_units = 0.0
            candidate.demotion_reason = reason


def build_candidates(
    prices: pd.DataFrame,
    probabilities: Mapping[tuple, float],
    *,
    min_edge: float = MIN_EDGE,
    min_prop_edge: float = MIN_PROP_EDGE,
    juice_limit: int = MAX_DEFAULT_JUICE,
    max_price: int = MAX_DEFAULT_PRICE,
    goalie_starters: GoalieStarters | None = None,
    clv_table: Mapping[str, Any] | None = None,
    strong_defence: Callable[[str, str], bool] | None = None,
) -> tuple[list[Candidate], list[Candidate]]:
    """Split priced rows into `(selections, passes)`.

    `probabilities` is keyed by
    `card_pricing.selection_key(...)`. A row with no
    key is not a pass — it is a row with no model opinion, and it appears in
    neither list. Passes are genuine judgements about rows the model *did*
    price.

    Among the rows that clear every gate, one rung per outcome is staked and
    the other rungs of that ladder are returned as leans at zero units — see
    the module docstring. Every candidate is still returned; nothing is
    dropped, and the probability map this reads is untouched, so the forward
    snapshot is unaffected.

    A `goalie_saves` best bet is staked only on the goalie `goalie_starters`
    names as tonight's starter (`data.starting_goalies`). None means nothing
    is known about starters, and every saves stake is withheld.

    `clv_table` (`clv_staking.load_table`) sizes each best bet's tier stake
    by its market's measured closing-line value (Cooper, 2026-11-10). None
    leaves every stake at its tier's.
    """
    starters = goalie_starters if goalie_starters is not None else GoalieStarters(
        unknown="No starting-goalie listing was given to the card."
    )
    selections: list[Candidate] = []
    passes: list[Candidate] = []
    #: The staked rungs, each beside the `selection_key` it was priced under,
    #: so the one-stake-per-outcome pass groups on the real key rather than on
    #: a rebuilt copy of it.
    staked: list[tuple[tuple, Candidate]] = []
    if prices.empty:
        return selections, passes

    # Best price per selection. A card that quoted the worst available price
    # would understate every edge; one that quoted a price from a book the
    # reader cannot reach would overstate it. Best-of-what-was-staged is the
    # honest middle, and the book is always named.
    best: dict[tuple, Any] = {}
    for row in prices.itertuples():
        market = str(getattr(row, "market", "")).strip()
        selection = str(getattr(row, "selection", "")).strip().lower()
        line_value = getattr(row, "line", None)
        try:
            line = float(line_value) if line_value is not None and not pd.isna(line_value) else None
        except (TypeError, ValueError):
            line = None
        # The same function the probability map was keyed with. Two hand-built
        # copies of this key disagreed twice — the CSV-NaN player and the
        # missing game date — and both failures were silent, because a key
        # mismatch is indistinguishable from "no modelled opinion".
        key = selection_key(row, market=market, selection=selection, line=line)
        try:
            price = float(getattr(row, "american_odds"))
            american_to_implied(price)
        except (OddsError, TypeError, ValueError):
            continue
        current = best.get(key)
        if current is None or price > float(getattr(current, "american_odds")):
            best[key] = row

    for key, row in best.items():
        market_key, player_key, home, away, selection, line, _day = key
        market = MARKETS_BY_KEY.get(market_key)
        if market is None:
            continue
        probability = probabilities.get(key)
        if probability is None:
            continue
        price = float(getattr(row, "american_odds"))
        implied = american_to_implied(price)
        edge = float(probability) - implied
        bar = lean_bar(market_key, selection, min_prop_edge) if market.is_prop else min_edge
        candidate = Candidate(
            date=str(getattr(row, "date", "")),
            commence_time=str(getattr(row, "commence_time", "")),
            home_team=home,
            away_team=away,
            market=market_key,
            selection=selection,
            player=clean_text(getattr(row, "player", "")),
            line=line,
            american_odds=price,
            book=str(getattr(row, "book", "")),
            model_probability=float(probability),
            implied_probability=implied,
            edge=edge,
            fair_american=(
                implied_to_american(min(max(float(probability), 1e-4), 1 - 1e-4))
            ),
            tier=_tier_for(edge, market.is_prop),
            suggested_units=0.0,
            section=PASSES_SECTION,
        )

        if edge < bar:
            candidate.section = PASSES_SECTION
            passes.append(candidate)
            continue
        if is_heavy_juice(price, juice_limit):
            candidate.section = PASSES_SECTION
            passes.append(candidate)
            continue
        if price > max_price:
            # An independent-count model overstates rare outcomes and the
            # market's favourite-longshot bias prices them short on top of
            # that. The two errors compound in the same direction.
            candidate.section = PASSES_SECTION
            passes.append(candidate)
            continue

        best_bar = BEST_BET_PROP_EDGE if market.is_prop else BEST_BET_EDGE
        candidate.section = (
            BEST_BETS_SECTION if edge >= best_bar else LEANS_SECTION
        )
        if (
            candidate.section == BEST_BETS_SECTION
            and market_key in STAKE_EXCLUDED_MARKETS
        ):
            # Demoted to a lean, never to a pass and never deleted: the
            # opinion cleared every bar the card sets and the record should
            # say so. Only the stake is withheld.
            candidate.section = LEANS_SECTION
            candidate.demotion_reason = STAKE_EXCLUDED_MARKETS[market_key]
        if candidate.section == BEST_BETS_SECTION:
            against = stat_side_reason(key, probabilities)
            if not against and market.is_prop:
                against = prop_confidence_reason(price, float(probability))
            if not against and market_key == "goalie_saves":
                against = starters.reason(
                    player=candidate.player, home=home, away=away, day=_day
                )
            if against:
                candidate.section = LEANS_SECTION
                candidate.demotion_reason = against
        excluded = lean_excluded_reason(
            market_key, selection, price, line=line, edge=edge,
            strong_defences=(
                None if strong_defence is None else bool(strong_defence(home, away))
            ),
        )
        if not excluded and candidate.section == LEANS_SECTION:
            excluded = lean_only_reason(market_key, selection, edge, price)
        if candidate.section in (LEANS_SECTION, BEST_BETS_SECTION) and excluded:
            candidate.section = PASSES_SECTION
            candidate.suggested_units = 0.0
            candidate.demotion_reason = excluded
            passes.append(candidate)
            continue
        if candidate.section == BEST_BETS_SECTION:
            multiplier, why = stake_multiplier(market_key, clv_table, selection)
            away = away_multiplier(market_key, selection)
            if away != 1.0:
                multiplier = min(multiplier * away, AWAY_STAKE_CAP)
                why = "; ".join(filter(None, [why, f"away side x{away:g} (2026-12-09)"]))
            candidate.suggested_units = round_stake(
                TIER_UNITS.get(candidate.tier, 0.1) * multiplier
            )
            candidate.stake_reason = why
            staked.append((key, candidate))
        selections.append(candidate)

    selections, staked = _one_under_per_game(selections, staked, passes)

    # One outcome, one stake. Runs over the rows that would be STAKED, after
    # every gate above has had its say, so a rung this pass demotes is one
    # that genuinely cleared the bar — it becomes a lean, not a pass, and not
    # a deletion.
    _one_stake_per_outcome(staked)

    # Last, once every gate (and the one-stake pass) has settled each
    # selection's section, so the number answers "how far can this price
    # fall and still be what the card calls it".
    for candidate in selections:
        market = MARKETS_BY_KEY.get(candidate.market)
        is_prop = bool(market is not None and market.is_prop)
        if candidate.section == BEST_BETS_SECTION:
            bar = BEST_BET_PROP_EDGE if is_prop else BEST_BET_EDGE
        else:
            bar = lean_bar(
                candidate.market, candidate.selection,
                min_prop_edge if is_prop else min_edge,
            )
        candidate.bet_down_to = bet_down_to(
            candidate.model_probability, bar, juice_limit=juice_limit
        )

    selections.sort(key=lambda item: (-item.edge, item.market, item.player))
    passes.sort(key=lambda item: (-item.edge, item.market, item.player))
    return selections, passes


def _one_under_per_game(
    selections: list[Any], staked: list[tuple[Any, Any]], passes: list[Any]
) -> tuple[list[Any], list[tuple[Any, Any]]]:
    """Keep the highest-edge game-total under on each game; the rest go to
    the passes with `ONE_UNDER_PER_GAME`."""
    unders: dict[tuple[str, str, str], Any] = {}
    for candidate in selections:
        if candidate.market == "total_goals" and str(candidate.selection).lower() == "under":
            game = (candidate.date, candidate.home_team, candidate.away_team)
            best = unders.get(game)
            if best is None or candidate.edge > best.edge:
                unders[game] = candidate
    keep = {id(c) for c in unders.values()}
    dropped = [
        c for c in selections
        if c.market == "total_goals" and str(c.selection).lower() == "under" and id(c) not in keep
    ]
    for candidate in dropped:
        candidate.section = PASSES_SECTION
        candidate.suggested_units = 0.0
        candidate.demotion_reason = ONE_UNDER_PER_GAME
        passes.append(candidate)
    gone = {id(c) for c in dropped}
    return (
        [c for c in selections if id(c) not in gone],
        [(k, c) for k, c in staked if id(c) not in gone],
    )


#: The two blocked cards that are not faults. Everything else that blocks a
#: card is one.
NOTHING_ALLOWLISTED = (
    "The provider policy allowlists no market this card can pick from, so no "
    "run today could build one. That is the policy's decision, not a fault, "
    "and it does not degrade the run."
)
NO_GAME_LEFT = (
    "No regular-season game is left to card today: the slate holds none, and "
    "the schedule has none still to be played on this league day. Not a "
    "fault, and it does not degrade the run."
)


def why_nothing_to_card(
    *,
    faults: Sequence[str],
    eligible: Sequence[str],
    slate_games: int,
    allowlisted_markets: Sequence[str] | None,
    scheduled_games: int | None,
) -> str:
    """Why a blocked card is not a fault, or "" when it is one.

    Gameday Refresh used to judge the run by the card step's exit alone, and
    that step exits 0 on every blocked card. Found by the failure-shape
    audit on the real 2026-10-01 slate: 8 games scheduled and the 09:30
    board pricing 7, so moneyline, puck_line and total_goals each read
    "Priced for 7 of 8 games" and the card was blocked. The run still
    published `degraded: false` to card-feed, finished green, and stood the
    15:00 backup down, while the comment went out as a degraded run. The
    same card at 15:00Z, with the eighth game posted, builds.

    So a blocked card is a fault, and degrades the run, unless no later run
    today could build a card either:

    * the policy allowlists no market the card may pick from. The lab
      shipped in this state, the 2026-08-29 withdrawal returned it to this
      state, and CLAUDE.md records the 2026-08-26 run in this state as
      green. A backup would buy the slate again only to be refused again.
      A withdrawal must only ever reduce what the card does, never double
      what the day spends; or
    * no regular-season game is left to card on this league day: nothing on
      the slate, and none in the schedule still to be played, as on an
      October morning whose board carries only exhibition games.

    Only the "no market is eligible" block can be either of those. A fault
    the caller names (stale prices, a model that would not fit, no logs) is
    always a fault, since it costs the forward ledger the day's opinions
    whatever the policy says. None means the caller cannot vouch: a policy
    that did not load, or a schedule cache with holes, never makes a block
    benign.
    """
    if faults or eligible:
        return ""
    if allowlisted_markets is not None and not any(
        market not in HARD_GATED_MARKETS for market in allowlisted_markets
    ):
        return NOTHING_ALLOWLISTED
    if slate_games == 0 and scheduled_games == 0:
        return NO_GAME_LEFT
    return ""


def build_card(
    prices: pd.DataFrame,
    probabilities: Mapping[tuple, float],
    *,
    eligibility: EligibilityReport,
    blockers: Sequence[str] = (),
    now: datetime | None = None,
    juice_limit: int = MAX_DEFAULT_JUICE,
    unresolved_names: Sequence[str] = (),
    allowlisted_markets: Sequence[str] | None = None,
    scheduled_games: int | None = None,
    goalie_starters: GoalieStarters | None = None,
    clv_table: Mapping[str, Any] | None = None,
    clv_note: str = "",
    strong_defence: Callable[[str, str], bool] | None = None,
) -> GamedayCard:
    """Assemble the card, or explain why there is not one.

    `allowlisted_markets` is what the provider policy allowlists, and
    `scheduled_games` is how many regular-season games the schedule still
    has to play on the card's league day. A caller that cannot vouch for
    either passes None. Both exist only to fill `nothing_to_card`, which
    says whether a blocked card is a fault (see `why_nothing_to_card`).
    """
    moment = now or datetime.now(timezone.utc)
    card = GamedayCard(
        generated_at=moment.isoformat(timespec="seconds"),
        slate_games=eligibility.games_in_slate,
        excluded_markets=dict(eligibility.exclusion_reasons()),
        blockers=list(blockers),
        unresolved_names=sorted(str(name) for name in unresolved_names),
    )

    eligible = [
        market
        for market in eligibility.eligible_markets
        if market not in HARD_GATED_MARKETS
    ]
    for market, reason in HARD_GATED_MARKETS.items():
        if market in eligibility.eligible_markets:
            card.excluded_markets[market] = reason
    card.included_markets = tuple(eligible)
    card.partial_markets = {
        item.market: item.reason
        for item in eligibility.markets
        if item.usable_for_picks and item.missing_games and item.market in eligible
    }

    if not eligible:
        card.blockers.append(
            "No market is eligible for automated picks. Every market is "
            "listed under excluded markets with its reason. None of them is a "
            "pass, an avoid, or a no-value call."
        )

    card.notes = _standing_notes(juice_limit) + clv_note_lines(clv_table, clv_note)

    if card.blockers:
        card.nothing_to_card = why_nothing_to_card(
            faults=blockers,
            eligible=eligible,
            slate_games=card.slate_games,
            allowlisted_markets=allowlisted_markets,
            scheduled_games=scheduled_games,
        )
        return card

    usable = prices[
        prices["market"].astype(str).str.strip().isin(eligible)
    ].copy()
    selections, passes = build_candidates(
        usable, probabilities, juice_limit=juice_limit,
        goalie_starters=goalie_starters, clv_table=clv_table,
        strong_defence=strong_defence,
    )

    guarded = apply_puck_drop_guard(
        [item.as_row() for item in selections], now=moment
    )
    card.quarantined = guarded.quarantined
    card.stake_removed_by_guard = guarded.stake_removed

    card.best_bets = [
        row for row in guarded.playable if row["section"] == BEST_BETS_SECTION
    ]
    card.leans = [
        row for row in guarded.playable if row["section"] == LEANS_SECTION
    ]
    for label in _outcomes_the_guard_left_unstaked(guarded.playable):
        card.notes.append(
            f"{label} carries no stake: the rung that held it was quarantined "
            "by the puck-drop guard after one-stake-per-outcome had already "
            "demoted its siblings. The outcome keeps its leans and its ledger "
            "rows; only the stake is gone. This happens when one game's rows "
            "disagree about their start time."
        )
    # Passes are also checked: a pass on a game that has started is not a
    # useful thing to publish either, and letting one through would mean the
    # guard's coverage depended on which section a row landed in.
    pass_guard = apply_puck_drop_guard(
        [item.as_row() for item in passes], now=moment
    )
    card.passes = pass_guard.playable

    # Defence in depth. The input was already filtered to eligible markets;
    # this catches a future change upstream that lets an excluded one through.
    leaked = sorted(
        {str(row.get("market")) for row in card.best_bets + card.leans}
        - set(eligible)
    )
    if leaked:
        card.blockers.append(
            f"An excluded market reached the selections: {leaked}. No card was "
            "produced."
        )
        card.best_bets = []
        card.leans = []
        card.passes = []
        return card

    card.card_generated = True
    return card


def _standing_notes(juice_limit: int) -> list[str]:
    return [
        "Recommendations only. No bet is placed by this repository, ever.",
        "An excluded market is not a pass, an avoid, or a no-value call. It is "
        "a market that was not usable, for the stated reason, and no price was "
        "invented for it.",
        "A selection whose game has started — or whose start could not be "
        f"confirmed — appears under '{QUARANTINE_SECTION}' with its stake "
        "removed. Ambiguity falls on the not-a-play side.",
        f"Nothing worse than {juice_limit} is selected. Plus-money props and "
        "alternate lines are preferred over forcing a heavy price.",
        "Leans are recorded and not staked. The smallest edges are mostly "
        "estimation error, and in the EPL lab they lost.",
        "One outcome is staked once. Where an alternate ladder prices the "
        "same outcome at several lines, the highest-edge rung is staked and "
        "the rest are recorded as leans naming it. This is not a per-game, "
        "per-slate or bankroll cap; there is none.",
        "No edge here is a demonstrated edge. See "
        "`data/outputs/what_we_can_claim.md` for what the evidence actually "
        "supports.",
    ]


def _price(value: object) -> str:
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return "-"
    return f"{int(number):+d}" if float(number).is_integer() else f"{number:+.1f}"


#: Selections whose line is a HANDICAP rather than a threshold. For these the
#: sign is the bet: `home -1.5` and `home +1.5` are opposite sides of two goals
#: and `:g` renders the second as a bare `1.5`, which reads as the first. Every
#: other market's line is a threshold on a count, where a sign would be noise.
_HANDICAP_SELECTIONS: frozenset[str] = frozenset({"home", "away"})


def _label(row: Mapping[str, Any]) -> str:
    player = str(row.get("player") or "").strip()
    line = row.get("line")
    selection = str(row.get("selection", ""))
    if line is None or pd.isna(line):
        line_text = ""
    elif selection in _HANDICAP_SELECTIONS:
        line_text = f" {float(line):+g}"
    else:
        line_text = f" {float(line):g}"
    if player:
        return f"{player} {selection}{line_text}".strip()
    return f"{selection}{line_text}".strip()

def _outcomes_the_guard_left_unstaked(playable: Sequence[Mapping[str, Any]]) -> list[str]:
    """Outcomes whose only staked rung was quarantined after the collapse.

    `_one_stake_per_outcome` runs inside `build_candidates`; the puck-drop
    guard runs later, on the rows. Every rung of one outcome sits on the same
    game, so the guard normally takes a whole outcome or none of it. They come
    apart only when one game's rows disagree about `commence_time` -- an
    unparseable or stale value on the very rung that kept the stake.

    Before the collapse a sibling rung would have carried the stake on. That
    is a real, narrow regression, and this does not repair it: promoting a
    sibling would mean staking a rung the card already decided against, on the
    strength of a timestamp it could not read. It says so instead, because a
    stake that vanishes between two passes is exactly the kind of thing that
    reads as "no opinion" and never gets asked about.
    """
    staked: set[tuple] = set()
    demoted: dict[tuple, str] = {}
    for row in playable:
        # Through `selection_key` and `outcome_group`, never hand-built. A
        # second copy of a key is the drift this whole change exists to
        # avoid, and the row carries the DISPLAY player name where the key
        # carries `player_key(...)` — hand-building here would group two
        # spellings of one player as two outcomes and miss the very case it
        # is looking for.
        group = outcome_group(
            selection_key(
                SimpleNamespace(**dict(row)),
                market=str(row.get("market", "")),
                selection=str(row.get("selection", "")),
                line=row.get("line"),
            )
        )
        if row.get("section") == BEST_BETS_SECTION:
            staked.add(group)
        elif str(row.get("demotion_reason") or "").startswith(
            LADDER_DEMOTION_PREFIX
        ):
            demoted.setdefault(group, _label(row))
    return [
        label for group, label in sorted(demoted.items()) if group not in staked
    ]


def _start_eastern(row: Mapping[str, Any]) -> str:
    """The selection's start time, in Eastern, or a dash it cannot fake.

    Every selection row must display its start time, because the reading
    layer downstream — Cooper's morning-brief task — quarantines any play
    whose start it cannot confirm *from the card content*. A card without
    start times would have every play it ever publishes arrive in the email
    under "unconfirmable — no longer a play", which is the guard working
    against a card that starved it.
    """
    from nhl_betting_lab.puck_drop import parse_commence_time
    from nhl_betting_lab.season import LEAGUE_TIMEZONE

    parsed = parse_commence_time(row.get("commence_time"))
    if parsed is None:
        return "unconfirmed"
    local = parsed.astimezone(LEAGUE_TIMEZONE)
    return local.strftime("%b %-d, %-I:%M %p ET")


def _rows_table(
    rows: Sequence[Mapping[str, Any]], *, staked: bool, down_to: bool = False
) -> list[str]:
    """One section's table. `down_to` adds the "Bet down to" column (Cooper,
    2026-11-01) after the price; best bets and leans carry it, passes do not,
    because a pass has no bar it cleared."""
    down_head, down_div = (" Bet down to |", "------------:|") if down_to else ("", "")
    header = f"| Game | Starts | Market | Selection | Model | Edge | Price |{down_head} Book |"
    divider = f"|:-----|:-------|:-------|:----------|------:|-----:|------:|{down_div}:-----|"
    if staked:
        header += " Units |"
        divider += "------:|"
    lines = [header, divider]
    for row in rows:
        game = f"{row.get('away_team', '')} @ {row.get('home_team', '')}".strip(" @")
        cells = (
            f"| {game or '-'} | {_start_eastern(row)} "
            f"| `{row.get('market', '-')}` | {_label(row)} "
            f"| {float(row.get('model_probability', 0.0)):.1%} "
            f"| {float(row.get('edge', 0.0)):+.1%} "
            f"| {_price(row.get('american_odds'))} "
            + (f"| {_price(row.get('bet_down_to'))} " if down_to else "")
            + f"| {row.get('book') or '-'} |"
        )
        if staked:
            cells += f" {float(row.get('suggested_units', 0.0)):g} |"
        lines.append(cells)
    lines.append("")
    return lines


#: The team markets whose `home`/`away` selection is a side to win.
#: Cooper, 2026-10-10: "I want the stats combined into the model", then "I
#: still want to bet underdogs but only if the model actually says it has a
#: good shot of winning ... via the stats". A team best bet must clear the
#: edge bar AND the model's moneyline win chance for that team must be at
#: least `STAT_SIDE_MIN_WIN`. A favourite always clears it; an underdog only
#: when the stats give it a real chance. One that does not keeps its opinion
#: as a lean at zero units, never a pass and never deleted. The frozen
#: snapshot is written from the unfiltered prices before the card is built,
#: so this changes stakes and nothing the forward ledger scores. Totals,
#: team totals, the regulation draw and props are not sides and are
#: untouched.
STAT_SIDE_MARKETS: frozenset[str] = frozenset({"moneyline", "puck_line", "regulation_3_way"})
STAT_SIDE_PREFIX = "Against the stats:"


def stat_side_reason(key: tuple, probabilities: Mapping[tuple, float]) -> str:
    """Why a team-side stake is withheld, or "" when the stats back it.

    The team's chance is the model's moneyline win probability on the same
    game, read from the same map the card priced from, whatever the market:
    a puck line or regulation bet on a team is a bet that team plays well,
    and the win chance is the stats' read on that.
    """
    market, _player, home, away, selection, _line, day = key
    if market not in STAT_SIDE_MARKETS or selection not in ("home", "away"):
        return ""
    chance = probabilities.get(("moneyline", "", home, away, selection, None, day))
    if chance is None:
        return (
            f"{STAT_SIDE_PREFIX} the model holds no moneyline win chance for "
            "this side, so it cannot confirm the stats give it a real chance. "
            "Recorded as a lean and staked at zero."
        )
    if float(chance) >= STAT_SIDE_MIN_WIN:
        return ""
    team = home if selection == "home" else away
    return (
        f"{STAT_SIDE_PREFIX} the model gives {team} a {float(chance):.1%} "
        f"chance to win, under the {STAT_SIDE_MIN_WIN:.0%} the card asks of a "
        "side. The price is long enough to clear the bar, but the stats do "
        "not give it a real chance. Recorded as a lean and staked at zero."
    )


#: Cooper, 2026-10-10, on the stats check above: "i still want that to
#: apply for props. i want you the model to [be] confident in them hitting
#: relative to their odds bracket". A prop best bet is staked only when the
#: model's hit chance clears what the SHORTEST price in its odds bracket
#: would need for a best bet: that price's break-even plus
#: `BEST_BET_PROP_EDGE`. So a +135 prop is held to the +111 standard and a
#: -121 prop to the -135 standard; a price at the short end of its bracket
#: is held to exactly the bar it already cleared. The brackets are the
#: default picked that day, each about eight points of break-even wide;
#: Cooper can move them. A prop that fails keeps its opinion as a lean at
#: zero units. Like the team check, this changes stakes and nothing the
#: forward ledger scores, and it is not measured against real prices.
#: (shortest, longest) American price of each bracket.
PROP_ODDS_BRACKETS: tuple[tuple[float, float], ...] = (
    (-160.0, -136.0),
    (-135.0, -111.0),
    (-110.0, 110.0),
    (111.0, 150.0),
    (151.0, 200.0),
    (201.0, 300.0),
    (301.0, 400.0),
    (401.0, 600.0),
)
PROP_CONFIDENCE_PREFIX = "Not confident enough for its odds:"


def _american_label(price: float) -> str:
    return f"{int(price):+d}" if float(price).is_integer() else f"{price:+.1f}"


def prop_bracket(price: float) -> tuple[float, float] | None:
    """The odds bracket a prop price sits in, or None outside every bracket.

    Judged on break-even probability, so the brackets meet with no gap: a
    price belongs to the longest bracket whose shortest price it is not
    shorter than.
    """
    implied = american_to_implied(price)
    longest_first = sorted(
        PROP_ODDS_BRACKETS, key=lambda bracket: american_to_implied(bracket[0])
    )
    if implied < american_to_implied(longest_first[0][1]) - 1e-12:
        return None
    for short, long in longest_first:
        if implied <= american_to_implied(short) + 1e-12:
            return short, long
    return None


def prop_confidence_floor(price: float) -> float | None:
    """The least model hit chance the card stakes a prop at this price."""
    bracket = prop_bracket(price)
    if bracket is None:
        return None
    return american_to_implied(bracket[0]) + BEST_BET_PROP_EDGE


def prop_confidence_reason(price: float, probability: float) -> str:
    """Why a prop stake is withheld, or "" when the model is confident enough."""
    floor = prop_confidence_floor(price)
    if floor is None or probability >= floor - 1e-12:
        return ""
    short, long = prop_bracket(price)
    return (
        f"{PROP_CONFIDENCE_PREFIX} the model gives it a {probability:.1%} "
        f"chance to hit; props priced {_american_label(short)} to "
        f"{_american_label(long)} need {floor:.1%}. The price clears the edge "
        "bar, but the model is not confident enough for its odds bracket. "
        "Recorded as a lean and staked at zero."
    )


def _demoted_leans_by_reason(leans: Sequence[Mapping[str, Any]]) -> list[str]:
    """Every lean that was good enough to stake, listed under WHY it was not.

    A demoted lean silently sitting in the leans table would make the
    demotion invisible to the only reader who could judge it, so each one is
    listed again with its reason. Two passes demote, for two different
    reasons, and each group gets its own heading: until 2026-09-26 every row
    carrying a reason was listed under the ladder heading, so a lone `points`
    rung that no ladder ever touched was told a sibling rung had taken its
    stake.

    Grouped on the reason the ROW carries, never re-derived here, so the card
    and the JSON cannot disagree about why. Every demoted row lands in
    exactly one group -- a reason neither pass is known to write still gets
    listed, under a heading that claims nothing about it -- because a lean
    that vanished from this list would be the hidden opinion the demotion
    exists to avoid.
    """
    ladder: list[Mapping[str, Any]] = []
    against: list[Mapping[str, Any]] = []
    unconfident: list[Mapping[str, Any]] = []
    not_starting: list[Mapping[str, Any]] = []
    excluded: dict[tuple[str, str], list[Mapping[str, Any]]] = {}
    other: list[Mapping[str, Any]] = []
    for row in leans:
        reason = str(row.get("demotion_reason") or "").strip()
        if not reason:
            continue
        market = str(row.get("market", ""))
        if reason.startswith(LADDER_DEMOTION_PREFIX):
            ladder.append(row)
        elif reason.startswith(STAT_SIDE_PREFIX):
            against.append(row)
        elif reason.startswith(PROP_CONFIDENCE_PREFIX):
            unconfident.append(row)
        elif reason.startswith(STARTER_PREFIX):
            not_starting.append(row)
        elif reason == str(STAKE_EXCLUDED_MARKETS.get(market, "")).strip():
            excluded.setdefault((market, reason), []).append(row)
        else:
            other.append(row)

    lines: list[str] = []
    if ladder:
        # The reason names the rung that kept the stake, so it differs row
        # by row and is printed on each.
        lines.extend(
            [
                "One stake per outcome: where a ladder priced one outcome "
                "at several lines, one rung is staked and the rest are "
                "recorded here.",
                "",
            ]
        )
        lines.extend(
            f"- {_label(row)} (`{row.get('market', '-')}`): "
            f"{row.get('demotion_reason')}"
            for row in ladder
        )
        lines.append("")
    if against:
        lines.extend(
            [
                "Stats check: a team bet is staked only when the model gives "
                f"that team at least a {STAT_SIDE_MIN_WIN:.0%} chance to win. "
                "These cleared the edge bar without it and are recorded here.",
                "",
            ]
        )
        lines.extend(
            f"- {_label(row)} (`{row.get('market', '-')}`): "
            f"{row.get('demotion_reason')}"
            for row in against
        )
        lines.append("")
    if unconfident:
        lines.extend(
            [
                "Stats check, props: a prop is staked only when the model's "
                "hit chance clears what the shortest price in its odds "
                "bracket would need. These cleared the edge bar without it "
                "and are recorded here.",
                "",
            ]
        )
        lines.extend(
            f"- {_label(row)} (`{row.get('market', '-')}`): "
            f"{row.get('demotion_reason')}"
            for row in unconfident
        )
        lines.append("")
    if not_starting:
        lines.extend(
            [
                "Saves, starter check: a saves prop is staked only on the "
                "goalie Daily Faceoff lists as tonight's confirmed or likely "
                "starter. These cleared the edge bar without it and are "
                "recorded here.",
                "",
            ]
        )
        lines.extend(
            f"- {_label(row)} (`{row.get('market', '-')}`): "
            f"{row.get('demotion_reason')}"
            for row in not_starting
        )
        lines.append("")
    for (market, reason), rows in excluded.items():
        # One reason per market, so it is printed once as the heading and
        # every rung it withheld is listed beneath. These are leans at zero
        # units, never passes: the opinion cleared every bar the card sets.
        lines.extend([f"Stake withheld on `{market}`: {reason}", ""])
        lines.extend(f"- {_label(row)} (`{market}`)" for row in rows)
        lines.append("")
    if other:
        lines.extend(["Recorded as a lean at zero units, for the reason given:", ""])
        lines.extend(
            f"- {_label(row)} (`{row.get('market', '-')}`): "
            f"{row.get('demotion_reason')}"
            for row in other
        )
        lines.append("")
    return lines


def _due_line_text(row: dict) -> str:
    """"over 0.5", "over 1.5" (2+ goals), "over 2.5" (hat trick), or "no goal against" (shutout)."""
    if row.get("market") == "shutout":
        return "no goal against"
    return f"over {float(row.get('line', 0.5)):g}"


def render_drought_section(card: GamedayCard) -> list[str]:
    """Cooper's Due List: a selection list, not staked bets.

    No units and no stakes: a row is a player in a category on a drought that
    has reached a bar, with the bar he reached and which rule set it ("3
    (tier)", "4 (both)"), both bars as set for him, how unlikely a streak this
    long is for him ("1 in N for him"), his shots on goal a game during the
    drought against before it (since 2026-10-31), his posted line and power-play
    unit tonight and the goalie he faces (`due_context`), the card's own chance of the
    over and its gap to the price (information beside the row, never a
    filter or a stake), the band's
    measured record from the committed backtest or "no record", and the best
    price staged for him or "not posted". Heavy juice is a flag on the row,
    never a reason to hide it. The one line under the heading is the
    backtest's headline, read from its file.
    """
    if not card.drought_built:
        return []
    lines = [f"## {SECTION_TITLE}", "", card.drought_headline, "", BREAKOUT_HEADLINE, "", BIG_GAMES_HEADLINE, ""]
    if card.drought_rows:
        lines += [
            "| Player | Team | Opponent | Puck drop | Category | Line | Last season | Drought | Bar reached "
            "| Bars (tier / surprise) | Rarity | Line tonight | Goalie faced | Shots in drought | Model | Band record "
            "| Best price | Book | Tracked at | Flag |",
            "|:--|:--|:--|:--|:--|--:|--:|--:|:--|:--|:--|:--|:--|:--|:--|:--|--:|:--|--:|:--|",
        ]
        from nhl_betting_lab.drought_forward import tracked_stake
        for row in card.drought_rows:
            flags = (["heavy juice (shorter than -160)"] if row.get("heavy_juice") else []) \
                + ([f"{LOST_IN_TESTING_FLAG} (band interval below zero)"] if drought_lost_in_testing(row) else [])
            flag = "; ".join(flags)
            odds = row.get("american_odds")
            priced = odds is not None and not (isinstance(odds, float) and odds != odds)
            tracked = f"{tracked_stake(price=odds):g}u" if priced else "-"
            lines.append(
                f"| {row.get('player')} | {row.get('team')} | {row.get('opponent')} "
                f"| {_start_eastern(row)} | {drought_category_label(row.get('market'))} "
                f"| {_due_line_text(row)} "
                f"| {row.get('last_season')} | {row.get('drought')} | {drought_bar_text(row)} "
                f"| {drought_bars_text(row)} | {drought_rarity_text(row)} | {drought_line_text(row)} "
                f"| {drought_goalie_text(row)} | {drought_shots_text(row)} "
                f"| {drought_model_text(row)} | {drought_record_text(row)} "
                f"| {drought_price_text(row)} | {row.get('book') or '-'} | {tracked} | {flag} |"
            )
        lines += ["", "A list, not bets: no units, no stakes, and none of it is in the best bets above. "
                  "\"Tracked at\" is the notional size the site's Due List record counts it at (1u, "
                  "less at +200 and longer); \"lost in testing\" marks a band whose backtest interval sits below zero.", ""]
    else:
        lines += ["_Nobody on tonight's slate qualifies._", ""]
    lines += [f"- {note}" for note in card.drought_notes]
    if card.drought_unresolved:
        lines += [
            f"- Not resolved, so no price is shown for it: {name}" for name in card.drought_unresolved
        ]
    if card.drought_notes or card.drought_unresolved:
        lines.append("")
    lines.extend(card.due_scorecard)
    return lines


def _lean_exclusion_notes(passes: Sequence[Any]) -> list[str]:
    """One line per `LEAN_EXCLUDED_SIDES` reason that moved a row from the
    leans to the passes tonight, with how many."""
    counts: dict[str, int] = {}
    for row in passes:
        get = row.get if isinstance(row, Mapping) else (lambda k, r=row: getattr(r, k, None))
        reason = lean_excluded_reason(
            str(get("market") or ""), str(get("selection") or ""), get("american_odds"),
            line=get("line"), edge=get("edge"),
        )
        if get("demotion_reason") == STRONG_DEFENCE_REASON:
            reason = STRONG_DEFENCE_REASON
        if reason and get("demotion_reason") == reason:
            counts[reason] = counts.get(reason, 0) + 1
    return [
        f"{n} cleared the lean bar and are listed with the passes: {reason}.\n"
        for reason, n in sorted(counts.items())
    ]


def render_card(card: GamedayCard) -> str:
    lines = [
        "# NHL gameday card",
        "",
        f"- Generated: {card.generated_at}",
        f"- {card.summary_line()}",
        (
            "- Included markets: **"
            + (", ".join(card.included_markets) or "none")
            + "**"
        ),
        f"- Unit size: ${BANKROLL_UNIT_DOLLARS:g}",
        "",
    ]
    lines.extend(card.late_scratches)
    lines.extend(card.last_night)

    if not card.card_generated:
        lines.extend(
            [
                "## No card",
                "",
                *[f"- {item}" for item in card.blockers],
                "",
                (
                    "**No best bet, lean, pass, or stake was produced.** An "
                    "empty card that explains itself is useful; a card with "
                    "invented content is worse than no card."
                ),
                "",
            ]
        )
    else:
        lines.extend([f"## {BEST_BETS_SECTION}", ""])
        lines.extend(
            _rows_table(card.best_bets, staked=True, down_to=True)
            if card.best_bets
            else ["_No best bets._", ""]
        )
        lines.extend([f"## {LEANS_SECTION}", ""])
        lines.extend(
            _rows_table(card.leans, staked=False, down_to=True)
            if card.leans
            else ["_No leans._", ""]
        )
        lines.extend(_demoted_leans_by_reason(card.leans))
        lines.extend(
            [
                "Leans are recorded and not staked.",
                "",
                *_lean_exclusion_notes(card.passes),
                f"## {PASSES_SECTION}",
                "",
            ]
        )
        lines.extend(
            _rows_table(card.passes[:25], staked=False)
            if card.passes
            else ["_No passes._", ""]
        )
        if len(card.passes) > 25:
            lines.extend(
                [
                    f"_{len(card.passes) - 25} further passes not listed._",
                    "",
                ]
            )
        lines.extend(
            [
                (
                    "These are genuine model judgements about markets that "
                    "were priced and modelled. They are **not** the same thing "
                    "as the excluded markets below."
                ),
                "",
            ]
        )

    # The quarantined rows still carry `_removed_units`, so the result object
    # recomputes the removed stake rather than being told it — the rendered
    # total and the rows it lists cannot disagree.
    lines.extend(
        render_quarantine_section(
            QuarantineResult(playable=[], quarantined=card.quarantined)
        )
    )

    if card.stat_sides_built:
        lines.extend(
            render_stat_sides(
                StatSides(
                    rows=card.stat_sides,
                    removed_by_guard=card.stat_sides_removed_by_guard,
                    without_opinion=card.stat_sides_without_opinion,
                ),
                _start_eastern,
            )
        )

    if card.hits_lines_built:
        lines.extend(
            render_hits_lines(
                HitsLines(
                    rows=card.hits_lines,
                    fetched=card.hits_lines_fetched,
                    removed_by_guard=card.hits_lines_removed_by_guard,
                    without_opinion=card.hits_lines_without_opinion,
                ),
                _start_eastern,
            )
        )

    lines.extend(render_drought_section(card))
    if card.hot_built:
        from nhl_betting_lab.hot_list import render_section as render_hot_section

        lines.extend(render_hot_section(card.hot_rows, card.hot_notes, card.hot_unresolved))
    if card.points_parlay_legs is not None:
        from nhl_betting_lab.points_parlay import ParlayLearning, PointsParlay, render_section as render_parlay

        lines.extend(render_parlay(
            PointsParlay(legs=card.points_parlay_legs, missing_games=card.points_parlay_missing,
                         removed_by_guard=card.points_parlay_removed_by_guard,
                         learning=ParlayLearning.from_payload(card.points_parlay_learning)),
            _start_eastern,
        ))
    lines.extend(card.layer_scorecard)

    if card.unresolved_names:
        shown = card.unresolved_names[:20]
        lines.extend(
            [
                "## Names that could not be matched",
                "",
                (
                    "These appeared in the provider's prices and could not be "
                    "matched to a modelled team or player, so they produced "
                    "**no selection**. That is not a judgement about them — it "
                    "is a join that did not land. A fuzzy match would produce "
                    "a confident price for a bet nobody placed, on a row that "
                    "looks exactly like a correct one."
                ),
                "",
                *[f"- {name}" for name in shown],
                "",
            ]
        )
        if len(card.unresolved_names) > len(shown):
            lines.extend(
                [
                    f"_{len(card.unresolved_names) - len(shown)} further "
                    "unmatched name(s) not listed._",
                    "",
                ]
            )

    if card.partial_markets:
        lines.extend(["## Priced game by game", ""])
        for market, reason in sorted(card.partial_markets.items()):
            lines.append(f"- `{market}`: {reason}")
        lines.append("")

    lines.extend(["## Excluded markets", ""])
    if card.excluded_markets:
        for market, reason in sorted(card.excluded_markets.items()):
            lines.append(f"- `{market}`: {reason}")
    else:
        lines.append("- None.")
    lines.extend(
        [
            "",
            (
                "An excluded market is **not** a pass, an avoid, or a no-value "
                "call, and no price was invented for it."
            ),
            "",
            "## Safety",
            "",
            *[
                f"- {label.replace('_', ' ').capitalize()}: "
                f"**{'Yes' if value else 'No'}**"
                for label, value in sorted(card.safety.items())
            ],
            "",
            "## Standing notes",
            "",
            *[f"- {note}" for note in card.notes],
            "",
        ]
    )
    return "\n".join(lines)


def save_card(card: GamedayCard, *, output_dir: Path | None = None) -> dict[str, str]:
    directory = Path(output_dir) if output_dir else Path(OUTPUTS_DIR)
    directory.mkdir(parents=True, exist_ok=True)
    markdown = directory / CARD_MARKDOWN_FILENAME
    markdown.write_text(render_card(card), encoding="utf-8")
    json_path = directory / CARD_JSON_FILENAME
    payload = dict(card.__dict__)
    payload["selection_fingerprint"] = card.selection_fingerprint()
    payload["total_units"] = card.total_units
    json_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    return {"markdown": str(markdown), "json": str(json_path)}
