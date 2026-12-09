# NHL Betting Lab

Gated research tooling for NHL player props and team markets. It produces
measured, calibrated recommendation cards. **It never places a bet, and it
never invents a price.**

Player props are the primary product: shots on goal, points, goals (including
anytime scorer), assists, goalie saves, blocked shots, and hits — with the
alternate ladders riding the same markets. Team markets — moneyline, puck
line, totals, the regulation 3-way, and team totals — are priced and
modelled so that an edge anywhere can be found. What is deliberately *not*
wired, and why, is recorded in
[`docs/periphery_markets_decision.md`](docs/periphery_markets_decision.md).

Read [`CLAUDE.md`](CLAUDE.md) for the operating rules and
[`docs/what_we_can_and_cannot_claim.md`](docs/what_we_can_and_cannot_claim.md)
before believing any number this repository produces.

## The current answer to "does this work"

**No demonstrated edge, at full population, in either direction.** Buying
every retained event rather than a sample took the measurement to
**25,911 distinct wagers** in the four-hour window: **−0.3%, 95% interval
−1.5% to +1.0%**, which includes zero. (This line has quoted 25,949, from a
local store that no longer exists, and 25,009, from a rebuild on an
incomplete team-name map that dropped one side of every Utah game; see
`CLAUDE.md`.) The earlier +1.4% was a small sample and a
duplicated store; a later **−1.6% over 73,918** counted each of the ~2.8 book
quotes on one selection as its own bet, which measured a strategy the card
would never run and narrowed every interval by about √2.8. One wager is now
one bet at the best price the card could have taken. Best-of-N is
optimistically biased the other way, so those two numbers bracket the truth;
both ends are at or below zero.

Nothing survives correction *and* replicates. `points` (−4.4% over 6,194
wagers) and `blocked_shots` (+4.9% over 4,286) both survive correction on
the pooled window. `points` also survives within 2025-26 alone and is not
confirmed on 2024-25; `blocked_shots` survives within neither season. So
neither survives correction and then replicates. This line used to call
`points` a replicated loss; that came from a replication record built by
counting every book's quote as a bet.

The mechanism is understood rather than merely observed. The model is
**overconfident by 9 to 12 points on exactly the bets it selects** — it says
65%, the truth is 53% — while being calibrated overall, which is the
signature of a selection effect rather than a broken model. Regressing the
outcome on both views gives the market a coefficient of 0.97 and the model
0.03 with an interval spanning zero: **when the two disagree, the market is
right and the model's disagreement carries no information.** Line shopping
across eight books was tested too and there is nothing to harvest.

`data/manual/staging_provider_policy.json` nevertheless allowlists twelve
markets, at Cooper's decision and against the evidence bundle's own
recommendation, so the card does post selections: recommendations from a
model with no demonstrated edge, and every report says so. The full account is in
[`docs/why_the_model_has_no_edge.md`](docs/why_the_model_has_no_edge.md);
`data/outputs/what_we_can_claim.md` is regenerated every run and always says
what the measurements actually support.

## Setup

```bash
/opt/homebrew/opt/python@3.12/bin/python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install -e .
```

The production credential is the GitHub secret `NHL_ODDS_API_KEY`. For local
work only, copy `.env.example` to `.env`, fill it in, and `chmod 600 .env`. The
key is never printed, written, compared, or committed;
`tests/test_no_secrets_committed.py` enforces that.

## Commands

Every command below is read-only with respect to bets, policy, and receipts.
The two that spend credits say so and require an explicit flag.

### Data — free, public, no credential

```bash
# Fetch schedules, boxscores and the player-name registry. A completed game is
# never refetched, so a second run over the same window costs almost nothing.
PYTHONPATH=src .venv/bin/python scripts/fetch_nhl_data.py

# Rebuild the processed tables from the cache. No network access at all.
PYTHONPATH=src .venv/bin/python scripts/build_datasets.py
```

### Measurement — offline, no credits

```bash
# Walk-forward calibration -> data/outputs/props_calibration.md
PYTHONPATH=src .venv/bin/python scripts/run_props_calibration.py

# Price-based backtest -> data/outputs/player_props_backtest.md
PYTHONPATH=src .venv/bin/python scripts/run_player_props_backtest.py

# Cooper's Due List (70+ pts / 30+ g / 30+ a last season; listed when the
# drought reaches EITHER bar: the tier bar from last season's total, 3/4/5 games
# by band, or the surprise bar from his own hit rate, the smallest n with
# (1-p)^n <= 0.05) against bought prices -> data/outputs/drought_rule_backtest.md
PYTHONPATH=src .venv/bin/python scripts/run_drought_rule_backtest.py
# Settle the card's Due List and restate the rule's own forward record (offline)
PYTHONPATH=src .venv/bin/python scripts/run_drought_rule_forward.py
# Build today's Due List and Hot List for the 3 AM board, before the card
# (Publish Site runs it; it records, stakes and freezes nothing)
PYTHONPATH=src .venv/bin/python scripts/build_early_lists.py

# Did a result on one window hold on another? -> data/outputs/replication.md
PYTHONPATH=src .venv/bin/python scripts/run_replication.py \
    --discovery data/outputs/player_props_backtest_2025-26.json \
    --test data/outputs/player_props_backtest_2024-25.json

# The same bets with each interval counted per bet and per game, side by side
# (aggregate JSON; the report itself is unchanged). The Backtest Rerun
# workflow rebuilds every saved backtest report this way on the bought prices,
# uploading only the aggregate reports, and commits nothing.
PYTHONPATH=src .venv/bin/python scripts/run_player_props_backtest.py --phase late \
    --interval-comparison data/outputs/rerun/intervals_late.json

# Team markets, calibrated and priced -> data/outputs/team_markets_measurement.md
PYTHONPATH=src .venv/bin/python scripts/run_team_markets_measurement.py

# What the evidence supports -> data/outputs/what_we_can_claim.md
PYTHONPATH=src .venv/bin/python scripts/run_what_we_can_claim.py

# Modern stats (Corsi, Fenwick, xG, PDO, GSAx, iCF/ixG) as a shadow model,
# never on the card -> data/outputs/shadow_stats.md. --fetch downloads the
# free NHL play-by-play for every game not yet cached.
PYTHONPATH=src .venv/bin/python scripts/run_shadow_stats.py --fetch

# Period markets (h2h, three-way, spreads, totals for periods 1-3) as a
# shadow model, never on the card: walk-forward log loss and Brier against
# league period rates -> data/outputs/period_markets.md. Reads the same
# play-by-play cache; --fetch fills it (free, no odds credits).
PYTHONPATH=src .venv/bin/python scripts/run_period_markets.py

# Shadow models for power-play points, faceoffs won and shot attempts
# (player_shots, ASSUMED to be attempts until a posted line is checked),
# never on the card -> data/outputs/player_extras.md. Outcomes only, no odds;
# reads the same play-by-play cache, --fetch fills it.
PYTHONPATH=src .venv/bin/python scripts/run_player_extras.py --fetch

# First and last goal scorer as a shadow model, never on the card, scored
# walk-forward on outcomes -> data/outputs/scorer_markets.md. --fetch
# downloads free NHL play-by-play; no odds, no credit.
PYTHONPATH=src .venv/bin/python scripts/run_scorer_markets.py --fetch

# The three shadow models above against prices that were for sale: one bet per
# wager at the best price, flat stake, the card's measurement bars (3.5% period
# markets, 6% player markets), game-clustered intervals corrected across every
# figure -> data/outputs/new_market_backtest.md (aggregates only, no price,
# line or book). Reads the bought responses (data/raw/new_market_prices, never
# committed; in CI pulled from the private repository). No credit.
PYTHONPATH=src .venv/bin/python scripts/run_new_market_backtest.py --fetch
```

### The card — offline, gated

```bash
# Tonight's starting goalies from Daily Faceoff (free). A saves stake goes
# only on a goalie listed as confirmed or likely; run it before the card.
PYTHONPATH=src .venv/bin/python scripts/fetch_starting_goalies.py

# Prices whatever the policy allows and recommends only where the measured
# bars clear; a slate with no qualifying edge yields a card with no
# selections that says why. Every priced opinion is also frozen into
# data/archive/priced_snapshots/ — the day's first opinion stands, never
# repriced.
PYTHONPATH=src .venv/bin/python scripts/run_gameday_card.py

# Settle pending snapshots against final boxscores and rebuild the
# accumulating forward-evidence report. Offline; only ever appends.
PYTHONPATH=src .venv/bin/python scripts/run_forward_evidence.py

# Score every frozen opinion against the market's last word before puck drop.
# Offline: it reads the capture store, fetches nothing, spends nothing.
PYTHONPATH=src .venv/bin/python scripts/run_closing_line_value.py
# It also writes clv_by_market.json (data/processed and data/outputs): the
# bets' CLV per market, aggregate only, which the next card sizes each best
# bet's stake on (x1.5 above zero, x0.5 spanning, x0.25 below, unchanged under
# 200 bets or 30 games; nhl_betting_lab.clv_staking, Cooper 2026-11-10).

# Best bets by the run that first listed them (morning card, afternoon update,
# pre-game update): results from the ledger, CLV from the captures. Reads the
# card history on card-feed; aggregate only. Gameday Refresh runs it inside
# the CLV step, the one step that may read the private store.
git fetch origin +refs/heads/card-feed:refs/remotes/origin/card-feed
PYTHONPATH=src .venv/bin/python scripts/run_pick_timing.py --card-feed origin/card-feed

# The weekly review's scorecard (Cooper, 2026-11-12): best bets a day, the
# staked record by market and side, and every opinion on the self-learned
# edge, walk-forward, flagged by side when it loses or wins in both halves.
# Offline, aggregate only. --ledger takes card-feed's forward_evidence/ folder
# (or one CSV); it defaults to data/processed/forward_evidence.csv.
PYTHONPATH=src .venv/bin/python scripts/run_weekly_review.py --card-feed origin/card-feed

# Decide whether the card is worth an email and write the comment body.
PYTHONPATH=src .venv/bin/python scripts/post_card_to_issue.py --out comment.md
```

### Provider — the two that touch the network

```bash
# Confirm the credential is present. Costs no quota; prints only its length.
PYTHONPATH=src .venv/bin/python scripts/check_provider_credential.py

# How many credits are left. The /v4/sports listing is documented as free.
PYTHONPATH=src .venv/bin/python scripts/check_provider_quota.py

# Which NHL markets does the provider actually serve? Probes each candidate
# individually, so one bad name cannot hide the others.
PYTHONPATH=src .venv/bin/python scripts/discover_nhl_markets.py --live \
    --credit-cap 120

# Assess whatever is already staged. No credits.
PYTHONPATH=src .venv/bin/python scripts/run_provider_shadow.py

# Live shadow fetch. Team markets are a handful of credits; props are one
# credit per market per region per event and the cap is hard: 19 markets at
# the default two regions count 38 credits an event, so 190 buys 5 events.
# The card reads what this stages, through the policy's gates.
PYTHONPATH=src .venv/bin/python scripts/run_provider_shadow.py --live --props \
    --credit-cap 190

# Record the market's current best price on every selection, for closing-line
# value. Run repeatedly through the evening; the closing price for a game is
# the last capture strictly before its start.
PYTHONPATH=src .venv/bin/python scripts/capture_closing_lines.py --live \
    --credit-cap 400

# Merge two copies of the capture store without losing a row. Used by the
# private store's push on every day file it writes.
PYTHONPATH=src .venv/bin/python scripts/merge_capture_store.py \
    --mine mine.csv --theirs theirs.csv --out store.csv

# Push this run's closing prices to the PRIVATE store
# (cooperross399/nhl-closing-lines), or pull the whole store into a file
# outside the workspace for the CLV report. Needs NHL_CLOSING_LINES_TOKEN.
# A push refuses this public repository as a target, and any target the
# GitHub API does not call private; a pull refuses to write inside the
# workspace. Closing Lines and Gameday Refresh run it.
PYTHONPATH=src .venv/bin/python scripts/private_closing_store.py push \
    --processed-dir data/processed
PYTHONPATH=src .venv/bin/python scripts/private_closing_store.py pull \
    --out "$RUNNER_TEMP/private-closing-store/closing_line_captures.csv"

# Line Movement's capture chain, which lives only on branch `movement` of the
# same private repository. Every round restores it (pull, then unseal any
# sealed round), pushes this round to it (default branch only), checks the tip
# holds the round (verify), and seals what the tip lacks with
# NHL_CHAIN_FALLBACK_KEY when that check did not pass. Needs
# NHL_CLOSING_LINES_TOKEN (and the key, for seal/unseal). A missing `movement`
# branch is refused, never recreated by a round (--allow-new-chain seeds one).
PYTHONPATH=src .venv/bin/python scripts/private_movement_chain.py pull --dest data/processed
PYTHONPATH=src .venv/bin/python scripts/private_movement_chain.py unseal --dest data/processed
PYTHONPATH=src .venv/bin/python scripts/private_movement_chain.py push --processed-dir data/processed
PYTHONPATH=src .venv/bin/python scripts/private_movement_chain.py seal --processed-dir data/processed \
    --out "$RUNNER_TEMP/sealed/round.enc"
PYTHONPATH=src .venv/bin/python scripts/private_movement_chain.py verify --processed-dir data/processed
```

# Rebuild the price CSVs from the raw cached responses. Free, and the reason
# a clobbered file is a five-minute recovery rather than a re-purchase.
PYTHONPATH=src .venv/bin/python scripts/rebuild_price_files.py

# Capture today's board again, so line MOVEMENT becomes observable. Every
# price this lab ever held was taken once, four hours before puck drop, and
# a single observation cannot show a line moving. Writes only under
# data/processed/line_movement/ — never staging, never the ledger.
PYTHONPATH=src .venv/bin/python scripts/capture_line_movement.py --live \
    --credit-cap 600
# The 15:30 UTC round asks only the games facing off within 150 minutes
# (the afternoon starts no other round can close); a night without one
# spends nothing.
PYTHONPATH=src .venv/bin/python scripts/capture_line_movement.py --live \
    --credit-cap 600 --max-lead-minutes 150

# Capture who is NOT playing, and when that became knowable. Free: the NHL's
# own API, no provider credits. Runs in the same job as the price capture so
# the two share an instant and can be joined — which is what makes "was the
# scratch public before the market moved?" answerable a season from now.
PYTHONPATH=src .venv/bin/python scripts/capture_deployment.py

# Capture who was PROMOTED, and when that became knowable. The other half of
# the deployment signal: scratches say who is out, this says who moved up to
# the first line or the top power-play unit — the "usage about to rise" event
# that costs the model -6.44% over 5,661 bets. Free, no provider credits,
# game days only, polite delay. CANNOT be collected retroactively.
PYTHONPATH=src .venv/bin/python scripts/capture_line_combinations.py

# Record tonight's referee crews and add past games' crews to
# data/processed/referee_games.csv (newest first, --budget a run). The card
# moves each game's goals by its crew (Cooper, 2026-10-21). Free.
PYTHONPATH=src .venv/bin/python scripts/fetch_referees.py

# Record PostHockey's pre-game win probability for tonight's games not yet
# started, to data/processed/posthockey_tonight/<day>.csv. The card moves each
# moneyline half way to it, total held (Cooper, 2026-10-25). Free.
PYTHONPATH=src .venv/bin/python scripts/fetch_posthockey_pregame.py

# Cache the NHL shift charts (who was on the ice) for final games, newest
# first, --budget a run. run_shadow_stats.py --tables-only rates each skater's
# defence from them (on-ice 5v5 xG against relative to his team) and the card
# moves each club's defence for tonight's lineup (2026-10-26). Free.
PYTHONPATH=src .venv/bin/python scripts/fetch_shift_charts.py --budget 800

# Send each team's newest forward lines (L1-L4) and power-play units (PP1/PP2)
# from today's capture to The Lineup, Cooper's DFS lineup builder, by player
# name only, with D pairs and goalies in their own keys. Nothing older, no ids,
# no PK or IR group. Not evidence; nothing in the lab reads it back. Needs
# LINEUP_INGEST_TOKEN; without it, sends nothing.
PYTHONPATH=src .venv/bin/python scripts/publish_lineup_lines.py

# Send tonight's expected DraftKings points, p10/p90 and bonus chances to The
# Lineup, books' de-vigged means replacing the model's where a prop is staged.
# Derived means only: no price, line, book or id leaves. Touches no card.
PYTHONPATH=src .venv/bin/python scripts/publish_lineup_projections.py

# Scan the captured ladders for a book contradicting ITSELF: quoting a harder
# threshold as likelier than an easier one, which no view about hockey is
# needed to see. Free, reads only what is already captured. Counts occurrences
# and states the denominator; it settles nothing and reports no return. The
# return test is registered in docs/pre_registered_ladder_coherence.md.
PYTHONPATH=src .venv/bin/python scripts/run_ladder_coherence.py

### Historical prices — the expensive one

```bash
# Free: print what a purchase would cost and stop.
PYTHONPATH=src .venv/bin/python scripts/buy_historical_props.py \
    --from 2025-01-05 --to 2025-01-05

# Which prop markets does the provider retain at all? Probes --probe-events
# events (five by default) spread across the window. Each one not already
# bought is gated at up to 10 x markets x regions (140 at the defaults) before
# it is asked, and the day listings come out of the same cap, so a cap of 60
# probes only what the cache already holds.
PYTHONPATH=src .venv/bin/python scripts/buy_historical_props.py \
    --probe --live --from 2026-01-10 --to 2026-01-10 --credit-cap 60

# Free: which (event, snapshot) pairs the raw cache holds. Pick one the
# store has, so the venues are compared at the same moment.
PYTHONPATH=src .venv/bin/python scripts/probe_low_vig_venues.py --list-events

# Free: print what the venue probe would ask, and its worst case, and stop.
PYTHONPATH=src .venv/bin/python scripts/probe_low_vig_venues.py

# One event, one snapshot, capped: do Pinnacle, Novig, ProphetX and Betfair
# quote NHL player props at all, and at what margin? The venues outside
# `us,us2`. Also runnable as the manual-dispatch Venue Probe workflow.
PYTHONPATH=src .venv/bin/python scripts/probe_low_vig_venues.py \
    --live --credit-cap 400

# Which books, in which provider regions, quote NHL hits right now? One
# upcoming event, one request per region and market, capped on measured
# spend; names books and outcome counts, never a price. Also runnable as the
# manual-dispatch Hits Source Probe workflow.
PYTHONPATH=src .venv/bin/python scripts/probe_hits_sources.py \
    --live --credit-cap 30

# Tonight's PrizePicks hits lines (region us_dfs), for the card's unstaked
# "Hits lines (PrizePicks)" list: each line with the model's chance, no
# stake, no odds. Writes data/staging/dfs_hits_lines.csv, which the card's
# priced inputs never read. One credit per game returning hits; Gameday
# Refresh runs it after the price fetch.
PYTHONPATH=src .venv/bin/python scripts/fetch_dfs_hits_lines.py \
    --live --credit-cap 20
```

# Team markets, from the bulk endpoint — far cheaper, per snapshot not per event
PYTHONPATH=src .venv/bin/python scripts/buy_historical_team_prices.py \
    --from 2024-10-08 --to 2026-04-15

# The new markets (period markets, power-play points, faceoffs won, player
# shots, first and last scorer; 17 keys). Free dry run: 10 x markets x regions
# x events from the local tables (340 an event at worst at us,us2).
PYTHONPATH=src .venv/bin/python scripts/buy_new_market_prices.py \
    --from 2024-10-04 --to 2026-04-16

# Measure the real per-event charge on 20 events spread across the window and
# project the full buy from it -> data/outputs/new_market_probe.md. Spends up
# to the cap, listings included. Then the buy itself drops --probe-events.
PYTHONPATH=src .venv/bin/python scripts/buy_new_market_prices.py \
    --from 2024-10-04 --to 2026-04-16 --probe-events 20 --live --credit-cap 4000

# Tonight's unstarted regular-season games, live: 1 credit per market returned
# per region, 34 an event at worst. The New Market Prices workflow runs it daily.
PYTHONPATH=src .venv/bin/python scripts/capture_new_market_prices.py --live --credit-cap 640

# The responses live only in the PRIVATE repository (branch `new-markets` of
# cooperross399/nhl-closing-lines), gzip, one file per response, add-only.
# The pull refuses a folder inside the CI workspace.
NHL_CLOSING_LINES_TOKEN=... PYTHONPATH=src .venv/bin/python \
    scripts/private_new_market_store.py pull --prices-dir /tmp/new-market-prices
NHL_CLOSING_LINES_TOKEN=... PYTHONPATH=src .venv/bin/python \
    scripts/private_new_market_store.py push --prices-dir /tmp/new-market-prices
```

Props: between one and ten credits per market per event, per region, and the
lab asks two regions (`us,us2`). The provider documents ten for its bulk
historical endpoint and is ambiguous about the per-event one, so the real rate
is read from `x-requests-last` as it is spent and the cap is enforced against
the pessimistic reading; measured, it is ten per market returned, per region.
Team markets come from the bulk historical endpoint at `10 x markets x regions`
**per snapshot**, so a whole slate costs sixty credits at the lab's two regions
(`us,us2`) whether it holds four games or fourteen. Either way this is a
spending decision rather than a default.

### Gates and tests

```bash
# Assemble everything a human needs to decide on allowlisting a market.
# Read-only: it writes no receipt and approves nothing.
PYTHONPATH=src .venv/bin/python scripts/run_allowlist_evidence.py

# Decide whether a calibration correction ships, against real prices, with
# the verdict recorded to disk for the card's gate to read.
PYTHONPATH=src .venv/bin/python scripts/run_correction_experiment.py

# Decide whether the back-to-back rest adjustment ships, the same way.
PYTHONPATH=src .venv/bin/python scripts/run_rest_experiment.py

# The same decision for the props side of rest.
PYTHONPATH=src .venv/bin/python scripts/run_props_rest_experiment.py

# Does a player's recent form make better prop bets? Prices the card's
# long-run rates and recent form on the same bought prices. Records no verdict
# the card reads (Props Form Test workflow runs it in CI).
PYTHONPATH=src .venv/bin/python scripts/run_props_form_experiment.py

# Does the favourite, home ice and tonight's two teams improve the goalie
# saves projection? Walk-forward on outcomes and on the bought saves prices,
# against the current model (Saves Model Study workflow runs it in CI).
PYTHONPATH=src .venv/bin/python scripts/run_saves_model_study.py

# Does the card's learning from its own results (`self_learning`) pick
# better bets? Walk-forward over the forward ledger: each day priced with what
# had settled before it, against the card as it was.
PYTHONPATH=src .venv/bin/python scripts/run_self_learning_check.py --ledger data/processed/forward_evidence.csv

# Which model layers added from 2026-10-22 help on the settled live picks?
# Takes each layer out alone and reprices the same settled wagers against the
# same frozen prices. The Layer Scoring workflow runs it every Monday at
# 00:30 UTC (and on dispatch), no credit; Gameday Refresh restores its
# `layer-scoring` artifact, the Monday card carries a "Layer scorecard"
# section, and card-feed carries the report as latest_layer_scoring.md.
PYTHONPATH=src .venv/bin/python scripts/run_layer_scoring.py --history-dir dist/data/history

# How far has league scoring moved, does a three-week move persist, what does
# the scoring-environment factor do to the settled ledger's bets, and what
# PostHockey blend weight do the settled games support? Information only; the
# card fits both itself (Scoring Environment Study workflow, no credit).
PYTHONPATH=src .venv/bin/python scripts/run_scoring_environment.py --history-dir dist/data/history

# Does the dialled-in hits model (rink scorer, measured shrinkage, recency,
# own-games spread) price hits better? Walk-forward on outcomes and on the
# bought hits prices, overs and unders apart (Hits Model Study workflow).
PYTHONPATH=src .venv/bin/python scripts/run_hits_model_study.py

# Does shots on goal's own-games spread (and its measured shrinkage) price
# shots better? Walk-forward on outcomes, calibration by line, the bought
# card-window prices, and a forward-ledger replay, under the rule fixed in
# docs/sog_dispersion_decision_rule.md (Shots Model Study workflow, no credit).
PYTHONPATH=src .venv/bin/python scripts/run_sog_model_study.py

# Would a stricter rule for shots on goal overs (a 12% bar, a +200 cap, or no
# overs) have helped, on the bought card-window prices and the forward ledger
# from 2026-10-22? Rule fixed in docs/sog_over_rule_decision_rule.md (Shots
# Model Study workflow, `study: over_rule`, no credit).
PYTHONPATH=src .venv/bin/python scripts/run_sog_over_rule_study.py

# Do a centred power-play proxy or a measured shrinkage fix the low points
# and assists means? Walk-forward on outcomes, the bought prices and the
# forward ledger, by side, against a rule fixed in the script
# (Points Model Study workflow, no credit). Neither shipped on 2026-11-10.
PYTHONPATH=src .venv/bin/python scripts/run_points_model_study.py

# Which Due List settings are best? Searches the qualifier, drought bar and
# price window, scores each season's winner on the other season, and runs the
# same search on no-edge simulations. Changes no setting (Due List Tuning
# workflow runs it in CI on the bought prices).
PYTHONPATH=src .venv/bin/python scripts/run_due_list_tuning.py

# Do 2-goal games, hat tricks and shutouts come "due"? Hit rates by drought
# against each player's own rate, and the goals over 1.5 / 2.5 priced (Due List
# Tuning workflow runs it in CI on the bought prices).
PYTHONPATH=src .venv/bin/python scripts/run_due_list_big_games.py

# Where does the Due List make money, and would a Hot List (streaks and form)?
# This season's graded Due List sliced by group, price and drought; the shipped
# rule and a streak sweep on the bought prices; both on this season's forward
# ledger (Due List Tuning workflow runs it in CI).
PYTHONPATH=src .venv/bin/python scripts/run_due_hot_research.py --ledger-dir <card-feed forward_evidence folder>

# Refine the Due List's 1+ assist and 1+ point bars: every floor, drought bar and
# price window on both bought seasons and this season's forward ledger, ranked
# by the worst of the three (Due List Tuning workflow runs it in CI).
PYTHONPATH=src .venv/bin/python scripts/run_due_list_refine.py --ledger-dir <card-feed forward_evidence folder>

# Should the Due List take breakout players? Replays a rule fixed in advance on
# this season's forward ledger, split into halves (Due Breakout Study workflow
# runs it in CI; no credit, aggregates only).
PYTHONPATH=src .venv/bin/python scripts/run_due_breakout_research.py --ledger-dir <card-feed forward_evidence folder>

# How good are the DFS projections? Walk-forward MAE, rank and ceiling coverage
# of the lab's DraftKings projection against DK averages and the app's old
# formula (DFS Projection Test workflow runs it in CI on the bought prices).
PYTHONPATH=src .venv/bin/python scripts/run_dfs_projection_test.py

# The provider policy PR gate. Exits non-zero when the paperwork does not hold.
PYTHONPATH=src .venv/bin/python scripts/run_policy_pr_gate.py

# Do the experiments still decide what the repository says they decided?
# Compares the verdicts produced now against the ones committed. Reads and
# reports; never edits a live verdict. Exit 1 means something moved.
PYTHONPATH=src .venv/bin/python scripts/check_verdict_drift.py

PYTHONPATH=src .venv/bin/python -m pytest -q
PYTHONPATH=src .venv/bin/python -m compileall -q -f src scripts tests web
```

`pytest -q` over the whole suite is the only run there is. A subset run — a
path, `-k`, `-m`, `--ignore`, `--ignore-glob`, `--deselect`, an `addopts` in
`pyproject.toml`, or the same through `PYTEST_ADDOPTS` — exits 1 before a test
runs. The narrowing flags are read back off pytest's own configuration rather
than looked for in a command line, so they read the same however they were
assembled; a positional path is caught by its effect, when a hard-rule guard
collects nothing. Losing one test of a guard is caught too: the floor is per
TEST, comparing what each guard module defines on disk against what the run
collected (`tests/conftest.py`, `tests/test_the_guards_exist.py`).

A run with a skip, an xfail or an xpass in it exits 1 as well — including a
skip decided during COLLECTION, which is the shape a module-level
`pytest.skip(allow_module_level=True)` or `pytest.importorskip` takes and
which the run-time hook alone was measured not to see. There is no exemption
list.

CI's required status check is the job named **`Full test suite`**, and
`tests/test_workflows.py` pins that job to this same invocation by parsing the
workflow and executing its run blocks under stubs: the suite line may carry
only `-q`, `-rs` or `--color=no` and must be launched by `python -m coverage
run -m pytest`; the job may carry no `if:`, `needs:` or `strategy:`, and no
other job in that file may carry an `if:` for a `needs:` to point at; every
line in that file's `PINNED_TOOL_LINES` is pinned as a whole command and
observed under stubs to be reached; and every step of the job that starts an
interpreter must have `PYTHONSAFEPATH: "1"` in effect, which keeps the checkout
ROOT off `sys.path` so a `coverage.py` or `pyflakes.py` sitting there is not
the tool that runs. It does not touch the explicit `PYTHONPATH: src`.
`tests/test_the_guards_exist.py` refuses the TRACKED half of both places; an
untracked file on the `PYTHONPATH` entry is reached by neither, and is executed
as a known gap there rather than described as covered.

## Where the card comes from

GitHub Actions, not a laptop. **Gameday Refresh**
(`.github/workflows/gameday-refresh.yml`) runs daily in season and posts each
card to the pinned issue **NHL Betting Lab — Claude Operating Home**. When the
selections differ from the previous card, the comment's first paragraph
contains the phrase `Selections changed`.

**Closing Lines** (`.github/workflows/closing-lines.yml`) keeps the best price
on every selection in a **private repository, `cooperross399/nhl-closing-lines`**,
one file per UTC day. This repository is public, and a store here (a branch, a
release, a Pages site or an artifact) would be a downloadable odds file, which
the provider's terms forbid. Closing Lines buys nothing on its own schedule:
Line Movement Capture's fetch already carries the prices, so Closing Lines runs
each time Line Movement completes, pulls Line Movement's capture chain from
branch `movement` of the private repository onto its own runner (it uploads
nothing), derives the best price per selection per round from every day it
carries, and pushes those rows to the private store, the bulk moneyline, puck
line and total included (each Line Movement round asks for them beside the
per-event markets). An opinion in a market no round priced before face-off,
such as a day captured before the bulk request was added or a round whose bulk
request failed, is named as uncaptured rather than as a price the books pulled.
It can still be dispatched by hand to force a paid capture. The push and
Gameday Refresh's read both use the Actions secret
**`NHL_CLOSING_LINES_TOKEN`**: a fine-grained token limited to
`cooperross399/nhl-closing-lines` with Contents read and write. Closing Lines
stays disabled until that secret exists.

**The movement chain is private too (stage two):** Line Movement's capture
chain, which the store is derived from and which holds every captured price,
lives only on the private repository's `movement` branch. Line Movement
restores from it and pushes each round to it; a round the private tip does
not hold after the push is kept only sealed, encrypted with Cooper's key
(`NHL_CHAIN_FALLBACK_KEY`), until the next round brings it home. **Never re-run
a Line Movement run created before stage two merged:** a re-run executes that
run's old workflow, which pulled the whole private chain and uploaded it
publicly (CLAUDE.md). Public `line-movement` artifacts uploaded before
stage two stay downloadable until they expire. CLAUDE.md records both stages.

Gameday Refresh pulls the private store into the runner's temp directory
(never into `data/processed`, which it uploads publicly as `gameday-state`),
pulls the private movement chain beside it, and scores the union of the two
into `data/outputs/closing_line_value.md`: beat-the-close rate, CLV%, and the
de-vigged expected value at the closing line, for opinions and for bets
separately (a "bet" there, as in the forward-evidence report, is an opinion
clearing the 6% prop / 3.5% team measurement bar, not a bet the card staked),
and for the opinions clearing the card's best-bet bar as far as a frozen row
shows it (12% prop / 9% team, -160 to +600, no `points`, a moneyline side at
40%+ to win, a prop clearing its odds-bracket floor; it approximates the
staked bets and is not a list of them), with every interval clustered by game (one game's sides, rungs
and players are not independent trials). The report is aggregate: counts,
rates and intervals, never a price, a line or a book. It is the earliest honest
signal that the model is finding something — and it is not profit, which the
report says out loud.

Every run — including a "skip" run — also publishes the rendered comment, a
one-object status file, and the forward-evidence report to the **`card-feed`
branch** (`latest_card_comment.md`, `latest_status.json`,
`latest_forward_evidence.md`). That branch is how the scheduled cloud
routines read the card and track the season without any GitHub API
credential: a cloud session cloning this repository sees it over plain git.
A day with no new `card-feed` commit means the workflow itself did not
finish.
Only runs on the default branch post to the operating home or publish to
`card-feed`: a run dispatched on a feature branch builds and gates the card
as a rehearsal and publishes nothing, and the status line names the ref that
wrote it so the backup's precheck counts only a card `main` published.

The forward ledger is also backed up on the `card-feed` branch as one file per
snapshot day, `forward_evidence/<day>.csv` (a single file passed GitHub's 100 MB
limit on 2026-10-21). `scripts/split_forward_ledger.py split LEDGER DIR` writes
them and `scripts/split_forward_ledger.py join DIR LEDGER` puts the ledger back
together byte for byte; the restore uses the join when the state artifact
carries no ledger.

Each run starts from the previous run's state, restored by
`scripts/restore_state.py` from the newest run on `main` that actually carries
the `gameday-state` artifact — whatever its conclusion, with the newest
successful state laid underneath a red one. A listing or download GitHub does
not answer is tried three times, and one that still fails makes the run
degraded rather than reading as "nothing to restore": one HTTP 502 used to
restore the purchase's state instead, which has no snapshot archive, so the
day's frozen snapshot never settled and the green run passed the gap on for
good. A red run is what makes the next restore lay the last good state
underneath it. A run dispatched on a feature
branch is never a source: it ran code nobody reviewed, and Line Movement's
only unexpired artifact on 2026-09-25 was such a rehearsal, which would have
seeded the season's capture chain. Choosing "the newest successful run" picked a
skipped backup run (a success with no artifact) and threw away every degraded
run's cache and frozen snapshot. Line Movement Capture used to restore its
captures the same way, with `--union 3`; since stage two of the chain's move it
restores from the private repository's `movement` branch instead (see Closing
Lines above), and its push merges into that tip, so a run whose restore found
nothing cannot become the base the season is lost from. Historical Props Purchase
restores its bought prices and its state with `--refuse-unreachable`. If
GitHub cannot be asked, the run stops before it spends a credit or uploads
anything. Only an answer that no run carries them starts it without them: one
HTTP 502 used to read as "no purchase carries bought prices", and the run
bought the window again and uploaded a thin copy as the newest carrier.

| Workflow | Trigger | Spends credits |
|:---------|:--------|:---------------|
| Tests | every PR and push to main | no |
| Provider Policy PR Gate | PRs touching policy or receipts | no |
| Gameday Refresh | daily in season at 13:30 UTC, backup 15:00, afternoon update 20:30 and pre-game update 22:30 (each slot has a primary cron fired eleven hours early and a backup 20 minutes after the slot; `scripts/wait_for_round.py` holds the run until its slot and `scripts/slot_already_taken.py` stands a backup down once another run serves the slot); on demand, at once | yes, capped |
| Closing Lines | disabled until `NHL_CLOSING_LINES_TOKEN` exists; then after every Line Movement run, and by hand | only when dispatched by hand, capped |
| Provider Market Discovery | on demand; once on 15 October, which asks the three bulk markets only (props, ladders and candidates need a dispatch) | yes, capped |
| Historical Props Purchase | on demand only, never scheduled | yes, capped, required cap |
| Venue Probe | on demand only, never scheduled | yes, capped, required cap |
| Line Movement Capture | six rounds daily in season (14:00, 15:30, 18:00, 21:00, 23:00, 01:00 UTC; the 15:30 round asks only games facing off within 150 minutes, so a night with no afternoon game costs it nothing): each cron fires eight hours early (eleven for 15:30) and `scripts/wait_for_round.py` holds the run until its round, because GitHub starts scheduled runs hours late; by hand, now or at a set `at` time | yes, capped |
| Experiment Refresh | weekly; after the bought prices expire from CI (2026-11-29), it skips the experiments with a notice | no |
| Publish Site | daily, and after each Gameday Refresh | no |
| Site Odds Watch | every half hour; from 3 AM to noon New York `scripts/site_odds_check.py live` reads the live board and, when it is not today's or a game still to play has no moneyline, starts Publish Site by dispatch (`scripts/site_odds_check.py staged` is how a Gameday-started publish decides whether to ask odds) | no (the publish it starts asks about 6) |
| Season Sim | daily at 13:05 UTC, before the site builds; on demand | no |
| Season Sim Backtest | on demand only: scores the season engine on 2024-25 and 2025-26, report as the `season-sim-backtest` artifact | no |
| Design Drop Guard | on every pull request from a `design/**` branch: fails it unless it changes only page files | no |
| Design Drop | on `design/**` pull requests, after Tests passes on them, and on demand: pins shared pages to a new tag, merges on green, fans out to EPL, CBB and the hub | no |
| Lineup Contest Feed | daily at 15:15 and 20:15 UTC, and on demand: copies The Lineup's contest plan for tonight (names, links, fees; no balance) to the `lineup-feed` branch for the morning post | no |
| Lineup Snapshot | daily at 21:17 UTC, and on demand: records The Lineup's data calls for the canvas preview and force-pushes them to the `lineup-snapshot` branch of the private `cooperross399/lineup-snapshot` (never this repository) | no |
| Design Drop Intake | hourly, and on demand with `zip_url`: turns a zipped Claude Design drop at a public URL into a `design/**` branch and pull request | no |
| Shadow Stats | on demand, and on PRs that change `src/nhl_betting_lab/shadow/` | no |
| New Market Prices | daily in season (cron 10:00 UTC, which lands near the card's window): tonight's new-market prices, cap 640; on demand: probe, buy or backtest a past window. Prices go only to the private repository; the artifact is aggregate | yes, capped, required cap |

The site's **Season** page (`web/Season.dc.html`) is fed by **Season Sim**, which plays the rest of the regular season 10,000 times every morning from public data only — the NHL API for standings, rosters, club schedules and season-to-date skater and goalie stats, MoneyPuck for expected goals — plus the hand-kept availability list in `data/season_sim/roster_notes.json` (injured regulars expected back, opening goalie depth charts, rookies' ice time). `python web/build_season_json.py --out DIR` builds it locally (`--cache` keeps the fetched inputs, `--sims` sets the count); the model is under `web/season_sim/` and the file it writes is described in `web/SCHEMA.md` under `season.json`. The workflow uploads that file as the `season-sim` artifact, and Publish Site lays the newest successful run's copy over the committed baseline at `web/data/season.json`; when none can be restored the page keeps the baseline and labels its age, and the board is published regardless. It is a projection of the standings, published as one: no price is read, no credit is spent, and nothing on it is a pick.

Since 2026-10-26 the same simulated seasons also play the playoffs (NHL seeding, best-of-seven series, home ice to the better record, the strength gap shrunk to PostHockey's 0.479) and the trophy races (Art Ross, Rocket Richard, the wins lead, and the rookie points race for the Calder), and every team's strength is blended halfway toward the card's PostHockey-style ratings with each club's own home ice, restored from Gameday Refresh's state; without a current ratings file the season runs on its own ratings and says so. Season Sim also runs hourly, and `scripts/season_sim_has_new_games.py` lets an hourly run build only when a game has gone final since the last projection, so the Season page and every award race move after each game; Publish Site republishes after each run that built. `scripts/season_sim_inputs.py previous|ratings --into DIR` restores the last projection and the card's ratings for a run, and warns only when one could not be restored. `scripts/backtest_season_sim.py` (Actions → Season Sim Backtest) scores the engine on completed seasons and writes `data/outputs/season_sim_backtest.md`.

The Hart, Norris, Selke, Vezina and Calder are voted, so the Trophies section gives each one ranking built from three signals: the award odds consensus (every book's and prediction market's published odds on file, each with its own margin removed, then averaged; a source over 14 days old sits out while a fresher one exists), the latest media poll, and the award simulated inside the season simulation. In every one of the 10,000 simulated seasons the candidates' final points (a goalie's wins) are drawn as the trophy tables draw them, and the award's own model rates the field on those final numbers (Hart: points over the leader's to the sixth power, times 0.25 + 0.75 if his club makes the playoffs that season; Norris: points a game, ice time and 5v5 chances allowed against his teammates; Selke: those chances, points a game, faceoffs, penalty-kill time and takeaways less giveaways; Vezina: wins, goals saved above expected per 60 and save percentage, among goalies with two fifths of their club's starts; Calder: rookies' points over the rookie leader's to the sixth power; the season-to-date rates blended with last season's by games played). A player's sim chance is his average share of that vote across the seasons (`awards.simulated_shares`). Since 2026-10-29 each award model's weights are fitted to real ballots (`season_sim/award_fit.py`, `data/season_sim/award_voting.csv`: Hart 2008-09 on, Norris 2017-18 on, Vezina 2012-13 on, Calder 2014-15 on, Selke 2018-19, 2021-22, 2022-23, 2023-24, 2024-25 and 2025-26, the seasons whose full ballots were found, from Hockey-Reference and the NHL's award releases): each past season's field is rebuilt from its NHL and MoneyPuck stats (cached by Season Sim), the weights that best match each candidate's share of the vote are found, and they are used only where they predict seasons held out one at a time better than the hand-set weights; every model also rates the share of games played, so an injury costs ground. The page states which weights each award ran on. Kalshi's and Polymarket's award markets are read live from their public APIs on every build and join the odds, and each name carries a 30-day trend line and its move in a week, carried forward from the last build's season.json. The three are blended 0.45 / 0.2 / 0.35 (odds, poll, sim) into one chance per player; a build without the simulation's arrays falls back to a stats model and 0.5 / 0.3 / 0.2. The model's top three join the field even when no book or poll names them yet. The odds and polls live in `data/season_sim/award_inputs.json`, refreshed every morning by a scheduled Claude task ("Award odds and polls refresh", 12:20 UTC, before Season Sim's 13:05 UTC run) that reads the public odds articles, and the newest media polls (NHL.com's Trophy Trackers, ESPN's Awards Watch, other multi-voter polls, whichever is newest) and merges a pull request when anything moved, every block with its source URL and date (never logged in, never from a sportsbook's betting pages); the page flags any input more than 14 days old, and says "no poll yet" where none exists. It is a projection of the vote, not a price.

Pages designed in Claude Design publish themselves. Claude Design pushes page files to a branch named `design/<date>-<slug>` and opens a pull request; **Design Drop Guard** fails it unless every changed path is a page file (`ALLOWED` in `scripts/design_drop.py`: `web/*.dc.html`, the three shared libraries, `web/SCHEMA.md`, `web/DROP_NOTE.md`, `web/data/sample/**`, `web/logos/**`, and the lock below), and labels it `needs-builder` when `web/DROP_NOTE.md` changed, because a feed change is a builder change a design branch may not make. **Design Drop** then (1) copies any changed shared page, library or logo into `cooperross399/betting-lab-shared` under the next tag and pushes the re-pinned `web/shared.lock.json` to the design branch; (2) once Tests passes on the branch head and the guard passed on that same commit, squash-merges it and starts Publish Site; (3) opens a `shared-sync/<tag>` pull request in the EPL lab, the CBB lab and the hub copying that tag byte for byte, merges each only when every check on it passes, and starts its publish. `python scripts/design_drop.py guard --base origin/main --head HEAD` runs the guard locally. Cross-repository writes use the `DESIGN_DROP_TOKEN` secret, a fine-grained token with Contents, Pull requests and Actions read and write on the five repositories; without it each job stops red and says so.

Claude Design cannot push a branch, so it hands a drop over as a zip. **Design Drop Intake** takes it: dispatched with `zip_url`, or every hour from the fixed URL Claude Design publishes its latest drop to (the repository variable `DESIGN_DROP_INBOX_URL`, or else the first line of `.github/design-drop-inbox.url`), it downloads the zip, unpacks only page files (`python scripts/design_drop.py intake --zip FILE`, which accepts `web/...`, one folder around `web/`, or the contents of `web/`, and names everything it skips), and pushes a `design/<date>-<slug>-<hash>` branch with a pull request, which the guard and Design Drop take from there. A zip whose pages already match main, or whose branch is already open, opens nothing.

The public site is deployed from `web/` by **Publish Site**, which reads the lab's own outputs and the NHL's free schedule API, and deploys through the Pages API without pushing to any branch. Its history (each day's frozen board, which Results settles against, and the line series) comes from the newest successful publish's `site-history` artifact through `scripts/restore_state.py --success-only --require-newest`, and `scripts/site_history_floor.py` refuses to keep or deploy a history holding less than the one restored. A run that cannot restore the history fails without deploying, and the site keeps its last build: a failed API call used to read as "the history starts today" and truncate the public archive for good. Only a dispatch with `start_history_afresh` starts it over deliberately. It joins market lines and the card's picks through the staged prices, which since 2026-09-29 travel in `gameday-state` (PR #275): the day's live quotes — hundreds of team rows and thousands of prop rows, per book — in a public 90-day artifact, under the same stance as the rest of that state; that provider prices appear on the public page was decided there. The board reads only the rows whose `commence_time` falls on its own league day (`todays_rows`), so a build that restores an earlier day's state publishes those games unpriced rather than under that day's quotes, and a game the build holds no price for says "Not priced" rather than being called a pass. The forward ledger shows its size in wagers and never its return; no season accuracy record is tallied, so none is shown. The lab's state comes from the newest Gameday Refresh run that carries `gameday-state`, through `--require-listing --listing-attempts 3`: a listing that never answers stops the run before anything is built or frozen, where one HTTP 502 used to read as "no run carries the state" and freeze the schedule alone as the day's board. A listing that answers with no carrier still builds the schedule, and the next morning's Results says that board had no projection to settle.

**Experiment Refresh** re-runs the three experiments every Monday and opens a pull request when a verdict moves. Every experiment reads the bought prices, which exist in CI only in Historical Props Purchase's artifacts (newest carrier run 33450963332, expiring 2026-11-29); on 2026-09-25 the owner decided to let them expire rather than give them another home, because this repository is public and the provider's terms forbid redistributing bought prices as downloadable files. From then on, when GitHub answers and no run on main still carries `historical-props` or the purchase's `gameday-state`, the refresh restores the boxscores, builds the tables and samples, skips the experiments and the drift check with a `::notice::`, uploads no evidence artifact, and finishes green; the committed `data/outputs/*_experiment.json` and `*_experiment.md` stand as they were committed, and `verdicts.ships()` reads them unchanged. A listing that fails, a carrier whose download fails, or a carrier that restores and brings no prices still fails the run. To re-decide after the expiry, run the same commands locally in a checkout whose `data/processed` holds `historical_prop_prices.csv` and `historical_team_prices.csv`: `PYTHONPATH=src .venv/bin/python scripts/build_datasets.py`, `scripts/run_props_calibration.py --reuse-samples`, `scripts/run_correction_experiment.py`, `scripts/run_rest_experiment.py`, `scripts/run_props_rest_experiment.py`, then `scripts/check_verdict_drift.py`.

## Safety boundaries

- No bet is ever placed, and no betting is ever automated.
- A missing price stays missing; an excluded market is never reported as a
  pass, an avoid, or a no-value call.
- A selection whose game has started — or whose start cannot be confirmed — is
  quarantined and its stake removed. See
  [`docs/puck_drop_guard.md`](docs/puck_drop_guard.md).
- No market reaches the card without measurement against real prices and a
  reviewed human approval. Claude prepares the evidence and stops.
- Every measured number is printed with its sample size, and an interval that
  includes zero is reported as *no demonstrated edge*.

## Documents worth reading

| Document | What it is for |
|:---------|:---------------|
| [`CLAUDE.md`](CLAUDE.md) | The hard rules, and the contract strings |
| [`docs/project_status_for_claude.md`](docs/project_status_for_claude.md) | Where the lab is and what to do next |
| [`docs/what_we_can_and_cannot_claim.md`](docs/what_we_can_and_cannot_claim.md) | The rules for reading any number here |
| [`docs/nhl_data_sources.md`](docs/nhl_data_sources.md) | Every source, and what it cannot tell us |
| [`docs/puck_drop_guard.md`](docs/puck_drop_guard.md) | Why a started game can never be a play |
| [`docs/when_this_ends.md`](docs/when_this_ends.md) | The pre-registered stopping rule, and the date |
| [`docs/the_venue_route_is_closed.md`](docs/the_venue_route_is_closed.md) | Pinnacle and the exchanges, priced: dearer, or no props at all |
| [`docs/pre_registered_over_side_drop.md`](docs/pre_registered_over_side_drop.md) | A hypothesis registered before the season, and what would settle it |
| [`docs/why_a_lineup_feed_cannot_fix_the_cell.md`](docs/why_a_lineup_feed_cannot_fix_the_cell.md) | The deployment route, priced before it was bought: no detector specification exists |
| [`docs/pre_registered_ladder_coherence.md`](docs/pre_registered_ladder_coherence.md) | The last open route, registered before it could be fitted: books that contradict their own ladders |
| [`docs/goalie_props_need_a_confirmed_starter.md`](docs/goalie_props_need_a_confirmed_starter.md) | A measurement that was asking the wrong question |
| [`docs/why_ice_time_gets_its_own_correction.md`](docs/why_ice_time_gets_its_own_correction.md) | The mechanism behind the conditional correction |
| [`docs/provider_allowlist_approval.md`](docs/provider_allowlist_approval.md) | How a market becomes trusted |
| [`docs/claude_autonomy_operating_model.md`](docs/claude_autonomy_operating_model.md) | How Claude works here, and the two hard stops |
