# CLAUDE.md — NHL Betting Lab Operating Instructions

This repository is the source of truth for the NHL Betting Lab. Claude operates
it directly. Where anything else in the repo conflicts with this file, this file
wins.

**Active repo path: `/Users/cooperross/Projects/nhl-betting-lab`.**

The lab is modelled on `epl-betting-lab`, deliberately: the gates, the provider
staging discipline, and the honesty rules are carried over because they were
earned there. The centre of gravity is different. In the EPL lab player props
were the best-built and most honestly measured part of the pipeline but were
never enabled; **here props are the primary product**, and team markets exist so
that an edge anywhere can be found.

## Odds API plan: 5,000,000 credits a month (from 2026-11-11)

Cooper upgraded The Odds API subscription on 2026-11-11: "i updated my
subscription to 5 million credits. let all the models/hubs know". One account
funds every lab (nhl, cbb, epl/soccer, football, ncaaf — separate secret names,
one shared quota), and the month starts on the 1st (the counter reset to 99,954
on 2026-11-01). Before the upgrade the plan was 100,000 a month, and the account
was burning about 6,000 a day (60,650 used 2026-11-01 to 11, read off the soccer
card's quota line), on course to run dry around 2026-11-17. **Any figure in this
file that measures a spend against 100,000 (or 20,000) is superseded by this
note.** Live gates still read `x-requests-remaining`, which is the truth on any
given day; check it before a large purchase.

## Read these first

**The card is produced by GitHub Actions, not by anything on Cooper's machine.**
`.github/workflows/gameday-refresh.yml` — workflow name **`Gameday Refresh`** —
runs daily through the season: fetch results, fetch prices, rebuild every
report, render the card. It needs no laptop and no terminal. Read it at
Actions → Gameday Refresh → latest run. Never tell Cooper to open a terminal to
get a card.

Every session, in this order. These replace chat history as project memory.

1. `CLAUDE.md` (this file) — hard rules, which override everything.
2. `docs/what_we_can_and_cannot_claim.md` — what the evidence actually
   supports. Read before making any claim about whether this works.
3. `docs/nhl_data_sources.md` — where every number comes from and what each
   source cannot tell us.
4. `docs/provider_allowlist_approval.md` — how a market becomes trusted, and
   why Claude can never do it alone.
5. `docs/puck_drop_guard.md` — why a started game can never appear as a play.
6. `README.md` — full command reference.
7. Latest `data/outputs/` reports, then GitHub PRs, Actions runs, and the
   pinned **"NHL Betting Lab — Claude Operating Home"** issue.

## Current operating state

Every number below is measured, walk-forward, and carries its sample size.
Re-derive rather than trust if the data has moved.

- **Book access is worth +0.68 points and saturates by five books.** ROI at
  the shipped bar as reachable books grow: 1 → −1.02%, 2 → −0.81%, 3 →
  −0.59%, 5 → −0.40%, 8 → −0.34%; the last three books add 0.06 between them.
  No single book is positive alone (best Bovada −0.67%, worst Caesars
  −3.68%). **Opening more accounts cannot close the gap.**
- **The −0.34% headline assumes perfect shopping, which is the most
  favourable assumption available.** It takes the best of eight books on
  every wager, while real prop limits are small, books restrict winners, and
  the best price is disproportionately the stale one about to move. The
  honest bracket is **−1.6% (every quote, average price) to −0.34% (perfect
  shopping)**, and a real result sits nearer the middle. Quoting −0.34% as
  *the* number overstates what is reachable exactly as −1.6% understated it.
- **The card's hour costs nothing, measured. The mismatch was a
  documentation problem, not a performance one.** The same 2,555–2,887
  wagers, same outcomes, priced at both moments: **T−4.0h +4.41% [+0.47%,
  +8.35%]** against **T−9.5h +4.18% [+0.45%, +7.90%]** — the card's window is
  worth **−0.23 points**, inside noise. Compared on the wagers present in
  BOTH buys, because the 4h purchase predates the alternate ladders and a raw
  comparison would confound *when* with *what*. So the published numbers do
  transfer to production, and the last measured lever with an unknown answer
  is closed.
- **Those overlap figures are +4% and are NOT a finding.** The overlap is
  featured lines only. Splitting the full card window into featured and
  alternate rungs gives featured +1.50% [−0.50%, +3.49%] over 9,570 and
  alternate −2.45% over **270** — too few to say anything either way. Three
  slices of one dataset read +4.41%, +1.50% and −0.34%; the full population
  is −0.34% and the rest is what subsetting does. Recorded so nobody quotes
  the +4.4%.
- **A credit cap that could not hold, and now does.** The purchase estimates
  cost from the market keys asked for, but the provider bills per market
  *returned* and every alternate ladder bills on its own. A run capped at
  200,000 spent **289,984** — 107 credits an event against a predicted 70 —
  while the code and its test both asserted the cap "cannot be breached".
  The estimate stays at the documented 10x, because a guess dressed as a
  bound is worse than a guess; the cap is now enforced against the
  **measured running total** read from `x-requests-last`, which is far harder
  to mis-specify than an estimate, though not impossible (below). The test
  that asserted the false promise was replaced rather than satisfied.
  **2026-09-26 (#234): that measured gate could still overshoot by one
  event.** It asked whether spend had already *reached* the cap
  (`credits_spent >= cap`), not whether the next event would pass it (stub:
  107 charged against 70 estimated, cap 200, spent 214 with no error). It now
  projects one event ahead at the dearest charge seen, seeded with the
  estimate, as the team buy and the retention probe do, and a refusal is a
  counted budget skip rather than a stop. The bound is the rise in the
  charge: a run can pass the cap by at most how much the next charge exceeds
  the dearest seen, and not at all while charges do not rise. Any overspend
  is named in the buy's errors and fails `buy_historical_props.py` with
  exit 2.
- **The lab measured one thing and shipped another, by five and a half hours;
  it now holds both.** The first purchase bought every historical price at a
  median **4.0 hours** before face-off (p10 4.0, p90 4.0), while the
  production card runs **9.5 hours** before a 19:00 ET face-off, its backup
  8.0 — so every number here described a window the card does not operate in.
  It is the stale-minutes finding in structural form: at four hours the lineup
  is largely known, at nine and a half it is guessed. The second purchase
  bought the card's own window, and both are on disk and separately measured.
  Being bought and measured, not argued about.
- **A store holding two windows now refuses to be measured as one.**
  `stores.label_phases` derives hours-before-face-off from the snapshot, the
  backtest auto-detects the window and **raises** if the store holds more
  than one, and every report states the window it describes. Without it the
  best-price collapse would take the better of a four-hour and a nine-hour
  quote for one wager — a price nobody could have taken. The first version of
  this guard hardcoded a window that matched nothing and fell through
  silently, measuring the mixture it was written to prevent; it now
  auto-detects.
- **That guard then told the operator to do something the CLI could not do.**
  It raises "name the window explicitly" — and `run_player_props_backtest.py`
  had no `--phase` flag, so the only way to obey was to edit the source. This
  went unnoticed while the store held one window and fired the moment the
  line-movement capture added a second, which is the worst possible timing: an
  error instructing an impossible action reads as operator error and sends the
  reader hunting their own mistake. The flag exists now, and a test asserts the
  message names a flag the runner actually accepts.
- **And naming a window the store did not have measured every window at
  once.** The phase filter was applied only `if not kept.empty`, so
  `--phase card` against a store holding nothing but four-hour prices left the
  whole frame in scope and reported it under no label — the same silent
  fall-through the auto-detect was written to remove, still live on the path
  where a window is named. It had never fired because nothing named a window;
  both workflows now do, on every run. A named window that matches nothing
  measures nothing and says so. The three instalments of this guard —
  hardcoded and matching nothing, an error naming a flag that did not exist,
  and a named window falling through — are one lesson: **a filter that does
  nothing when it matches nothing is not a filter.**
- **The second window then overwrote the first, and 89.5% of the measured
  population was deleted without a word.** `PRICE_IDENTITY` carries no
  timestamp — correctly, because two labels of one moment are one quote — so
  when the 9.5-hour purchase was appended to a store already holding the same
  2,710 events at 4.0 hours, every card-window quote landed on the identity of
  the four-hour quote it matched and `keep="last"` gave the collision to the
  newcomer. **1,126,739 of the 1,259,312 four-hour rows were destroyed**,
  leaving 132,573 — only the quotes whose line or book happened not to recur.
  Nothing raised, the store still held 2,675,428 rows, and
  `player_props_backtest.md` went on reporting "−0.3% over 25,947 bets, 4.0
  hours before face-off" against a store that could produce 8,007. Replaying
  the append on the real files reproduces the store on disk **to the row**
  (2,675,428) under the old key and keeps 3,802,164 under the new one. The key
  is now the quote **plus the window** `label_phases` derives, which is the
  granularity every measurement here already slices on; under-collapsing
  across windows costs a window. (This said over-collapsing inside a window
  "costs nothing the backtest can see". That was wrong: the alternate ladders
  and the anytime scorer fold onto the featured market, line and selection,
  so one book at one instant can quote one identity twice, and keeping the
  last row discarded a takeable better price. Fixed 2026-09-28, below.)
- **It was recoverable, because the raw cache is the evidence and the CSV is
  not.** Every response was still in `data/raw/historical_props` — 5,688
  event-odds files, 2,723 events, both windows — so `rebuild_price_files.py`
  reconstructed the store: **3,804,233 rows**, and the rebuilt four-hour
  window is identical on the quote identity to the store the purchase run
  uploaded minutes before the clobber (1,259,309 quotes, zero rows different
  in either direction). The local checkout held 516 of those 6,252 cached
  files and the rest were in the CI artifacts; both have been restored to
  disk. This is the second time the raw cache has turned a destroyed price
  file into a five-minute recovery.
- **`player_props_backtest.md` and `player_props_backtest_card.md` were built
  on the six-entry alias team map until 2026-09-24.** With no `team_names.csv` or boxscore cache beside the run, the
  backtest voided the non-Utah side of every Utah game: 902 bets in the
  `late` window, every one in a Utah game, and the committed report read
  25,009 bets at −0.2% where the full map gives 25,911 at −0.3%. Rebuilt with
  the full map, they are the figures below. No market's verdict moved in
  either window.
- **Both windows are now measured, and neither shows a demonstrated edge.**
  `late` (T−4.07h, 1,259,312 rows, 2,704 events, 8 books, 6 markets):
  **25,911 bets, −0.3%, 95% interval −1.5% to +1.0%**. `card` (T−9.57h,
  2,544,921 rows, 2,722 events, 14 books, 7 markets): **28,287 bets, −0.0%,
  95% interval −1.2% to +1.1%**. Both include zero. Per market in the card
  window: `points` −4.2% (6,140) and `blocked_shots` +7.9% (3,026) both still
  exclude zero and survive the family correction; `shots_on_goal` +1.5%
  (9,245), `assists` −1.0% (3,742), `hits` −1.3% (5,178), `goals` −2.8%
  (842), `goalie_saves` −5.5% (114) all span zero. In the late window
  `points` −4.4% (6,194) and `blocked_shots` +4.9% (4,286) survive; the rest
  span zero. **These two rows are not a window comparison.** The 9.5-hour buy
  asked a second region and got six more books, so its best-of-N is taken
  across fourteen rather than eight; it carries `hits`, which the four-hour
  buy has none of; and it holds almost no `goalie_saves` (114 bets against
  1,727), because at nine and a half hours the books have not yet posted them.
  The window question was already answered on the matched overlap — +4.41%
  against +4.18%, −0.23 points — and that comparison stands.
- **The canonical 25,947 very nearly reproduces, once the team map is
  right.** This bullet said it "does not reproduce from anything that still
  exists": the rebuilt four-hour window gave 25,009 bets, and 24,996 of the
  canonical 25,947 rebuilt exactly while 951 did not. Every one of those runs
  used the six-entry alias team map, which voided the non-Utah side of every
  Utah game. With the full map the raw cache rebuilds **25,911 bets, and
  25,895 of the canonical 25,947 reproduce exactly** — same book, same odds,
  model probability identical to the last bit — while 52 do not and 16 are
  new. The verdict is unchanged in every version: no demonstrated edge.
- **`dedupe_prices` deduplicated on whatever identity columns it was handed.**
  `PRICE_IDENTITY` includes `provider_event_id`; a frame read without it has
  nothing telling one date from another, so every night's quote on the same
  player-market-line-book collapsed onto one row. Asked to dedupe the real
  2,675,428-row store that way it returned **64,253** rows and reported
  success — silent 40x data loss inside the one function whose entire job is to
  be trusted. The live measurement path never hit it (`run_backtest` uses
  `best_price_per_wager` on a full key, and both buy scripts pass whole rows),
  so this was a trap rather than a live defect, and it was found by an analysis
  script walking into it. It now raises and names the missing column.
- **The −2.70% null was misdocumented, and the error flattered the model.**
  "Betting every wager it has an opinion on" meant every wager with a
  **positive** model edge — a population already **77.6% unders**, so the null
  already contained the model's direction. Betting literally every wager
  returns **−27.45% over 475,395**, wrecked by 153,320 longshot alternate-line
  overs at implied <0.10 returning −71.6%. The −2.70% reproduces exactly
  (−2.63%, n=99,931) under the correct reading. Quoting it as "the model
  recovers 87% of the vig" was wrong in the model's favour and that phrasing
  reached two external reviews before it was caught.
- **The honest decomposition, which is better for the model than the wrong
  one was.** Anchored on a direction-neutral baseline (bet both sides of every
  two-sided market, best price): −5.74% → blind unders −3.90% → the model's
  90.1/9.9 side mix −4.26% → the shipped card −0.29%. So **direction is worth
  +1.85 points, side mix is worth −0.37, and within-side selection is worth
  +3.97** — the three reconcile exactly. Selection carries all of the weight.
- **The model's selection is real and survives a placebo, which nothing else
  in this project has.** Its unders beat a size-matched random draw of unders
  it did not pick by +4.75 points, and **+3.34 points [+1.04%, +5.71%]** after
  matching on market × line × 5-point price bucket (107 cells, 99.9% of the
  card). Bonferroni-corrected for 7 markets: [+0.14%, +6.54%]. It reproduces
  in both seasons (+2.90, +4.05) — including 2025-26, where the over-shade
  disappears entirely (+0.0032, includes zero), which is the strongest
  available evidence that the selection is not the direction in disguise.
  **Not redundant is not profitable:** the card is still −0.29% over 25,947,
  95% [−1.76%, +1.19%], **no demonstrated edge**.
- **Above its own 6-point bar the edge ranks nothing.** ROI slope on claimed
  edge inside the unders +0.337 [−0.081, +0.734]; inside the overs −0.352
  [−1.357, +0.701]. Both include zero. Ranking the card's own bets by claimed
  edge does not beat ranking them at random (top-1000 permutation p=0.069).
  The 6% bar is a **gate that works and a ranking that does not** — do not
  size by edge, do not trim to a top decile, and do not read 6% as a measured
  optimum. Below the bar the edge does rank, within fixed price buckets
  (+6.61 points top vs bottom quintile), so the ranking is real and exhausted
  by the time the gate fires.
- **No threshold rescues the model, and not for the reason it looked like.**
  Realised over-edge regressed on model–market disagreement gives a slope of
  **0.18**, so a 6-point disagreement is worth ~1.1 points of true edge
  against a 2.70-point toll; clearing the toll needs ~15 points of
  disagreement, which **does occur** (3.0% of markets, n=6,474). But every
  threshold from 0% to 25% has an interval including zero, the sweep is
  **flat, not decreasing** (so there is no winner's curse — the curse is a
  uniform 24% haircut on claimed edge, not a reversal), and the swept optimum
  of 16% (+4.55%) sits at the 64th percentile of a permutation null
  (p=0.36) and collapses to **−0.00% held out**.
- **The model anticipates price movement, but negligibly.** Its disagreement
  with the card price predicts the direction of the move to the late window:
  +0.0112 logit per unit [+0.0095, +0.0127], **after** controlling for mean
  reversion, and 0 of 200 permutations that destroy only its player-level
  information reach that coefficient (z=58.8). But reversion is ~17× stronger,
  and the effect is worth about 0.06 probability points per standard
  deviation. Real, and not worth money on its own.
- **The over side is a measured drag.** The card's 2,572 overs return
  **−4.48%** [−8.92%, −0.10%] and cost 0.37 points. Dropping the over side is
  the one change the analysis actively supports — but it was not
  pre-registered, so it is now written down as a hypothesis with a forward
  test and a decision rule (`docs/pre_registered_over_side_drop.md`, 2026-09-02).
  **The card is not changed:** both sides keep being priced and frozen,
  because dropping the side now would destroy the only sample that could test
  it, and a rule that removes its own evidence can never be wrong.
- **A lineup feed cannot fix the stale-ice-time cell, and there is no
  detector specification to hold one to.** Sweeping an 11x11 sensitivity x
  specificity grid on the target a feed can see — a role change that persists
  past tonight — **all 121 cells span zero**, including the corner: a
  *perfect* detector leaves the card at **+0.26% [-1.45%, +1.86%]** over
  20,855 bets. The cell is three groups and a feed sees the wrong two: rises
  that persist −9.98% (n=2,662, visible), one-off big nights −7.22%
  (n=5,160, **invisible** — two thirds of the cell's 638 lost units sit here,
  and it is tonight's game variance, not deployment), and players whose role
  IS expanding but who were quiet tonight **+5.57%** (n=2,430) — whom a feed
  would tell you to abstain from. `docs/why_a_lineup_feed_cannot_fix_the_cell.md`.
- **The last open route is registered, not being tried.** Alternate-ladder
  staleness was recorded as "not yet" rather than "no", because
  `scripts/buy_historical_props.py` never bought the alternate ladders and
  the store therefore offers **83 comparable rung pairs in two seasons** —
  one violation, which is a sample, not a rate. The forward capture does
  request them, so the question becomes answerable for the first time this
  season. Registered 2026-09-22 with its tiers, placebo, cluster floor and a
  2026-12-01 feasibility checkpoint fixed in advance:
  `docs/pre_registered_ladder_coherence.md`. The detector
  (`src/nhl_betting_lab/ladder_coherence.py`) is deliberately unreachable
  from the card and from the forward ledger — the ledger is written *before*
  the eligibility gate, so anything reaching the probability map would
  contaminate the 2027-04-25 measurement.
  `tests/test_ladder_route_cannot_reach_the_ledger.py` holds that apart.
- **2026-09-25: the ladder depth checkpoint reads its registered unit, and
  can run.** Two detector defects, fixed and recorded here as the
  registration permits. `ladders_with_two_rungs` — the field the
  registration names for its 2,000 floor, and defines as ladders carrying two
  or more *de-viggable* rungs — counted two or more lines of either side, so
  the report and the Line Movement summary printed **284,544** for the
  bought store where the registered count is **57**, and **13,010** for the
  first seventeen game days of 2025-26 (core markets only, the shape a 422
  fallback leaves) where it is **0**: history cleared the floor 142 times
  over and the depth-zero alarm could never fire. It now counts rungs with a
  de-vigged price; the line count is kept as `ladders_with_two_lines`. And
  the scan grouped on `snapshot`, which forward captures do not carry — they
  stamp `captured_at` — so it raised on every capture and every run summary
  read "Ladder scan wrote no report"; the runner now takes `captured_at` as
  the moment. No threshold, band, floor or date moved, and no report from
  this scan had ever been published.
  `tests/test_ladder_depth_counts_deviggable_rungs.py`.
  **2026-09-26 (#240): a damaged day is named, not skipped.**
  `run_ladder_coherence.py` skipped a damaged line-movement day without a
  word, and the Line Movement step's `|| true` hid an undecodable byte. The
  scanner now names each unreadable day, in the report and in the JSON's
  `unreadable_captures`, and leaves it out of the depth. **The run is red
  only for the day it wrote.** The step passes `--fail-on-day` with the
  league day the capture appended to; damage in that file is an `::error::`
  and exits 2, which the step keeps under `continue-on-error` until a final
  gate after every upload (`steps.ladder.outcome == 'failure'`) turns the
  run red. A damaged *earlier* day is a standing `::warning::` and a summary
  line on every later run, and exits 0: the chain carries every day and
  each run restores the newest copy, so otherwise one bad October day would
  red every run of the season and bury the line-unit and scratch-list gates.
  Run by hand with no day named, any damage exits 2. No step repairs a
  damaged file in the chain. Since stage two (#298) the chain is branch
  `movement` of the private `cooperross399/nhl-closing-lines`, and earlier
  copies of a day are in that branch's history (no `line-movement` artifact
  is uploaded any more). `private_movement_chain.py push` cannot replace a
  damaged tip copy: it keeps the repaired file beside it as an `unmerged/`
  sidecar and exits 2 (see "Merging a sidecar"). Whether to add a repair
  procedure is still Cooper's call.
  **2026-11-10: the checkpoint's depth is read over its own window, and
  printed in the log.** A defect fix the registration permits. The scan
  counted only the depth across every day the chain holds, so read after
  2026-10-15 it could not say what "the first seventeen days" carried; and
  it wrote the registered depth only to the step summary and the
  `ladder-coherence` artifact, while the job log printed every other count.
  Reading the overdue checkpoint from the job log found the number missing.
  `find_violations(..., depth_by=)` now splits the registered depth by the
  capture's day file in the same pass (no second scan, no count changes),
  and the runner prints the whole chain's depth and the window's (day files
  through 2026-10-15) to the log, the report and the JSON
  (`checkpoint_window`, `ladders_with_two_rungs_by_day`; ladder counts
  only, no price, line or book). No threshold, band, floor, window or date
  moved. `tests/test_the_ladder_checkpoint_reads_its_own_window.py`.
  **2026-11-10: the depth checkpoint is read, 26 days late, and the route
  stays open.** The registered checkpoint is 2026-10-15, on depth. (The
  "2026-12-01 feasibility checkpoint" in the bullet above is the first
  draft's date, which the registration replaced before the season. Its
  "December checkpoint" in "Settlement is deferred" is left over from the
  same draft.) Line Movement run 42831356579: **30,530 ladders with two or
  more de-viggable rungs in the 17 day files through 2026-10-15**, against
  the floor of 2,000 (history: 57); 85,086 over all 43 day files. Not
  zero, so not the 422 fallback. The scan's standing count: **0 violations
  at or above 2 points in 295,746 comparable wagers** (476,833 rung pairs,
  1,144,939 ladders with two or more lines). That is a count, not a
  return. With no flagged wager the registered test has no population, and
  its 600-sample and 40-cluster floors cannot be met unless violations
  appear. Nothing changes: collection continues and the test is decided
  on its date. The result is a dated note in
  `docs/pre_registered_ladder_coherence.md`.
  **And the Capture job's timeout is 45 minutes, not 20.** The scan reads
  every day the chain holds, so it grows with the season: it took 6.4 to
  15.9 minutes per round on 2026-11-09/10, and the checkpoint run finished
  about a minute inside 20. Captures and the private push come before the
  scan, so a timeout would have lost no row, but it would have cancelled
  the ladder report and every gate after it. **Owner item:** the scan grows
  linearly with the chain, so 45 minutes will itself run out around
  midseason. The options are to scan only the new day, to scan once a day,
  or to vectorise the per-ladder loop. Each is a detector or workflow
  change, and none is made here.
- **The oracle ceiling was an outcome filter, not a line-label result.**
  Abstaining above a 2-minute realised rise gives +3.11% [+1.39%, +4.80%] and
  a random-removal placebo reaches only −0.30% (z=8.3), so the cell is
  genuinely special — but realised ice time correlates with tonight's settled
  stat (+0.175 shots, +0.163 blocks), so "abstain when minutes were high" is
  substantially "abstain when the under was going to lose". A **one-bit
  placebo** carrying only the SIGN of the ice-time move — no band, no rank,
  no minutes — reproduces it (+3.05% vs +3.12%, difference +0.07
  [-1.04, +1.31]), and league-wide quantile bins with no line structure
  **beat** it by 1.77 points. It also fails replication: +5.23% in 2024-25,
  +0.76% [-1.76%, +3.17%] in 2025-26.
- **The feasible role-to-minutes translator is worth nothing, and is built
  anyway.** `models/role_minutes.py` maps a line label to a predictive
  distribution over minutes, walk-forward, wired into nothing. Re-pricing the
  card with the best label inferable from a player's own history returns
  **−0.02 points [-0.84, +0.81]** — any label derived from a player's history
  is a coarsening of that history. It scores AUC 0.568 at seeing the rise
  against 0.560 for a plain trailing read (a perfect label scores 0.839), and
  **47.5% of >2-minute rises involve no band change at all**. Trailing-10
  beats it at predicting minutes outright, MAE 1.984 vs 2.551.
- **Collection continues regardless, as a cheap option and not a thesis.**
  Every number above uses realised ice-time RANK as a stand-in for a line
  label, because no real label exists for these two seasons. A posted line
  states intent before the game and carries no same-game leakage, which is a
  reason to keep the option open and not a reason to expect it to pay. The
  forward test is pre-registered with its decision rule.
- **The promotion half of the deployment signal is now collected.**
  `capture_deployment.py` records who is OUT; `capture_line_combinations.py`
  records who moved UP — first line, top power-play unit — which is the
  "usage about to rise" event that costs −6.44% over 5,661 bets. Both run in
  the Line Movement job beside the price capture, so all three share an
  instant. Rehearsed 2026-09-02: 32 teams, 1,236 role rows, 655 players.
  **Every row carries two timestamps and they are not interchangeable:**
  `source_updated_at` is the source's claim about freshness, `retrieved_at` is
  when this lab held the value, and `line_combinations.usable_before` gates on
  the second and never the first. Gating on the source's own stamp would let a
  page fetched tonight count as available this afternoon, which would
  manufacture a deployment edge out of information nobody had. It cannot be
  collected retroactively — the source keeps no archive.
- **The store holds no line-movement capture yet, only two fixed windows**
  (card ~9.5h, late ~4.07h; median gap 5.50h with an IQR of exactly
  5.50–5.50h). The shipped bets were struck at the **later** of the two, so
  beat-the-close is undefined rather than negative, and any event study of
  price reaction is a forward exercise from 2026-09-29 onward.
- **The loss is stale ice time, measured to four times the size of the loss
  itself.** Split the card by whether a player's near-future usage rises or
  falls against the model's trailing-ten estimate: usage about to fall
  +5.82%/+3.22%, stable −0.13%, **usage about to rise by >2 minutes −6.44%
  over 5,661 bets, −364.6u** — 98% of them unders, against a card that loses
  89.6u in total. Substituting next-three-game mean TOI takes the card to
  **+4.63%**, and realised TOI to +5.16%; both are **oracles** that use
  information from after the card is built and are quoted as an upper bound,
  never as an achievable figure. Every prior-only reshuffle of box-score
  history lands between −0.30% and +0.02%, and a box-score proxy for the
  coming shift has R²=0.080 — **the information is not in the box score**.
- **The venue route is closed, measured rather than assumed.** The model
  recovers ~87% of the toll it pays and stops 0.29 points short, so a venue
  charging less would close the gap with no model change. Priced on one event
  where every venue is comparable at the same instant (130 credits, run
  33629672530): **Pinnacle charges 7.18% on NHL props against DraftKings'
  6.31%** — 1.08 points *dearer* than the toll already paid, pricing like
  BetMGM. Its reduced juice is a main-markets fact (3.00% moneyline vs a 4.47%
  field) that does not reach props. And **no exchange lists NHL props at all**:
  Novig, ProphetX, Betfair, Matchbook and Smarkets returned the moneyline and
  nothing else, the prop calls billing zero. Already visible in owned data —
  LowVig.ag holds 18,102 NHL team-market rows and zero prop rows. The `us,us2`
  string now stands on measurement, not on the reachability argument in
  `odds_api.py`. `docs/the_venue_route_is_closed.md`.
- **No book is materially sharper than any other.** On a common slate of
  21,642 markets the seven major books forecast within **0.0006 log loss**
  (0.0003 Brier) of one another; FanDuel leads on points but the lead does not
  separate from BetOnline.ag under a date-cluster bootstrap and **reverses in
  2025-26**. The raw full-sample ranking is a schedule artifact — it tracks
  each book's base rate (0.26 to 0.50), so a book quoting mostly 0.5-line goal
  props scores well for free. There is no sharp book here to use as truth.
- **Betting the outlier against the consensus loses.** Full population
  **−5.84% [−6.09%, −5.61%] over 642,947 quotes**; zero of 40 credible cells
  positive before or after correction; the one positive-pointing season cell
  (2025-26 +2.84%, spans zero) inverts to −6.94% in 2024-25. The premise fails
  too: where a book diverges from consensus, the outlier forecasts at least as
  well as the consensus does.
- **Boosts are real money and the model is mostly redundant to them.** The
  break-even profit boost on the canonical population is **3.2%** (3.7%
  clustered by date), so any boost of 10% or more is positive with the
  interval excluding zero (10% → +4.55% [+3.27%, +5.80%]). That is mechanical,
  not a forecasting result: a roughly fair-priced population is handed B ×
  0.484 per unit. **Within its own bets the model cannot rank better than a
  free market devig** (paired top-quartile difference +1.59% [−1.94%, +5.03%],
  spans zero) and the market's probability is the better-calibrated one
  (Brier +0.0084 [+0.0069, +0.0099] in the market's favour). The binding
  constraint is the menu: books boost **overs on stars**, and this model
  favours the over on 20.6% of markets with a card-grade over edge on **0.5%**.
  Priced at stated assumptions, boosts are worth **$0.3k–$1.6k a season** at
  $25–$50 caps — a separate, capped, book-rationed income, **not a change to
  the card's edge**.
- **Thirteen candidate inputs were investigated and none survived.**
  MoneyPuck xG and per-shot files, per-game PP time on ice, linemates from
  shift charts, opposing goalie identity and quality, shot-danger share,
  scratches, ESPN opening lines. Several are real, free, per-game and cover
  both bought seasons; none beats the price. The confirmed-goalie idea was
  **inverted**: the card already has the starter implicitly, because books
  only post goalie props for the goalie they expect to start.
- **Two textbook fixes made the card worse, which is the point.** Per-player
  rates are over-shrunk (out-of-sample slopes 1.32 assists, 1.26 shots, 1.21
  points, 1.80 hits) and dispersion is mis-specified (one league-wide
  variance-to-mean ratio). Correcting either is statistically right and moved
  the card to −1.27% and −0.47%/−0.93% respectively. **The market already
  holds the corrected view**, so improving agreement with a reality that is
  already priced buys nothing. `docs/where_the_remaining_error_lives.md`.
- **Both leakage-free attacks on the stale-minutes cell are dead, measured.**
  Teammate absence — the mechanical cause of a role expanding, and knowable
  from participation history with no new source — moves R² on the *shift*
  from 0.0117 to 0.0117, flags 175 of 49,857 player-games and catches 1.3%
  of real rises. Pre-game ice-time volatility does not separate the bad bets
  either: five equal bands run −1.33%, +0.59%, −0.40%, +0.68%, −1.30%, every
  one spanning zero with no gradient, and dropping the two most volatile
  bands takes the card from −0.35% to −0.38%. **Nothing knowable before puck
  drop from this lab's data predicts the shift.** The only remaining path is
  an external projected-lineup feed, which has no historical archive for the
  bought seasons and therefore cannot be measured before it is used — it
  would have to be collected forward from opening night and judged a season
  later. `docs/where_the_remaining_error_lives.md`.
- **The full two-season population is bought, and the model shows no
  demonstrated edge on it — in either direction.** 2,704 events and 1,259,312
  four-hour price rows collapsing to **25,911 distinct wagers** at the shipped
  bar: **−0.3%, 95% interval −1.5% to +1.0%**, which includes zero. The earlier
  +1.4% came from a 192-event sample thirty times smaller and was noise.
  This bullet has read 25,949 and 25,009. The 25,949-era counts (26,091,
  25,949, 25,947) came from a local store that no longer exists; the 25,009
  was the raw cache rebuilt on the six-entry alias team map. With the full
  map the raw cache gives 25,911, and 25,895 of the 25,947 canonical bets
  reproduce exactly. Nothing about the verdict moves.
- **An earlier version of this bullet said −1.6% over 73,918 bets, interval
  excluding zero, and called it a demonstrated loss. That was wrong, and how
  it was wrong is worth keeping.** The price store holds every book's quote
  on the same selection — 2.83 of them on average — and `run_backtest`
  counted each as an independent bet. That measured a strategy this lab
  would never run (every book at its average price, rather than the one best
  price `gameday_card.build_candidates` actually takes) and made every
  interval about √2.83 too narrow, because eight quotes on one outcome are
  eight copies of one coin flip. One wager is now one bet at the best price.
  The sibling football lab already did this and says so in its own report;
  this one did not, which is the cost of two labs that share no code.
  **Best-of-N is optimistically biased in the other direction** — the best
  price is the likeliest to be stale — so −0.3% and −1.6% bracket the truth
  rather than one replacing the other. Both ends are ≤ 0.
  Per market at one bet per wager, on the four-hour window the raw cache
  reproduces: `points` **−4.4% (6,194)** still excludes zero and still
  survives correction; `goalie_saves` −2.5% (1,727) now **spans zero**, where
  per-quote counting had it as a demonstrated loss; `shots_on_goal` +1.3%
  (9,379, spans zero); `assists` −1.3% (3,761, spans zero); `goals` −6.8%
  (564, spans zero). `blocked_shots` is the only positive at +4.9% over
  4,286. **No result survives correction and then replicates.** Until
  2026-09-24 this line said `points` did, as a demonstrated deficit, and that
  `blocked_shots` failed replication; but `replication.md` had not been
  rebuilt since per-quote counting was retired, and its two seasons summed
  to 73,918 bets. At one bet per wager they are 13,436 and 12,475, which sum
  to the 25,911. `blocked_shots` survives the correction in neither season,
  and `points` survives it only in 2025-26. 2024-25 has `points` −3.3%
  (2,726) and `blocked_shots` +4.6% (2,697), both inside the correction, so
  there is nothing for 2025-26 to confirm. Run the other way, `points`
  survives in 2025-26 (−5.4%, 3,468) and is not confirmed on 2024-25. So
  neither survives correction and then replicates. (Until 2026-09-24 this
  line also said neither season carried either market alone, which was never
  true of `points` in 2025-26.)
  (These counts read 6,202 / 1,733 / 9,395 / 3,762 / 564 / 4,293 until
  2026-09-02, and 5,984 / 1,680 / 9,043 / 3,630 / 546 / 4,126 on the alias
  team map until 2026-09-24; no ROI moves by more than three tenths of a
  point and no verdict moves at all.)
- **The reason it loses is that the model's disagreement with the market
  carries no information.** Fitting its bias on 2024-25 and testing on the
  145,751 opinions of 2025-26 it had not seen: raw error −6.34%, corrected
  −0.63%, market −2.11% — so the model *can* be made calibrated. Then
  `outcome ~ market_implied + (corrected_model − market_implied)` puts the
  coefficient on the disagreement at **+0.032, interval [−0.037, +0.102]**.
  Zero. The market's error stays flat near −1% however loudly the model
  disagrees, while the model's error grows in proportion to the disagreement
  (−3.6% at ±3%, −19.5% at +15% and above). This rules out every fix that is
  a re-weighting of the same signal: a higher bar is worse because higher
  claimed edge is where it is more wrong, and shrinking toward the market is
  arithmetically the same as raising the bar. `docs/why_the_model_has_no_edge.md`.
- **Line shopping was tested too, and there is nothing to harvest.**
  De-vigging each book and pricing every quote against the leave-one-out
  consensus of the *other* books: of 161,891 quotes only **1,557 (under 1%)**
  were positive-EV at all, and those realised −3.4% with an interval spanning
  zero. The eight books are tightly aligned on NHL props at this snapshot.
  Ladder staleness is **untestable** on bought history (3,208 of 647,126
  player-game-book combinations carry 3+ rungs) and becomes answerable only
  as the live fetch accumulates. Three hypotheses have now been tested
  against this one dataset; a fourth would be fishing, and the honest
  position is that what remains is information the market lacks, not a
  cleverer statistic. `docs/why_the_model_has_no_edge.md`.
- **A duplicated store does not look wrong, it looks significant.** The
  purchase deduplicated on the whole row, timestamps included, so two buys of
  the same window wrote every quote twice under two snapshot labels. ROI is
  unchanged by exact duplication and the interval narrows by root two — the
  first clean run reported 144,060 bets and an interval half again too tight.
  `stores.dedupe_prices` keys on the quote (event, market, player, selection,
  line, book) and never on when it was fetched. The key is still time-free;
  since 2026-09-28 time picks the survivor inside a window: the latest
  snapshot, then the better price at that instant (#244).
- **`what_we_can_claim` announced a replicated loss as good news.** Its
  headline predicate tested measured + survives-correction + replicated and
  never read the sign, so `points` at −6.6% triggered "at least one survived
  the correction and then replicated". The one document whose job is to stop
  a number being misread must not be the thing misreading it; it now
  separates a demonstrated edge from a demonstrated deficit and names the
  deficit.
- **Team markets are now bought in full, and show no demonstrated edge.**
  16,920 credits bought every snapshot of both seasons: **308,944 price rows
  over 398 game dates from 21 books**, up from 24,292 rows over 77 dates. At
  one bet per wager, in the `late` window strictly before face-off: moneyline
  **−6.6% over 954** (−13.6% to +0.4%), puck line **−4.2% over 1,117** (−9.4%
  to +0.9%), totals **−4.0% over 1,216** (−9.4% to +1.4%). Every interval
  includes zero. `data/outputs/team_markets_measurement.md` is the source.
- **Those figures read +0.0% / −1.3% / −2.5% until 2026-09-24, and all three
  were flattered.** The measurement took the best price per wager across
  *every* snapshot the store held, and never called `label_phases` — whose own
  docstring names exactly this defect. Two things leaked in. The store holds
  two windows, `late` (inside six hours) and `early` (fifteen or more), and
  7,410 of 24,726 wagers are quoted in both, so the collapse took whichever
  paid more. And **34,196 rows were captured at or after face-off** — 21,434
  at exactly the start, 12,692 inside the first three hours, 70 later, one
  event 26 days after its game — which `label_phases` files under `late`
  because a negative number of hours is fewer than six. A flat-stake loss
  costs one unit whatever the price, so a maximum taken across time only ever
  inflates the winners. Removing the post-start rows alone moves moneyline
  +0.0% → −3.9%; choosing one window moves it to −6.6%. The `early` window,
  measured separately: moneyline +4.1% over 347, puck line −0.4% over 505,
  totals −1.3% over 923, every interval spanning zero. `late` is committed
  because it is nearer the card's window (the card prices ≈9.5h out; `late`'s
  median is 1.5h, `early`'s 24h) and holds four times the prices. It is also
  the less flattering of the two, so the choice cannot be read as shopping for
  a number. The measurement now refuses an unnamed window, as the props
  backtest already did, and drops anything not captured strictly before
  face-off in every window — the closing rule this lab already uses for CLV.
  **No verdict moved**: every interval spanned zero before and spans zero now.
  Match rate is 96%, 96% and 95% of WAGERS (moneyline, puck line, totals)
  after the line grid was widened to every line the full buy actually
  holds — totals from 2.0 to 13.5, puck lines to 6.5 — because a line the
  grid does not carry is a price the measurement silently discards, which is
  how a third of the bought totals once vanished. (2026-09-25: the report's
  reconciliation counts one per wager at its best price and printed it as
  "prices seen" — moneyline's "4,200 prices seen" are 4,200 wagers from
  71,430 quote rows, beside "Prices measured: 212,964" rows. It now says
  wagers and prints the quotes; no number moved, and the committed report
  keeps the old labels until it is regenerated.)
- **The thin sample's +9.1% totals was noise, and the full buy proves it.**
  On 217 wagers totals read +9.1%; on 2,201 it read −2.5% (−4.0% over 1,216
  once measured in one window before face-off). That is what a
  small sample does when repriced, and it is the reason a number is never a
  finding until the sample can carry it.
- **The same data counted per QUOTE says all three are demonstrated losses.**
  Run without the collapse, the full store gives moneyline −7.3% over 17,937,
  puck line −5.4% over 19,418, totals −5.0% over 14,971 (measured on the
  mixed-window store, post-start prices included, before the 2026-09-24
  window fix; the point it illustrates does not depend on that) — every interval
  excluding zero and surviving the family correction. Per wager, all three
  span zero. Twenty-one books quoting one game is not twenty-one bets, and
  the distortion is large enough to manufacture three demonstrated losses out
  of three null results. It is the clearest demonstration in this repository
  of why `stores.best_price_per_wager` exists.
- **What ships is what the recorded verdicts say, through one door.**
  `verdicts.ships()` reads each experiment's `ships` list;
  the card and the default sample generators consult it rather than asserting
  policy in code. In force now: the **team back-to-back adjustment**
  (+5.8u in the `late` window, must-not-lose, not an edge; the +19.4u this
  line used to quote counted every book's quote as a bet, mixed two windows
  and took 1,070 bets priced after face-off) and the **props
  back-to-back adjustment** (+18.7u in the `card` window, **all of it from
  `shots_on_goal`**, +41.9u, while the other six markets net −23.2u; same
  must-not-lose bar. The diagnostic behind it: own-side scoring −6%,
  opponent-side +5%, both-tired cancelling, the tired team's goalie busier,
  across seven independent settlement columns). Not in force: **every
  calibration correction**. The pooled Platt, which improved calibration,
  finishes 168.5u behind raw. The by-TOI correction won +162.8u bucketed on
  *actual* ice time and lost 37.6u against raw on *expected* ice time, the
  only TOI a card can know, both on the original 4,777-bet sample; on the
  full `card`-window population it finishes 95.9u behind raw. (The records
  were rebuilt on 2026-09-24 on the full population at one bet per wager,
  with the full team-name map; the first rebuild that day ran on the
  six-entry alias map. They had said +11.4u and −97.0u on the original
  sample. No verdict moved.)
  The
  standard for any conditioned quantity: **conditioned on what, known when?**
  `docs/why_the_toi_correction_does_not_ship.md`.
- **The third game in four nights was checked and not built.** One suggestive
  cell (−7.4 over 232) with a contradicting mirror (−2.3 where fatigue
  predicts positive) is what noise looks like.
  `docs/schedule_states_checked.md` holds that record — in `docs/`, because
  its first draft was appended to a regenerated output and lasted one re-run.
- **The join-vocabulary bug family is at five members, all fixed and all
  tested by reproduction**: provider team names vs abbreviations, UTC dates
  vs league game dates (69% of all bought prices silently discarded), `home
  −1.5` vs `home_minus`, `h2h_3_way` outcomes staged as team names, and a
  CSV round-trip turning empty players into the truthy string `"nan"` on one
  side of a hand-built key. One `selection_key` function now builds every
  join key on every side, the fixtures use it too, and `season.clean_text` /
  `row_game_date` are the only readers of CSV-borne text and dates.
- **The backtest joins players by identity, not by string.** Every alias of
  a name (including initials collapsed: "J.T." meets "JT"), disambiguated by
  the teams in the priced game; a lone candidate on the wrong team is a void,
  not a match; a parenthesised birth year — the provider's own disambiguator
  for the two Elias Petterssons — never aliases to the bare name. The two
  Sebastian Ahos settle against their own games on all 123 nights both
  dressed.
- **The team-name map is never empty, so "is it missing?" is asked another
  way.** `build_team_name_map` always adds the Utah and Arizona aliases, so
  with no boxscores cached it returns six entries: `if not map` can never
  fire, and neither can a guard counting resolved *sides*, because the
  aliases resolve one side of every Utah game. Measured on the bought
  stores, the alias-only map resolves both teams of 0 rows and one side of
  14,514 (team, `late` window, 212,964 rows) and 229,388 (props, 3,804,233).
  Four readers ran on it silently wherever `team_names.csv` and the
  boxscore cache were absent: the team measurement (0 bets in every market,
  rendered downstream as "no historical prices have been bought"), forward
  settlement (every row written off as unsettleable after 14 days, and the
  day marked settled for good), the props backtest (the team check skipped,
  and in Utah games the other side voided), and the card (a dead blocker,
  and the six-entry map saved as `team_names.csv`, which every later
  reader preferred to a rebuild). All four now read the map from
  `--processed-dir`, refuse with `UnresolvedTeamsError` when no row
  resolves BOTH teams, and the card blocks on — and never saves — a map
  `cache_derived_spellings` says the cache supplied nothing to (#107, #108,
  #116, #117).
- **A settled day is marked only after its rows reach the ledger** (#113).
  The marker used to be touched before the write, so a write refused for a
  damaged or short ledger left the day marked with its rows never written,
  and it was never retried. And every shrink guard's floor now counts rows
  as pandas reads them (#115): blank lines, which pandas skips, had made a
  ledger with one row and three blank lines "hold" four, so every honest
  append to it was refused.
- **The earlier headline numbers were data defects, and stay on the record as
  such**: +18.1% shots_on_goal came from the UTC join discarding seven prices
  in ten (survivors were matinees); the goalie-saves "miscalibration" was
  relief appearances nobody can bet; the fixed line grid threw away a third
  of the bought totals. Each fix is tested by reproducing the defect.
- **92% of prop bets lean Under, and the claimed edge shrinks on
  realisation** — books hang the vigged, publicly-shaded side on the Over, and
  bets are selected exactly where estimation error concentrates. Diagnosis,
  not finding; stated in the backtest report.
- **The weekly Experiment Refresh works, and it took six firings to get
  there.** It re-runs every experiment against everything known that week and
  compares the verdicts it produces with the ones committed; a moved verdict
  opens a pull request rather than editing the card's policy, because a job
  that rewrites policy on its own is tuning by another name. **Its first
  firing reported a clean bill having re-decided nothing.** The six defects,
  in order: (1) a false "nothing moved" while all three experiments had
  failed; (2) the bought prices and walk-forward samples never restored;
  (3) the samples could not be built because the processed tables came from a
  later step; (4) the experiments hit the phase guard, since the store now
  holds two snapshot windows and they named neither; (5) one experiment
  genuinely re-decided while the step named "Note when this run started" sat
  *after* the work, so fresh files read as stale; (6) green, and correct.
  **Five of the six failed in the direction of reporting that nothing had
  changed.** Every one would have first appeared on a Monday in season.
  **After 2026-11-29 it re-decides nothing, on purpose.** The bought prices
  exist in CI only in Historical Props Purchase's artifacts, and on
  2026-09-25 the owner decided to let them expire (public repo; the
  provider's terms forbid redistributing them as files). When every listing
  answers and none of the three price-carrying pairs restores a run, the
  restore step emits a `::notice::` and `prices=expired`, the experiments,
  the drift check and the evidence upload are skipped, and the run is green;
  the committed verdicts stand. A failed listing or download, or a carrier
  that restores without prices, stays red. Re-decide locally (README,
  Experiment Refresh).
- **On the current data, all three recorded verdicts still hold**: `by_toi`
  off, `props_b2b` in force, `team_b2b` in force — re-decided rather than
  assumed, and now measured in the window the card actually runs in.
- **A guard that has never fired is an assumption**, and this lab has now
  proved that twice. Fire every scheduled workflow at least once before
  trusting its silence.
- **`closing-lines.yml` stays unscheduled on purpose, and CLV works anyway.**
  It was about to be given a cron for ~24,600 credits a season before the
  obvious question got asked: the line-movement capture already runs **five
  times a day** in season and writes every column a closing price needs. Its
  rounds (14:00, 18:00, 21:00, 23:00 and 01:00 UTC) close a 19:00 ET start
  with the 23:00 round in EST, an hour out. In EDT it depends on the
  provider's `commence_time`, the face-off the close is judged against: for
  a game listed at the NHL's 19:00, the 23:00 round lands at face-off, the
  strictly-before rule excludes it, and the close is the 21:00 round, two
  hours out; for a game listed at 19:10, the 23:00 round closes it ten
  minutes out. The provider listed 58% of 2025-26 games ten minutes late
  (see the 2026-09-30 entry). A second job
  would have re-bought the same board and added another scheduled surface to
  fire and fix. `closing_lines.load_captures` now falls back to the movement
  store, the dedicated store still wins when it holds anything, and the
  closing rule is the same for both — the last price captured strictly before
  the face-off and, since 2026-09-26, no more than 150 minutes before it
  (`closing_lines.CLOSE_MAX_LEAD`; the dated entry below says which starts
  that leaves with no close). **"CLV works anyway" was true on a laptop and false in CI until
  2026-09-24:** the movement store lives on Line Movement's runner, Gameday
  Refresh never downloaded it, and the `closing-lines` branch it reads had no
  writer and did not exist, so every in-season CLV report would have read
  nothing. From 2026-09-24 each Line Movement run handed its closing prices
  over as the `closing-line-captures` artifact for Closing Lines to merge
  into that branch; since 2026-10-01 neither exists (see the next entry), and
  Closing Lines derives the rows from the chain (since stage two, pulled from
  the private repository's `movement` branch) and pushes them to the private
  store. That path fetches nothing and spends no credit. **Except the bulk team markets (found 2026-09-25):**
  the retired capture also bought `h2h`, `spreads` and `totals`, and Line
  Movement asks only for the per-event markets and their ladders, so no
  moneyline opinion can ever meet a close, and a featured puck line or total
  only when an alternate ladder repeats its line. The CLV report now names
  those opinions as uncaptured rather than as selections the books pulled.
  **Cooper decided to capture them (2026-09-29):** each Line Movement round
  now also calls `fetch_team_markets` (3 markets x 2 regions = about 6
  credits, outside the per-event cap) on the same `captured_at`, `now`,
  window and preseason screen, and writes its rows into the same day file
  and the closing-line store (`capture_line_movement.capture_team_markets`).
  It runs after the per-event fetch and never moves the exit: an
  EmptySlateError is an absence, any other failure a `::warning::`, and a
  lost per-event round still exits 2 with the team rows kept. A bulk row's
  `fetched_at` is its own request's instant (microseconds) where a per-event
  row's is the round's `captured_at`; `closing_lines.team_market_rows` reads
  that, and `run_ladder_coherence.py` drops those rows so the registered
  ladder depth still counts one book's one response. The site reads the
  moneyline open from them and still no open total or puck line.
- **The closing-line store is the PRIVATE repository
  `cooperross399/nhl-closing-lines` (2026-10-01), and since stage two (#298)
  so is the movement chain it is derived from; only the public
  `line-movement` artifacts uploaded before stage two are still
  downloadable, until they expire. Read both halves.** This repository is public, so a
  `closing-lines` branch here (or a release, a Pages site, or an artifact)
  would be a permanent, downloadable file of captured odds (book, price,
  line, capture time), and The Odds API's terms forbid redistributing their
  data as downloadable files that serve as raw data. That is why Closing
  Lines was disabled on 2026-09-25 (#126), before its first in-season run.
  Cooper's decision on 2026-10-01: closing-line data must never be published
  publicly, and CLV must work. What #286 did:
  - **Closing Lines** runs when Line Movement completes, pulls the chain from
    the private repository's `movement` branch onto its runner (until stage
    two it downloaded that run's public `line-movement` artifact), derives
    one best-price row per selection per round from **every day file the
    chain holds**, one at a time
    (`closing_lines.load_movement_captures`, the dedicated store's rows by
    construction), and pushes them with `scripts/private_closing_store.py
    push` to `captures/<UTC day>.csv` in the private repository, merging
    through `merge_capture_store.merge` (no row a day file held is dropped,
    except an exact duplicate of another row in it). Reading every day means a failed push, or a week without the
    token, heals on the next push for as long as the chain carries the days.
    It holds **no write grant** on this repository. Line Movement no longer
    uploads the `closing-line-captures` artifact (the 17 uploaded before #286
    merged expire seven days after upload, the last on 2026-10-09).
  - **The script refuses** this repository (and the repository a run is in)
    by exact name, accepts a `--remote` (tests only) only as a local path
    not named for a public lab or a canonical github.com URL naming exactly
    the checked repository, and asks the GitHub API that the target is
    private (`"private": true`, not merely not false) before every push. Exit codes:
    0 pushed or nothing new; 1 GitHub unreachable; 2 a damaged movement day,
    dispatched file or remote day file (every other day is still pushed; a
    damaged movement day keeps it red until repaired, as it keeps the CLV
    report red); 3 no token; 5 refused (public target, not private, token
    turned away, a repository rule declining the push, store without
    `main`). A damaged store day file is repaired by restoring
    `captures/<day>.csv` from the private repository's history.
  - **Gameday Refresh** pulls the store with `private_closing_store.py pull`
    into `$RUNNER_TEMP`, outside the workspace, because "Upload the state for
    the next run" uploads `data/processed` whole as the public `gameday-state`
    artifact, and deletes it after the report. It **always** restores the
    movement chain too, and `run_closing_line_value.py` scores the union of
    both (`--captures-dir` is repeatable), so a round the store has not
    received yet is still scored. Since stage two both sources are private
    (the store on `main`, the chain on `movement`) and both are pulled into
    `$RUNNER_TEMP`. Store exit 4 (no captures yet) is a clean run, and so is
    a `movement` branch that exists and holds no day (the chain's pull exits
    0); chain exit 4 means the private repository has no `movement` branch,
    which since 2026-10-02 means it was deleted or renamed, so the step fails
    red with `store_fault=missing-chain`. Exit 1 (unreachable) degrades the
    run; exit 2 (a damaged day file: the good days
    are still scored), 5 (token turned away; "Report the outcome" says to
    replace the secret) and 3 (no token at all: nothing private can be read)
    fail the step red without degrading it, because a backup would hit the
    same fault. The published report (`latest_closing_line_value.md` on
    card-feed, and `gameday-reports`)
    is aggregate only: counts, rates and intervals, never a price, a line or
    a book.
  - **The secret is `NHL_CLOSING_LINES_TOKEN`**, an Actions secret on this
    repository: a fine-grained personal access token, resource owner
    cooperross399, repository access *only* `cooperross399/nhl-closing-lines`,
    repository permissions **Contents: Read and write** (Metadata: Read is
    added automatically), nothing else. The steps that read it: Gameday
    Refresh's CLV step; Closing Lines' hand-off and publish steps; and Line
    Movement's restore, private push, private check and seal (the seal reads
    it only to list the tip). The fallback key `NHL_CHAIN_FALLBACK_KEY` is
    read only by Line Movement's restore (to unseal) and its seal step.
    `tests/test_closing_prices_never_reach_the_public_repo.py` pins both
    lists across every workflow, at workflow, job and step level and in any
    spelling (`TOKEN_HOLDERS`, `KEY_HOLDERS`).
  - **Closing Lines stays disabled until that secret exists and one push has
    landed in the private repository.** Re-enable it then, and only then:
    `gh workflow enable closing-lines.yml`. Verified locally on 2026-10-01
    with the real private repository: a push of the 2026-10-01 14:00
    `line-movement` artifact (23,363 rows over three days), an idempotent
    second push, a pull, and a CLV report from the pulled store
    byte-identical to the one from the movement chain (4,244 of 4,333
    opinions matched).
  - **The movement chain moved too, in two stages (Cooper chose "staged",
    2026-10-02).** Line Movement's day files hold every book's every rung,
    face-off round included, a superset of the private store; until stage
    two they lived in the public `line-movement` artifact, where anyone could
    download them and run `load_movement_captures`.
    - **Stage one (#289, 2026-10-02): dual-write.** Each round restored from
      the public artifact, folded in the private copy on branch `movement`
      of `cooperross399/nhl-closing-lines`, pushed its three stores there,
      and checked the private tip held every row it uploaded publicly
      (`scripts/private_movement_chain.py` pull/push/verify). Every merge is
      `restore_state.union_csv`: no row dropped, exact duplicates kept (3.7%
      of movement rows are), a file whose parse disagrees with its line
      count never merged. Public retention dropped from 90 days to 7. The
      branch is separate from `main` because a movement file there would be
      read by the store's pull as closing prices. Seeded 2026-10-02 from run
      37032219942 (12 files, 258,447 rows; a fresh pull was byte-identical).
      Its first weekend ran with a token GitHub rejected (401), so nothing
      reached the private copy from Actions until 2026-10-05.
    - **Stage two: the chain's only home is the private repository.** Line
      Movement restores from it (`pull`), folds in any sealed round
      (`unseal`), pushes straight after the captures (default branch only),
      and checks the tip holds the round (`verify`). No step uploads the
      chain publicly. A round whose push fails, or whose check finds the
      private tip short of it, is SEALED (since the pre-merge review, the
      check alone decides: see below): encrypted with
      AES-256 under Cooper's key (secret `NHL_CHAIN_FALLBACK_KEY`, which only
      Cooper set and nobody has read) into a 7-day `line-movement-sealed-N`
      artifact that is unreadable without the key; every later round
      decrypts and folds it in, and that round's push brings it home. The
      gate says whether a failed round was sealed or is on no copy. A
      re-run's second attempt recovers the first from the private chain or
      its seal; `--fold-run` and `line-movement-attempt-N` are gone. Closing
      Lines pulls the chain from the private repository onto its runner
      (uploading nothing), and the CLV step pulls both the store and the
      chain into `$RUNNER_TEMP`, never `data/processed`. The site's moneyline
      open, which no frozen board ever carried, simply stays empty: the site
      may never hold the store's token.
    - **Review fixes (third commit of #298):** a missing `movement` branch is a
      fault everywhere (Line Movement's restore, Closing Lines, the CLV step),
      and `push` refuses to recreate it (`--allow-new-chain` is for a manual
      seed only), so a deleted branch cannot come back as a thin chain. A day
      file whose copy cannot be merged with the tip's is kept on the private
      branch as a sidecar (`unmerged/<store>/<day>/<blob>.csv`), counted as
      held by `verify`, and parked the same way by `unseal`, so no rows strand
      in a seal that expires. `unseal` skips sealed copies the tip already
      holds; `seal` holds only what the tip lacks (everything, when the tip
      cannot be listed in time or lacks nothing). `restore_state.union_csv`
      takes an older copy whole when it extends the newer byte for byte. The
      fallback key must be at least 32 characters with no surrounding
      whitespace (one saved as whitespace only reads as not set, exit 3).
      **Known limit:** a seal lasts 7 days and no Line Movement
      round runs from May to late September, so a round sealed in the
      season's last week (push failing then) would expire unfolded; the lab's
      end date (2027-04-25) falls inside that window.
    - **Pre-merge review fixes (2026-10-06, last commit of #298):**
      - **The check decides the seal, not the push.** The seal runs when
        the check did not pass (failed, timed out or cancelled). A push that
        failed while the check passed (an earlier attempt landed, or a copy
        kept as a sidecar) has nothing to seal; before this it sealed the
        whole season and the gate said the round would "fold in". The push
        step records its exit (`steps.private_push.outputs.exit`) and the
        gate says which: exit 2 means "merge the sidecar by hand", any other
        means "nothing is lost, the push log says why".
      - **The seal cannot wait out its step on a stalled GitHub.** Listing
        the tip (to trim the seal) is one attempt, each git call killed with
        its whole process group after 20 seconds (`TIP_LISTING_SECONDS`);
        on a timeout everything on disk is sealed. Unbounded, git waited past
        the step's 2 minutes and the round was on no copy, in exactly the
        case the seal exists for. Seals are gzip-compressed at level 1, so a
        whole-season seal still fits the step (`unseal` opens plain ones
        too), and `unseal` names a wrong key even when CBC's padding check
        lets it through (about once in 256) by checking for an archive.
      - **Every check warns while a sidecar waits** (`::warning::` and a run
        summary line naming it), because only the round that kept it is red.
      - The guards now pin the fallback key's readers across every workflow
        (reading every raw string, so `secrets['NAME']` inside a `run:` is
        seen, and counting any index that is not a quoted literal, or
        `toJSON(secrets)`, as reading every secret); read upload paths line
        by line and fail closed (the private folders, the runner's temp
        directory in any spelling, an unresolved `${{ }}`, `~`, an absolute
        path or `..` are refused, the seal being the one pinned exception);
        treat any action named `upload-artifact` as an upload whatever its
        owner, and pin the set of actions used; keep the site from naming
        the chain's script or the key; and `.gitignore` the chain's folders,
        `merged/`, `unmerged/` and `round.enc`/`round.tar`, so a local pull
        or an opened seal cannot be committed here.
    - **Merging a sidecar.** A push that cannot merge this run's copy of a
      day file with the tip's (a different header, or a parse that disagrees
      with its line count) keeps it as `unmerged/<store>/<day>/<blob>.csv` on
      `movement` and exits 2. Its rows reach no reader until merged: pull,
      Closing Lines, the CLV report and the ladder scan read day files only.
      By hand, in a folder outside any checkout of this public repository:
      `D=$(mktemp -d); gh repo clone cooperross399/nhl-closing-lines
      "$D/chain" -- -b movement`. In `$D/chain`, compare each
      `unmerged/<store>/<day>/<blob>.csv` with `<store>/<day>.csv`, repair
      whichever side is damaged so both share the header, and write the day
      file as the multiset union of both (no row dropped, exact duplicates
      kept, as `restore_state.union_csv` does). Then MOVE each merged
      sidecar, do not delete it: `mkdir -p merged/<store>/<day> && git mv
      unmerged/<store>/<day>/<blob>.csv merged/<store>/<day>/`. A sealed
      round holding the same copy stays downloadable for up to 7 days, and
      the `merged/` mark is what tells its unseal the copy is home; deleted,
      it would be parked again and that round would go red. Commit, push
      normally (never force), and `rm -rf "$D"`. The next check stops
      warning; `merged/` is never read as a day file.
    - **The fallback key.** Cooper set `NHL_CHAIN_FALLBACK_KEY` on
      2026-10-05 with `openssl rand -base64 48 | tr -d '\n' | gh secret set
      NHL_CHAIN_FALLBACK_KEY -R cooperross399/nhl-betting-lab`, which keeps
      no copy, so today only a workflow round can open a seal. To be able to
      open one by hand (the known limit above is the case for it), replace
      it with a key you keep, at a moment when both of these print nothing:
      no Line Movement run unfinished (`gh run list -R
      cooperross399/nhl-betting-lab -w line-movement.yml -L 50 --json status
      -q '.[] | select(.status != "completed") | .status'`; a run reads its
      secrets when it is queued, so one already waiting would seal with the
      old key), and no unexpired seal (`gh api
      repos/cooperross399/nhl-betting-lab/actions/artifacts --paginate -q
      '.artifacts[] | select(.name | startswith("line-movement-sealed-")) |
      select(.expired | not) | .name'`), because a seal opens only with the
      key that made it. Then `KEY=$(openssl rand -base64 48)`, keep `$KEY`
      somewhere safe off GitHub, and `gh secret set NHL_CHAIN_FALLBACK_KEY -R
      cooperross399/nhl-betting-lab --body "$KEY"`. To open a seal by hand,
      outside any checkout of this repository: `D=$(mktemp -d); gh run
      download <run-id> -R cooperross399/nhl-betting-lab -n
      line-movement-sealed-<attempt> -D "$D"`, then
      `NHL_CHAIN_FALLBACK_KEY="$KEY" openssl enc -d -aes-256-cbc -pbkdf2 -iter
      200000 -md sha256 -pass env:NHL_CHAIN_FALLBACK_KEY -in "$D/round.enc"
      -out "$D/round.tar" && tar -xf "$D/round.tar" -C "$D"` (gzip or plain).
      Its files go home with `private_movement_chain.py push --processed-dir
      "$D"` and the store token; then `rm -rf "$D"`.
    - **Never re-run a Line Movement run created before #298 merged.** A
      re-run executes that run's own workflow file (GitHub re-runs a run at
      its original commit, up to 30 days after it started) with the secrets
      as they are today. Stage one's file (#289 until #298) pulled the whole
      private chain into `data/processed` and uploaded it as the public
      `line-movement` artifact, and every older file uploads its own fresh
      paid capture publicly. That is every such run, green or red: the red
      runs of 2026-10-02 to 10-05 (the 401-token weekend) look like
      candidates and are not, and those rounds cannot be captured again
      anyway. Only deleting the runs makes a re-run impossible (`gh run
      delete <id>`, which also deletes their public artifacts; list them
      with `gh run list -R cooperross399/nhl-betting-lab -w line-movement.yml
      -L 500 --json databaseId,createdAt -q '.[] | select(.createdAt <
      "<merge time, UTC>") | .databaseId'`). Moving the token to a new secret
      name would stop a re-run pulling the chain, but not uploading its own
      fresh capture. Either is Cooper's call.
    - **The cutover.** A run executes the workflow file of the commit it was
      created at, and Line Movement runs are created hours before their
      round. So any stage-one run still queued or in progress when #298
      merged runs stage one's file afterwards: it uploads the chain publicly,
      as every stage-one round did, and pushes its round privately. Runs
      created after the merge use stage two's file. Waiting for a gap would
      not have helped: the in-flight runs upload either way, and every run
      created while waiting would have been one more stage-one upload; nor
      would cancelling them, which loses rounds that cannot be captured
      again. What the cutover needs is a check of each in-flight run after it
      finishes: if its private push or check failed, its round is only in
      its public artifact, which no stage-two round reads, so fold it in by
      hand within its 7 days, outside any checkout (`D=$(mktemp -d); gh run
      download <run-id> -R cooperross399/nhl-betting-lab -n line-movement -D
      "$D"`; the artifact unpacks to the three store folders, so
      `private_movement_chain.py push --processed-dir "$D"` with the store
      token takes them; then `rm -rf "$D"`). The runs in flight at the merge
      and what their checks said are recorded on #298.
    - **What is still downloadable:** the `line-movement` artifacts uploaded
      before stage two, until they expire (90 days for those before
      2026-10-02, 7 after). Deleting them needs `actions: write` and is
      Cooper's call. `gameday-state` also still carries that run's staging
      quotes, as before.
  - `tests/test_closing_prices_never_reach_the_public_repo.py` holds the
    routes it can: no push here carries a capture store, no artifact names
    one, the set of uploads that can carry captured or bought prices is
    pinned to the known four, however a path is spelled (so a new carrier
    fails), the CLV step replayed against a
    real private store leaves no captured price in the workspace, the
    script's refusals, and a report built from sentinel prices prints none
    of them.
- **2026-10-05: the modern stats are a shadow model, not the card's.**
  Cooper asked for the model to use Corsi, Fenwick, xG, high-danger
  attempts, PDO, GSAx, special-teams rates and iCF/iFF/ixG, and chose to
  build them beside the card rather than into it, because the card's model
  is frozen until 2027-04-25. `nhl_betting_lab.shadow` computes them from
  the NHL's free play-by-play (the lab's own xG, each season fitted on
  earlier seasons only) and `scripts/run_shadow_stats.py` measures them
  walk-forward against the card's team and prop rates on outcomes, which
  can rule a stat out and never in. The **Shadow Stats** workflow runs it
  (no credit). Nothing on the card's path may import the package
  (`tests/test_the_shadow_model_cannot_reach_the_card.py`); promoting a
  stat onto the card needs a price backtest and Cooper's decision.
  **The public site is rated on them (Cooper, 2026-10-05: "built into it,
  not separate").** The first measurement found recent xG with a
  goaltending (GSAx) and a finishing factor beat the goals ratings on every
  column (moneyline +7.58 per 1,000 games [+3.46, +12.15], 2,603 games), so
  Publish Site builds those ratings each run (`run_shadow_stats.py
  --tables-only`, writing `shadow_team_ratings.json`) and the board's
  projections, win probabilities, fair prices, puck line, totals and
  regulation split read off them (`web/build_site_json.py::rate_on_xg`;
  `board.json` says `ratings`). The site reads a file and imports nothing
  from the package. The pick and its edge are the card's, priced on the same
  ratings since the switch below. A missing or
  stale ratings file falls back to goals with a warning, never to no board.
  **2026-10-05, NOT a defect fix: Cooper moved the card's team markets onto
  the same ratings ("Full switch" on a decision card), before the decision
  date, which `docs/when_this_ends.md` lists under "may not".** Moneyline,
  puck line, totals, the regulation three-way and team totals are priced on
  the xG ratings from the first card of `XG_RATINGS_FROM` (2026-10-06,
  `models/team_ratings.py`), and those are the opinions frozen into the
  ledger. Props are untouched. Unlike the `points` staking change, this one
  changes what is tested, so the team-market half of the test restarts:
  `build_forward_report` sets aside team-market rows frozen before that day
  (counted as `superseded_team_rows`, measured nowhere) and the 2027-04-25
  verdict on team markets covers xG games only, a shorter season of
  evidence. Gameday Refresh builds the ratings (`run_shadow_stats.py
  --fetch --tables-only`, free) before the card; the card reads the JSON
  and still imports nothing from the shadow package. A missing or stale
  file prices the team markets on goals and notes it on the card
  (`team_ratings: "goals"`); the run is not degraded, because a backup
  would rebuy the prices to hit the same NHL outage. The evidence before the switch: outcomes only (moneyline +7.58
  log-loss per 1,000 games [+3.46, +12.15] over 2,603 games); the price
  backtest against the bought team markets is
  `run_shadow_stats.py --price-backtest` (Shadow Stats, `price_backtest`).
- **2026-10-08: PostHockey's glossary is in the shadow model, not the
  card's.** Cooper asked for the knowledge of posthockey.com/glossary to go
  into the model. Built the same way as the 2026-10-05 modern stats, beside
  the card and measured before anything moves: a context expected-goals
  model (`xg.context_design_matrix`, column `xg_ctx`: the play before the
  attempt, its owner, how long ago and how far away, a rush flag, the score
  state), Bayesian shooter and goalie talent updated shot by shot exactly as
  the glossary's section 4 states (`shadow/talent.py`; no age drift and no
  league-environment term, and the random-walk variances are this lab's
  choice), shooter-adjusted xGF/xGA (`xgf_adj`/`xga_adj`, since `_sh` already
  means shorthanded), GSAx(sh), GSAx+ and the A-F tiers. Two team variants
  (`xg_context_luck`, `xg_shooter_gsax`) and two goals-prop variants
  (`ixg_context_finishing`, `ixg_talent`) join the Shadow Stats
  measurement. Only the full measurement builds them; `--tables-only`, which
  writes the ratings the site and the card read, does not, and
  `tests/test_shadow_posthockey.py` checks the plain columns and the ratings
  file are unchanged. Not built: Net Rating's on-ice half, QoC/QoT, Implied
  Purpose, xGAx, WPAx and iWPA (shift charts and a win-probability model;
  linemates from shift charts already failed against prices here), badges
  (a display), All Three Zones microstats (licensed to PostHockey's
  patrons). Moving any of it onto the card is Cooper's call, after a price
  backtest.
- **This lab has an end date, decided before the data existed: 2027-04-25.**
  Everything measurable on bought history has been measured and comes back
  null. The single open question is whether the model beats prices on data
  that did not exist when it was built, which only the forward ledger can
  answer. The rule is pre-registered in `docs/when_this_ends.md`: a corrected
  interval spanning zero or negative means **stop** — archive both labs and
  disable the routines; positive on one season is a candidate needing a
  second season, never a green light; under 3,000 settled opinions means the
  pipeline failed rather than the model. **Nothing about the model, the edge
  bar or the market list may change before that date.** Defect fixes may,
  each recorded here with its date, because a fix that silently alters what
  is being measured is indistinguishable from tuning.
- **The forward-evidence organ exists and runs in Gameday Refresh.** After
  the card prices a slate, every opinion is frozen into a dated snapshot —
  the first opinion of the day stands, never repriced — and once a day's
  games are all final it settles as a unit into
  `data/processed/forward_evidence.csv`, by the same identity join and
  settlement rules as the historical backtest. Voids return the stake;
  a game with no result inside fourteen days is counted unsettleable, never
  guessed. `data/outputs/forward_evidence.md` restates what the ledger
  supports, in the house vocabulary. This is the only price evidence the
  regulation three-way has so far, since it has never been bought
  historically (it is per-event only and was never requested); the only
  price evidence `team_total` has so far, since it too has never been
  measured against real prices; and the accumulating out-of-sample test for
  every market and every shipped policy at once. (Until 2026-09-26 this
  line named hits too; hits has had
  historical prices since the 9.5-hour purchase, 5,178 settled wagers — see
  "Hits is retained historically after all" below.)
- **2026-09-25, a defect fix recorded as `docs/when_this_ends.md` requires:
  the forward report counts one bet per wager.** The snapshot and the ledger
  keep one row per book — they are evidence, and the CLV report reads them —
  but `build_forward_report` counted every row, so a selection quoted by
  eight books was eight opinions and eight bets: the per-quote counting
  retired from the backtests on 2026-08-31, still live in the report the
  2027-04-25 decision reads. Replayed on the bought card window, the
  per-quote rule reads −1.34% over 114,292, interval excluding zero ("Stop"),
  where one bet per wager reads −0.03% over 28,287, spanning zero; and the
  3,000-opinion floor would have been met about 3.7× early. Every count is
  now taken after `closing_lines.collapse_to_best`, and the report prints
  ledger rows beside the wagers they collapse to. The model, the edge bar,
  the market list and the staking rule are unchanged, and the published
  ledger held no rows when this landed (card-feed, last card 2026-08-28).
- **2026-09-25: the props backtest counted one wager per UTC day, and one
  per spelling.** Its best-price collapse keyed on the raw `date` column —
  the UTC commence date — so a 7pm ET face-off and the next afternoon's game
  shared a key, and each player's wager on a back-to-back collapsed to
  whichever game paid more: 4,196 late-window and 5,337 card-window keys
  spanned two games, while the reconciliation printed "Accounted for: all of
  them". It also keyed the raw player string, so one player spelled two ways
  by two books was two wagers. It now keys on the game and
  `player_props.player_key`. Measured on the bought store with the fixed
  code: late **26,050 bets, −0.33% [−1.55%, +0.89%]** (was 25,911, −0.27%),
  card **28,452, −0.10% [−1.26%, +1.06%]** (was 28,287, −0.03%). No verdict
  moves: `points` and `blocked_shots` still exclude zero and survive the
  family correction in both windows, and every other market still spans
  zero. **The committed reports under `data/outputs` still carry the
  pre-fix figures, and the receipts pin them by checksum** — regenerating
  them and re-attesting is Cooper's call, not a side effect of the fix.
- **2026-09-26, a defect fix recorded as `docs/when_this_ends.md` requires:
  the forward report's zero column reads the corrected interval.**
  `build_forward_report` already computed each market's interval corrected
  across the markets measured, as the 2027-04-25 rule corrects, but only the
  verdict sentence used it. The payload's `low`/`high`/`includes_zero` and
  the table's "Includes zero" column were the plain 95% interval, so a market
  could read "no" there while its corrected interval spanned zero and the
  verdict beneath it said no demonstrated edge (the test fixture: 100
  even-money bets at 60-40 over two markets, plain +0.7% .. +39.3%,
  corrected −2.1% .. +42.1%). The payload now also carries `adjusted_low`,
  `adjusted_high`, `survives_correction` and `looks` from the same
  `RoiInterval`; the table labels "95% interval, uncorrected" and "Corrected
  interval", and its "Survives correction" column reads the verdict's own
  `survives_correction` — yes, no, or "too few (<30)" under the 30-bet
  floor below which nothing survives. `low`/`high`/`includes_zero` keep
  their meaning. Counting, bet selection, the verdict rule, the model, the
  edge bar, the market list, the staking rule and the ledger's schema are
  unchanged, and the forward ledger held zero rows on 2026-09-26.
  `tests/test_the_forward_zero_column_reads_the_corrected_interval.py`.
- **2026-09-26, an open question, decided 2026-11-09: which population the
  registered statistic pools.** `docs/when_this_ends.md` decides the lab on
  "the forward ledger's pooled return on frozen opinions, one bet per wager
  at the best price the card could have taken, corrected across the markets
  measured. Opinions, not bets", against a floor of "3,000 settled
  opinions". That reads two ways: **every settled opinion** (A), both sides
  of every line and every rung, with no edge bar; or **only the opinions
  that clear the edge bar** (B). It was open from 2026-09-26. **On
  2026-11-09 (14:30 UTC) Cooper decided it, in his word: "B"**: the
  registered statistic is population B, the settled opinions clearing the
  measurement bar (6% prop / 3.5% team, not the card's staked best bets),
  one bet per wager at the best price, game-clustered, corrected across the
  markets measured, the floor counted in B's own opinions.
  `forward_evidence.registered_statistic` now carries
  `population_undecided: False`, `registered_population`,
  `reference_population` and `population_decided_on`; the page names B as
  registered and A as reference only. Before 2027-04-25 no reading is the
  decision and no outcome is attached; from that date `registered_outcome`
  is the rule table's row for B's corrected interval, never A's. Counting,
  intervals, bars, the floor, the model and the ledger are unchanged. The
  registration itself is not edited; a dated note under it records the
  answer.
- **2026-09-26, a defect fix recorded as `docs/when_this_ends.md` requires:
  a close is a price near face-off.** `closing_lines.closing_prices` took the
  last capture strictly before face-off however early it was, so on a night
  the 21:00 UTC Line Movement round missed, an 18:00 UTC price was scored as
  the close of a 23:00 UTC game, five hours out (and a 14:00 price, had the
  18:00 round missed too). A close must now also be no more
  than `CLOSE_MAX_LEAD` — **150 minutes**, inclusive — before face-off. A
  selection priced before face-off but never within the bound is counted
  under `no_close_not_near_face_off`, a subset of `no_close` that every CLV
  report prints, zero included: never scored, never dropped, and kept apart
  from markets never captured at all. The bound comes from the crons: a
  19:00 EDT start's best close is the 21:00 round, 120 minutes out, and
  from 1 October every 19:00, 19:30 and 22:00 ET start, EDT or EST, has a
  round within 120 minutes when the rounds run on time. **Some starts can
  never close under today's crons**: 17:00 EDT; 16:00 and 23:00 EST
  (listed at the NHL time; until the 15:30 UTC round of 2026-11-11, below,
  this list also held 13:00, 13:30 and 14:00 EDT and 12:00, 12:30 and 13:00
  EST). On 29-30 September only the
  18:00 and 23:00 rounds are scheduled, so on both days every start from
  17:00 to 19:00 EDT has none (and, with no 14:00 round, every start up to
  14:00 EDT), and on the 29th so do 22:00, 22:30 and 23:00 EDT; the 30th's
  late games close on the 01:00 round of 1 October. Their opinions always
  land in that bucket.
  A late round that slips past face-off is excluded, and the close falls to
  the round before: 19:00 EST and 22:00 EDT starts lose their close once
  that round runs more than 60 minutes late, 19:30 EST past 90, 19:00 EDT
  and 22:00 EST past 120, and 19:30 EDT never, its fallback round sitting
  exactly 150 minutes out. A round at about 15:30-16:00 UTC would close the
  12:00-14:00 ET starts above (12:00, 12:30 and 13:00 EST; 13:00, 13:30 and
  14:00 EDT) at 38 credits an event; Cooper approved one on 2026-11-10 and
  it runs from 2026-11-11 (below). It does not close 17:00 EDT or 16:00
  EST (both 21:00 UTC, whose nearest round is 18:00, 180 minutes out) or
  23:00 EST. CLV is a report, not the 2027-04-25
  measurement, so no opinion, ledger row or decision figure moves.
  `tests/test_a_close_is_a_price_near_face_off.py`.
- **2026-09-26 (#235): a damaged line-movement day is named in the CLV
  report, not skipped.** `load_movement_captures` skipped a damaged
  `line_movement/<day>.csv` (does not parse, zero bytes, missing a capture
  column, or parses short of its line count) silently, so that day's
  opinions read as "no closing price found" and the CLV run exited 0. It is
  now named in `closing_line_value.md` and in an `::error::`, every other
  day is still scored, and `run_closing_line_value.py` exits 2 — the same
  rule as a damaged priced snapshot. It is not raised, as the dedicated
  store is, because the movement store is per-day and raising would stop the
  good days being scored. The run is red for *any* damaged movement day,
  including one that predates a schema change and lacks a capture column
  (the old code skipped those on purpose), until the file is restored or
  removed. Live: Gameday Refresh's CLV step scores the movement chain beside
  the store (since stage two it pulls the chain from the private
  repository).
- **2026-09-26: seven passages of wording said something the numbers did
  not.** No
  number, verdict, gate, stake or ledger row moved in any of them, and a
  committed report under `data/outputs` that carries the old wording keeps
  it until Cooper regenerates it (the receipts pin them by checksum).
  `what_we_can_claim.md` and `player_props_backtest.md` called the prop
  return "understated" and the measurement "conservative in that one
  direction"; the one-sided vig makes only bet *selection* stricter, and
  the printed return is best-of-N, which leans optimistic (both generators,
  the backtest docstring and `docs/what_we_can_and_cannot_claim.md`). The
  forward report called the ledger the only price evidence for hits, which
  has 5,178 settled historical wagers; it now names the regulation
  three-way, which has never been bought historically (it is per-event only
  and was never requested). `team_total` has never been measured against
  real prices either. The `points` stake-exclusion
  reason on the card quoted two windows as one measurement; each figure now
  names its window, as the staking-rule entry below does. The evidence
  bundle said the held-out window "did not confirm" `points` when nothing
  was tested — 2024-25 did not carry it alone, and 2025-26 excludes zero on
  its own — and now names why a replication is untestable. The props
  backtest set a probability-point claimed edge beside a per-unit ROI; it now
  sets the model's expected return per unit staked, (1 − P(push)) × (p ×
  decimal − 1) over every bet, against the ROI, and labels the point edge as
  points (the bets CSV keeps its 14 columns). The card listed stake-excluded
  `points` leans under the one-stake-per-outcome ladder heading; each
  demoted lean now sits under the reason its row carries. And `web/SCHEMA.md`
  named sources the site builder never reads: finals come from the live NHL
  schedule endpoint (a build with no network fails and writes neither file),
  and `record.forward` from `forward_evidence.json`, never `closing_lines`.
- **2026-09-26: workflow faults that read as success, and one success that
  read as a fault.** None moves a price, measurement, verdict, the model,
  the edge bar, the market list, the staking rule or the ledger's schema.
  Gameday Refresh: a failed fetch of `closing-lines` took the "No capture
  store yet" branch and CLV then scored the previous run's restored
  `closing_line_captures.csv` as today's; any restored store is now deleted
  first, and `git ls-remote` tells an absent branch (clean, and expected
  while Closing Lines is disabled) from an unreachable or unreadable one
  (degraded). The `gameday-state` upload ran after the card-feed publish and
  nothing read its outcome, so a failed upload published `degraded: false`
  and stood the 15:00 backup down; it now runs straight after the last step
  that writes state, and anything but a success goes into
  `run_degraded.txt`. The card notification called a clean forced post, and
  a card blocked only for a reason the card names as benign (no market the
  card may pick from is allowlisted, which includes an allowlist holding
  only hard-gated markets; or no game left today),
  "degraded" while the run published `degraded: false`; it now reads
  `nothing_to_card` as the workflow does, and such a block still posts.
  Experiment Refresh restored with `|| true` and no `--refuse-unreachable`,
  so one 502 on the purchase listing re-decided every verdict on an older
  price file with a green run; it now uses the purchase's
  `--refuse-unreachable --attempts 3` and fails naming GitHub, and a listing
  that answers with no carrier is still an absence. Its drift check's "not
  re-decided" branch was held only by a source grep that the summary text
  also matched, and is now behaviour-tested. Historical Props Purchase
  dropped a day whose listing failed and exited 0, so a partial window, or
  none, read as a finished buy and a probe wrote its retention record over a
  thinned window; it now names each failed day and exits 2 (a buy still buys
  the days that listed; a probe asks nothing). A purchase run refused at the
  restore, or whose rebuild failed, printed the checkout's committed
  `player_props_backtest.md` into its summary as its own measurement; it now
  says no measurement was produced. And the `Full test suite` job's pyflakes
  and compileall lines now read `web/`, with a test that fails any
  top-level directory of Python the gates do not name.
- **2026-09-26: four inputs that could go wrong without a word.** A capped
  fetch spent on games already under way: `fetch_player_props` sorted the
  board by start and spent `max_events` and the credit cap front to back,
  nothing dropped a started game, and on the 15:00 UTC backup an afternoon
  game in progress was bought first — then quarantined by the puck-drop
  guard — while the evening games it displaced went unpriced, and
  `fetch_team_markets` truncated its capped board to the same first games.
  Both fetches, `fetch_player_props` and `fetch_team_markets`, now drop,
  before the sort and the cap, every event whose start is at or before the
  fetch instant or cannot be confirmed, and warn how many. The two scripts
  that run both (`run_provider_shadow.py` and `capture_closing_lines.py`)
  pass one clock reading to each, because a game staged by one and not the
  other would leave every per-event market "priced for N−1 of N". A started game
  could never reach the card, so no opinion that could be frozen changes;
  its rows are simply no longer staged. `fetch_club_season_schedule` cached
  the API's `{"games": []}` for a season not yet published, and nothing
  refreshes a club schedule, so a club asked too early had no game ids and
  no boxscores all season; an answer with no regular-season game is now
  never written and a cached one is asked again — the club-schedule twin of
  the registry fix below. `run_forward_evidence.py` given a non-default
  `--output-dir` or `--archive-dir` alone paired a scratch archive with the
  real forward ledger, so a scratch card's snapshots settled into it. It now
  exits 2 when a non-default archive (named, or implied by a non-default
  `--output-dir`) meets the default processed directory because
  `--processed-dir` was left out; naming `--processed-dir`, even the real
  one, runs. Gameday Refresh, which passes no flags and so uses the real
  archive, is unchanged. And the site's history index counted best bets
  without reading `priced`, so the Archive listed a board with no priced
  game as "0 best bets", an excluded state shown as a no-value call; it is
  now `bets: null`, shown as "not priced".
- **2026-09-26: two public-board defects, site only.** The card, the forward
  ledger, the model, the edge bar, the market list and the staking rule are
  untouched by either. (#233) The board judged preseason per night, not per
  game: on a night mixing a regular-season game with an exhibition, both
  were projected, priced and picked, frozen into the site's history, and
  graded on the next morning's Results page. Every game that is not
  `gameType` 2 is now published as schedule only and never settled; the card
  already screened exhibitions per game. (#236) The board published a lean
  as a best bet: `build_board` picked the highest edge among best bets and
  leans and set no `kind`, so a lean was headed "Best bet", counted in the
  history index, graded into Results' Model picks, and could displace the
  game's real best bet. The pick now prefers a best bet, labels a lean as a
  lean, and the picks record counts best bets only. This one was latent
  until 2026-09-29, when #275 carried the staged prices to Publish Site.
- **2026-09-26, NOT a defect fix: Cooper changed the staking rule before the
  decision date, which `docs/when_this_ends.md` lists under "may not".** The
  card no longer stakes `points`. This entry exists because the alternative
  was the change landing silently, and in April nobody could have said what
  was actually tested.
  `points` is the one market here measured as a loss that survives
  correction: **-4.2% over 6,140 card-window wagers**, 95% interval -6.7% to
  -1.7%, -7.6% to -0.7% after correcting for the 8 figures measured on the
  same data (7 markets and the overall figure), -256.8 units realised. In the late window it is -4.4% over 6,194, 95% interval -6.9% to
  -2.0%, holding within that window's 2025-26 season alone at -5.4% over
  3,468 (2,726 + 3,468 = 6,194; this sentence ran the two windows together
  until 2026-09-26). On the late window the evidence bundle's verdict is that
  "a loss that survives the correction still argues against enabling this
  market, not for it".
  **Why this does not change what is being tested, which is the ground the
  decision stands on.** `write_snapshot` runs on the unfiltered priced frame
  before `build_card` is called, and the frozen row carries market, player,
  selection, line, price, book, model probability and edge -- and **no
  column for a section, a stake, a unit count or a tier**. So the forward
  ledger, and every interval computed from it, is identical whether or not
  the card staked the row. `when_this_ends.md` says the test scores
  "opinions, not bets"; the opinions are untouched. Two tests now pin this
  (`test_an_excluded_market_still_freezes_into_the_snapshot`,
  `test_the_snapshot_schema_carries_no_stake_at_all`), the second so that a
  later change cannot make the ledger stake-dependent without going red.
  So the LETTER of the freeze names the staking rule and the PURPOSE of the
  freeze -- "a test whose subject changes mid-run measures nothing" -- is not
  engaged, because the subject is unchanged. Cooper decided on 2026-09-26
  that the purpose governs. That is a judgement, not a derivation, and it is
  recorded as his.
  The mechanism is `STAKE_EXCLUDED_MARKETS`, deliberately separate from
  `HARD_GATED_MARKETS`, which is about information this lab lacks and says
  outright it is "not a judgement that the market has no value". This is that
  judgement. An excluded rung becomes a lean at zero units naming the
  measurement that withheld the stake -- never a pass, never deleted.
  Reversible by deleting one dict entry. The model, the edge bar and the
  market list are unchanged, and `points` stays allowlisted. It landed before
  the first live card: forward ledger **zero rows**, card-feed's last card
  2026-08-28 (`decision: none`).
- **2026-09-26, a defect fix recorded as `docs/when_this_ends.md` requires:
  one outcome is staked once.** `selection_key` includes the line and
  `ALTERNATE_PROVIDER_KEYS` maps every alternate ladder back to one project
  market, so a single player's `points` ladder -- over 0.5, over 1.5, over
  2.5 -- was three staked selections on one outcome at three prices. On the
  worked fixture that is 1.0 unit ($25.00) where the card intended 0.5
  ($12.50); all three rungs settle together on one point, so it was one
  position sized three times, not three positions. Staked rows are now
  grouped on `selection_key` minus the line and only the highest-edge rung
  keeps the stake; the rest become leans at zero units naming the rung that
  took it. `selection` stays in the grouping, so team-total home and away,
  both puck-line sides, and an `over` against its own `under` never collapse.
  **This is NOT a per-game, per-slate, cross-market or bankroll cap**, and the
  card says so in its standing notes.
  **Read the tension rather than the boilerplate: this one does change how
  many stakes an outcome receives, which is the staking rule.** It is
  recorded as a defect on the ground that the card already intended one stake
  per outcome and already collapses anytime-scorer into `goals` over 0.5
  "exactly so their measurements can never drift apart", and that
  `selection_key`'s own docstring records this same bug class fixed once
  before -- two spellings of a player meant "the card listed one outcome
  twice", 234 wager keys across 61 events. Cooper made that call on
  2026-09-26 and this line is the record of it, not a claim that the question
  was never open. The model, the edge bar and the market list are unchanged.
  It landed before the first live card: the forward ledger held **zero rows**
  and card-feed's last card was 2026-08-28 (`decision: none`), so nothing
  already measured is re-cut by it.
- **2026-09-26, a defect fix recorded as `docs/when_this_ends.md` requires:
  a player new this season gets a name.** `fetch_player_registry` served any
  cached registry and `fetch_nhl_data.py` never refreshed one, so a season's
  first answer stood all season. 2026-27's came on 2026-08-26, before a game
  was played, and named nobody (the stats API answers `{"data": [], "total":
  0}` for a season that has not started); every Gameday Refresh since logged
  "Registry 20262027: 0 players (cache)." and carried the file forward in
  gameday-state. A nameless player's props land under "Names that could not
  be matched": no opinion, no card, **no forward-ledger row**. On the 2025-26
  analog that is 160 players, 58 of them past the model's 15-game minimum,
  3,033 of 52,478 player-game rows, 55 of the 58 quoted in the bought prices
  (4,937 of 135,284 event-player-market triples) — the season's rookies, a
  non-random slice, silently absent from the 2027-04-25 measurement. A
  registry is now read from cache only once its season has closed (fetched
  on or after 1 August of its second year); the season being played is asked
  again every run and merged, never shrunk; an answer naming nobody is never
  written; a malformed or short page fails the fetch rather than being cached
  as the season; and pages are requested in `playerId` order, because
  unsorted paging lost 22 of 2025-26's 940 players and 25 of 2024-25's 924.
  **Closed seasons are untouched**: every cached 2023-24 to 2025-26 registry,
  local and in CI (whose first run was 2026-08-25), was fetched after its
  season closed and is read as before, so no published figure moves. The
  model, the edge bar, the market list, the staking rule and the ledger's
  schema are unchanged. It lands before opening night, and no newcomer can
  reach the 15-game minimum before mid-November, so no frozen opinion is
  re-cut.
  `tests/test_a_registry_cached_before_its_season_ended_is_asked_again.py`.
- **2026-09-26, a defect fix recorded as `docs/when_this_ends.md` requires:
  a saves prop on a goalie who did not start is void.** The boxscore lists
  every goalie who dressed, so the backup who sat all night is in the logs
  with no ice time and no saves, and forward settlement graded him: a saves
  under on him settled as a win the book would have refunded, and an over as
  a loss. The historical backtest never scored those games — a goalie
  appearance under `walk_forward.GOALIE_START_SECONDS` (2,400 seconds)
  produces no sample and so no bet — so the ledger was settling by a rule the
  backtest it is compared with never used. It now voids a `goalie_saves` row
  under that threshold, and leaves one with no recorded ice time
  unsettleable rather than guessing. Skater props are untouched. **This is
  the backtest's rule, not a book's**: books grade a starter pulled at 28
  minutes as action, and this voids him, as the backtest always has dropped
  him. So pulled starters — mostly under wins — are missing from both sides
  of the comparison, a survivorship bias the two share on purpose rather
  than one the ledger alone would carry. Settling both on the boxscore's
  starter flag, which `build_datasets` does not yet record, is the fix for
  that and would move historical figures, so it is not made here. The model,
  the edge bar, the market list, the staking rule and the ledger's schema
  are unchanged, and the ledger held zero rows when this landed.
  `tests/test_a_goalie_who_did_not_start_voids_his_saves.py`.
- **2026-09-26 (#239), a defect fix recorded as `docs/when_this_ends.md`
  requires: a postponed game is not tonight's regular-season game.**
  `season.known_regular_season_games`, which the card's preseason screen
  matches every price row against, ignored `gameScheduleState`, while
  `scheduled_regular_season_starts`, which builds the eligibility slate,
  drops any stated state other than `OK`. A game postponed on the day
  (`PPD`) stays in the cache under its original date, and a provider still
  listing it has a future commence time, so it passed the screen and the
  puck-drop guard: it was priced, could be staked, and was frozen into the
  night's snapshot. `settle_snapshots` then held the whole night for the
  14-day patience window and wrote that game's rows off as `unsettleable`.
  Both readers now share one rule (`season._is_scheduled`), so the screen
  drops a called-off game before pricing and no opinion is frozen for it.
  What the forward ledger records changes in exactly one way: a game the
  cached club schedules mark called off, with no copy marking it `OK`,
  contributes no rows, where it used to contribute `unsettleable` ones. A
  club-schedule cache fetched before the postponement (a local run, or a
  restore from the purchase artifact) still lets the game through, and where
  the two clubs' copies disagree a stale `OK` outvotes a fresh `PPD`; which
  of the two rules should win is Cooper's call. A game postponed *after* the
  card freezes (or frozen while the cache is partial, where the screen
  deliberately abstains) still holds its night for 14 days and settles as
  `unsettleable`; that is unchanged and is also Cooper's call. The model,
  the edge bar, the market list, the staking rule and the ledger's schema
  are unchanged. It lands before opening night, with zero ledger rows.
  `tests/test_a_postponed_game_is_not_a_regular_season_game_tonight.py`.
- **2026-09-26 (#242), a defect fix recorded as `docs/when_this_ends.md`
  requires: exhibition games no longer spend the per-event cap.**
  `run_provider_shadow.py` spent the 320-credit cap in face-off order before
  the card's preseason screen ran. On a mixed night (2026-09-29 onward) an
  early exhibition took one of the 8 places, and every per-event market for
  the regular-season game it displaced read "priced for k of N": INCOMPLETE,
  excluded, and missing from the frozen snapshot. Both fetches now drop
  posted events the cached regular-season schedule does not know, before the
  cap, by the card's own rule (`known_regular_season_games`, same key, same
  team map, abstaining past the cached range), and only when
  `schedule_cache_is_complete` holds; an incomplete cache screens nothing.
  The model, the edge bar, the market list and the staking rule are
  unchanged. It changes which regular-season games get per-event prices on
  a mixed night, restoring games the cap was meant to buy. The screen runs
  in every `run_provider_shadow.py` run, so exhibitions no longer take
  Provider Market Discovery probe slots either (the whole posted board,
  `--max-events 20`). With a complete cache, exhibitions no longer reach
  staging, so the card's "N price row(s) are for games the regular-season
  schedule does not know ... excluded" line normally no longer prints, and
  the count appears in the shadow run's log instead ("N posted event(s) are
  not on the cached regular-season schedule"). **It merged on 2026-09-28,
  before the first mixed night (2026-09-29), so no frozen opinion is re-cut.**
- **2026-09-28 (#243): a branch run never publishes the card.** Gameday
  Refresh read no ref. Dispatched on a feature branch, it commented its card,
  built by unreviewed code, on the operating home and committed a clean
  `latest_status.json` for today to card-feed; main's next scheduled
  precheck then read today's card as already published and stood the run
  down, and main restores only from main's runs, so that day's frozen
  opinions never reached the forward ledger. The post and card-feed steps now
  run only on a schedule or when `github.ref` is the default branch (the
  schedule is let through first because `github.event.repository` has never
  been seen on a cron run here). A branch dispatch still fetches, gates and
  renders the card as a rehearsal, publishes nothing, and finishes green;
  "Report the outcome" counts a skipped publish as a failure only where the
  publish was meant to run. The status line records the ref that wrote it,
  and the precheck counts only a clean card from its own ref. Still open, and
  Cooper's call: the restore fallback takes `forward_evidence.csv` from
  card-feed without checking the ref, and a branch dispatch still runs the
  live price fetch (`skip_provider_fetch` rehearses for free). No card,
  snapshot, ledger row, gate, cap or contract string changed.
  `tests/test_a_branch_run_never_publishes_the_card.py`.
- **2026-09-28 (#249), a defect fix recorded as `docs/when_this_ends.md`
  requires: Line Movement screens exhibitions before its cap.**
  `capture_line_movement.py` spent its 600-credit cap (15 events at 38) in
  face-off order over an unscreened board, so from 2026-09-29 into early
  October an exhibition facing off first could skip a regular-season game for
  budget and lose that round's movement and closing price, which cannot be
  collected later. It now runs the shadow run's preseason screen, moved to
  `nhl_betting_lab.preseason_screen`, with the same abstentions. The screen
  now also keeps, game by game, any game whose two clubs do not both resolve
  (it had dropped them), and drops a game only when both clubs resolve and
  the schedule holds the pairing in neither orientation; the card still
  drops what it cannot resolve, so the screen can cost a place under a cap
  but never a game the card would keep. Line Movement caches the season's
  club schedules for free first (`fetch_nhl_data.py --schedules-only`,
  bounded at 3 minutes). No card, snapshot, ledger row, cap or verdict
  changed. Watch the first 2026-09-29 Line Movement log: "Preseason screen:"
  means it is screening; "WARNING: the team-name map holds only the built-in
  aliases" means it abstained.
- **2026-09-28 (#248), a defect fix: the CLV report no longer counts
  tonight's slate as unclosed.** Gameday Refresh builds
  `closing_line_value.md` minutes after the card freezes the day's opinions,
  so every report counted tonight's games under "no closing price found" and
  explained them as "No book pulled these". `build_clv_report` now takes
  `now` (the runner passes the clock, or `--now`); an opinion whose parsed
  start is strictly after it is counted on its own line as not yet played and
  in none of the matched, no-close, uncaptured or bet counts. An unparseable
  start stays in the ordinary counts. The closing rule, the close-lead bound,
  the snapshot and the forward ledger are unchanged. Latent while Closing
  Lines is disabled.
- **2026-09-28 (#246), wording only, not a defect in what is measured:
  population B and the Bets streams are the measurement bar, not the
  stake.** The forward report called population B "the opinions the card
  would have bet", and the CLV report said its Bets view measured "what the
  bankroll would actually have done". Both filters are the 6% prop / 3.5%
  team measurement bar. The card stakes only best bets (12% / 9%), nothing
  shorter than -160 or longer than +600, and nothing in `points` or
  `goalie_saves`; and because the snapshot is frozen from the unfiltered
  prices, B also holds rungs one-stake-per-outcome demoted, markets the card
  could not use that day, a blocked card's opinions, and rows the puck-drop
  guard pulled. The pages now say so, built from the card's own constants.
  No number, population, bar or computation moved. Whether the 2027-04-25
  decision should instead read a staked "population C" is Cooper's call.
- **2026-09-28 (#245): the evidence documents give the true reason nothing
  is supported.** The allowlist bundle's recommendation said every market
  was unmeasured or spanned zero, above its own lines recording `points` (a
  loss) and `blocked_shots` (one window, not confirmed) with corrected
  intervals excluding zero; it now names each for what it is, and a market
  under the 200-bet reading floor is "too thin to read". The claims document
  said "does not exclude zero" for any market under 30 bets, where the
  correction is refused rather than failed, and now says too few bets. No
  verdict moves. The committed bundle and claims document keep the old
  wording until regenerated, which is Cooper's call.
- **2026-09-28 (#244), a defect fix: the rebuild deduplicates as the
  purchase does, and `dedupe_prices` keeps the later moment, then the better
  simultaneous price.** `rebuild_price_files.py` deduplicated on the whole
  row, so two cached responses of one event inside one window kept every
  quote twice; it now writes through `stores.dedupe_prices`. And
  `dedupe_prices` kept whichever colliding row came last: anytime +250 beside
  goals over 0.5 +210 kept +210, discarding a takeable better price. Within
  one identity and window it now keeps the latest snapshot, better or worse,
  and at that snapshot the better price, parsing `snapshot` as ISO 8601 so
  two spellings of one instant are one instant (`label_phases`, which draws
  the window, still infers the format from the first row; changing that
  changes measurement and is Cooper's call). **This changes what every future
  purchase append keeps.** The rebuilt `late` window's 1,259,312 rows against
  1,259,309 quotes means a fixed rebuild writes at most 3,804,230 rows, not
  3,804,233; the "identical on the quote identity" comparison is unaffected.
  Every figure computed from the rebuilt store can move if it is rebuilt —
  the backtests, the `props_b2b` and `by_toi` experiments, `replication.md`,
  `what_we_can_claim.md`, the allowlist bundle and this file's per-quote
  counts; only bet counts and per-wager best prices have a guaranteed
  direction (they can only stay or fall). Nothing committed is regenerated.
  Owner notes: a rebuilt TEAM store is not the purchased one (the rebuild
  stamps the provider's returned time, minutes before a round-hour face-off,
  so the 21,434 "at exactly the start" rows would pass the strictly-before
  filter), and `label_phases` files post-start rows under `late`, so
  keep-latest can replace a pre-start quote with one the measurement drops.
- **2026-09-29 (#252), a defect fix: the calibration report's ice-time
  correction is indexed on expected ice time.** `props_calibration.measure_market`
  bucketed its grouped correction, and the "beats the pooled curve" verdict,
  on actual TOI even when `expected_toi_seconds` was present — the hindsight
  index `docs/why_the_toi_correction_does_not_ship.md` retired. It now fits,
  scores and tables on expected TOI only, and with no expected column the
  grouped correction is not measured (no fallback). The actual-TOI table stays
  as a labelled hindsight diagnostic with no verdict, and the JSON names
  `grouped_index`. No shipped verdict moves (`by_toi` reads
  `correction_experiment.json`, `ships: []`). The committed
  `props_calibration.md` still says the correction beats the pooled curve for
  all 7 markets until it is regenerated, which is Cooper's call.
- **2026-09-29 (#254), a defect fix: a replication needs a held-out window of
  the same phase.** `run_replication.py` accepted one file as both windows, a
  re-run of one window under a second label, and a `late` payload against a
  `card` one, and recorded every survivor `replicated`, which
  `allowlist_evidence` reads as a held-out confirmation. It now refuses
  (exit 1, nothing written) the same file, the same measurement apart from
  `generated_at`, a missing phase and differing phases, and the report names
  both windows. A survivor too thin to test is headlined "not tested (too few
  bets)", never "did not replicate". Overlapping `--from/--to` windows are
  still not detected, and `--phase all` payloads cannot be replicated. The
  committed `replication.md` is not regenerated.
- **2026-09-29 (#256), two defect fixes.** `what_we_can_claim.md`'s pooled
  prop line copied the naive interval's `includes_zero`, so it could say "the
  interval excludes zero" where the backtest's own corrected verdict was no
  demonstrated edge; it now reads the corrected interval, with the market
  lines' branches. And `run_player_props_backtest.py` given a `--from/--to`
  window matching none of N>0 rows reported "No historical prop prices are on
  disk" and overwrote the contract `player_props_backtest.json`/`.md` with a
  zero-row measurement; it now errors, exits 1 and writes nothing. No workflow
  passes those flags.
- **2026-09-29 (#257), two defect fixes in Gameday Refresh.** card-feed's
  `latest_status.json` was dated by the publish step's wall clock, so a clean
  card for day D published after midnight stood day D+1's scheduled runs down.
  It is now dated by the card's own league day (`generated_at` in
  America/New_York; with no card, `run_league_day.txt`, the day the run
  started) and carries `card_day`; the precheck stands a run down only for a
  clean, default-branch status whose `card_day` is today, so a pre-fix status
  never counts (at most one duplicate backup the day it landed). And a 200
  board listing none of the window's games is an empty slate (exit 3) only
  when the cached schedule lists no regular-season game there still to face
  off; otherwise it is a failed fetch (exit 2, degraded, and the 15:00 backup
  runs its budgeted ~326-credit fetch, the existing response to any failed
  fetch). No cap, gate or contract string changed.
- **2026-09-29 (#253), a defect fix: a red run's frozen snapshot is laid
  back.** `restore_state._fill_from_last_success` laid only the newest success
  under a red restored run, so when the 15:00 backup could not download a red
  13:30 primary that had frozen and posted day D's snapshot, the backup froze
  its own later opinion as D, and no later restore ever read the primary
  again: the posted first opinion never reached the forward ledger. The fill
  now lays every carrier down to and including the newest success, newest
  first, `overwrite=False`, keeping the longer ledger; where an older carrier
  froze a *different* snapshot for a day, the older (first-frozen) copy
  replaces the restored one, unless that day has settled (a `.settled` marker
  or its rows in the ledger, as `settle_snapshots` reads it; an unreadable
  ledger replaces nothing). A passed-over red run that will not download is a
  `::warning::` and is asked for again next restore, not a red run (which
  would fire the ~326-credit backup daily until the artifact expired); under
  `--refuse-unreachable` (Historical Props Purchase) it still refuses before
  spending. Owner notes: the laid-back 13:30 opinion replaces a 15:00 one the
  backup may have posted; a long red streak costs one download per red
  carrier (worst case ~29, ~1 GB); a run re-run by hand keeps its place in the
  listing and can be misread as the earlier freeze.
- **2026-09-29 (#255), three defect fixes.** (1) A Line Movement re-run
  deleted attempt 1's round: its restore could not see its own in-progress run
  and "Keep the captures" uploads `line-movement` with `overwrite: true`,
  which in upload-artifact v4 is per run, not per attempt. A re-run now folds
  the run's own artifact in first (`restore_state.py --fold-run
  $GITHUB_RUN_ID`, the restore's `union_csv`). If that download fails, or a
  CSV cannot be merged, nothing is overwritten: this attempt is uploaded as
  `line-movement-attempt-N` and the run goes red. Nothing restores that name,
  so the two must be unioned by hand, and a later green attempt does not
  bring it back into the chain. (2) Provider Market Discovery now caches the
  club schedules (free, never fatal, 3 minutes) before its probe, so the #242
  preseason screen runs there too; it restores nothing and had always
  abstained. (3) `fetch_player_props`' `events_seen` counts the windowed,
  unstarted, screened slate, as the team fetch does; it read "2 of 13" on a
  two-game night. It feeds only a log line. No cap, gate or verdict changed.
- **2026-09-29 (#258), a defect fix recorded as `docs/when_this_ends.md`
  requires: the forward report's intervals count the game, not the wager.**
  Populations A and B and each market's Bets interval were `stats.roi_interval`
  over the collapsed wagers, and the page called each wager "an independent
  draw", but every rung, both sides of a line and every player in a game settle
  on one boxscore. In a null through the real `build_forward_report` (90 games
  x 8 players x a 5-rung ladder at fair prices, 3,600 wagers), population B's
  corrected interval read "excludes zero" in 18.0% of runs, 51.7% with a shared
  game-pace shock. They are now `stats.clustered_mean_interval` on (home, away,
  league game date) with the same `len(markets)` looks: 5.3% and 7.0%. It is
  the old interval exactly when every game holds one wager and never narrower,
  so a market can stop surviving correction but never start; the point
  estimate, populations, bars and ledger schema are unchanged, and the ledger
  held no settled rows. A market whose bets all come from one game reads
  `-inf% .. +inf%` until a second settles. The props backtest and team
  measurement still used the unclustered interval until 2026-11-10 (below). Three
  wording fixes rode along: the CLV "not yet played" line no longer says
  "staked"; the measurement-bar note says games the puck-drop guard withheld
  at the freeze are in neither population; the goalie void sentences are built
  from `GOALIE_START_SECONDS`.
- **2026-09-29 (#261), a defect fix recorded as `docs/when_this_ends.md`
  requires: the card's player resolver reads every alias of the provider's
  spelling.** `PlayerPropsModel.resolve_player` looked up only the provider
  name's plain normalisation, while the backtest and forward settlement join
  on `player_name_aliases` on both sides, so a book's "A.J. Greer" against
  registry "Anthony-John (AJ) Greer" (or "J.J. Peterka" against "JJ
  Peterka") got no card opinion and no ledger row while the measurement bet
  him. The resolver now unions the players every form reaches and resolves
  only when that is exactly one (team narrows as before), settlement's own
  candidate rule; "Elias Pettersson (2004)" still never binds the bare name.
  A spelling whose forms reach two players now has no opinion. Merged at
  06:10 UTC, before the first card, with zero ledger rows, so no frozen
  opinion is re-cut. The model, edge bar, market list and staking rule are
  unchanged.
- **2026-09-29 (#262), two defect fixes.** (1) With one club's roster
  refresh lost, `price_props` fell back to a mover's logged club even though
  that club's fresh roster was held and left him off, pricing him against his
  own club. A held logged-club roster that omits him now leaves him
  unresolved and named, **but only while one of tonight's two clubs has no
  roster held**: the roster endpoint leaves active regulars off (22 measured
  on 2026-09-29, Bedard among them), so with both rosters held the logs still
  decide his side, as before. (2) The selection fingerprint keyed on the
  best-price book's raw spelling, so a best-book switch between "Lafrenière"
  and "Lafreniere" posted "Selections changed"; it now keys on `player_key`,
  and the previous card's fingerprint is recomputed from its saved
  `best_bets` so the change of rule posts nothing spurious. The marker
  string is unchanged.
- **2026-09-29 (#263), a defect fix: a passed-over red run is asked for
  again.** After #253 a red run whose download failed was only a warning
  ("the next restore asks for it again"), but when the run that warned was
  green the next restore took it alone and never asked, and the same run
  settled the day from the backup's later opinion, which `_first_opinions`
  can never replace once settled. The restore now writes such runs to
  `data/processed/unlaid_runs.json` (inside gameday-state); every later
  merging restore asks for them again, dropping one when laid, expired, or
  after `UNLAID_TRIES` = 3 restores, each with a warning. While the file
  lists a run, `settle_snapshots` settles no pending day and
  `run_forward_evidence.py` prints a `::warning::`; the run stays green.
  Inside an unbroken red streak a run can be listed afresh, so the hold can
  recur, but the ledger settles at least every third restore. Owner calls:
  the 3-restore bound, and holding every pending day rather than only the
  days that run could have frozen. A hand run with a stale list holds until
  the file is removed.
- **2026-09-29 (#264), three defect fixes in Line Movement, none spending a
  credit.** A board with nothing in the window while the cached schedule
  lists regular-season games still to face off now exits 2 (#257's rule,
  shared as `season.regular_season_games_still_to_play`, on the capture's
  own clock). `capture_line_combinations.py` names every lost team in a
  `::warning::` and exits 2 when fewer than half the pages were read (the
  threshold is the fixer's choice). And "Restore today's captures" runs with
  `--attempts 3 --limit 10 --problem-file` under a 5-minute step timeout,
  with a final gate that turns the run red when the restore failed, timed
  out, or could not reach a carrier; the timeout keeps a GitHub outage from
  starving the paid capture of the 20-minute job. Thin runs still count
  toward `--union 3`, so three in a row can still drop older carriers
  (now red the same day); skipping them is an owner item.
- **2026-09-29 (#265), three defect fixes in calibration.**
  `run_props_calibration.py` refuses a named `--start-date/--end-date`
  window that yields no sample from non-empty logs (exit 1, writes nothing),
  and an empty fit never overwrites a `current_corrections.json` holding
  curves (the card applies them only when `by_toi` ships, which it does
  not). The calibration report's standing note is derived from the recorded
  `by_toi` verdict and no longer says no historical prices have been bought.
  `correction_experiment.json` records `phase`, `phase_hours` and
  `phase_hours_by_window`, and its `.md` names the window. No workflow
  passes date flags; the committed reports keep the old text until
  regenerated.
- **2026-09-29 (#266), a defect fix: a ledger that parses short is refused,
  not written over.** One stray quote made pandas read 4 ledger rows as 3
  without raising, and the shrink guard compared the total after the append
  with the file, so the new day's rows hid the loss and a settled day
  vanished while its marker stood. `_read_ledger` now refuses a parse shorter
  than the file's rows (`CorruptStoreError`, exit 2), and the guard compares
  the existing part at write time. Rows on disk are counted by
  `_ledger_rows_on_disk`, which leaves out lines a quoted newline spans
  (judged blank as bytes, as `existing_row_count` does) so a whole ledger
  with multi-line fields is still appended to, but never a folded line that
  begins with a snapshot date, which is a swallowed row. This also fixes such
  a ledger being refused as a shrink. `closing_lines.append_captures`
  refuses a short read the same way. `load_ledger`, read-only, stays
  forgiving (an owner item).
- **2026-09-29 (#267), four defect fixes.** Readers of `replication.json`
  (the allowlist bundle and the claims document) apply a verdict only to a
  figure of the same snapshot phase as both compared windows; a record naming
  no phase (pre-#254) is no record, which can only remove support. The
  replication headline names contradicted, unconfirmed and untested
  survivors after replicated ones. `fetch_player_props` resets
  `events_seen` after `max_events`. And `ladder_coherence._rungs_from`
  resolved a same-instant duplicate rung by row order; it now keeps the
  better-paying price per line and side, as `dedupe_prices` does. **This is
  a detector defect fix recorded as the ladder registration permits, before
  the first game and before any registered result exists.** No band, floor
  or unit moved, but it is a choice: it can only raise the violation count
  against a featured-market-only or per-provider-market rule (it cannot
  invent a violation no single market offered, because de-vigging is
  proportional). Keeping each provider market's rung apart instead is
  Cooper's call.
- **2026-09-29 (#269), two defect fixes.** A Daily Faceoff team page served
  200 without a `combinations` payload (a Next.js soft-error page) returned
  no rows without raising, so it never counted as lost and #264's
  half-the-teams rule could not fire; it now counts as lost, named in the
  `::warning::`. A real team page with an empty `players` list (no lines
  posted yet) is read, not lost, and is listed on a plain line, so a quiet
  round stays green (whether it should warn is Cooper's call). And the
  forward report defined an unsettleable row only as a game with no final
  result; it now also names rows that cannot be settled against a found,
  final game (a name matching two players, unrecorded goalie ice time, a
  missing line or stat, an unknown selection, a level final), from one
  helper for both branches. No number moved.
- **2026-09-29 (#270), a defect fix: Gameday Refresh's soft Fetch results
  step is bounded.** It had no step timeout inside the 45-minute job, so an
  NHL API outage (four attempts with backoff and a 30-second client timeout
  per request, some 160 live requests before any boxscore) could use up the
  job and leave the day with no card and no snapshot, though the step is
  documented as soft. The fetch now runs under `timeout 18m` (the datasets
  are still rebuilt on the restored cache, and a `::warning::` says so), the
  step has `timeout-minutes: 20` as a backstop, and "Record what went wrong"
  treats a `cancelled` outcome like `failure`, so the run is degraded and the
  15:00 backup runs. The heaviest healthy run on today's command took 6.3
  minutes (600 new boxscores, 2026-08-28). Owner items: a circuit breaker in
  `fetch_nhl_data.py`, and carrying `data/raw/nhl/club_schedule` in
  gameday-state (about 128 live requests a run).
- **2026-09-29 (#273), two defect fixes.** `merge_capture_store.py`, which
  Closing Lines uses to publish its store, compared the merged total with the
  remote's rows, so a remote that parsed short (a stray quote) was hidden by
  the local rows and a shorter store was written; each side's parse is now
  checked against its own file's row count, as #266 does for the ledger, and
  a refusal is an `::error::`, exit 1, nothing written (Closing Lines is
  disabled, so no run changes). And the ladder report's printed rate divided
  one-per-wager violations by every rung pair; it now prints violations over
  comparable wagers (`comparable_wagers`, display only) beside the pair count.
  No registered count, band, floor or JSON field moved.
- **2026-09-30 (#285), a documentation fix: the close is judged on the
  provider's clock.** `CLOSE_MAX_LEAD`'s comment, and the CLV paragraph
  above, said the 23:00 round "is never a close" for a 19:00 EDT start
  because it lands at face-off. Face-off for the close is the provider's
  `commence_time`, and it is often not the NHL's time. Across 2,459 events
  of the bought team prices, it was the NHL time for 65% and about ten
  minutes later for 35%: 12% in 2024-25, 58% in 2025-26, and 6 of the 7
  games of 29-30 September. A late-listed game closes on the round at its
  NHL start, ten minutes out. The comment now gives the close lead, the
  lateness tolerance and the no-close starts under both listings, generated
  by a half-hour sweep. `test_the_bound_is_what_the_capture_schedule_can_meet`
  now checks every common evening start under both listings. Moving the
  evening rounds to a quarter to the hour was measured on the 2026-27
  schedule and not adopted: about 1,284 games closed against 1,283 for
  today's rounds at 58% listed late, and 1,292 for today's at 6 in 7.
  No cron, bound, rule, report figure or verdict changed.
- **2026-09-25, a defect fix recorded as `docs/when_this_ends.md` requires:
  the card refuses stale prices.** The policy's `max_provider_run_age_hours`
  (12, policy-wide and on `the_odds_api`) was parsed and never applied —
  `run_is_fresh` had no caller outside the tests — while
  `docs/provider_allowlist_approval.md` and the evidence bundle said
  freshness runs on every card. Prices staged on a Monday and carded on the
  Wednesday, 50 hours later, staked 0.5u at Monday's price and froze it as
  the day's first opinion. The card now judges the oldest staged row at
  `--now` against the stricter of the two limits; stale, blank or
  unreadable stamps block the card with the age and the limit named, reach
  no pricer and freeze nothing, and every priced run prints the age. Gameday
  Refresh fetches in the same job and (until 2026-09-29, #275) never restored
  `data/staging/` — since then it restores the previous run's and clears it
  before the fetch — so no CI card, snapshot or ledger row changes.
- **2026-09-25: two credit caps did not hold.** `fetch_player_props` read
  `if credit_cap and ...`, so a cap of 0 (also its default) was no cap:
  on a 30-event board at 38 credits an event, cap 190 made 5 requests and
  cap 0 made 30 (1,140 credits), and `run_provider_shadow.py --props` and
  `capture_closing_lines.py` passed a dispatched "0" through. A missing,
  zero or negative cap is now refused, by the library before it asks
  anything and by both scripts at parse time. And the team-price buy gated
  each snapshot at one region (30 credits) while asking `us,us2` and being
  billed 60, never comparing its measured spend with the cap: cap 2,000
  over 90 snapshots spent 3,960, the workflow's default cap of 60 spent
  120, and the dry-run quote was half the bill. It now gates on
  `provider.region_count` and on measured spend, and quotes at the live
  region count. 395 of the 475 snapshots in the bought team store carry
  `us2` books, so past buys did ask for both regions. No price, measurement
  or verdict changes.
- **2026-09-25: the docs misstated the per-event cap and what the card
  reads.** The gameday and probe caps were documented at one region's
  arithmetic; the quota bullet below has what 320 buys, measured on the real
  schedule. Seven places said the card cannot read `data/staging/` — the
  `odds_api` docstring, the note in every provenance file, the shadow report
  and its docstring, the shadow script, the approval doc, the project status
  — while `run_gameday_card.py` reads it by name and stakes its prices. And
  `docs/provider_allowlist_approval.md` listed "staging validation" and
  "checksum" among every card's checks: the card opens no receipt (the PR
  gate recomputes evidence checksums) and validates no staged file (one it
  cannot parse is skipped). All corrected; no cap, input, verdict or policy
  changed. The committed evidence bundle, pinned by the receipt's checksum,
  still names "Staging validation" in its notes; regenerating it is
  Cooper's call. `tests/test_the_docs_state_the_cap_and_staging_truthfully.py`.
- **2026-09-25: both calibration reports printed a "95%" interval that
  counted rows as trials.** `props_calibration.md` prices every player-game
  at each line of a fixed grid (two lines for goals and assists, five for
  hits and goalie saves), and `team_markets_measurement.md` prices every
  selection at every line of a game, so one game is many rows sharing one
  outcome. The "95% on observed" was a Wilson interval on those rows, and
  the props ⚠ floor and market floor counted rows. The interval is now
  clustered on the game (`stats.clustered_wilson_interval`): a Wilson
  interval at the effective sample size the game-clustered variance implies,
  never narrower than the one on the rows. The props floors count
  player-games, and both tables print player-games or games beside the
  samples. Measured on the real samples (the unfixed code reproduces the
  committed props report byte for byte), the props intervals widen 1.03x
  (goals) to 1.62x (hits), so the printed ones covered about 77-94%. The
  goalie "pulled or partial" row, 830 line samples from 166 goalie-games,
  moves from 8.5% .. 12.6% to 7.7% .. 13.9%. In the team report 10 of 36
  rows move: the puck_line and total_goals 0-10% and 90-100% buckets widen
  1.82-1.87x (they covered about 71%). total_goals 90-100% goes from 97.3% ..
  97.6% to 97.2% .. 97.7%, and puck_line 10-20% from 17.0% .. 18.3% to 16.9%
  .. 18.4%, which still excludes the predicted 14.5%. No point estimate,
  Brier score, count or verdict moves, and no code reads these intervals.
  Every bucket still clears the floor (the smallest has 166 player-games).
  One reading moves: in blocked_shots "20 min and up" the pooled-corrected
  32.0% sat just outside 32.1% .. 32.6% and now sits inside 32.0% .. 32.7%,
  and that correction is not in force on the card. **Both committed reports
  still carry the pre-fix intervals, and the receipts pin them by
  checksum** — regenerating and re-attesting is Cooper's call. Still counted
  in rows: `PlattCalibration.MINIMUM_SAMPLES` and the 200-sample verdict
  floor, which gate the correction fit rather than an interval, and the team
  report's 200-row market floor.
- **2026-09-25: two corrections were labelled with the wrong count.** The
  props correction (its markets plus the overall figure) was printed as "the
  7 markets tested" for six markets (8 for the card window's seven) and now
  reads "7 figures measured on the same data (6 markets and the overall
  figure)"; and `what_we_can_claim.md` headed the `late` pool "Across every
  measured prop market" above a list carrying `hits` from the `card` window,
  and now reads "Across 6 of the 7 measured prop markets" and names `hits` as
  outside it. No number changed. The team measurement's family still counts
  every sample market, four with `regulation_3_way`, while the bought store
  prices three; narrowing it to three would loosen the correction slightly
  (moneyline −15.2% .. +2.0% against today's −15.5% .. +2.4%, no verdict
  moving), and loosening a gate is Cooper's call, so it is left at four. The
  committed reports still carry the old wording.
- **Hits is retained historically after all, and "no book keeps it" was a
  region artifact.** The 256-event probe that concluded hits could not be
  measured (2,600 credits) asked **one region**, and both books that quote it
  — ESPN BET and theScore Bet — are in the second. The 9.5-hour purchase,
  which asked `us,us2`, came back with **16,048 hits rows over 1,218 events**
  from those two books, 2025-10-14 to 2026-04-19, settling **5,178 wagers at
  −1.3%, 95% interval −4.0% to +1.4%** (5,021 at −1.2%, −3.9% to +1.5%, on
  the six-entry alias team map until 2026-09-24) — no demonstrated edge, and
  the first
  price evidence hits has ever had. The backtest now retires an unmeasurable
  verdict for any market the same run measures, because printing both in one
  document is the report contradicting itself — and **retention is no longer
  a paid snapshot that can go stale.** `buy_historical_props.py --from-cache`
  derives it from every response ever bought: 5,432 responses over 2,723
  events, for **zero credits and no network**, against the 256 a probe could
  afford. All seven prop markets are measurable on that evidence
  (`player_hits` seen in 1,218 of 5,432), and only responses that requested
  exactly the market list are read, because a market missing from a request
  that never mentioned it is not evidence of anything. **The regulation three-way
  still accumulates forward**: it is per-event only, and it was wired end to
  end without ever being *requested* until the dead-code test caught it, so
  every declared market must appear in a fetch list.
- **2026-09-25: the retention table counted responses under "Events
  probed".** `retention_from_cache` makes one probe per cached response, and
  the four-hour and 9.5-hour buys each priced nearly every event, so the
  table printed 5,432 "events" over 2,723, and three events priced at two
  moments could clear the absence floor of five. It now counts distinct
  events — an event is seen for a market when any of its responses carried
  it — and prints the response count beneath. Measured on the real cache
  with the fixed code: events probed 5,432 → 2,723 for every market; seen in
  5,431 → 2,723 for shots on goal, points, goals and assists,
  `player_total_saves` 2,570 → 2,298, `player_blocked_shots` 4,715 → 2,631,
  `player_hits` 1,218 of 5,432 → **1,218 of 2,723** (22% → 45%; the 2,706
  four-hour responses asked one region and carry no hits). No verdict moves:
  all seven stay measurable and none is unmeasurable. The cache key carries
  the market list and not the regions, so an event whose only response asked
  one region still counts as probed and unseen for hits (one event today).
  **The committed props reports still print the pre-fix table
  (`1218/5432`) and the receipts pin them by checksum**; regenerating them,
  and `historical_props_retention.json` (whose checksum the evidence bundle
  records), is Cooper's call.
- **The price CSVs are derived data**; every bought response is cached raw
  and the CSVs rebuild from the cache. `build_datasets` refuses to shrink an
  accumulated table by more than half (each file guarded on its own, rows not
  existence, `--allow-shrink` as the deliberate override).
- **Caches are checked before reuse, six ways**: renamed market, added
  market, schema change, and a widened line grid — the last because the CI
  state artifact restores the previous run's samples forever, which would
  have reproduced the biased totals measurement indefinitely — and, since
  2026-09-25, the back-to-back policy each row records (`use_rest`) against
  the verdict in force, and every game the logs hold from the cache's first
  sampled date. Before that a cache from the withdrawn policy passed (194,707
  of 749,115 fitted means differ) and a cache the logs had outgrown was
  reused forever. The correction experiment refuses samples from the other
  policy and samples the logs have outgrown (the same reach check). The
  calibration removes a cache it refuses before regenerating, so a rebuild
  that fails leaves no samples and Experiment Refresh fails rather than
  re-deciding on the refused file (2026-09-26, #241). A game the sample
  generator itself cannot price (a skipped refit window, or no priced
  player) now makes the experiment refuse freshly built samples too,
  failing Experiment Refresh until someone looks, which is the intended
  direction.
- **The measured historical rate is ten credits per market returned per
  event, per region.** One provider account funds every lab, and its quota
  is **3,635,739 remaining of 5,000,000** as of 2026-09-02 (1,364,261 used
  this cycle; read from the sibling lab's scheduled quota check). This line
  said "88,527 of 100,000" until 2026-09-02 — a figure from before the plan
  changed, forty times too small, and the denominator under every "fits the
  quota" sentence below. Those conclusions still hold; the margin is simply
  far wider than they state.
- **The props cost estimate omitted the region multiplier for its whole
  life.** `historical_props.estimate_credits` computed `events x markets x
  10` while the provider bills `10 x markets returned x regions` and the lab
  asks for `us,us2`. So the "107 an event against a predicted 70" above was
  not the documented rule being wrong: it was the rule with the region factor
  applied (10 x ~5.35 returned x 2) and the estimate leaving it out. The
  measured-spend gate meant nothing overspent because of it, but every
  dry-run quote was half the real figure. Callers now pass
  `provider.region_count`. (This said the sibling
  `historical_team_prices.estimate_credits` "carried the factor from the day
  it was written". Its signature did; its only caller did not, and the team
  buy had no measured-spend gate either — fixed 2026-09-25, above.)
- **A player's side comes from the roster, not from his last game.** The
  models learn rates from game logs and that is right — shooting travels with
  the player — but the logs also carry the club he last played for, which in
  October is the club he left. Measured on the real 2026-27 rosters against
  the fitted model: **166 of 815 priced players (20.4%) had changed clubs**,
  and each one matched neither side of tonight's game, so each produced no
  opinion at all. A fifth of the pool missing from opening night, looking
  exactly like books not posting props. `current_rosters()` decides the side
  now; the logs are the fallback, and a roster naming a club not in the game
  fails the same safe way a stale log does.
- **The season fits the quota, measured against the real schedule; the
  per-event cap does not fit the slate.** 185 game days, 1,344 games,
  2026-09-29 to 2027-04-10; a mean of 7.3 games a night and a maximum of 16.
  The provider bills every asked per-event market once per region and the
  lab asks two (`us,us2`), so the 19 asked markets are 19 markets x 2
  regions = 38 credits an event. Uncapped, one fetch a day is **52,182
  credits** (51,072 per-event, 1,110 bulk) and two are 104,364, against the
  3,635,739 remaining read on 2026-09-02; at today's cap of 640 one fetch a
  day is at most 52,182, since 640 clips no night (42,530 at the old 320). (This line said 26,091 for one fetch and 52,182 for two
  until 2026-09-25, one region's arithmetic, and "88,527 remaining" until
  2026-09-02, a figure from before the plan changed. The conclusion held
  both times.) **The Gameday Refresh per-event cap of 640 buys 16 events,
  a full slate; until 2026-10-06 it was 320, which bought 8.** Until
  2026-09-25 this line said 320 clipped none of the
  185 nights, as 16 games x 19 = 304 — the region factor left out, since the
  cap was set on 2026-08-28 and `us2` was added the same day. Measured
  (read-only) on the real 2026-27 club schedules, it clips **72 of the 185
  nights** and leaves **254 games** unpriced; the fetch takes the first eight
  by face-off, and on those nights every market only the per-event fetch
  prices — the seven props, the regulation three-way, team totals, 9 of the
  12 allowlisted markets — is INCOMPLETE and excluded from the card. 608 is
  the smallest cap that clips no night (16 x 38); 640 clips 0. **2026-10-06:
  Cooper raised the cap to 640** after the first 9-game night (the first card
  on the xG ratings) lost all nine per-event markets as "priced for 8 of 9
  games" and carried 0 best bets. One fetch a day now costs at most 52,182
  credits a season (646 a run at most), and a small night costs what it did.
  Provider Market Discovery still has the gap: its 380 buys 10 events
  against a `--max-events 20`, and raising it is a separate credit decision.
  `tests/test_periphery_markets.py` now checks the gameday cap at markets x
  regions; the discovery check still divides by markets alone. The second scheduled trigger now stands down
  when the first already published a clean card to `card-feed`, so the
  ordinary season costs the one-run figure and the backup still fires
  whenever the primary did not finish or finished degraded.
- **Gameday Refresh runs green end to end** (verified 2026-08-26: live team
  prices staged, models fitted, card correctly blocked, comment posted).
  That card was blocked by the policy alone, because nothing was allowlisted
  then, and such a block is still a green run. **Since 2026-09-26 a card
  blocked by anything else on a game day is a degraded run**: red,
  `degraded: true` on card-feed, and the 15:00 backup runs. That covers a
  market priced for 7 of 8 games, stale prices, a model that would not fit,
  no prices at all, and a policy file that does not load. Until then the
  workflow read only the card step's exit, which is 0 on every blocked card,
  so such a run published itself as clean and stood the backup down
  (`tests/test_a_blocked_card_is_a_degraded_run.py`). The card's
  `nothing_to_card` says which kind of block it is.
  **Since 2026-09-26 (#238) a failed settlement, measurement rebuild,
  closing-line value report or card-feed publish fails the run red, and none
  of them degrades it.** The four steps were `continue-on-error` with no id,
  so `run_forward_evidence.py` exiting 2 on a torn ledger, or
  `run_closing_line_value.py` on a damaged store, finished green. "Report
  the outcome" now names each failure and exits non-zero, including on an
  empty slate. None of them is written into `run_degraded.txt`: the backup
  would restore the same state, run the same scripts and fail identically,
  buying the prices again for nothing. A failed card-feed push publishes no
  status, so the backup runs anyway
  (`tests/test_a_failed_settlement_fails_the_run.py`,
  `tests/test_a_failed_card_feed_push_fails_the_run.py`).
  Props return no rows this far from the season — an absence, not a fault.
  The alternate ladders and all per-event markets ride the per-event fetch;
  asking the bulk endpoint for them 422s the whole request.
- **Twelve markets are allowlisted as of 2026-09-23, against the evidence
  bundle's own recommendation**, which supports enabling nothing: no market
  survives correction and then replicates; `points` (−4.4%) and
  `blocked_shots` (+4.9%) survive correction on the pooled window, `points`
  also within 2025-26 alone and not on 2024-25, `blocked_shots` within
  neither season; `hits` is measured only in the
  9.5-hour window (−1.3% over 5,178, spanning zero); seven more show no
  demonstrated edge; and `regulation_3_way` and `team_total` have never been
  measured against real prices. The receipt says so in its own reviewer
  statement.
  Allowlisting says a market's prices may be used; it is not a claim that
  the model beats them, and every report continues to say it does not.
  The receipt is `odds_api-20260924T150657-0400-cooperross399`. It re-attests the
  approval a third time on 2026-09-24, against the props reports rebuilt on
  the full team-name map, and corrects the figures and the "within neither
  season" clause the previous statement carried. The three earlier receipts
  are in `superseded/`. The approval did not change; the evidence under it
  did.
- **The 2026-08-27 approval of the same markets was withdrawn on
  2026-08-29**, because the evidence it cited moved underneath it: the
  receipt was signed against +1.4% over 4,830 bets, and the full population
  says -1.6% over 73,918. The gate caught it on its own — the receipt's
  evidence checksums stopped matching — which is exactly what that check is
  for. Claude withdrew it, which is the only direction Claude may move that
  file, because withdrawal can only ever reduce what the card may do.
  **Re-enabling anything needed Cooper to read the current evidence and sign
  a new receipt, and that is what happened on 2026-09-23**, re-attested three
  times on 2026-09-24. Four receipts are kept under
  `data/manual/human_acceptance_receipts/superseded/` — the withdrawn
  2026-08-27 one and the three superseded re-attestations — each the record
  of a decision that was really made; a receipt in that directory approves
  nothing, and the shipped policy cites none of them. **This bullet is the
  history of the withdrawal, not the current state**: what the card produces
  now is decided by the remaining gates — completeness, freshness and
  puck-drop — and not by the allowlist. `goalie_saves` still cannot
  produce a selection even if allowlisted, for want of a confirmed-starter
  source (`docs/goalie_props_need_a_confirmed_starter.md`).
  **The withdrawal cited a number this file now records as wrong, and the
  withdrawal stood anyway.** "−1.6% over 73,918" was per-quote counting, and
  the reproducible figure is −0.3% over 25,911 — which spans zero, so it
  demonstrates no edge either. That correction reinstated nothing on its own:
  withdrawal only ever reduces what the card may do, and only Cooper reading
  the evidence and signing a new receipt could move it back, which is the
  step that then happened.
  `data/manual/staging_provider_policy.json` is the state that governs. It
  allowlisted nothing from the withdrawal until Cooper approved twelve
  markets on 2026-09-23, which is what it holds now. **An earlier version of this file also carried a
  bullet saying all eleven markets were allowlisted**, contradicting this one
  forty lines further down, alongside a verbatim duplicate of the quota
  paragraph. Both are gone. **This bullet then carried the mirror-image
  defect**: after the twelve-market approval landed it went on asserting that
  the card "produces no selection, no lean, no pass and no stake", so the file
  again disagreed with itself about whether the card may bet — this time by
  understating what the policy allows. Two bullets disagreeing about that is
  the worst possible thing for this file to be unsure of, in either
  direction.
- **The provider's whole NHL catalogue is either wired or recorded as
  deferred with its reason** (`docs/periphery_markets_decision.md`,
  2026-08-27): the six prop alternate ladders and the anytime scorer land on
  existing approved markets; `team_total` is new, priced off the scoreline
  matrix, settles from the boxscore, and stays card-excluded until a human
  receipt names it while its opinions accumulate forward. Period markets and
  first/last scorer are deferred — no period model, no goal-order data —
  not silently dropped. The per-event fetch is windowed to the day's slate
  (`--horizon-days 1`; an unwindowed 32-event August board starved the
  nearest nine games) and the cap is 640 against the pessimistic bound —
  sixteen events at two regions, the largest night (320, eight events, until
  2026-10-06; the quota bullet above has the measurement); an asked-for market nobody quotes costs
  nothing.
- **2026-09-26 (#237): a future game is not fetched every run, nor cached.**
  `fetch_nhl_data` put the whole season in scope and `fetch_boxscore` served
  only finals from cache, so every scheduled game was requested on every run
  (up to about 600 requests a night in season), spent the `--max-games`
  budget, and had its `FUT` answer written to `data/raw/nhl/boxscore`.
  Gameday Refresh's thin-history check, Experiment Refresh's 500-boxscore
  floor and Historical Props Purchase's "No boxscores were restored" warning
  all counted those files. Now a game whose start is after now, or that a
  live schedule calls `FUT`/`PRE`, is not requested; a cached club
  schedule's state is not believed, and an unconfirmed start is fetched. A
  game rescheduled *earlier* than its cached start is skipped until that
  cached start passes, then fetched: its result arrives late, not lost.
  Only final boxscores are cached, and every workflow count counts only
  those. No dataset row changes: `build_datasets` already skipped non-final
  boxscores.
- **Data**: three seasons cached — 3,936 games, 157,419 player-game rows,
  121 unresolved names (0.08%). A completed boxscore is never refetched, and
  (since 2026-09-26, #237) a game known not to have been played is not
  fetched.
- **Calibration** (can rule out, never in): 2.5M walk-forward prop samples,
  every skater market bent by ice time
  (`docs/why_ice_time_gets_its_own_correction.md`); team model overconfident
  on favourites (its docstring's opposite prediction left on the record in
  `models/team_model.py`).
- **2026-10-07: Cooper's drought rule is an unstaked list on the card, and
  he picks from it.** Cooper's decision, in his words: "Keep trying with
  points/goals/assists for player props. Players who scored 70+ points / 30+
  goals / 30+ assists, and among those, who is on a current 5+ game drought in
  each respective category. IF they fit that criteria then it's a bet. For the
  higher-end producers like McDavid there is no value in 1+ point, but goal
  props for guys like him can be identified with this trend." And, after
  seeing the backtest: "idc, run the rule and i will pick from your selections
  based on my NHL knowledge and from watching games every night." The rule,
  per category: 70+ points, 30+ goals or 30+ assists LAST regular season (the
  prior completed season), and 5+ straight regular-season games dressed for
  without one in that category, carried across the season boundary, entering
  tonight, is the over 0.5 in that category (the anytime scorer folds into
  `goals`). **The backtest headline, read from
  `data/outputs/drought_rule_backtest.json` (2024-25 and 2025-26 bought
  prices, best price, card window, flat stake, 95% interval bootstrapped over
  game nights): points -15.8% over 69 wagers (-35.9% to +6.9%); goals -4.3%
  over 971 (-14.6% to +4.9%); assists -10.4% over 1,804 (-17.1% to -4.3%).
  No category's interval is above zero: no demonstrated edge, and assists is a
  demonstrated deficit.** Cooper has seen it and decided; the card states it
  in one line and does not argue it.
  What shipped: the card's section "Drought rule — Cooper's list", built every
  game day by `drought_rule.build_drought_list` from the player logs, the
  current rosters and the schedule alone, so it publishes with "not posted"
  prices on a night the card is blocked for prices. It is a LIST: no units,
  no tiers, no edge, nothing in the best bets, leans, passes, selection
  fingerprint, stakes or frozen snapshot. Each row: player, team (the roster's,
  not the log's last club), opponent, puck drop, category, line (over 0.5), last
  season's total, current drought, and the best staged price with its book, or
  "not posted" (never filled in). A price shorter than -160 is flagged on the
  row, never hidden. Sorted by category, then longest drought first. The
  puck-drop guard applies (`apply_puck_drop_guard`): a started game, or one
  whose start cannot be confirmed, is not listed. A price name two players
  share resolves to neither and is listed as unresolved. The qualifiers come
  from `prepare_logs`, **moved from `scripts/run_drought_rule_backtest.py` into
  `src/nhl_betting_lab/drought_rule.py`** so the card and the evidence are one
  function (tonight is entered as one more row per player, asked of
  `prepare_logs` itself). It reaches Cooper through the card markdown, the
  operating-home comment (a changed list posts, without the marker phrase),
  `latest_card_comment.md` on card-feed (every run), and the site
  (`data/outputs/drought_list.json`, carried in `gameday-reports`, restored by
  Publish Site, written by `web/build_site_json.py` as `games[].drought` and
  `droughtNote`, the shape `web/SCHEMA.md` names).
  **Gradeable, apart from the registered test.** Each listed row is recorded
  with its price to `data/processed/drought_list/<day>.csv` (first price
  stands; a row listed "not posted" may take one once; a settled day is never
  reopened), settled by `scripts/run_drought_rule_forward.py` using the forward
  ledger's own settlement helpers (a player who never entered is void, the
  14-day patience window, one row per wager at the listed best price) into
  `data/processed/drought_forward.csv`, and restated in
  `data/outputs/drought_rule_forward.md` (listed count, hit rate, flat-stake
  ROI, game-clustered 95% interval, per category and overall, with the
  backtest headline beside it). A row with no posted price is graded for the
  hit rate and is not a wager. It records the RULE's results; Cooper's actual
  picks are his and are not tracked. `tests/test_the_drought_forward_record.py`
  proves `write_snapshot`'s frozen opinions, `forward_evidence.csv` and
  `build_forward_report` are byte for byte what they would have been.
  **Unchanged: the model, the edge bar, the market list, the staking rule
  (`STAKE_EXCLUDED_MARKETS` included), how the model's own selections are
  chosen, the provider policy and the registered 2027-04-25 forward test.**
  This is a list added beside them, not a change to any of them.
- **2026-10-07, evening: the Drought List. The drought bar now scales with
  the player, two ways, and the list is named for what it is.** Cooper's
  framing: the better the player, the shorter the drought that makes him
  worth a look. The flat 5-game bar shipped that morning (#307, above) is
  replaced; the base qualifier is not: 70+ points, 30+ goals or 30+ assists
  LAST regular season, per category, and the current drought is still the
  straight regular-season games he dressed for without one in that category,
  carried across the season boundary, exactly as `prepare_logs` counts it. A
  player is listed when his drought reaches EITHER of two bars:
  1. **The tier bar**, from last season's total in the category (`TIERS`):
     points 100+ -> 3, 85-99 -> 4, 70-84 -> 5; goals 40+ -> 3, 35-39 -> 4,
     30-34 -> 5; assists 60+ -> 3, 45-59 -> 4, 30-44 -> 5.
  2. **The surprise bar** (equal surprise, which Cooper also liked), from his
     own prior-season hit rate p = (prior-season regular-season games with
     one or more in the category) / (prior-season regular-season games
     dressed, never his team's games): the smallest n >= 1 with (1 - p)^n
     <= 0.05 (`SURPRISE_LEVEL`). Undefined when p = 0, so he never qualifies
     on this bar; 1 when p = 1.
  Each listed row carries both bars, which bars his drought has reached
  (`rule`: "tier", "surprise" or "both"), his hit rate, the rarity of a
  streak this long for HIM ((1 - p)^drought, shown as "1 in N for him"), his
  tier band and that band's measured record from the committed backtest
  (`cell_record`, null when the file lacks it, never guessed). Sorted by
  category, then rarest first, then longest drought, then name.
  **The measurement, read from the regenerated
  `data/outputs/drought_rule_backtest.json` (`SHIPPED: either bar`, 2024-25
  and 2025-26 bought prices, best price, card window, flat stake, 95%
  interval bootstrapped over game nights): points -1.6% over 311 wagers
  (-10.8% to +7.1%); goals -7.0% over 1,355 (-14.1% to +0.4%); assists
  -8.4% over 2,135 (-14.4% to -2.3%). No category's interval sits above
  zero: no demonstrated edge, and assists is a demonstrated deficit.** The
  two bars apart, same window: for points the surprise bar lists everyone
  the tier bar does and more (surprise only 311 at -1.6%, tier only 101 at
  -6.9%); for goals the tier bar does (tier only 1,355 at -7.0%, surprise
  only 508 at -11.1%); assists tier only 2,130 at -8.4%, surprise only
  1,068 at -12.9%. Three cells are worth naming, and none is a finding:
  **assists 60+ @3 is +10.5% over 184 (-1.2% to +23.6%)**, the one band
  whose interval nearly clears zero and does not; **goals 40+ @3 is -12.4%
  over 494 (-22.8% to -1.0%)**, a loss whose interval excludes zero, which
  is the best goal scorers on a 3-game drought; and **points 100+ @3 is
  +15.5% over 15 wagers (-25.5% to +46.9%)**, fifteen wagers, which can say
  nothing either way. Cooper has seen the morning's numbers and decided to
  implement the list regardless, as a list he picks from with his own NHL
  knowledge; the card states the headline in one line and does not argue
  it. What shipped: `drought_rule.TIERS`, `SURPRISE_LEVEL`, `tier_bar`,
  `surprise_bar`, `band_label`, `bars_reached` and `cell_records`;
  `prepare_logs` now also carries `prior_gp` and `prior_hit_<market>`;
  `qualifiers_entering` and `build_drought_list` list on either bar and
  carry the new fields; the backtest keeps the flat rule's buckets (`RULE:
  drought 5+` and the control, so the history reads the same) and adds
  `SHIPPED: either bar`, `TIER bars only`, `SURPRISE 5% only` and, per
  band, `TIER <band> @<bar>` and `TIER <band> ==<bar>`, with `tiers`,
  `surprise_level` and `rule` at the top of its JSON; `backtest_headline`
  reads the SHIPPED bucket. The card section is titled "Drought List"
  (`SECTION_TITLE`; it was "Drought rule — Cooper's list") and shows the bar
  reached ("3 (tier)", "4 (both)"), both bars, the rarity and the band's
  record beside the price. The dated lists and their forward record
  (`drought_forward`) keep their columns. **Still an UNSTAKED list: no
  units, no tiers-as-stakes, nothing in the model's selections, the
  selection fingerprint, the stakes, `STAKE_EXCLUDED_MARKETS`,
  `write_snapshot`, `forward_evidence.csv` or `build_forward_report`.
  Unchanged: the model, the edge bar, the market list, the staking rule and
  the registered 2027-04-25 forward test.** The site (`web/`) still renders
  the list from `drought_list.json`; its own sentence about the rule is the
  site's to update.
  **Review fixes (same evening), nothing staked or registered touched.** The
  row also carries `one_in`, N in "1 in N for him" computed once from the
  UNROUNDED (1 - p)^drought (`drought_rule.one_in`): `rarity`'s 4 dp had
  quantised the rarest rows, the ones the sort puts first (0.25^7 printed
  "1 in 10,000" where it is 1 in 16,384, and anything under 0.00005 printed
  "rarer than 1 in 10,000"); `rarity_text` and the page read it, and a row
  without it (written before the field) reads N off the rarity as before.
  The page (`web/Board.dc.html`) had omitted the "for him" line for exactly
  those rows (rarity 0.0 while the card printed "rarer than 1 in 10,000 for
  him"); it now prints the card's spellings, with a thousands separator,
  and skips a row that is not an object instead of throwing on it. The
  cell's "This cell 2024-26" label was hard-coded on a page three labs
  share; the builder now publishes `droughtWindow` ("2024-26", read from
  the backtest JSON's card-window seasons, null without the file) and the
  page prints that. `drought_for_game` no longer dies on an unhashable
  `rule` (a TypeError that took the whole site build down), and `_real` /
  `_whole` refuse an infinity (json.dumps writes `Infinity`, which the
  browser's JSON.parse refuses). `surprise_bar` returns None, not a
  ZeroDivisionError, for a p so small that 1 - p is 1.0; `drought_before`
  refuses a None/NaN stat (it had counted one as a hit) and counts a hit at
  one or more. The tests pin the sort's "then drought descending" tiebreak
  at equal 4-dp rarity, the committed headline's 311 / 1,355 / 2,135 (the
  flat rule's test pinned 69 / 971 / 1,804), and the page's rows rendered
  through its own component under node on the builder's output.
  2026-10-07 (later): renamed to Due List, Cooper's name for it, on every
  page and the card; identifiers keep `drought`.
- **2026-10-09: the Due List is tracked season long as if 0.25u were bet on
  every entry, every night.** Cooper: "I would like for the due list to be
  tracked season long on the website as if we bet .25u on each one every
  night." Nothing is bet, and none of it reaches the card's selections,
  stakes, the props tallies, `forward_evidence` or the registered test. What
  changed: every graded Due List row on results.json carries `units` (0.25u
  at its price; a push 0; a void, an ungraded row or one with no price at all
  None), and `record.dueList` / `dueList.season` carry `stake`, `units`,
  `staked` (and `returnPct`). The season record is read from the lab's own
  ledger (`data/processed/drought_forward.csv`, restored by Publish Site)
  when present, else summed from the frozen boards. Two additions in the lab
  (`drought_forward`, run by `run_drought_rule_forward.py` in Gameday
  Refresh's Due List step): `backfill_lists` rebuilds every regular-season
  night of this season before the first recorded list (2026-10-07) with
  `build_drought_list`, TODAY's either-bar rule, the logs of games before
  that night, and the prices the card froze that morning
  (`priced_snapshots/<day>.csv`, read only); `fill_prices` gives an entry
  recorded with no price the card's frozen price for that morning, in the
  list file and, if the night has settled, in the ledger. Both are named in
  `data/processed/drought_list/sources.json` and on the Results page. An
  entry no frozen price covers stays "not posted": graded for the hit rate,
  no units. `tests/test_due_list_is_never_staked.py` became
  `tests/test_due_list_is_tracked_at_a_quarter_unit.py`, by Cooper's request.
- **2026-10-10: the Due List's goals rule changed, on Cooper's word, after
  the tuning research.** Cooper: "leave assists and move goals to 25+ with a
  10-game drought, i still want the 40+ goals at 5-game drought too tho".
  Goals now qualify at 25+ goals last season (`THRESHOLDS`), listed at a
  drought of 10 (25-39) or 5 (40+) (`TIERS`), and no longer on the surprise
  bar (`SURPRISE_MARKETS` is points and assists). Points and assists are
  unchanged. The research (`scripts/run_due_list_tuning.py`, Due List Tuning
  workflow run 38069590532, two seasons of bought prices, best card-window
  over 0.5): no setting held up on the season it was not picked on; a drought
  does not make the over better value, and for assists makes it worse
  (-0.415 logit per 5 games [-0.616, -0.217] beyond the price); 25+ goals at
  10+ was the one setting both seasons picked, +7.9% over 207 (2024-25) and
  +12.4% over 147 (2025-26), intervals spanning zero, and the same search on
  random data finds one that good about a third of the time: **no
  demonstrated edge.** The committed backtest was regenerated on the new rule
  (Due List Tuning run 38072353385; card window, either bar, best price,
  flat stake, 95% interval bootstrapped over nights): points -1.6% over 311
  (-10.8% to +7.1%), goals +3.6% over 537 (-9.3% to +19.2%), assists -8.6%
  over 2,157 (-14.6% to -2.3%). No category's interval sits above zero: no
  demonstrated edge, and assists is a demonstrated deficit. Goals by band:
  25-39 @10 +10.8% over 325 (-10.3% to +31.4%), 40+ @5 -7.4% over 212
  (-24.8% to +11.2%). The regenerating run graded 678 more card-window
  selections than the committed run it replaced (2025-26 games it could
  match), which moves assists from 2,135 to 2,157 with its rule unchanged,
  and restored a thinner `late` window (74,966 selections against 111,546),
  which the headline does not read. Still an UNSTAKED list: the model, the edge bar, the
  market list, the staking rule and the registered 2027-04-25 test are
  unchanged, and recorded lists and their forward record keep their columns
  (nights already recorded are not rebuilt).

- **2026-10-31: the Due List's assists rule changed, on Cooper's word, and
  every row shows its shots and the card's own chance.** Cooper chose "Yes,
  60+ assists only" on a decision card. Assists now qualify at 60+ last
  season (`THRESHOLDS`), tier bar 3 (`TIERS`), and the surprise bar still
  applies. The list's first three weeks (Oct 8-29, graded from card-feed's
  card history against the forward ledger, best price): 179 entries, 36.3%
  hit against 37.3% implied, -3.2u at 1u each; assists were 121 of them at
  -3.7u. Regenerated backtest (Due List Tuning run 41203596438, card window,
  either bar): points -1.6% over 311 (-10.8% to +7.1%), goals +3.6% over 537
  (-9.3% to +19.2%), assists **+10.5% over 184 (-1.8% to +23.8%)**, where
  30+ assists read -8.6% over 2,157. No category's interval sits above zero:
  **no demonstrated edge**, and the 60+ band was picked after seeing it.
  Every row now also carries `drought_sog` / `usual_sog` (shots on goal a
  game during the drought against his rate in up to 82 games before it,
  `shots_during_drought`) and `model_probability` / `model_edge` (the card's
  own chance of the over and its gap to the best price), as card columns and
  as `droughtShots`, `usualShots`, `modelChance`, `modelEdge` on the site
  JSON. Both are information, never a filter. The backtest's new shots split
  separates nothing: goals with shots up +18.2% over 69 (+61% in 2024-25,
  -15% in 2025-26), shots down +3.1% over 302; on the live list the model
  agreeing made -2.7u over 49. Still an UNSTAKED list: the model, the edge
  bar, the market list, the staking rule, the snapshot, the forward ledger
  and the registered test are unchanged.
  **Round two, same day (Cooper: "yes do all that except 4").** `due_context.annotate`
  runs on the list after it is built:
  - **Not dressing:** a player whose club posted tonight's lines (16+
    skaters, the card's rule) without him is taken off and named in the
    list's notes.
  - **Line tags:** each row carries `line_tonight` / `pp_tonight` (not
    `line`, which is the prop's 0.5), the latest earlier capture's
    `line_before` / `pp_before`, `line_move` (up, down, same, mixed) and
    Daily Faceoff's `status`.
  - **The goalie he faces:** `opp_goalie` and `opp_goalie_status` (Daily
    Faceoff), and `opp_goalie_backup`, true when he is not the goalie with
    the most starts in his club's last 20 games. It also carries
    `opp_goalie_vs_expected`, his regressed GA over xGA minus 1 from the
    ratings file.

  These are card columns "Line tonight" and "Goalie faced" and site
  fields (`web/SCHEMA.md`). The recorded lists and the Due List ledger
  gain `model_probability` / `model_edge` (older files read blank). Every
  Monday the card carries "Due List scorecard": the last full Sunday to
  Saturday and the season, by category, hits, units at 0.25u, and model
  agreed vs disagreed (`drought_forward.build_scorecard`). It is saved
  every run as `due_list_scorecard.md`. None of it is measured against
  prices; apart from the not-dressing removal it filters nothing. Same
  unchanged list as above.
- **2026-11-04: big games on the Due List: 2+ goals, hat tricks, shutouts
  (Cooper: "work shutouts/2 goal games/hat tricks into the due list for the
  really elite goalscorers/goalies").** Three categories beside points,
  goals and assists (`drought_rule.BIG_GAMES`): `two_goals` (goals over 1.5)
  and `hat_trick` (over 2.5) for a skater with 40+ goals last season, at 20
  and 30 games dressed without one; `shutout` for a goalie with 5+ shutouts
  last season at 15 starts without one (a start is 2,400 seconds; a shutout
  is no goal against over 59 minutes or more). The two goal categories take
  the best staged goals over 1.5 / 2.5; a shutout is never priced (no book in
  the feed quotes one), so it is graded for hits only. A shutout row skips
  the lines check and is taken off when Daily Faceoff lists another goalie
  as his club's starter. Settled in `drought_forward` (2+ goals and hat
  tricks as goals over their line, `settle_shutout` void when he did not
  start) and on the site (`DUE_LIST_MARKETS`). **The measurement
  (`scripts/run_due_list_big_games.py`, Due List Tuning run 41759820070,
  2024-25 and 2025-26, card window, best price): a drought makes none of
  them likelier.** Cooper asked for "good parameters for each", so the floor
  and bar are the least bad cell of that sweep that both seasons agree on
  (picked after seeing it, so the figures flatter them): 2+ goals at 40+ /
  20: hit 7.7% against 10.7% implied, **-23.6% over 391 (95% -47.9% to
  +2.6%)**, -24.3% and -21.0% by season, no demonstrated edge; hat trick at
  40+ / 30: **-58.6% over 1,269 (-81.1% to -33.2%)**, a demonstrated loss
  at every floor and bar tried; shutouts at 5+ / 15: 6.7% of 210 starts
  against 11.4% the season before (shorter or longer bars and other floors
  are no better). First shipped at 40+/15, 40+/40 and 4+/15 (-27.8% over
  576, -66.3% over 1,056, 4.8% of 475). Then, on Cooper's "test as many
  seasons as you can", `--history 2009` read the NHL's free game logs for
  every possible qualifier, 2010-11 to 2025-26 (rates only; no prices before
  2024-25; Due List Tuning run 41765146539): at every floor and bar a
  drought leaves the event as likely or less likely than for the same
  players at any drought. Shipped settings against bar 0: 2+ goals 6.7% vs
  7.7% (1,776 games), hat tricks 1.1% vs 1.3% (5,436), shutouts 7.0% vs
  7.3% (1,850 starts); no other cell does better beyond noise, so the
  settings stand. Every row carries its record and the
  card prints the headline. Still an UNSTAKED list: the model, the edge bar,
  the market list, the staking rule, the snapshot, the forward ledger and the
  registered test are unchanged.

- **2026-11-10: the Due List is widened for more picks every day (Cooper:
  "i want more picks on the due list everyday").** Every bar moves one step:
  points 60+ (100+ @2, 85-99 @3, 70-84 @4, 60-69 @5), goals 20+ (40+ @4,
  25-39 @8, 20-24 @10), assists 40+ (60+ @3, 40-59 @4), the surprise bar
  unchanged; 2+ goals at 35+ and 15 games, shutouts at 4+ and 12 starts; hat
  tricks unchanged. Measured (Due List Tuning on #444, card window, either bar,
  best price, flat stake, 95% interval bootstrapped over nights): points
  -3.5% over 574 (was 311), goals -6.9% over 1,631 (was 537), assists -5.6%
  over 988 (was 184), about three times as many wagers. No category's
  interval sits above zero: **no demonstrated edge**, and two new bands are
  demonstrated losses on their own (goals 20-24 @10 -19.0% over 659, assists
  40-59 @4 -9.3% over 804); 2+ goals at 35+/15 is -36.8% over 1,285. Entering
  2026-11-10, 5 skaters league-wide were past the new 2+ goals bar and 3
  goalies past the new shutout bar, where none were past the old ones. Cooper picks from the list; each row still shows
  its band's record. Still an UNSTAKED list: the model, the edge bar, the
  market list, the staking rule, the snapshot, the forward ledger and the
  registered test are unchanged, and nights already recorded are not rebuilt.

- **2026-11-17: the Due List's assists and 2+ goals bars are re-measured, and
  2+ point games join it (Cooper: "Research and refine the parameters for 1+
  assist, 2+ goals, and hattricks. Also research and find parmaters to add 2+
  point games to the due list").** `scripts/run_due_list_big_games.py` now
  sweeps every floor and drought bar for 1+ assist (over 0.5), 2+ goals (over
  1.5), hat tricks (over 2.5) and 2+ points (over 1.5) on both bought seasons
  (card window, best price, flat stake, 95% interval bootstrapped over
  nights) and ranks each setting by its worse season (150+ wagers, 50+ in
  each season), bar 0 at the same floor as the control. Due List Tuning run
  44104405522:
  - **1+ assist: 55+ assists at 3 games** (was 40+, with 60+ at 3 and 40-59
    at 4): +9.2% over 301 (-2.0% to +19.9% as regenerated by run 44105894144; -1.2% in the sweep), +9.3% in 2024-25 and +9.0% in
    2025-26. 60+ at 3 read +10.5% over 184; 40+ at 4 -7.3% over 884.
  - **2+ goals: 40+ goals at 20 games** (was 35+ at 15, -36.7% over 1,284, a
    demonstrated loss): -23.4% over 390 (-47.7% to +3.0%).
  - **Hat tricks: unchanged at 40+ and 30**: -58.6% over 1,268 (-79.2% to
    -33.3%). Every setting tried is a demonstrated loss of about 60%.
  - **2+ points, new (`two_points`): 100+ points last season, 3 games
    without 2+ points**, priced at the best points over 1.5: -0.8% over 174
    (-19.7% to +17.9%). 90+ at 3 read -6.1% over 303, 60+ at 3 -10.6%; a
    longer drought makes a 2-point game less likely, not more.
  Shutouts are unchanged. Every interval spans zero or sits below it: **no
  demonstrated edge**, and every setting was picked after seeing it, so the
  figures flatter it. `BIG_GAMES` specs carry a `stat` (goals, points,
  shutouts) that prices, counts and settles each (`drought_forward`; the site
  counts goals plus assists for `two_points`); Board and Results read the new
  category through `smooth_pages` patches. Still an UNSTAKED list: the model,
  the edge bars, the market list, the staking rule, the snapshot, the forward
  ledger and the registered test are unchanged, and nights already recorded
  are not rebuilt.
  **Later the same day, Cooper: "make the hat trick and 2+ goals a longer
  game streak so that the profit may improve based on their due-ness".** 2+
  goals now lists a 40+ goal scorer at 25 games without one (was 20), hat
  tricks at 50 (was 30), read off the same run: 2+ goals -23.0% over 253
  (-55.4% to +12.8%; -31.3% in 2024-25, +10.1% in 2025-26), hit 7.9%
  against 10.6% implied; hat tricks -63.1% over 853 (-87.8% to -33.9%), hit
  0.8% against 2.6%. A longer drought did not make either likelier (2+ goals
  at 30 read -24.4% over 152; hat tricks at 40, 60 and 80 read -66.3%,
  -67.2% and -63.5%): no demonstrated edge, and hat tricks remain a
  demonstrated loss. Fewer rows a night as a result. Same unstaked list.

- **2026-11-09: Due List hat tricks are tracked at 0.1u (Cooper: "hat tricks
  should be tracked as .1u bets for the DUE LIST", then "back-check and apply
  the .1u all the previous hat trick wagers on the DUE list also").** Every
  other Due List entry stays at 0.25u; a hat trick risks 0.1u on a plus price
  and enough to win 0.1u on a minus one (`build_site_json.DUE_LIST_STAKES`,
  `due_stake`; the lab's `drought_forward.TRACKED_STAKES`, `tracked_stake`).
  Every tracked figure is restated from each entry's own price and result, so
  past hat tricks read at 0.1u too: tracker rows, the season and kept-night
  tallies, the ledger's season line and the Monday scorecard. Nothing is bet;
  the card, snapshot, ledger, model and staking rule are unchanged.
- **2026-11-10: plus-money props are tracked smaller on the site, by price
  (Cooper: "goal scorers/props +200 to +500 are going to be .15u wagers and
  go back and edit any previous wagers also. Anything +501 to +1500 is .1u
  and +1500 or greater is .05u", then ".25u for the others like usual").**
  Every tracked prop (Due List entries, prop best bets, prop leans) priced
  +200 to +500 is 0.15u, +501 to +1500 0.1u (+1500 itself is read as 0.1u),
  longer 0.05u; anything shorter stays 0.25u, to win 0.25u on minus odds.
  It replaces the Due List hat-trick 0.1u of 2026-11-09. Each row is restated
  from its own price and result, so every past wager reads at the new stake:
  tracker.json, the season and kept-night tallies, prop_leans.json, the lab's
  Due List season line and Monday scorecard (`build_site_json.prop_stake`,
  `prop_leans.stake`, `drought_forward.tracked_stake`; one set of brackets,
  pinned by `tests/test_plus_money_props_are_tracked_smaller.py`). Team picks
  stay 0.25u. Nothing is bet; the card, snapshot, ledger, model, edge bars
  and staking rule are unchanged.
- **2026-11-10: the Due List shows each row's tracked size, tags a band
  that lost in testing, and keeps a live record by group (Cooper chose "All
  three").** Each row on the card ("Tracked at") and the site (`stake`, a
  "Tracked at" fact) shows the notional size the season record counts it at
  (`drought_forward.tracked_stake` / `build_site_json.prop_stake`). A row
  whose band's committed backtest interval sits wholly below zero is flagged
  "lost in testing" (`drought_rule.lost_in_testing`, read from the row's own
  `cell_record`, never a hard-coded list; today goals 20-24 @10, -19.0% over
  659, and assists 40-59 @4, -9.3% over 804) and stays on the list. Due List
  tracker rows carry their `band` (kept nights take it from their frozen
  board, `with_due_bands`), tracker.json gains `byDueGroup`, and the Record
  page a "Due List by group" table. The board patches live in
  `web/smooth_pages.py` (Board is a pinned shared page). Still an UNSTAKED
  list: the model, the edge bars, the market list, the staking rule, the
  snapshot, the forward ledger and the registered test are unchanged.
- **2026-10-09: the card's player props are on the public site.** Cooper:
  "player props need to be posting to the website". The pages had rendered a
  `props` block since the 2026-10-07 drop, and `season_record` summed one,
  but nothing wrote it, so every board read "Props are not on this board".
  `web/build_site_json.py::build_props` now writes the card's prop best bets
  and leans for the board's league day, every figure the card's own (price,
  book, model probability, edge, tier, units), joined to a game through the
  provider names the team pick uses; passes are counted in the note, never
  listed; an excluded market is named as excluded. `grade_props` settles the
  frozen rows the next morning on the box-score logs by the forward ledger's
  rules (no row in a boxed game is void, a goalie under 2,400 seconds is
  void, no box score yet waits). Site only: the card, the snapshot, the
  forward ledger, the model, the edge bar, the market list and the staking
  rule are untouched. It publishes the card's best price and book per prop,
  as the board already did for team picks and the Due List; no capture
  store, line history or closing price reaches the site.
  `tests/test_the_site_publishes_the_cards_props.py`.
  Later the same day, Cooper: "Only show the best bets, not the leans for
  player props". `build_props` now lists prop best bets only; leans are
  counted with the passes in the note. Boards frozen before this carry lean
  rows and are graded as before.
- **2026-10-10: stat sides, on the card and the board.** Cooper: "I want to
  make sure were not only looking for edges but looking for sides that the
  stats say should win." The card's best bets are where the model's chance
  beats the price, so a game whose favourite is priced right never said who
  the stats favour. The card now carries a "Stat sides" section
  (`nhl_betting_lab.stat_sides`): every priced game tonight, the moneyline
  side with the larger model win chance (the same xG ratings the card prices
  on), its fair price, the best staged price and book, and how the chance
  compares with that price ("best bet on the card", "N pts long, under the
  bar", "N pts short"). The puck-drop guard applies; a game without an
  opinion on both sides is counted, never guessed. The site already showed
  each team's win % inside the expanded game; each game's row now reads
  "Stats: TOR 58%" too (`web/Board.dc.html`, from `winProb`), and the
  Results strip's "Straight up" record already grades that side. The
  section itself stakes nothing and adds nothing to the snapshot, the
  forward ledger or its report. No measurement here shows that backing the
  stats' side at the market's price makes money, and the section says so.
  **Then, the same day, NOT a defect fix: Cooper changed the staking rule
  before the decision date** ("I want the stats combined into the model",
  then "I still want to bet underdogs but only if the model actually says
  it has a good shot of winning ... via the stats"). A team best bet in
  `moneyline`, `puck_line` or `regulation_3_way` is staked only when it
  clears the edge bar AND the model's moneyline win chance for that team is
  at least `stat_sides.STAT_SIDE_MIN_WIN` (40%, the default picked that day;
  Cooper's to move). A favourite always clears it; an underdog only with a
  real chance. One that fails, or a side with no moneyline opinion, becomes
  a lean at zero units naming why (`stat_side_reason`), under its own
  heading. Totals, team totals, the regulation draw and props are untouched.
  As with the `points` exclusion, `write_snapshot` freezes the unfiltered
  priced frame before `build_card`, so the forward ledger and the registered
  test score the same opinions; only stakes move. Unmeasured against real
  prices: whether it helps is for the team-markets backtest.
  **Then props, the same day and on the same footing** (Cooper: "well i
  still want that to apply for props. i want you the model to [be]
  confident in them hitting relative to their odds bracket"). A prop best
  bet is staked only when the model's hit chance clears what the SHORTEST
  price in its odds bracket would need for a best bet: that price's
  break-even plus `BEST_BET_PROP_EDGE` (`gameday_card.PROP_ODDS_BRACKETS`,
  `prop_confidence_reason`). Brackets, the default picked that day, about
  eight points of break-even wide: -160..-136 needs 73.5%, -135..-111
  69.4%, -110..+110 64.4%, +111..+150 59.4%, +151..+200 51.8%, +201..+300
  45.2%, +301..+400 36.9%, +401..+600 31.9%. A price at the short end of its
  bracket is held to the bar it already cleared; a longer one inside it is
  held to more. One that fails is a zero-unit lean under "Stats check,
  props". On the 2026-10-10 card it would have kept 8 of the 20 prop best
  bets. Snapshot and ledger unchanged, as above. Not measured against real
  prices, and the record says a higher flat bar did not help (the threshold
  sweep is flat); whether a bracket-relative one does is a backtest away.
- **2026-10-11: The Lineup gets the lab's DraftKings projections.** Cooper:
  "Yes do all of that" (five improvements to how the model feeds his DFS app).
  `nhl_betting_lab.dfs_projections` turns the props model's expected counts
  into expected DraftKings points, p10/p90 and the four bonus chances.
  Goalies are projected as if they start (win chance from the
  xG team ratings). Gameday Refresh sends them with
  `scripts/publish_lineup_projections.py` (default branch only,
  `continue-on-error`, token `LINEUP_INGEST_TOKEN`) to the worker's
  `/projections`. Only derived means leave: no price, line, book, player id or
  capture time. `publish_lineup_lines.py` now also sends D pairs and goalies,
  in their own keys beside the lines. The **DFS Projection Test** workflow
  measures the projection walk-forward against DraftKings averages and the
  app's old formula (`data/outputs/dfs_projection_test.md`). First run (CI
  run 38183419740, 133,435 player-games, 2023-24 to 2026-27): MAE 4.790
  against 4.824 for DraftKings' average and 4.833 for the app's formula,
  paired against the average -0.033 [-0.059, -0.012]: measurably closer,
  by a small margin. The books' de-vigged means were measured WORSE than the
  model's on the 83,183 player-games carrying a card-window prop (MAE 4.785
  against 4.665, paired +0.120 [+0.111, +0.129], bias +0.818: a proportional
  de-vig keeps the over's shading), so the send leaves them out unless run
  with `--anchor-on-books`. p90 was beaten 9.8% and p10 undercut 5.2% of the
  time (10% each if right). Site/app only:
  the card, snapshot, forward ledger, model, edge bar, market list and staking
  rule are untouched.
- **2026-10-12, NOT a defect fix: blocked shots, hits and goalie saves can
  reach the card.** Cooper: "How do we get blocked shots, goalie saves, and
  hits on the card". All three were allowlisted and priced and never once
  reached a card. Books post them late: on every 9:40 AM ET card from
  2026-09-29 to 2026-10-12, blocks were priced for 0-3 games of the slate,
  hits for none until 1 of 3 on 2026-10-12, saves for 0-2 (the 18:29 UTC
  dispatch of 2026-10-06 had saves for 8 of 9 and blocks for 6 of 9), so
  `require_full_slate` excluded them every day. And `goalie_saves` was in
  `HARD_GATED_MARKETS` for want of a confirmed starter. Three changes, the
  first two gate changes Cooper made, recorded as his:
  1. **Game by game** (`gameday_card.GAME_BY_GAME_MARKETS`,
     `assess_markets(game_by_game=...)`): the three are eligible for the
     games a book has posted them in, and the card names the games they are
     missing under "Priced game by game". Every other market stays strict.
     Whether the posted games differ from the rest, the measurement
     `market_eligibility`'s docstring asks for, has not been made.
  2. **Saves on the books' goalie.** `HARD_GATED_MARKETS` is empty. Books
     post a saves line only for the goalie they expect to start, and void it
     if he does not play; the model prices him as the backtest did, on real
     starts. A late switch the books have not yet repriced is the risk left.
  3. **An afternoon update.** Gameday Refresh gains a third cron, `30 12 *
     1-4,10-12 *`, held to 20:30 UTC (4:30 PM EDT, 3:30 PM EST), which the
     precheck never stands down. It re-prices the slate at the 640 cap (up to
     646 credits a run, about 52,000 a season against 3.6M remaining) and
     posts the card again when the selections changed. The day's first
     snapshot still stands, so **the forward ledger and the 2027-04-25 test
     are unchanged**: they score the morning's frozen opinions, which already
     carried every one of these markets a book had posted. Only the card's
     selections and stakes move.
  Measured on bought prices, card window: `blocked_shots` +7.9% over 3,026,
  surviving correction; `hits` −1.3% over 5,178 and `goalie_saves` −5.5% over
  114, both spanning zero: no demonstrated edge on either. The model, the
  edge bars, the bracket rule, the market list and the staking rule are
  unchanged.
- **2026-10-14, a defect fix: a saves stake needs tonight's listed
  starter.** The card staked Jake Oettinger over 24.5 saves (-110, Fliff,
  0.25u) in DAL @ COL; Daily Faceoff had confirmed Casey DeSmith at 11:46
  UTC, two hours before the card, and Oettinger did not play. The
  2026-10-12 premise that "books post a saves line only for the goalie they
  expect to start" was false: a book still quoted Oettinger at 20:41 UTC, and
  the same card priced both Colorado goalies. Gameday Refresh now runs
  `scripts/fetch_starting_goalies.py` (free, soft, 2 minutes) before the
  card, writing `data/processed/starting_goalies.csv` (date, teams, goalie,
  strength label, the source's news time, `retrieved_at`; no price). A
  `goalie_saves` best bet is staked only when Daily Faceoff lists that goalie
  as his team's starter marked Confirmed, Likely or Expected
  (`data.starting_goalies.STAKEABLE_STRENGTHS`); otherwise it is a lean at
  zero units under "Saves, starter check" naming who is listed. No listing,
  "Unconfirmed", a file over 12 hours old, or a failed fetch withholds every
  saves stake. Like the stats checks, it changes stakes only: the snapshot is
  frozen before `build_card`, so the forward ledger and the 2027-04-25 test
  are unchanged. The model, the edge bar, the market list and the allowlist
  are unchanged. `tests/test_a_saves_stake_needs_the_listed_starter.py`
  replays the night.
- **2026-10-13: period, extra-prop and scorer markets are shadow models,
  not the card's.** Cooper asked for three groups ("Do 1, 2, and 3"): period
  markets (`h2h_p1..p3`, `h2h_3_way_p1..p3`, `spreads_p1..p3`,
  `totals_p1..p3`), `player_power_play_points`, `player_faceoffs_won` and
  `player_shots`, and `player_goal_scorer_first` / `_last`. Each is built in
  `nhl_betting_lab.new_markets` (`periods.py`, `player_extras.py`,
  `scorers.py`) from the NHL's free play-by-play, which carries what the
  boxscore lacks (goals by period, PP assists, faceoff counts, missed and
  blocked attempts, goal order), and measured walk-forward on outcomes only by
  `scripts/run_period_markets.py`, `run_player_extras.py` and
  `run_scorer_markets.py`, which the **Shadow Stats** workflow now runs (no
  credit). Outcomes can rule a model out and never in. Nothing on the card's
  path may import the package (`tests/test_the_shadow_model_cannot_reach_the_card.py`).
  Stated assumptions to check against a book's rules before any price
  backtest: a tied period grades `h2h_pN` as a push; `player_shots` is shot
  attempts (unblocked attempts are measured too); scorer markets count
  overtime, never the shootout, a player who did not dress is void. None of
  these markets is in the fetch list or has price history, so none can be
  priced, backtested or allowlisted yet; asking for them in the daily fetch,
  and buying history, spend credits and are Cooper's call. The model, the edge
  bar, the market list, the staking rule and the registered test are
  unchanged.
- **2026-10-13: those markets are priced, privately, and nothing reaches the
  card.** Cooper approved both the daily fetch and the historical buy ("do it
  all"). The 17 keys (`new_markets.prices.CORE_KEYS`: the 12 period markets,
  `player_power_play_points`, `player_faceoffs_won`, `player_shots`, first and
  last scorer) are a separate fetch, NOT added to `odds_api`'s lists or
  `markets.py`, so the card, the snapshot, the forward ledger and the
  allowlist never see them. `scripts/capture_new_market_prices.py` asks
  tonight's unstarted regular-season games (the preseason screen and the
  started-game drop before the cap) at 1 credit per market returned per
  region, gated at 17 x 2 = 34 an event; `scripts/buy_new_market_prices.py`
  buys a past window at 10 per market returned per region, gated at 340 an
  event, dry-run by default, with `--probe-events N` to measure the real
  charge on a spread sample and project the full buy. Both enforce the cap on
  measured spend projected one event ahead at the dearest charge seen (#234,
  `prices.gated_buy`), refuse a missing or zero cap, never re-buy a cached
  response, and fall back once to the core keys on a 422 (the alternate
  spellings, `--with-alternates`, have never been seen served for NHL).
  **Budget:** the daily capture runs from the **New Market Prices** workflow
  (cron 10:00 UTC, months 1-4 and 10-12, default branch only) with a cap of
  640, which covers a 16-game night (16 x 34 = 544); at 7.3 games a night
  that is at most about 46,000 credits a season, less whatever is not
  served. A full two-season buy (about 2,700 events at 9.5 hours) is at
  worst 918,000 credits; the probe measures the real figure before any buy,
  and the buy itself is a dispatch with Cooper's cap. **The prices live only
  on branch `new-markets` of the PRIVATE repository
  `cooperross399/nhl-closing-lines`** (`scripts/private_new_market_store.py`,
  gzip, one file per response, add-only; it refuses the public lab, wants
  `"private": true`, and pulls only outside the workspace), and on a runner
  only in `$RUNNER_TEMP/private-new-markets`; no step uploads them.
  `scripts/run_new_market_backtest.py` joins them to the shadow models'
  walk-forward opinions (one bet per wager at the best price, flat stake,
  bars 3.5% period / 6% player, game-clustered intervals corrected across
  every figure, `player_shots` settled as attempts and as unblocked attempts
  with the mean posted line printed beside both) and writes aggregates only
  to `data/outputs/new_market_backtest.md`. The first workflow push needs
  `seed_branch` ticked to create the branch. Moving any market onto the card
  still needs a backtest, an allowlisting receipt and Cooper's decision. The
  model, the edge bar, the market list, the staking rule and the registered
  test are unchanged.
  **Same day, the probe changed the plan.** New Market Prices run
  38470625496 (probe, cap 4,000) bought 11 past events for 2,940 credits,
  **267 an event measured**, projecting about 494,000 for the full buy; its
  quota check read **85,422 remaining of 100,000** before the probe and
  82,462 after, not the 3,635,739 of 5,000,000 the quota bullet above
  records (read 2026-09-02). Cooper then chose **"Daily only"** on a
  decision card: the nightly capture runs (about 27 credits an event
  measured live, roughly 200 a night) and **no historical buy is made**; the
  backtest runs once enough captured games accumulate. The 11 probe events
  are held on the private branch. Every credit figure in this file that
  says a spend "fits the quota" was written against the larger plan; check
  `scripts/check_provider_quota.py` in the latest run before any new spend.

- **2026-10-21, NOT a defect fix: goalie saves are priced on tonight's
  game (Cooper, 2026-10-20: "Re-evaluate and fine-tune the goalie saves
  portion of the model. Factor in the team that is favored to win and home
  ice advantage.").** The old mean was the goalie's career shots against
  per sixty, which follows him across clubs and moves about twice as much
  as saves do; it projected heavy favourites' goalies (65%+) at 23.46 saves
  where they made 22.46 (326 starts), big underdogs' (35% or less) at 25.93
  where they made 27.83 (309). `models/saves_context.py` recalibrates it on
  tonight's two teams' recent shot rates, home ice, the rink's counting
  bias and start minutes (`SHIPPED`, variant `G`); the favourite enters
  through the two teams' shot rates (it projects those two groups at 23.17
  and 26.94). With no shot counts in the games table the card falls back
  to the old mean (`SavesInputs.for_card`). Measured walk-forward by
  `scripts/run_saves_model_study.py` (Saves Model Study run 39536283289)
  under a rule fixed before the run: out of sample +0.0510 log-likelihood
  per start [+0.0417, +0.0604] over 4,024 starts (both seasons alone
  exclude zero), MAE 4.998 against 5.266; on the bought saves prices at the
  6% bar +52.0u over 668 against -47.3u over 1,703 (`late`), -4.2u over 44
  against -6.3u over 114 (`card`). Variants adding the market moneyline
  scored as well on outcomes but lost more than the old model on the
  `card`-window prices, so under the rule they did not ship. No edge is
  claimed: the `late` figure is uncorrected and chosen among seven.
  `docs/goalie_saves_context.md`. **This changes what the forward test
  scores for `goalie_saves`**, as the xG switch did for team markets: saves
  rows frozen before `SAVES_CONTEXT_FROM` (2026-10-21) are set aside
  (`superseded_saves_rows`), and the 2027-04-25 verdict on saves covers the
  new model only (192 saves rows were in the ledger). Every other market,
  the edge bars, the bracket and starter checks, the market list and the
  staking rule are unchanged. **The Lineup's goalie projections**
  (`publish_lineup_projections.py`, `dfs_projections.project_slate(...,
  saves_inputs=)`) read the same model from 2026-10-21, on the DFS
  Projection Test's walk-forward goalie comparison
  (`saves_context.walk_forward_means`, the "Goalies on the card's saves
  model" section of `dfs_projection_test.md`): on 6,187 starts (DFS
  Projection Test run 39549990121) DraftKings-points MAE 7.807 against
  7.871 on the old saves mean, paired -0.065 [-0.100, -0.024], and bias
  -1.012 against -1.239; DraftKings' own average 8.122.
- **2026-10-21, a defect fix recorded as `docs/when_this_ends.md` requires:
  a late market reaches the ledger.** Books post blocked shots, hits and
  goalie saves after the 9:40 AM ET freeze, the card picks them game by game
  (`GAME_BY_GAME_MARKETS`), and the 20:30 UTC re-price staked them while the
  morning snapshot stood untouched: on 2026-10-19 the card staked 13 saves
  bets and 5 blocks the forward ledger never saw. `write_snapshot(...,
  late_markets=GAME_BY_GAME_MARKETS)` now lets a later run add, to the
  standing snapshot, a late market's rows for every game the snapshot holds
  no row of that market for. That is the first opinion on that market in that
  game, so nothing is repriced: a (game, market) already frozen keeps every
  row, other markets keep the first-snapshot rule, a settled day takes
  nothing, and the puck-drop guard applies. The rows are appended, so the
  morning file is a byte prefix of the later one, and
  `restore_state._first_opinions` no longer puts an older carrier's copy back
  over a copy that only extends it. The model, the edge bar, the market list
  and the staking rule are unchanged; the ledger now holds late-market
  opinions it used to miss.

- **2026-10-21: the shadow team variants and per-team home ice were priced,
  and nothing switched.** Cooper said "Yes do all tht" to re-testing them and
  switching on a winner. `run_shadow_stats.py --price-backtest` now prices,
  on identical games and the bought team prices, the old goals ratings, the
  live xG ratings, both PostHockey variants and the live ratings with
  per-team home ice (`team_home_ice`, two years of goals shrunk at 150
  games). The switch rule was committed before any result was read
  (`docs/team_variants_decision_rule.md`): beat the live ratings in units in
  both windows, and lose no more than 5u in any `late` market. Shadow Stats
  run 39550297681, 3,798 games: none passed (context xG worse in both;
  shooter-adjusted xG +55.9u `late` but -22.9u `early`; per-team home ice
  +10.9u `late`, level `early`, and -10.4u on `late` totals). Every interval
  spans zero, live included: no demonstrated edge. The Props Form Test re-run
  repeated -32.9u against long-run. The card, the ledger and the model are
  unchanged.

- **2026-10-21, NOT a defect fix: Cooper switched the card's team markets
  onto PostHockey's shooter-adjusted xG and each team's own home ice, against
  the switch rule.** Hours after the entry above, Cooper: "I dont give a shit
  if you find that it makes more money. I am telling you that i want it to
  affect the model. I know it will", then "We will always be betting picks
  the day of" (the `late` window, where shooter-adjusted xG was +55.9u and
  per-team home ice +10.9u against live; neither passed the committed rule,
  and every interval spans zero: no demonstrated edge). The ratings file
  (`shadow_team_ratings.json`, built by `run_shadow_stats.py --tables-only`
  in Gameday Refresh and Publish Site) is now `xg_shooter_gsax`
  (`measurement.RATINGS_VARIANT_KEY`: recent shooter-adjusted xGF/xGA with
  GSAx(sh)) and carries `home_ice`, each team's log deviation from the
  league's home edge over the two years before the ratings date, shrunk at
  150 games (`measurement.team_home_ice`), which `TeamModel.home_ice` applies
  to every team market. Every run now builds context xG and shooter talent,
  which only the full measurement did. The combined pair was never priced as
  a pair before the switch; `--price-backtest` now prices it
  (`xg_shooter_home`). This changes what the forward test scores for team
  markets, as the 2026-10-05 switch did: rows frozen before
  `TEAM_RATINGS_FROM` (2026-10-22) are set aside (`superseded_team_rows`),
  and the 2027-04-25 verdict on team markets covers the new ratings only.
  Props, the edge bars, the stat-side and bracket checks, the market list
  and the staking rule are unchanged. A missing or stale file still prices
  on goals and says so.
- **2026-10-21, NOT a defect fix: each club's last five games are factored
  into team markets and props (Cooper: "I want to make sure the model is
  learning from itself each night too ... how every team is playing in their
  last five games", then "i dont want to completely rely on the last 5 games
  i just want it to be factored in").** Every model already re-fits on every
  game each run; what was missing was short-term team form. **Team markets:**
  `measurement.team_form` takes each club's venue-adjusted shooter-adjusted
  xGF and xGA over its last `TEAM_FORM_GAMES` (5) against its own
  recent-weighted level, shrunk at `TEAM_FORM_SHRINKAGE_GAMES` (15, so five
  games keep a quarter of the move) and clamped to 0.9-1.1; `xg_team_ratings`
  multiplies it into attack and defence and publishes it as `form`, so the
  card, the site and The Lineup read it with no reader change. **Props:**
  `PlayerPropsModel.team_form` (`team_form_factors`) multiplies a skater's
  expected count by his own club's last-five production and tonight's
  opponent's last-five concession of that stat, each against the club's
  record in the logs, same shrinkage, clamped to 0.85-1.18; the card passes
  the roster's club. Goalie saves are untouched (the saves context model
  already reads both clubs' recent shot rates). Constants are this lab's
  choice, made before any price was read. Measured for information on the
  bought prices (`run_shadow_stats.py --price-backtest`, variant
  `xg_shooter_home_form` against the same re-rated nightly without form;
  `run_props_form_experiment.py --team-form`); the walk-forward prices form
  night by night (`generate_prop_samples(team_form=True)`, default off, so
  every committed measurement is unchanged). Live from the 2026-10-22 card,
  the same day the team-market test restarts (`TEAM_RATINGS_FROM`). **Prop
  ledger rows frozen before 2026-10-22 were priced without form and are NOT
  set aside**, unlike saves and team markets: setting them aside would
  discard every prop opinion so far, and whether to is Cooper's call. The
  edge bars, the bracket and starter checks, the market list and the staking
  rule are unchanged.
- **2026-10-21, NOT a defect fix: rest and travel, the opponent's matchup by
  position, and tonight's posted lines are on the card (Cooper: "Okay do all
  of that and add it n", after a list of factors that included these).** All
  three are live from the 2026-10-22 card; constants are this lab's choice.
  **Rest and travel** (`rest.schedule_state`): a club with 3-10 days off is
  rested, one that crossed two or more time zones since its last rink
  travelled (`RINK_UTC_OFFSET`); `TeamModel` fits a for/against factor for
  each from its training games, shrunk as back-to-backs are, and applies it
  total-preserving, so it moves who scores and never the expected total;
  each factor is clamped to 0.9-1.1, and it applies whatever the
  back-to-back verdict says. The public board prices it the same way.
  **Matchup by position** (`PlayerPropsModel.opponent_group_factors`): a
  prop reads what tonight's opponent allows forwards or defencemen in that
  stat, falling back to the all-skater table, shrunk the same way. **Posted
  lines** (`lineups.tonight_lineups`): Gameday Refresh captures Daily
  Faceoff's lines before the card ("Capture tonight's posted lines",
  soft). For a club with at least 16 skaters posted, a skater not on its
  lines gets no opinion and is named on the card's log; everyone else's
  expected ice time comes from his line and power-play unit through
  `models.role_minutes`, blended with his own last ten, so a promoted player
  takes the higher line's minutes; and half the share of the club's last-20
  points held by recent regulars missing tonight comes off its attack,
  floored at 0.85. A club with no posted lines prices as before. The
  walk-forwards price rest/travel and position only when asked
  (`schedule=True`, `position_matchup=True`), so every committed measurement
  is unchanged; Shadow Stats prices `xg_shooter_home_form_schedule` and
  Props Form Test `--test position_matchup`, for information. The lines
  have no history before 2026-09-29 and are measured forward. The snapshot
  freezes whatever the card priced, so these change what the forward test
  scores from 2026-10-22, as last-five form does; prop rows before then are
  not set aside (Cooper's call). The edge bars, the bracket and starter
  checks, the market list and the staking rule are unchanged.
  **Line movement since the first card** (`price_movement`, same request):
  a later run that day (the 20:30 UTC re-price, a backup) reads the day's
  first priced snapshot as the open and moves each opinion half the median
  change in implied probability over books quoting it both times, at most
  five points. The first card of a day sees none, and the private movement
  chain is not read (no new token holder). Late-market rows the re-price
  adds to the snapshot carry the moved probability.
  **Referee crews** (`referees`, same request): Gameday Refresh's "Record
  tonight's referee crews" (`scripts/fetch_referees.py`, free, soft) reads
  tonight's crews from the NHL right-rail and adds past regular-season games'
  crews to `data/processed/referee_games.csv`, 300 a run newest first, so
  the history fills over the first few days. (Its first version read each
  name from the wrong key, so the first run, 2026-10-21, found no crews and
  every factor was 1.0; #348 reads `fullName.default`, as the NHL serves it.) A referee's factor is his
  games' total goals over the league's, shrunk at 120 games; a crew is the
  mean of its known referees, clamped to 0.95-1.05, and scales both clubs'
  expected goals (the total moves, the split does not) and every skater's
  goals, assists and points in that game. Penalties are read through goals
  because goals are what the bets settle on. A game with no crew posted
  when the card runs moves nothing; the public board does not read crews.
  **The pre-game update** (same request): a fourth Gameday Refresh cron,
  `30 14 * 1-4,10-12 *`, held to 22:30 UTC (6:30 PM EDT, 5:30 PM EST),
  which the precheck never stands down. It re-captures the posted lines,
  crews and starting goalies, re-prices the slate (moved with the books
  since the morning card) and posts the card again when its selections
  changed; games under way are pulled by the puck-drop guard, and the
  day's first snapshot still stands. About 290 credits on an average night
  (up to 646 at the 640 cap), about 9,000 a month; the run of 2026-10-21
  read 61,239 credits remaining.
- **2026-10-25, NOT a defect fix: the hits model is dialled in (Cooper:
  "enhance and improve the hits portion of our model. DIal it in more",
  then "i think overs could be in play a lot more often").** Four parts,
  `player_props.HITS_OPTIONS`, all on the card from the first card after
  this merges; the walk-forward prices any subset (`hits_options`, default
  none, so every committed measurement stands). **Rink:** hits are counted
  by the home club's scorer, so each club's rink factor is total hits in its
  last 82 home games over its last 82 road games (its own style cancels),
  shrunk at 20 home games, rescaled to average 1.0, clamped 0.6-1.6
  (`fit_hits_rink_factors`); every logged hit is divided by its rink's
  factor before any hits rate, baseline, opponent or form table is fitted,
  and tonight's rink's factor is multiplied back in. **Shrinkage:** a
  skater's hit rate is shrunk toward his position by an empirical-Bayes
  amount (noise over the real spread of hit rates, bounded 3,000-70,000
  seconds) instead of the 70,000 every stat shares, which pulled heavy
  hitters toward an average forward (the out-of-sample slope recorded
  above for hits was 1.80). **Recency:** a game's weight in the hit rate
  halves every 60 of the player's games. **Spread:** the negative-binomial
  dispersion for hits is measured inside each player's own games (method
  of moments around his own mean, times the rink); measured on the whole
  column it counted grinder-versus-winger as game-to-game noise, piled
  probability on 0 and 1 hits and under-priced every over. Measured
  walk-forward by `scripts/run_hits_model_study.py` (Hits Model Study
  run 40151716329, 129,419 player-games, 2023-24 to 2026-27); information
  only. Log-likelihood per player-game against the old model: +0.0607
  [+0.0584, +0.0630] for all four; rink alone +0.0005; rink with the
  own-games spread alone -0.0129 (that spread needs the lighter
  shrinkage beside it). Skaters the old model put at 2+ hits (7,382):
  predicted 2.385 old and 2.981 new, actual 2.840. On the bought hits
  prices (`card` window, 6% bar, one bet per wager): old -65.8u over
  5,249 (-1.25%), 13 of them overs; all four +125.7u over 2,621, +4.80%
  [+1.17%, +8.43%], overs -0.11% over 1,151 and unders +8.64% over
  1,470. Uncorrected, four variants tried on one dataset, and the parts
  were chosen on reasoning before this run but checked against it: not
  a demonstrated edge. The edge bars, the bracket check, the market list and
  the staking rule are unchanged; the snapshot freezes what the card
  priced, so hits opinions frozen from the next card are the new model's,
  and earlier ones are not set aside (Cooper's call).
- **2026-10-25, NOT a defect fix: PostHockey's pre-game win probability is
  blended into the team markets (Cooper asked for what PostHockey does that
  the model lacks to be wired into the card).** PostHockey rates a game on
  the players dressed (Estimated Net Rating), the listed goalies' season
  forecasts, home ice and back-to-backs, and publishes P(home wins) free at
  `posthockey.com/api/v1/live`. `scripts/fetch_posthockey_pregame.py`
  ("Record PostHockey's pre-game win probability", soft, free, before the
  card and at the pre-game update) writes it to
  `data/processed/posthockey_tonight/<day>.csv`; `posthockey.tonight_targets`
  reads the latest pre-game read per game (never a live number), and
  `TeamModel` moves goals between the sides, total held, until its moneyline
  is `posthockey.BLEND_WEIGHT` (0.5) of the way to it. Puck line and team
  totals follow; game totals do not move. `TeamModel.pregame_weight`
  defaults to 0, so every walk-forward and measurement is unchanged; the
  public board does not read it. Constants are this lab's choice, not
  measured against prices. The full read of the site and what still differs
  is `docs/posthockey_gap_list.md`.
- **2026-10-25, NOT a defect fix: tonight's listed starter prices the team
  markets (Cooper chose PostHockey's "goalie tonight" as model step 1).** The
  ratings file now also carries `team_goalie` (the GSAx(sh) factor inside
  each team's defence), `goalies` (each goalie's own GA over shooter-adjusted
  xGA, `measurement.goalie_factors` on `xga_adj`, regressed toward
  `unseen_goalie`) and `unseen_goalie` (`measurement.UNSEEN_GOALIE_FACTOR`,
  1.02: PostHockey starts an unseen goalie at -1.40 goals saved per 1,000
  shots). The card (`_listed_starters`, `team_ratings.apply_starters`) reads
  Daily Faceoff's listing for the day, matches each goalie to his NHL id
  through the logs, divides the team's goaltending out of its defence and
  multiplies the starter's in, clamped to 0.85-1.15; a listed goalie with no
  record gets the unseen factor, a club with no listing or a file without
  the goalie tables moves nothing. Attack, defence and form are unchanged
  (checked on the 2026-10-25 state: identical teams, 134 goalies).
  Not measured against prices; constants are this lab's choice.
- **2026-10-25, NOT a defect fix: the team ratings are score-adjusted
  (PostHockey's score & venue adjustment, Cooper's model step 2).** Every
  even-strength attempt is weighted (`metrics.score_weights`) so that in
  each season and score state (5v5: three or more down to three or more up;
  4v4/3v3: trailing, tied, leading) the home side's share of shooter-adjusted
  xG equals the season's home share at that strength, each state's total
  preserved; power play, penalty kill and extra attacker keep weight 1, as
  does a state under 20 xG. The textbook shares (McCurdy 2014), not
  PostHockey's talent-controlled ones; venue stays in, because the ratings
  divide it out themselves. The table gains `xgf_sva`/`xga_sva`, and
  `xg_team_ratings` builds on variant `xg_shooter_sva` whenever the table
  carries them (`score_adjusted: true` in the file; the file's `variant`
  stays `xg_shooter_gsax`, its family); goaltending still compares goals
  with unweighted xGA. Checked on the 2026-10-25 state (4,095 games): total
  xG unchanged to 1e-15, net rating moved -0.069 (OTT) to +0.025 (NYR, SJS),
  leading teams up. `xg_shooter_sva` joins the price backtest for
  information. Not measured against prices before going live.
- **2026-10-25, NOT a defect fix: tonight's dressed lineup sets each
  club's attack on player ratings (PostHockey's model step 3).** Every
  skater carries an offensive rating (`lineups.skater_ratings`): his
  offensive game score per game (0.75 goals, 0.625 assists, the mean of
  Luszczyszyn's 0.7 and 0.55 since the logs do not split them, 0.075 shots),
  over his last three seasons weighted 1/0.5/0.3 by games, with 10 games
  (forwards) or 20 (defencemen) of his position's newcomer average mixed in
  (PostHockey's Estimated Net Rating offence weights; no aging, and no
  defensive half, which needs on-ice shift data). A posted club's attack
  moves by half the gap between tonight's sheet and its usual eighteen
  (most games in its last 20), per skater, clamped 0.85-1.10; a skater with
  no record reads as a newcomer. It replaces the old points-share hole,
  which could only take attack off: a star back from injury now puts it
  on. On the 2026-10-25 logs: McDavid 111.4 per 84, newcomer forward 28.8;
  EDM without him x0.969, with him x1.027. Not measured against prices.
- **2026-10-25, NOT a defect fix: skater ratings and tonight's starting
  goalie are aged (PostHockey's model step 4).** Birth dates come from the
  rosters the card already caches (`nhl_api.current_birth_dates`).
  **Skaters:** `lineups.aging_curves` fits, per forwards and defencemen, a
  season's change in offensive game score per game as linear in age, by
  weighted least squares on consecutive seasons of the same skater (20+
  games each, harmonic-mean weights, at least 150 pairs, ages 19-38);
  `skater_ratings` moves each past season along it to his age this season
  before averaging. On the 2026-10-25 logs both curves peak at 27 (survivors
  only, as PostHockey says of its own). **Goalies:** `team_ratings.apply_starters`
  multiplies a starter's factor by exp(-term x share), term read off
  PostHockey's published goalie age curve (`GOALIE_AGE_CURVE`, logits, peak
  +0.031 at 24, -0.094 at 40) and share his own record's weight
  (`goalie_games` / (+ `goalie_shrinkage_games`) in the ratings file). Not
  built, and why: a scoring-environment term `E` would move every team's
  xG together and the ratings divide by the league mean, so it changes no
  price; an era split is moot because the lab's play-by-play starts in
  2023-24, all in PostHockey's chip era. Not measured against prices.

- **2026-10-26, NOT a defect fix: the defensive half of each skater's
  rating moves the club's defence for tonight's lineup (PostHockey's Net
  Rating has one; Cooper: "Make it perfect like Post Hockey").** Gameday
  Refresh caches the NHL shift charts (`scripts/fetch_shift_charts.py`,
  free, newest first, 800 a run, its own Actions cache), and
  `run_shadow_stats.py --tables-only` rates every skater from them
  (`shadow.defence`): his on-ice 5v5 shooter-adjusted xG against per second
  minus his team's with him off the ice, last three seasons weighted
  1/0.5/0.3, shrunk toward zero by 60,000 seconds of 5v5 ice time, times his
  own 5v5 ice time a game, sign flipped and clamped to +/-0.20 goals a game,
  published as `skater_defence` in the ratings file. `lineups._lineup_defence`
  moves a posted club's defence by half the goals tonight's sheet prevents
  beyond its usual eighteen's, over 3.0 goals a game, clamped 0.90-1.10. A
  skater with no rating counts as zero; no shift charts cached moves nothing.
  No age curve (no defensive history long enough to fit one). Not measured
  against prices; constants are this lab's choice.

- **2026-10-26: game pages, a track record and a methods page on the site
  (Cooper: "Make it perfect like Post Hockey").** Site only, plus one
  descriptive field on the card: `gameday_card.json` carries `team_factors`,
  each priced game's home win chance repriced layer by layer in the card's
  own order (`factor_breakdown.slate_breakdowns`: strength with form divided
  out, home ice, form, rest, lineup, goalies, referees, PostHockey), ending
  at the card's moneyline before line movement. It reads the model and
  changes no price, selection, stake, snapshot or ledger row. The site
  publishes it as `games[].factors` with each side's ratings, and writes
  `record.json` (calibration of published win chances against finals, Brier
  against the frozen no-vig market, and line movement after moneyline picks
  from the board's own line series; accuracy only, never a return) and
  `ratings.json` (team table, top and bottom defenders). New NHL-only pages
  `Game.dc.html`, `Record.dc.html`, `Methods.dc.html` (`web/SCHEMA.md`;
  the design drop of 2026-10-26 replaced the first drafts).

- **2026-10-26: one results page (Cooper: "transform the archive results
  pages into one big page of all our results and tracking for each
  team/player/player prop/market").** Site only. Each settled night now keeps
  its graded best bets (team picks at the card's stake, prop best bets at the
  card's stake, priced Due List entries at 0.25u notional) as `bets`
  (`build_site_json.tracker_rows`); a night kept without them is settled again
  once. `tracker.json` sums them by group, market, prop type, team, player,
  price band and month, and `Tracker.dc.html` ("All results", the design
  drop that replaced the first draft `Tracker.html`) shows them with filters,
  search and every bet; it replaces the Archive tab on the NHL pages (the
  archive is linked from it). Team picks frozen before the board recorded
  their stake count at 1u and are marked. These are the published picks the
  Results page already grades. No card, snapshot, ledger row or stake changed.

- **2026-10-26, Cooper's call: units and return are published.** The third
  page drop states it: units, win–loss records and return for every graded
  best bet are on All results, superseding the 2026-10-05 call that kept any
  return off the site until 2027-04-25 (`docs/when_this_ends.md` records it;
  the registered statistic, date and rule are unchanged).
  `tests/test_site_publishes_no_forward_return.py` was retired; what it also
  held (the schedule fetch's user agent, the empty-state wording, the
  favicon, the nav) moved to `tests/test_site_pages_hold_their_line.py`, with
  a test that the Due List is tracked and never called a bet.
  `test_record_json_has_no_return.py` is `test_record_json_carries_no_units.py`:
  the calibration page still carries no units. `record.json` gains
  `markets.total` (games by the over's published chance, against the over
  coming in), `markets.puckLine` (by the favourite's cover chance), 5-point
  bands merged to at least 10 games with Wilson intervals, and `dueList`
  (priced entries since 2026-10-09, hit rate, the price of their mean decimal
  odds and its flat-stake break-even); the drop's sealed-hash block was
  dropped with the seal. `tests/test_tracker_json_shape.py` and
  `tests/test_tracker_rows_trace_to_archive.py` pin tracker.json.

- **2026-10-26: the shared pages are pinned by tag.** Board, Results,
  Archive, Graphic, `lib/live.js`, `lib/format.js`, `lib/sports.js` and the
  team logos are one set of files in the NHL, EPL and CBB labs (and the hub,
  for the two libraries); `lib/sports.js` had already drifted three ways.
  `web/shared.lock.json` pins a tag of `cooperross399/betting-lab-shared` with
  every file's SHA-256, Publish Site copies that tag in
  (`web/sync_shared.py --from`, failing on any byte that differs, and
  publishing the committed copies with a warning when the clone fails), and
  `tests/test_shared_pages_identical.py` holds the committed copies to the
  lock. NHL stays the editing home for page drops; a drop lands in the shared
  repository, is tagged, and each lab bumps its lock by pull request.
  Logos are 128 px now (`web/fetch_logos.py` shrinks each download; about
  2.2 MB to 0.5 MB here). Pages caches every file for ten minutes and cannot
  be raised, so `web/hash_assets.py` names `support.js` and `lib/*.js` by
  content at publish and points the pages at those names.

- **2026-10-28, NOT a defect fix: the card learns from its own results
  (Cooper: "I just want it to learn from the most information possible.
  Whatever helps it make winning plays more often").** Until now every model
  refit each run on the games, and nothing fed back whether its opinions won
  against the price. `nhl_betting_lab.self_learning` fits, per market, on
  the forward ledger's settled opinions (one per wager at the best price,
  each game counting once; team markets from `TEAM_RATINGS_FROM`, saves from
  `SAVES_CONTEXT_FROM`) `logit P(win) = logit(price) + a + w * (logit(model)
  - logit(price))`, with a ridge prior of 10 toward `(0, 1)` (the card as it
  was), `w` held to 0-1.5 and `a` to +/-0.25. `run_gameday_card.py` applies
  it to the probabilities AFTER `write_snapshot`, so the ledger, what it
  learns from next time, and the 2027-04-25 test are unchanged; only edges,
  selections and stakes move. It writes `data/outputs/self_learning.md` and
  `.json`. Fitted through 2026-10-27: shots on goal w=0.81, points 0.84,
  assists 0.86, hits 0.72, total goals 0.93, the rest 0.94-1.03. Before the
  switch, Cooper's season records from the ledger at the morning best price:
  total-goals leans 87-147-15, -15.6u over 249 (234 overs); team leans
  -26.6u over 987; prop leans +131.2u over 2,927; stats-check props held
  back -3.9u over 239. Walk-forward
  (`scripts/run_self_learning_check.py`, 22 days after a week's warm-up,
  best-bet bars): card as it was +1.2u over 379, learned +17.0u over 237;
  the prior of 10 was picked on that same run (5: +10.9u over 173; 20:
  +7.1u over 303; 40: +3.9u over 338; 150: +5.3u over 369). Three weeks:
  no demonstrated edge. The model, the edge bars, the market list and the
  staking rule are unchanged.

- **2026-11-01: the site refreshes at 7:00 AM New York, and a failed live-score
  poll is quiet.** Cooper asked for both. Publish Site gains two crons (10:55
  and 11:55 UTC) and a `when` job that keeps only the one at 7 AM in New York
  that day; a 7 AM board is built on yesterday's card, so it is shown and not
  frozen. And "Live scores unavailable — retrying in 2 min" no longer shows:
  the Board shows the last update time while it retries, and a prop's live
  tracker hides until its box score loads. That page is shared, so the change
  is on `betting-lab-shared` main, pinned here as `v12.1`, a BRANCH, because
  this session could not push tags; the lock's hashes still hold it byte for
  byte. EPL and CBB stay on `v12` until the next drop fans out. A Claude Design
  drop built on an older Board would bring the message back: the next drop's
  Board should keep this behaviour.
  **2026-11-02: the crons written at 10:55 and 11:55 UTC had not started by
  12:34 UTC**, the lateness Gameday Refresh and Line Movement already work
  around. The morning crons now fire eight hours early (02:55 and 03:55 UTC),
  the `when` gate reads New York's offset at the slot, and `wait`/`wait-more`
  hold the publishing run there (`scripts/wait_for_round.py`). Publish Site's
  `publish-site` concurrency group moved from the workflow onto the publish
  job, so a Gameday Refresh completion cannot cancel the wait.
  **2026-11-03: the stood-down run blocked every publish after it.** The
  02:55 UTC run stands down at `when` and GitHub records it as a success
  that uploaded nothing, so the site-history restore (`--success-only
  --require-newest`) took it as the newest publish and the 7 AM run failed
  ("the run holds no such artifact", run 41618590042). The restore now
  passes `--require-job "Publish Site"`: `restore_state.job_ran` asks
  GitHub for the run's jobs and passes over a run whose publish job was
  skipped; a jobs listing that cannot be asked is a refusal under
  `--require-newest`, never a reason to read an older run.
  **2026-11-04: a branch shadowed the pinned tag.** `betting-lab-shared` holds
  both a tag `v13` (the lock's bytes) and an older branch `v13`, pushed when
  a session could not push tags, and `git clone --branch v13` takes the
  branch, so every publish from #421 on failed "Board.dc.html: v13 differs
  from the lock". Publish Site now fetches `refs/tags/<tag>` first and a
  branch of that name only when no tag exists (`v12.1` was a branch);
  Design Drop's fan-out fetches the tag only.
  **2026-11-11: the 7 AM board carries today's odds.** Cooper: "the
  website needs to have live odds and be fully running by 7am daily". The
  7 AM build restored last night's re-price, whose staged prices are for
  yesterday's games, so today's games showed no odds until the 9:40 card.
  Every Publish Site run not started by Gameday Refresh now asks the bulk
  team markets for today (`run_provider_shadow.py --live`, no `--props`,
  about 6 credits; at most three such runs a day) into the runner's
  `data/staging`, before the board is built. Soft: a failure builds the
  board as before. The card, snapshot and ledger never read that runner.
  Cooper's request is the approval for this scheduled spend.
  **2026-11-12: an eleven-hour primary for each 7 AM slot.** The 03:55
  UTC cron started at 11:58, eight hours and three minutes late, and the
  site published at 7:05. Publish Site now also fires at 23:55 and 00:55
  UTC (`wait_for_round.CRON_LEADS`, eleven hours ahead), as Gameday
  Refresh's slots do; the eight-hour crons stay as backups, and when both
  arrive the publish job's group lets one finish.

- **2026-11-02: one tab bar on every page, and smoother tab switches.**
  Cooper: the Season tab dropped Tracker and Record and showed an Archive tab
  "which shouldnt even be a thing", and pages "visibly glitch whenever i click
  a different tab". `Season.dc.html` had its own hard-coded tabs; it now draws
  the same list as Tracker, Record and Game. Publish Site runs
  `web/smooth_pages.py` on the published pages (not the committed, pinned
  shared ones): the site's dark on `html`/`body` before anything draws (the
  blank page between tabs was the browser's white), a cross-document view
  transition, and preloads of the React files `support.js` loads. Site only.
  `tests/test_pages_move_smoothly.py`.
  **Later the same day, Props and Results still glitched** (Cooper: "When i
  click the props and results tab it still glitches"). Measured in a browser
  at 390 px: the header's Site links jumped a row when the page's data
  arrived, Board and Results drew their tabs without Props, Season, Record
  or Tracker and with an Archive tab until then, and Board opened on
  `#props` drew Tonight first. `smooth_pages.py` now also starts Board and
  Results with this site's tabs and the address's tab (exact-string
  patches to the published copies, which fail the publish if a page no
  longer holds them), keeps the Site links on their own row on a narrow
  screen, keeps a line for the date above each headline, and sizes every
  tab bar's tabs the same way. Season gained the Methods, EPL and CBB
  links, and Record, Methods and Game the 56 px tab width the others use.
  Shared pages stay pinned; a design drop that changes these strings
  turns the publish red until `PATCHES` is updated.

- **2026-11-03: the card's prop leans are tracked on the site at 0.25u
  each (Cooper: "0.25u per bet. to win .25u for -odds": a minus price risks
  what wins 0.25u).**
  Cooper: "track the prop leans record/profit on the website". Site only:
  `web/prop_leans.py` reads every card from card-feed's history of
  `latest_card_comment.md` (each league day's first card that lists a prop
  lean), settles each lean on that day's `forward_evidence/<day>.csv`, and
  writes `prop_leans.json`; Publish Site fetches card-feed first ("Read
  card-feed for the prop leans record", soft). All results
  (`Tracker.dc.html`) shows them as their own "Prop leans" group, card and
  filter, never in the bets' headline or "Everything". Through 2026-11-02:
  2,476 listed, 1,079-1,331, 31 void, 35 unmatched (all 2026-10-06), -4.03u
  on 675.45u risked over 2,410 graded (-0.6%). Nothing is bet; the card, snapshot, ledger, model, edge
  bars and staking rule are unchanged.
  2026-11-08 (Cooper: "The website isnt showing the prop lean
  record/profit"): the Props tab's "Prop leans" card and the Results
  strip read the same graded record (`build_site_json.lean_season_line`
  into `record.propLeans` and `props.seasonLeans`) with its units at 0.25u.
  They had read the nightly boards, which list prop best bets only since
  2026-10-09, and printed no profit. `smooth_pages.py` patches both pages.

- **2026-11-03: Record and Tracker are one page, pages no longer jump, and
  the four season records carry a 0.25u profit.** Cooper: "results/season/
  record/tracker pages all glitch when you click on them still", "combine
  record/tracker into one page for all of the sports on the website ... Just
  make it simple", "I want a tracked profit/loss for best bets/totals/leans/
  straight up underneath the record", ".25u per bet. to win .25u for -odds".
  Site only. **The glitch:** every page draws twice, from its template and
  again when its data arrives, and the second draw moved everything (one
  layout shift of 0.44 on the live Results page, 0.43 on Tracker); #405 and
  #408 had steadied the header and tab bar only. `web/smooth_pages.py` now
  adds a gate that keeps the page undrawn until its same-site data has
  arrived and nothing has changed for 120 ms (1.6 s at most), so the browser
  keeps the page you left on screen until the new one is ready; the
  cross-document view transition was taken out, because it shows the new
  page's first (empty) frame. Speculation rules let Chrome draw a tab while
  the pointer rests on it. Measured locally after: zero layout shifts on
  every page. **One page:** `Record.dc.html` ("Our record") is the old
  Tracker in plain words plus "Do our win chances come true?" read from
  record.json's buckets; the old calibration, Brier and line-movement view
  is gone, and `Tracker.dc.html` forwards to it. Tabs end at Record on every
  page; the published shared pages and lib/sports.js draw no Tracker or
  Archive tab (`NO_TRACKER_TAB`, publish-time patches, the committed shared
  copies stay pinned). EPL and CBB get the same page and smoothing in their
  own repositories. **Profit:** `settle` writes `summary.money` per record
  (`record_units`, `RECORD_STAKE` = 0.25; straight up at the frozen board's
  moneyline for the projected winner, totals at the projected side's price,
  best bets and leans at the pick's price), `season_record` sums it into
  `season.money`, re-settling once any kept night without it, and the board
  strip and the Results season cell print it ("+1.25u at 0.25u a bet").
  Nothing is bet; the card, snapshot, ledger, model, edge bars and staking
  rule are unchanged.
- **2026-11-04: PrizePicks hits lines are an unstaked list on the card
  (Cooper chose "Add as lines only").** No sportsbook the lab reaches has
  quoted hits since the 2026-10-27 card; the Hits Source Probe (run
  41734366995) found only PrizePicks, region `us_dfs`, a pick'em app whose
  quotes are not sportsbook odds. Gameday Refresh's "Fetch PrizePicks hits
  lines" (`scripts/fetch_dfs_hits_lines.py`, soft, cap 20, one credit per
  game returning hits) writes `data/staging/dfs_hits_lines.csv`, which
  `_staged_prices` never reads. The card prices those lines into a separate
  map and lists each with the model's over and under chance under "Hits
  lines (PrizePicks)" (`nhl_betting_lab.dfs_hits_lines`): no units, no odds,
  nothing in the fingerprint, snapshot, forward ledger or allowlist; the
  puck-drop guard applies. PrizePicks is not a book the card may price from.
- **2026-11-04: every tracked bet on the site is 0.25u, to win 0.25u on
  minus odds.** Cooper: "Make it so every bet weve tracked on the website in
  records and stuff is all .25u or to win .25u for -odds". Site only:
  `web/build_site_json.restake` restates every tracker.json row (team picks,
  prop best bets, Due List) from its own price and result by `record_units`,
  including rows kept at the card's stake; prop best bets' `profitUnits`, the
  Due List's units and risk (`due_units`, `due_risk`) and the season's props
  and Due List units use the same rule. Prop leans and the four strip records
  already did (#417, #418). The card's own stake on tonight's board, the
  card, snapshot, ledger, model, edge bars and staking rule are unchanged.
- **2026-11-04, NOT a defect fix: points overs are listed as leans from a
  3% edge (Cooper chose "Lean points overs more often" on a decision card,
  after "i like taking points overs").** The prop leans record on the site
  had fallen from +16.8u (10-18) to -7.51u (through 11-03, 1,109-1,379),
  and points unders carried it: 111-171, -18.3u since 10-19, while scoring
  rose (6.98 goals a game from 10-28 against 6.22 before 10-19); grading
  checked out against the ledger. `gameday_card.LEAN_BAR_OVERRIDES` and
  `lean_bar` lower the card's listing bar for `points` `over` only; a points
  over is still never staked (`STAKE_EXCLUDED_MARKETS`). `MIN_PROP_EDGE`,
  the forward ledger, its report and every backtest are unchanged, so
  nothing measured moves; the site's leans record will hold the extra
  overs. No measurement supports it: every points over 0.5 at the best
  price returned -7.6% over 3,001 through 10-18, -5.5% over 1,420 from
  10-19 to 10-27 and -0.2% over 1,120 since 10-28, and the model's 6%+
  overs about -11% since 10-19.
- **2026-11-05, NOT a defect fix: the leans and the site's Totals record
  are reworked (Cooper: "reevaluate our leans and totals for NHL on the
  website. I want to see that record start to turn around").** The site
  read, through 2026-11-04: team leans 60-95-7, -3.47u; Totals 115-132-3,
  -8.09u; prop leans 1,115-1,392, -9.46u (all at 0.25u). Three changes:
  1. **Self-learning learns each side apart** (`self_learning.fit_trust`,
     keys `market:side` from `side_of`: over/under, home/away/draw, puck-line
     favourite/underdog), each side pulled toward its market's fit with the
     same prior of 10, so a thin side reads as its market. Walk-forward
     (`run_self_learning_check.py --by-side`, ledger 09-29 to 11-04, 30
     days after a week's warm-up, leans at 0.25u): prop leans -6.0u over
     1,976 by market, -4.2u over 1,626 by side; team leans +19.9u over 303
     and +25.1u over 331; best bets +5.4u over 298 and +0.8u over 238 (1u).
  2. **Points unders are never listed as leans** (`LEAN_EXCLUDED_SIDES`):
     they go with the passes, reason named, still priced, frozen and settled
     in the ledger. `points` is the market measured as a loss surviving
     correction (-4.2% over 6,140 card-window wagers, nine in ten unders),
     and as leans this season they went 247-315, -22.0u, while every other
     prop lean together made +10.2u.
  3. **The site's Totals record grades the model's side**, not the
     projected total against the line (`build_site_json.total_side`): the
     side whose price the model's chance beats by more. The projection is a
     mean against a line set near the median, so it called the over on 79%
     of boards while the model's chance of the over averaged 52%. Replayed
     on the 235 graded frozen boards: 107-125-3, -8.07u then; 108-124-3,
     -5.89u now. The side is frozen on the board (`total.side`); earlier
     boards keep their grading, so no past record moves.
  None shows a demonstrated edge, and the totals model has never beaten the
  price: these stop the records losing on calls the model did not make,
  they do not promise a profit. The snapshot, forward ledger, model, edge
  bars, market list and staking rule are unchanged; only the card's
  self-learned edges (and so its selections) and the listing move.
- **2026-11-09, NOT a defect fix: points and assists on the card (Cooper's
  decision of 2026-11-09, "Yes do all 4").** The forward report read
  `points` -68.4u over 1,434 and `assists` -22.6u over 757: population B
  (6% bar, one bet per wager at the best frozen price, 1u), reproduced from
  card-feed's ledger through 2026-11-08. Diagnosis: both losses are the
  unders (points -58.3u over 1,078, assists -23.7u over 663), where the
  model holds the under about ten points likelier than it lands (points
  0.666 against a 0.551 hit rate and a 0.574 price; assists 0.722, 0.617,
  0.633): the price is near right and the model is not, worst where it
  disagrees most (edge 9%+) and where the under is not the price's
  favourite. Everything frozen from 2026-10-22 lost (points unders -13.5%
  over 527); before it they were level. What the card actually lists,
  replayed with its self-learning: points unders already nothing (#427);
  points overs from the 3% lean bar -41.1u over 773, of which longer than
  +200 -54.3u over 317 (-13.2% to 10-21, -24.0% from 10-22) and +200 or
  shorter +13.2u over 456; assists unders -15.6u over 130 listed (-6.9% to
  10-21, -21.9% from). Two changes: **assists unders join points unders in
  `LEAN_EXCLUDED_SIDES`**, and an excluded side is now neither listed nor
  staked (a best bet goes to the passes, reason named); and **points overs
  priced longer than +200 are not listed** (`LEAN_MAX_PRICE`). Replayed,
  the card's points and assists listing (leans and stakes) goes from -54.8u
  over 996 (-5.5%, -14.1% to +3.1%) to +14.2u over 548 (+2.6%, -8.8% to
  +13.9%) at 1u, game-clustered: chosen on the same weeks it is scored on,
  every interval spans zero, **no demonstrated edge**. The snapshot is frozen before
  `build_card`, so the forward ledger, population B and the 2027-04-25 test
  are unchanged, and the report's -68.4u / -22.6u will keep reading what the
  model thinks, not what the card lists. The model, the edge bars and the
  market list are unchanged. `tests/test_points_and_assists_on_the_card.py`.
- **2026-11-09: each layer added from 2026-10-22 is scored on settled live
  picks (Cooper, "Yes do all 4").** `scripts/run_layer_scoring.py` (the
  **Layer Scoring** workflow, no credit) takes each layer out alone and
  reprices the same settled wagers against the same frozen prices and
  outcomes: team layers from the card's own breakdown frozen on each night's
  board (`games[].factors`, from 2026-10-26), prop layers from the
  walk-forward props model with and without the layer, self-learning
  walk-forward on the ledger. Line movement and posted lines' prop ice time
  are not scorable from settled data (the snapshot holds the morning's first
  opinion). The cut rule was fixed in the script before it ran: taking the
  layer out must improve population B by 2+ points over the wagers either
  version bets, improve the staked bets, and improve B in both halves of the
  window. The results and what was cut are in the next entry.
- **2026-11-09, NOT a defect fix: the lineup layer is taken off the team
  markets (Cooper's decision of 2026-11-09, "Yes do all 4", by the rule
  above).** Layer Scoring run 42721827449, settled wagers frozen 2026-10-22
  to 11-08, one bet per wager at the best frozen price, 1u, game-clustered
  ("contribution" = units with the layer minus without, over the wagers
  either version bets; B = 6% prop / 3.5% team bar; staked = the card's
  stake rules). Team layers on 95 games with a frozen breakdown (3 of 98
  did not match the ledger and were left out), moneyline and totals: B with
  every layer +22.9u over 226, staked -5.9u over 12.
  | Layer | B contribution | Staked contribution | Verdict |
  |:--|--:|--:|:--|
  | Own home ice (#344) | +5.0u (45 changed) | 0.0u | keep |
  | Last-five form, team (#345) | +8.0u (168) | -12.0u | keep |
  | Rest and travel (#346) | -1.9u (25) | -1.8u | keep, too few |
  | Lineup ratings, aging, defence (#353-#356) | -20.6u (88), both halves | -8.4u | **cut** |
  | Starting goalies, team (#351) | -29.6u (111), +2.9 / -32.6 | +2.2u | keep |
  | Referee crews (#346) | 0.0u (0 changed) | 0.0u | keep, too few |
  | PostHockey 50/50 blend (#350) | +2.7u (35) | +1.3u | keep |
  | Last-five form, props (#345) | -54.5u (1,204), -90.9 / +36.5 | +2.9u | keep |
  | Matchup by position, props (#346) | -26.0u (271), both halves | -0.7u | keep (-1.1 pts, under the 2-point bar) |
  | Self-learning by side (#383, #427) | +90.9u (2,174) | +14.3u | keep |
  Props by the walk-forward model (56,674 wagers matched, correlation 0.996
  with the frozen probability, mean gap 1.6 points): B with every layer
  -163.3u over 2,210 (-7.4%, -14.1% to -0.6%), staked +12.6u over 98. Every
  layer's with-and-without intervals overlap and every staked interval spans
  zero: **no demonstrated edge** for or against any layer. Not scorable from
  settled data, so kept: line movement, posted lines' prop ice time, the
  base shooter- and score-adjusted xG ratings (no "off" exists), and the
  referees on props. **The cut:** `lineups.TEAM_LINEUP_LAYER_ON = False`;
  the lineup attack and defence factors are still computed and printed, the
  breakdown's lineup step reads zero, and posted lines still decide which
  skaters get a prop opinion. This changes the team-market opinions frozen
  from the next card, as the 2026-10-21 switches did; `TEAM_RATINGS_FROM`
  is not moved, so the 2027-04-25 team verdict pools both (Cooper's call to
  set aside). Starting goalies and props form lost most in population B but
  not consistently, so the rule keeps them; the next scoring will say
  whether that holds.

- **2026-11-09: every Gameday Refresh slot has two crons, and runs once
  (Cooper: "Yes do all 4").** GitHub started the 05:30 card cron up to 8.6
  hours late and never ran the 12:30 cron behind the 20:30 afternoon update
  on 2026-11-09. Each slot now has a primary cron fired 11 hours ahead
  (`30 2`, `30 9`, `30 11` for 13:30, 20:30 and 22:30 UTC) and keeps its old
  cron as a backup aimed 20 minutes after the slot (`30 5`, `30 12`, `30 14`
  now wait to 13:50, 20:50 and 22:50; `wait_for_round.CRON_LEADS`); the 15:00
  backup is unchanged. The precheck first asks
  `scripts/slot_already_taken.py` whether another run's "Gameday Refresh" job
  started no earlier than 30 minutes before the slot and is running or
  succeeded, a hand dispatch included, and stands down if so; anything it
  cannot read counts as free. No cap, gate, card rule or contract string
  changed; a day both crons arrive and the check misses can cost one extra
  re-price.
- **2026-11-10: the layers are re-scored every Monday, and the CLV report
  reads the card's best-bet bar (Cooper: "All").** Report only; nothing the
  card prices, selects or stakes moves, and no snapshot or ledger row
  changes.
  - **Layer scorecard.** Layer Scoring (`scripts/run_layer_scoring.py`, #438)
    now runs on a cron, `30 0 * * 1` (Monday 00:30 UTC, Sunday evening in
    New York, so a start eight hours late still finishes before the 13:30
    UTC card), and keeps `layer_scoring.md` / `.json` as the `layer-scoring`
    artifact (30 days, aggregate only). Gameday Refresh's soft "Restore the
    weekly layer scorecard" step lays the newest one into `data/outputs`
    before the card; the Monday card carries a "Layer scorecard" section
    (`nhl_betting_lab.layer_scorecard`: per layer, population B with it, its
    contribution in units, wagers changed, the staked contribution and the
    rule's verdict), naming a missing report, or one more than 8 days old,
    rather than showing it as this week's; and every card-feed commit carries
    the report as `latest_layer_scoring.md`. A "cut" is the rule's verdict
    and changes nothing: taking a layer off stays Cooper's call. No credit,
    no new token holder, no new card-feed writer;
    `test_no_push_to_this_repository_carries_a_capture_store` now names
    `latest_layer_scoring.md` among card-feed's files, deliberately.
  - **CLV, read 2026-11-10** (card-feed's `latest_closing_line_value.md`,
    built 2026-11-09 23:47 UTC from the private store and movement chain,
    one bet per wager, intervals clustered by game). It works: 150,143
    opinions, 142,215 matched to a close, 7,928 without one (7,689 with no
    capture within 150 minutes of face-off), 1,706 not yet played.
    **All opinions**: beat the close 45.5% [44.9%, 46.1%] (tied 43,472),
    mean CLV +0.12% [-0.03%, +0.27%] over 271 games: no demonstrated edge;
    EV at the close -4.5% [-4.6%, -4.4%]. **Population B** (6% prop / 3.5%
    team bar): 6,413 matched over 270 games, beat 63.0% [60.7%, 65.2%],
    mean CLV **+2.66% [+1.93%, +3.39%]**, interval above zero, while EV at
    the close is -1.3% [-2.1%, -0.6%]: these opinions are taken at better
    prices than the close (both best-of-books), but priced against the
    de-vigged close they are still worth less than nothing. By market (family-wise, 12 markets), B's CLV
    excludes zero for `shots_on_goal` +3.53% (2,213), `goals` +2.36% (223)
    and `assists` +1.15% (732); `puck_line` +1.08% (283) touches zero; the
    rest span it. The report had no view of the staked bets, so it now
    carries a third, **the card's best-bet bar** (`closing_lines.
    clears_best_bet_bar`: 12% prop / 9% team, -160 to +600, no `points`, a
    moneyline side at 40%+, a prop clearing its odds-bracket floor), overall
    and by market. It approximates the staked bets and is not a list of
    them: the card stakes on the self-learned edge (applied after the
    snapshot), and the frozen row cannot show the puck-line and regulation
    win-chance floor, the saves starter check or one stake per outcome. Its
    first figures come with the next Gameday Refresh run.

- **2026-11-10, NOT a defect fix: the league scoring environment moves the
  scoring props and the team total (Cooper: "All").** The models' rates are
  fitted on every game the logs hold, so a league-wide rise in scoring never
  reached an expected count. `nhl_betting_lab.scoring_env` reads, from games
  before tonight, the league's per-game rate over the last `ENV_DAYS` (21)
  days against every regular-season game before tonight (the fit window),
  keeps games / (games + `ENV_SHRINKAGE_GAMES` (150)) of the move, and
  multiplies goals, assists, points and shots on goal (`ENV_STATS`; blocks,
  hits and saves are untouched) by that target over the model's own level,
  clamped 0.90-1.12. Last-five team form's league-wide part (the mean
  club's for x against) is divided out, so a league rise already in form
  is not counted twice. The team model's expected goals are scaled
  (`TeamModel.environment`) so its league total (fitted total x mean attack
  x mean defence) reads the target; the factor breakdown copies the model,
  so it applies at every step. Off by default (`PlayerPropsModel.scoring_env`
  empty, `TeamModel.environment` 1.0, `generate_prop_samples(scoring_env=False)`),
  so every committed measurement stands. The card writes
  `data/outputs/scoring_environment.md`. **Measured** (Scoring Environment
  Study run 42729446405, `scripts/run_scoring_environment.py`): total goals
  a game 6.21 before 10-19 (84 games), 6.34 from 10-19 to 10-27 (62), 6.73
  from 10-28 (84), against 6.20 over the 4,218-game fit window; skater
  assists 10.21 -> 11.63 and points 16.30 -> 18.31 over the same periods,
  while shots on goal (54.3 -> 54.9) and blocks did not rise and sit below
  the fit window (57.4, 30.0). Read for the 2026-11-10 card (142 games):
  total goals x1.029, goals x1.031, assists x1.039, points x1.036, shots
  x0.982 before the form adjustment. **Persistence argues against it for the
  scoring stats:** on 51 weekly readings in earlier seasons, the share of a
  three-week move that carried into the next two weeks was 0.19 for total
  goals [-0.11, 0.54], 0.13 goals, 0.02 assists, 0.06 points, every
  interval spanning zero (implied shrinkage 600-6,900 games), against 0.98
  [0.85, 1.13] for shots, 1.14 blocks and 0.85 hits (largely season-to-season
  counting shifts). The 150-game shrinkage is Cooper's call to move, not a
  measured optimum. Price replay on the settled ledger since 2026-10-07
  (approximate: each frozen chance inverted to a Poisson mean, scaled,
  re-read; totals moved by target over the fit window), one bet per wager
  at the best frozen price, game-clustered: population B props +34.4u over
  3,971, +0.9% [-5.4%, +7.1%], against -3.2u over 3,918 without (+37.6u on
  345 changed wagers, +17.3 / +20.3 by half; shots +45.6u, goals +10.0u,
  points -3.9u, assists -14.0u); staked props -5.8u over 135 against -3.6u
  over 133; totals population B +24.6u over 449 against +10.3u over 360.
  Every interval spans zero: **no demonstrated edge.** For context, the
  ledger's population B points unders from 10-28 hit 50.0% against a
  model 65.9% (314 wagers, -44.8u), and shots overs 14.8% against 26.7%
  (310, -93.1u).
- **2026-11-10, NOT a defect fix: the PostHockey blend weight is refitted
  every card (Cooper: "All").** `posthockey.BLEND_WEIGHT` = 0.5 was never
  tested. `posthockey.fit_blend_weight` now fits the weight w minimising the
  log loss of own + w x (PostHockey - own) over w in 0..1 on every blended
  game settled before the card, shrinks it toward 0.5 by games / (games +
  `BLEND_SHRINKAGE_GAMES` (200)) and bounds it to 0..1; the card writes
  `data/outputs/posthockey_blend.md`/`.json`. Its sources: the card's own
  record from now on (`data/processed/posthockey_blend.csv`, the factor
  breakdown's step before the blend, the target and the weight, first row
  per game), and before that the forward ledger's frozen home moneyline read
  back at 0.5 (own = 2 x frozen - the day's first PostHockey read; approximate,
  the card blended on the goals split). **Measured** (same run): the card's
  own refit, 98 settled games 2026-10-26 to 11-08 (all ledger backfill), best
  0.46, in force **0.487**; log loss 0.6343 card alone, 0.6318 at 0.5, 0.6354
  PostHockey alone. On the frozen site boards' exact breakdown, 95 games
  10-27 to 11-08: best 0.77, bootstrap 95% [0.00, 1.00], 0.72 before 11-01
  (39) and 0.79 from it (56), shrunk 0.587; log loss 0.6323 at 0, 0.6263 at
  0.5, 0.6254 at 0.77. The two sources disagree and both intervals cover
  the whole range: the data cannot tell the weight apart from 0.5. Replayed
  on the ledger's moneyline at 0.77, population B -0.7u over 23 against
  -4.3u over 20 (23 changed: too few to judge). **No demonstrated edge.**
- **Both are applied before the snapshot is frozen**, so from the
  2026-11-10 card the forward ledger's prop and team opinions carry them,
  as last-five form and the other 2026-10-21 layers did. Earlier rows are
  not set aside (Cooper's call). The edge bars, market list and staking
  rule are unchanged.

- **2026-11-10, NOT a defect fix: best-bet stakes lean on measured CLV per
  market (Cooper, on the two proposals of that morning: "ALL").** Cooper's
  standing rule is that factors he asks for go live on the card. The CLV
  step of Gameday Refresh now also writes `clv_by_market.json`
  (`nhl_betting_lab.clv_staking.market_table`), an aggregate table of the
  CLV report's **Bets view** (population B), per market: wagers, games, mean
  CLV, its plain 95% game-clustered interval (not corrected across markets),
  beat rate, verdict and stake multiplier. No price, line or book. The next
  card reads it (`load_table`, from `data/processed`, carried in
  gameday-state) and multiplies each best bet's tier units: **x1.5** where the
  interval sits above zero ("beats the close"), **x0.5** where it spans zero
  ("no demonstrated CLV"), **x0.25** where it sits below zero, and **x1**
  under 200 wagers or 30 games ("too few to judge"). A missing, unreadable
  or over-4-day-old table changes nothing and the card says so. Each staked
  row names its multiplier (`stake_reason`), and the card's notes print the
  table. First table (dispatch run 42829927916, through 2026-11-09): beats
  the close: shots_on_goal (2,244 bets), points (1,412), assists (740),
  team_total (521), puck_line (283), goals (223); no demonstrated CLV:
  total_goals (408, x0.5); too few to judge: goalie_saves (174),
  regulation_3_way (176), hits (120), blocked_shots (86), moneyline (80).
  Points stays never staked (`STAKE_EXCLUDED_MARKETS` applies first), so its
  x1.5 moves nothing. **CLV is not a return: beating the close is a
  measured leading indicator and no demonstrated edge.** The snapshot is
  frozen before `build_card`, so the forward ledger and the 2027-04-25 test
  are unchanged; only stakes move. The model, the edge bars, the market list
  and the stats, bracket and starter checks are unchanged.
  **Same day, Cooper's decision (via the coordinator): `shots_on_goal`
  overs take no CLV bump.** Since 2026-10-28 the forward ledger's
  population B `shots_on_goal` overs hit 14.8% where the model said 26.7%
  (310 wagers, -93.1u at 1u, best frozen price), so a market verdict must
  not size them up while the over model is wrong.
  `clv_staking.BUMP_HELD_SIDES` holds (`shots_on_goal`, `over`) at x1 (a cut
  below x1 still applies) and the row's `stake_reason` names the hold; the
  unders keep x1.5. It lifts when the over model is fixed. Stakes only.
  **The diagnosis, and why no fix shipped** (card-feed's ledger through
  2026-11-09, one wager per selection at the best frozen price, 1u, read
  directly from the ledger's `edge`; this count gives 319 overs at -50.5u
  since 10-28, where the coordinator's read was 310 at -93.1u). Population B
  overs since 10-28: hit 16.0% against 19.0% implied and 26.8% modelled;
  before 10-28 they made +84.3u over 628. Two causes, measured on 4,039
  settled shots player-nights whose ladder fixes the model's mean and
  spread (every one fits NB with r = 4.37, the one league-wide spread):
  (1) **the spread is far too wide.** The mean is calibrated (predicted
  2.15, actual 2.14), but realised excess variance gives 1/r = 0.047 (r
  about 21, the same in both halves) against the model's 0.229, because the
  spread is measured on the whole column, counting player-to-player
  differences as game noise (the defect hits' own-games spread fixed). A
  thinner spread scores better out of sample: log-likelihood per
  player-game +0.019 [+0.014, +0.024] at r = 20 (Poisson +0.016). It inflates
  every high-rung over: across all opinions the model gave 5.5+ overs 5.8%
  where 4.5% landed. (2) **the overs it picks are where its mean runs
  high.** On the over player-nights population B picked, the model's mean
  beat the realised count by 0.27 shots (175, to 10-21), 0.38 (69, 10-22 to
  10-27) and 0.50 (139, from 10-28); on the unders it fell short by 0.20 to
  0.27. Regressing the count on the model's mean and the de-vigged market's,
  the model's carries 0.20 and the market's 0.91. **Neither repair fixes
  the settled overs.** Re-priced on the frozen prices at r = 20, population
  B overs since 10-28 go from -21.9u over 313 to -40.1u over 289 (-13.9%
  [-38.0%, +10.3%]); since 09-29 from +54.2u to +9.8u. Moving the mean
  toward the market by the weight fitted before 10-28 (0.30) helps the
  log-likelihood (+0.010 from 10-28) and leaves 16 overs, all lost: shrinking
  toward the market is raising the bar, as recorded above. Every interval
  spans zero: no demonstrated edge either way. So the hold stays, the model
  is unchanged, and the spread is an open defect: a within-player spread for
  shots (as hits has) needs its walk-forward measurement on the bought
  prices before it ships, since a thinner spread lost units here.
  **Same day: that within-player spread was built and measured, and it
  fails its rule, so the card and the hold are unchanged.**
  `player_props.SOG_OPTIONS` = {`dispersion`, `shrinkage`}: shots' spread
  measured inside each player's own games (the hits method of moments, no
  rink), with the shot rate's empirical-Bayes shrinkage measured against it
  (bounds 3,000-70,000 s). Off in the walk-forward by default and off on the
  card (`SOG_CARD_OPTIONS` empty). The rule was fixed before the run
  (`docs/sog_dispersion_decision_rule.md`): out-of-sample log-likelihood up
  with its interval above zero, AND units on the bought card-window prices
  not below zero nor below the baseline, AND the same on the forward-ledger
  replay. Shots Model Study runs 42847594029 and 42849637805 (identical
  numbers):
  1. **Log-likelihood passes**: +0.0114 per player-game [+0.0102, +0.0126]
     over 133,358 walk-forward player-games (spread alone +0.0045
     [+0.0035, +0.0056]). Measured inside players' own games, shots are no
     wider than Poisson: 95.7% of rows price Poisson (the rest are early
     refits short of 20 players with 30 games, which keep r = 4.4).
     Calibration of the over, predicted / observed: 1.5 0.450 / 0.445
     baseline, 0.472 candidate; 2.5 0.249 / 0.233, 0.247; 3.5 0.130 / 0.111,
     0.116; 4.5 0.066 / 0.049, 0.050. So the thinner spread fixes the
     high-line tail and overstates 1.5.
  2. **Bought card-window prices fail** (6% bar, one bet per wager):
     baseline **+133.7u over 9,325, +1.43% [-0.65%, +3.52%]** (overs +4.6u
     over 355, unders +129.1u over 8,970); candidate **-62.4u over 8,279,
     -0.75% [-2.86%, +1.35%]** (overs -88.9u over 5,918, -1.50% [-4.00%,
     +0.99%]; unders +26.5u over 2,361). The thinner spread turns the card
     from 96% unders to 71% overs, and those overs
     lose.
  3. **Ledger replay passes** (33,505 of 33,574 settled shots wagers from
     09-29 re-priced, refit weekly; correlation 0.994 with the frozen
     probability; population B): baseline +10.3u over 2,221, +0.46% [-5.96%,
     +6.89%], overs -90.4u over 623 (hit 19.3%, modelled 28.2%); candidate
     +28.3u over 2,269, +1.25% [-3.71%, +6.20%], overs -40.4u over 1,425
     (hit 43.1%, modelled 53.0%), unders +68.6u over 844.
  Every interval spans zero: no demonstrated edge for either. It fails
  condition 2, so nothing moves on the card and the x1 hold on
  `shots_on_goal` overs stays. Its overs still overstate their chance by
  about ten points on the ledger, which is cause (2) above, the mean, and
  a spread cannot fix that.
- **2026-11-10: picks first listed by the afternoon and pre-game re-prices
  do not demonstrably trail the morning card, so nothing changed.** Cooper
  asked whether later picks are worse ("ALL"). `scripts/run_pick_timing.py`,
  run inside the CLV step (it needs the private store; it writes aggregates
  only to `pick_timing.md`/`.json`, and card-feed gets
  `latest_pick_timing.md`), attributes each best bet on card-feed's card
  history to the run that first listed it (UTC hour: morning 10-18,
  afternoon 18-22, pre-game otherwise) and scores it at the card's price,
  1u flat, settled by the forward ledger and, for rows the ledger lacks, the
  box-score logs by its own rules. Dispatch run 42829927916, 126 cards, 428
  picks: morning 275 (267 settled, 134-130-3, **+6.79% [-7.79%, +21.37%]**;
  mean CLV **+3.75% [+2.89%, +4.61%]** over 250 with a close); afternoon 141
  (135 settled, -8.86% [-30.44%, +12.72%]; CLV +3.03% [+1.16%, +4.91%] over
  52); pre-game 12 (+11.69%; CLV -0.42% over 8). Late minus morning: CLV
  **-1.18% [-3.06%, +0.69%]** over 60 late picks, return **-13.98% [-39.75%,
  +11.80%]** over 147: **no demonstrated difference** on either. The rule,
  fixed before the reading: late additions trail when, with 50+ late picks,
  the difference's interval sits wholly below zero for CLV or return; then
  re-price additions would have been leans. They did not, so the re-prices
  stake as before. The report reruns every Gameday Refresh, and the question
  is Cooper's to reopen when it moves.
- **2026-11-10, a defect fix, site only: the season simulator gives a
  goalie who is out today no remaining starts.** The Season page split each
  club's remaining starts by its goalie depth chart and knew a goalie was
  hurt only when the weekly hand-kept `data/season_sim/roster_notes.json`
  said so, and it read the NHL's season roster, which keeps a goalie gone to
  injured reserve, the minors or another club. Any such goalie the notes had
  not caught kept his usual share of every remaining game, so the club's
  projected goaltending, and the playoff and standings odds, were his. Season
  Sim now reads who is out today, free and with no account
  (`season_sim.fetch.fetch_availability`): each club's current NHL roster
  (`roster/{ab}/current`), Daily Faceoff's injured-reserve groups (the lab's
  `line_combinations` parser) and its starting goalies (`starting_goalies`).
  `season_sim.model.goalie_availability` marks a goalie out when Daily
  Faceoff lists him on injured reserve (or an out status; day-to-day is not)
  or his club's current roster answered without him; the notes' return date
  stands where they give one, and otherwise he starts nothing for the rest
  of the horizon. A goalie listed as tonight's confirmed, likely or expected
  starter is back whatever else says; "Unconfirmed" is not enough. His
  starts go to the club's healthy goalies by their usual share, and a
  healthy goalie with no usual share (a call-up behind an injured pair) now
  takes a night no weighted goalie can play, where the injured pair used to.
  A source that does not answer moves nobody and is named in a run warning;
  the moves are printed in a "Goalie availability" notice. The card, the
  snapshot, the forward ledger, the model, the edge bars and the staking
  rule are untouched. `tests/test_season_sim_gives_injured_goalies_no_starts.py`.
  **Same day, the first live run (Season Sim 42832549612) showed Daily
  Faceoff files day-to-day players in its injury group too**, so John Gibson
  (DET, listed DTD) lost every remaining start. A day-to-day, game-time or
  questionable status is now never out, whatever group he is filed in. The
  same run moved six goalies onto their noted return dates (Lyon, Andersen,
  Gustavsson, Shesterkin, Merzlikins, Demko), as the notes already had them.
- **2026-11-10: the points and assists under bias was diagnosed, two fixes
  were measured, and neither ships (Cooper's request of 2026-11-10; a
  measurement, not a defect fix; the card, snapshot, forward ledger and
  2027-04-25 test are unchanged).** The 2026-11-09 entry found population B
  holding the points under at 0.666 against a 0.551 hit rate. Read off the
  forward ledger's own frozen opinions (every settled opinion, both sides,
  no bar), all priced as Poisson: points mean 0.558 against 0.600 landed
  over 6,454 player-games (-7.6%), assists 0.378 against 0.424 over 5,126
  (-12.3%, actual = 1.20 x predicted), goals 0.179 against 0.183 over 8,914;
  once the mean is scaled to what landed the Pearson dispersion is 1.02 and
  0.99, so the shape is right and the level low. Two candidate causes, built
  as `player_props.SCORING_OPTIONS` (`pp_centred`: the power-play proxy,
  1 + 1.4 x (share - 0.12), averages about 0.94 for forwards, so it trims
  nearly every skater's rate; `shrinkage`: an empirical-Bayes shrinkage for
  points and assists in place of the shared 70,000 seconds). Measured by
  `scripts/run_points_model_study.py` (**Points Model Study** run
  42841943839; walk-forward 2023-24 to 2026-27 priced as the card prices,
  with form, matchup by position and the scoring environment; 133,358
  player-games, 9,358 in 2026-27) under a rule fixed before the run (both
  markets: log-likelihood gain above zero pooled AND in 2026-27, and no
  wider model-to-hit gap on either side at over 0.5). **No variant passed:**
  pooled log-likelihood per player-game vs old, points +0.0004
  [+0.0000, +0.0007] centred, +0.0005 [+0.0000, +0.0009] shrinkage, +0.0008
  [+0.0003, +0.0014] both; in 2026-27 alone every points interval spans zero
  (both +0.0017 [-0.0002, +0.0037]); centring and shrinkage widened the
  under gap, both together the over gap (points overs 0.612 model / 0.592
  hit against 0.591 / 0.608). **The diagnosis: the bias on the card is
  selection, not the mean.** Across every walk-forward opinion the old
  model's points under is level (leans under: 0.700 model, 0.696 hit,
  112,078 player-games; assists 0.768 / 0.762, 130,788). Selected at the 6%
  bar the gap is about ten points in every variant: bought prices (`card`
  window) points unders old 0.622 model / 0.513 hit / 0.530 price over
  6,534, -3.5% [-6.1%, -0.9%]; both fixes 0.633 / 0.527 / 0.544 over 2,794,
  -3.4% [-7.3%, +0.6%]; forward ledger points unders old 0.668 / 0.519 /
  0.575 over 1,037, -11.2% [-18.2%, -4.1%]; both 0.678 / 0.531 / 0.587 over
  599, -10.4% [-18.4%, -2.5%]. Where the model disagrees with the price it is
  the model that is wrong, as `docs/why_the_model_has_no_edge.md` already
  measured; a level fix moves which wagers clear the bar, not that. So
  `SHIPPED_SCORING_OPTIONS` is empty, the parts stay for a later measurement,
  and **`LEAN_EXCLUDED_SIDES` should keep the points and assists unders**:
  nothing here corrects them. Uncorrected, three variants on one dataset;
  every price interval cited for a fix spans zero or sits below it: no
  demonstrated edge.
- **2026-11-10, a performance fix the ladder registration permits: the
  ladder scan is incremental.** `run_ladder_coherence.py` rescanned every
  day file the chain holds on every Line Movement round (6.4-15.9 minutes
  by 2026-11-10 over 43 days, growing; #447 raised the job to 45 minutes).
  With `--cache-dir` it keeps each readable day's counts in
  `ladder_scan_cache.json`, keyed on the day file's name, the SHA-256 of its
  bytes and the detector's fingerprint (the script, `ladder_coherence.py`,
  `closing_lines.py`, `stores.py`, `models/value.py`, pandas and numpy
  versions), and reads only new or changed days; a damaged day is never
  cached, so it is read and named every run. One round appends to one day
  file and a ladder is one book at one instant, so every count is a sum over
  days, and the report, JSON, checkpoint window, per-day depth, violations,
  `unreadable_captures` and the `--fail-on-day` exit are byte for byte a
  full scan's (`tests/test_the_ladder_scan_is_incremental.py`, against the
  old concatenated scan). Line Movement keeps the cache in
  `$RUNNER_TEMP/ladder-scan-cache` through `actions/cache` (`ladder-scan-`
  keys): counts and hashes only, no price, line, book, player or event, and
  no upload names it. A synthetic 20-day, 237k-row chain: 23 s full, 0.0 s
  warm, 1.4 s with today's file changed. No threshold, band, floor, date or
  registered count moved.
- **2026-11-10: Season Sim's restore warnings were the step scripts, not
  failures, and three roster-note names are matched. Site only.** Run
  42837197651's log carried "The last season projection could not be
  restored" and "The card's team ratings could not be restored" because both
  sentences sat in the steps' `run:` blocks, which GitHub prints at the top
  of every step log; that run had restored both (projection from run
  42832549612, card ratings through 2026-11-09, blended at 0.50), and none
  of the 40 runs before it had failed either. Both restores are now
  `scripts/season_sim_inputs.py` (`previous`, `ratings`; the same
  `restore_state.py` calls), which prints a warning only when it happens.
  The roster-note warnings were real: start shares were compared with the
  roster's spelling exactly ("Arvid Soderblom", "Rémi Poirier"), and skater
  and goalie names likewise; `season_sim/model.py` now falls back to the
  folded name (accents, case, punctuation) when exactly one player has it.
  Dylan Larkin, suspended off DET's roster, moved from `out` to `returning`
  with his birth date (1996-07-30). A share that still matches no rostered
  goalie now names the club's rostered goalies in its warning. The first run with it
  (42848058246) named both remaining shares as stale notes, not spellings:
  CHI rosters Spencer Knight and Drew Commesso (Söderblom's 0.35 moved to
  Commesso), NJD rosters Hellebuyck and Allen (Poirier's 0.08 moved to
  Allen).
- **2026-11-10: club schedules are carried between Gameday Refresh runs,
  and a cached one is refreshed once stale** (the #270 owner item).
  `fetch_club_season_schedule` served any cached schedule for good and
  `fetch_nhl_data` never asks it to refresh, while gameday-state did not
  carry `data/raw/nhl/club_schedule`, so every run started cold and asked
  32 clubs x 4 seasons = 128 requests. gameday-state now uploads the folder
  (free public schedule, no price), and each file carries its fetch instant
  under `fetched_at` (the returned payload never does).
  `nhl_api.club_schedule_is_fresh` serves a season fetched on or after its
  close (1 August of its second year, the registry's boundary) for good,
  the season being played only while its copy is under
  `CLUB_SCHEDULE_MAX_AGE` (6 hours), and an unstamped file never (asked once,
  then stamped). So a run asks 0 or 32 instead of 128: the 13:30 card and
  the 20:30 re-price refetch the current season, the 15:00 backup and 22:30
  pre-game update are served it, and a PPD (#239) reaches the screen at most
  one slot late. A failed refresh still raises and is counted; the stale
  file stays on disk for the screen. #237's rule stands: a cached copy's
  `gameState` is not believed. Line Movement, Provider Market Discovery and
  New Market Prices run `--schedules-only` on cold runners and are
  unchanged. No card, snapshot, ledger row, gate, cap or credit moves.
  `tests/test_club_schedules_are_carried_and_refreshed_when_stale.py`.
- **2026-11-10, a defect fix recorded as `docs/when_this_ends.md`
  requires: the props backtest and the team measurement count the game,
  not the wager.** #258 left both on `stats.roi_interval` over the
  collapsed wagers, which treats every rung, side and player of one game as
  an independent draw though all settle on one boxscore. Both now use
  `stats.clustered_mean_interval` on (home, away, league game date), the
  forward report's key (props: each club resolved through the team-name
  map; a row naming no club falls back to its event id, else is its own
  draw), with the same family (`looks`). It is the old interval exactly
  when every game holds one wager and never narrower, so a market can stop
  surviving correction but never start; point estimates, bets, counts,
  windows and the `by_side` table's contents are unchanged
  (`clustered_mean_interval` now carries `wins`/`pushes`). In a null of 40
  games x 6 skaters sharing a game shock at fair prices, the per-bet
  interval excluded zero in 44% of 300 runs and the clustered one in 7%,
  2.5x as wide. Not measured on the bought prices (not on disk here).
  **No committed report under `data/outputs` was regenerated and no
  verdict was re-decided**; the receipts pin them by checksum, and
  regenerating them is Cooper's call.
  `tests/test_backtest_intervals_count_the_game.py`. The fixture of
  `tests/test_a_correction_names_what_it_counted.py` put 800 wagers in one
  game; each now has its own night, or no interval could be bounded.
- **2026-11-10, a defect fix: the NHL fetch stops asking a dead API (the
  #270 owner item).** An outage cost every request four attempts (30-second
  timeouts, 2+4+8 seconds of backoff), about 160 live requests before any
  boxscore, so it spent the whole 18 minutes Gameday Refresh gives "Fetch
  results". `fetch_nhl_data.py` now installs `nhl_api.CircuitBreaker`: after
  `CIRCUIT_BREAKER_THRESHOLD` (5) requests in a row fail on every attempt
  (unreachable, or 429/5xx), nothing more is asked this run. Any answer from
  the API, a 404 included, resets the count. A request not asked counts as
  failed, a `::warning::` names how many were skipped, and the fetch exits 1,
  so the datasets are rebuilt on the cache and the run is degraded as
  before. Worst case now about 1 minute on fast 5xx and about 11 on a
  hanging API. Other callers of `nhl_api` see no breaker. A healthy run asks
  and caches exactly what it did. `tests/test_the_nhl_fetch_stops_asking_a_dead_api.py`.
- **2026-11-11: the saved backtests, rebuilt on game-counted intervals
  (Cooper, 2026-11-10: "ALL"). A measurement, not a re-attestation: the
  committed reports under `data/outputs` still carry the old figures, and
  the receipts pin them by checksum until Cooper re-attests.** The
  **Backtest Rerun** workflow (#458; dispatch only, no credit, nothing
  committed) restores the bought prices from Historical Props Purchase's
  artifacts, rebuilds the prop store from the raw cache (the carrier's CSV
  is the clobbered 2,675,428-row store, which measured 8,069 `late` bets;
  6,252 cached responses rebuild 3,802,164 rows; the team store is used as
  bought), regenerates the walk-forward samples on the current code
  (807,428 predictions, 3,943 games), and uploads only aggregate .md/.json.
  `run_player_props_backtest.py --interval-comparison` prints each figure
  per bet and per game on the same bets, so the counting is the only
  difference. Figures from the pull-request run 42957679774 (bets, ROI,
  corrected interval per game; per bet in brackets):
  `late` (4.07h): all props 26,158 over 2,614 games, -0.29%, -2.30% ..
  +1.72% (-1.96% .. +1.38%); `points` 6,252, -4.42%, -8.21% .. -0.64%
  (-7.82% .. -1.03%), survives; `blocked_shots` 4,362, +4.97%, +0.60% ..
  +9.34% (+0.66% .. +9.28%), survives; `shots_on_goal` 9,456 +1.25%,
  `assists` 3,794 -1.31%, `goalie_saves` 1,727 -2.47%, `goals` 567 -7.25%,
  all spanning zero both ways. `card` (9.57h): all props 28,583, -0.03%,
  -1.95% .. +1.89%; `points` 6,194, -4.15%, -7.97% .. -0.34% (-7.60% ..
  -0.71%), survives; `blocked_shots` 3,071, +8.06%, +2.84% .. +13.29%
  (unchanged: the game error fell below the bet error, so the bet error
  holds), survives; `shots_on_goal` 9,326 +1.42%, `assists` 3,778 -0.84%,
  `hits` 5,250 -1.24%, `goals` 850 -3.33%, `goalie_saves` 114 -5.49%, all
  spanning zero. Seasons (`late`): 2024-25 13,604 bets +1.05%, nothing
  survives (`blocked_shots` +4.88% over 2,754, corrected -0.67% .. +10.42%);
  2025-26 12,554 bets -1.74%, `points` -5.50% over 3,491 survives (-10.53%
  .. -0.47%). Replication: nothing survives on 2024-25, so every market is
  untestable, as committed. Team (`late`, per game): moneyline -5.8% over
  1,066 (-14.4% .. +2.8%), puck line -3.7% over 1,248 (-10.1% .. +2.6%),
  totals -3.2% over 1,390 (-11.9% .. +5.5%), every interval spanning zero;
  the team wagers moved from 954 / 1,117 / 1,216 because the team samples
  were regenerated on the current code, so the team change is not the
  counting alone. **No survives-correction verdict moved, in either window,
  either season or any team market.** The one interval that changed sides
  is uncorrected: the 2025-26 pooled `late` figure read -3.49% .. -0.00%
  per bet and -3.91% .. +0.42% per game, and it never survived correction.
  Counting the game widened the pooled intervals about 1.2x and the
  per-market ones barely: the bets inside one game are mostly different
  players and markets. Bets differ from the committed 25,911 / 28,287
  because of the 2026-09-25 key fix, #244's dedupe and the regenerated
  samples; no verdict turns on it. **No demonstrated edge**, as before:
  `points` remains a loss that survives correction and does not replicate,
  and `blocked_shots` a gain that survives correction in both pooled
  windows and in neither season alone.
- **2026-11-11: an early-afternoon Line Movement round closes the
  afternoon starts (Cooper's credit approval, 2026-11-10: "ALL" on a card
  reading "Afternoon check: Afternoon games get scored on beating the
  closing line, at roughly 38 credits per afternoon game").** Under the
  14:00, 18:00, 21:00, 23:00 and 01:00 UTC rounds, 13:00, 13:30 and 14:00
  EDT and 12:00, 12:30 and 13:00 EST starts had no capture within
  `CLOSE_MAX_LEAD` (150 minutes), so their opinions always landed in
  `no_close_not_near_face_off`. A sixth round now runs at **15:30 UTC**:
  cron `30 4 * 1-4,10-12 *`, fired eleven hours ahead (an entry in
  `wait_for_round.CRON_LEADS`, as Gameday Refresh's primaries are), because
  GitHub has started crons here up to 8.6 h late and a 12:30 EDT or 11:30
  EST start listed ten minutes late (16:40 UTC) loses its close once the
  round is 70 minutes late. One cron, as every Line Movement round has:
  Line Movement has no slot check, so a backup cron would buy the
  afternoon games twice whenever both arrived; a skipped run costs that
  day's afternoon closes. "Capture prices" reads the cron and passes
  `--max-lead-minutes 150` (dispatch input `max_lead_minutes` for a hand
  run): both fetches drop every event facing off after the capture plus
  150 minutes (`odds_api` `starts_by`, `_drop_after`), so only the
  12:00-14:00 ET games are asked, at 38 credits each, under the same
  600 cap. The bulk team request (about 6 credits, billed whatever it
  returns) is asked only when such a game is in scope, or, when the events
  list failed, when the cached schedule lists one (`ask_team_markets`). A
  night with no afternoon game reads the free events list and spends
  nothing. A board missing a scheduled afternoon game is still a lost round
  (exit 2): `regular_season_games_still_to_play(starting_by=)` counts only
  games inside the lead, so the evening slate never turns it red.
  **What now cannot close, on time:** listed at the NHL time, 17:00 EDT and
  16:00 and 23:00 EST; listed ten minutes late, 16:30 EDT and 15:30, 22:30
  and 23:00 EST. **Cost, estimated, not counted:** the 2026-27 club
  schedules were not reachable from the session that built this. The
  2026-09-30 sweep found 81 of 1,344 games with no close at the NHL time,
  most of them in the window this round covers; with the 12:00-12:30 ET
  starts it also asks, about 75-90 games a season at 38 credits is about
  2,900-3,400 credits, plus about 6 for the bulk request on each of some
  45-55 afternoon days, so **about 3,200-3,800 credits a full season**,
  less for the rest of this one, at most 600 a round. The round's log says
  "This round asks only games facing off by ..." and the provider summary
  line gives the spend. The capture, the deployment and line-combination
  captures, the private push and the ladder scan run as in every round. No
  bound, close rule, report, card, snapshot or ledger row changed.
  `tests/test_the_afternoon_round_asks_only_afternoon_games.py`.

- **2026-11-11: a stricter rule for `shots_on_goal` overs was tested on
  past prices and none passed, so the card is unchanged (Cooper's decision
  of 2026-11-10, "ALL" on a card: "test a stricter rule for shots overs and
  only switch it on if it passes on past prices").** Three candidates and
  the rule were fixed and committed before any result was read
  (`docs/sog_over_rule_decision_rule.md`): `bar` (shots overs need a 12%
  edge), `cap` (no shots over longer than +200) and `exclude` (no shots
  overs). A candidate's improvement D is minus the units of the population-B
  overs it removes (R), 1u flat at the best price, one bet per wager,
  game-clustered intervals. It passes only if D > 0 on the bought
  card-window prices pooled and in both seasons, D > 0 on the forward
  ledger from 2026-10-22 pooled and in both halves, R's ledger return sits
  wholly below zero with a Bonferroni interval across the three, and R
  holds 30+ wagers on each source. `scripts/run_sog_over_rule_study.py`,
  Shots Model Study run 42956259408 (`study: over_rule`, #459):
  - **Bought prices** (`card` window, 9.5 hours, walk-forward with the
    card's layers, 6% bar): 11,467 shots bets, unders +143.9u over 11,204
    (+1.3% [-0.7%, +3.2%]); overs **-9.8u over 263, -3.7% [-16.5%,
    +9.1%]** (2024-25 -5.1u over 65, 2025-26 -4.7u over 198). `bar` removes
    258 (-13.1u, D +13.1u; +6.3u and +6.8u by season); `cap` removes none
    (no selected over priced past +200); `exclude` D +9.8u.
  - **Forward ledger** (population B shots from 2026-10-22, 1,205 wagers;
    unders +17.3u over 716, +2.4% [-5.5%, +10.3%]): overs **+0.3u over
    489, +0.1% [-35.6%, +35.7%]**, hit 17.8% against a modelled 27.4%
    (first half to 10-31 +11.8u over 278, second -11.5u over 211). `bar`
    removes 462 at -0.2u (D +0.2u; halves -8.6u and +8.8u); `cap` removes
    421 at +4.4u (D -4.4u); `exclude` D -0.3u (halves -11.8u and +11.5u).
    Every corrected interval on R spans zero (`bar` -45.1% to +45.0%).
  **No candidate passes**: `bar` and `exclude` improve history in both
  seasons but not the ledger in both halves, and nothing is demonstrated;
  `cap` fails everywhere. Every interval spans zero: no demonstrated edge
  either way. The shots overs still land about ten points under their
  modelled chance, but they are priced long enough that population B's
  overs since 10-22 broke even at 1u (the -93.1u from 10-28 quoted above
  was a different count; the diagnosis entry's own count read -50.5u over
  319). Nothing moved: the model, the card's bars, caps and listing,
  `clv_staking.BUMP_HELD_SIDES` (shots overs still held at x1), the
  snapshot, the forward ledger and the 2027-04-25 test.

- **2026-11-11, NOT a defect fix: game-total unders are listed only at 5.5
  or 6.5, with a 6% edge, one per game (Cooper: "the totals portion of the
  model needs to be reevaluated. it loses the most", then "i dont want
  unders completely gone just reevaluate when we select them and at what
  number (6.5, 6, or 5.5)").** Read off card-feed's card history and forward
  ledger, 2026-09-29 to 11-09, best price, 1u: the total unders the card
  listed went **22-47-4, -10.2u over 73**, while its total overs went
  161-195-22, **+54.2u over 378**; population B's unders -28.3u over 77, its
  overs +53.1u over 356. By line, the unders listed at 6 went 3-10-3 (-6.3u;
  population B 2-14), at 5.5 5-12 (-4.3u), at 6.5 7-12 (-4.7u), and the
  alternate rungs (3.5 to 5, and 7) were long prices that mostly missed; in
  18 games the card listed two unders on one total. By edge, under 6% went
  19-37-4 (-3.5u) and 6% or more 3-10 (-6.7u). On the main line the model's
  disagreement with the de-vigged price carries no information (logistic
  weight 0.16, 95% -0.92 to 1.26, 285 games). The unders broke with the
  scoring rise: main-line unders landed about 52% through 10-18 and about
  42% after, at 6.5 to 6.7 goals a game. The scoring-environment layer of
  2026-11-10 now prices that rise; scaling each listed under's model total
  by 1.03 leaves 10 of the 73 above the lean bar. The rule
  (`gameday_card.TOTAL_UNDER_LINES`, `TOTAL_UNDER_MIN_EDGE`,
  `total_under_reason`, `_one_under_per_game`): a game-total under is
  listed or staked only on a 5.5 or 6.5 line (never 6, where the losses sat
  on a push-able line), only with an edge of 6% or more, and at most one per
  game (the highest edge). Anything else goes to the passes, reason named.
  Overs are unchanged. The site's Totals record follows the card:
  `web/build_site_json.total_side` calls the under only under the same rule
  and otherwise makes no call (`"none"`), so `settle()` grades nothing for
  that game; replayed on the main lines at 0.25u the over calls went 101-93,
  +0.90u against 143-142, -1.56u for every call. Boards already graded keep
  their grading. No line, edge band or subset of the unders made money, the
  rule was chosen on the weeks it is scored on, and every interval spans
  zero: **no demonstrated edge**. The snapshot is frozen before
  `build_card`, so the forward ledger, population B and the 2027-04-25 test
  are unchanged; the model, the market list and the self-learning fit are
  unchanged. `tests/test_leans_and_totals_turnaround.py`.
  **Then, the same morning (Cooper: "focus on games with elite
  goalies/great defenses"):** a game-total under is also listed only where
  both teams' defence factor, with tonight's listed starter applied, is at
  or below the league median (`run_gameday_card.strong_defences`,
  `gameday_card.STRONG_DEFENCE_REASON`); the card prints which clubs
  qualify. Measured on goals against to date (the ledger's team totals,
  teams with 5+ games), it points the other way: the card's unders in games
  between two above-median defences went 0-20 over 6 games (-20.0u at 1u),
  the rest 20-26 (+8.2u); on the main line those games' unders landed 44%
  over 45 games against 46% elsewhere, because the market had already set
  their totals lower (6.03 against 6.32). Wired in on Cooper's word; no
  demonstrated edge either way. The site's Totals call applies the line and
  edge rule only, since the board carries no defence rating.

- **2026-11-12: a weekly upgrade review, and its scorecard (Cooper: "I
  want this to become a weekly task where you analyze the entire model, the
  lineup, and the nhl section of website and you find improvements ... Then
  you auto implement them", then "Go ahead and do a run now").** A routine
  runs it every Tuesday. `scripts/run_weekly_review.py`
  (`nhl_betting_lab.weekly_review`, offline, no credit) reads every card on
  card-feed and the forward ledger and writes `data/outputs/weekly_review.md`
  and `.json`: best bets and units a day, the staked record by market and
  side for the last week and the season (at 1u and at the card's stake), and
  every opinion on the self-learned edge, walk-forward, one bet per wager at
  the best frozen price, split at the median day, a side flagged only with
  20+ wagers losing or winning in both halves. Aggregates only: no price,
  line, book or player. **The first run (ledger 2026-10-06 to 11-11), and why
  nothing on the card moved:** best bets fell from about 15-25 a day to 1-4
  from 2026-10-28, when self-learning began shrinking edges (2 today, 0.25u);
  staked best bets read +19.6u over 324 at 1u for the season (+7.29u at the
  card's stakes), +8.75u over 195 to 10-21, +13.39u over 87 from 10-22 to
  10-27, and -2.52u over 42 since 10-28. Flags: `points` under -30.8u over
  216 (already never listed or staked), `blocked_shots` under -8.8u over 109
  (-8.1% [-25.1%, +9.2%]; the bought card window measured blocks at +7.9%
  over 3,026, and the CLV report's best-bet bar reads blocks' EV at the close
  -6.0% over 86), `shots_on_goal` under +20.9u over 572 (+3.7% [-5.8%,
  +12.7%]). A walk-forward sweep of the prop best-bet bar on the learned
  edge was not monotone (12%: -0.2u over 85; 10%: -5.4u over 157; 9%: +13.5u
  over 213; 6%: +37.4u over 536). Every interval spans zero: **no
  demonstrated edge**, so no bar, side or market moved, and the blocks-under
  and volume leads are read again next week. The model, edge bars, market
  list, staking rule, snapshot, forward ledger and registered test are
  unchanged.

- **2026-11-12: a CLV-scaled stake is rounded to a size Cooper uses (Cooper,
  seeing 0.125u and 0.375u on the card: "what is the .125u and .375u. that
  is never a quantity we discussed", then "just do .15 and .35 instead").**
  `clv_staking.round_stake` turns the tier stake times the 2026-11-10 CLV
  multiplier into 0.15 for 0.125 and 0.35 for 0.375 (his words), anything
  else to the nearest 0.05 and never under 0.05; a tier's own stake (0.5,
  0.25, 0.1) is unchanged. Stakes only: the model, edge bars, market list,
  multipliers, snapshot, forward ledger and registered test are unchanged.

- **2026-11-17: the weekly upgrade's second run changed no money rule; the
  review now says which flagged sides the card already keeps off.** Read
  through settled 2026-11-15 (card-feed's ledger, 48 days; CLV report built
  2026-11-16 22:47 UTC; Layer Scoring of 2026-11-16). Best bets this season
  +23.7u over 339 at 1u, +7.92u at the card's stakes; since 2026-11-10 18
  bets, +1.08u at 1u, -0.62u at stake. The card's best-bet bar beats the
  close 70.8% [63.2%, 77.3%] over 409 rows (183 games), mean CLV +4.10%
  [+1.41%, +6.80%], EV at the close -0.9% [-2.0%, +0.2%]. On the
  self-learned edge (6% prop / 3.5% team, 2026-10-06 to 11-15, split at
  10-26) only `points` under excludes zero, -30.0u over 219 (-13.7%
  [-26.9%, -0.5%]), and it is already never listed or staked; `assists`
  under loses in both halves (-7.3u over 112) and is off too. Leads that do
  not move the card: `goalie_saves` over -24.3u over 147 (30 games; +14.4u
  then -38.6u), `blocked_shots` under -7.9u over 110 for a second week,
  both spanning zero: no demonstrated edge. The Monday scorecard's only
  "cut" is the lineup layer, off since 2026-11-09. So `weekly_review`
  gains an "On the card" column (`card_status`, read from
  `LEAN_EXCLUDED_SIDES` and `STAKE_EXCLUDED_MARKETS`), so a flag on a side
  the card already keeps off is not read as a new lead. Report only: the
  card, snapshot, ledger, model, bars and stakes are unchanged.

- **2026-11-19: the Due List loses goals 20-24, and a Hot List sits beside
  it (Cooper: "where can we gain profit on the DUE list and could we
  investigate the possibility of adding a HOT list like guys who are playing
  super well or on point/goal/assist streaks").** `scripts/run_due_hot_research.py`
  (Due List Tuning run 28 on #491; aggregates only) reads three things.
  **This season's Due List** (forward record, 2026-09-29 to 11-17): 418
  graded, 396 priced, 31.8% hit against 32.2% implied, +32.1u at 1u
  (+8.1%, -18.0% .. +44.4%), +1.16u at the tracked sizes; by category at
  tracked sizes 1+ assist -1.19u (196), 1+ goal +2.03u (109), 1+ point
  -0.58u (34), hat tricks +0.80u (45), 2+ goals +0.10u (12). The 1u profit
  is long prices (+501 or longer +35.2u over 60, 4 hits); every slice's
  interval spans zero but one, -150 to -111 at -39.2% over 23. **The bought
  seasons** (card window, shipped rule, 2,506 wagers, -4.2% [-10.3%,
  +1.8%]): goals 20-24 lost in both, -20.8% over 355 (2024-25) and -16.8%
  over 304 (2025-26), the one band to lose in both and already tagged "lost
  in testing"; goals 25-39 won in both (+7.0% over 353, +4.6% over 293);
  assists 55+ won in both (+9.3%, +9.0%); goals priced +111 to +150 lost
  about 25% in both (116), not acted on (live +15.7% over 53 across all
  categories). **So `THRESHOLDS["goals"]` is 25 and `TIERS["goals"]` drops
  (20, 10).** Regenerated backtest (Due List Tuning run 29 on #491, card
  window, either bar): goals +1.3% over 972 (-8.6% .. +11.5%; +0.3% over
  582 and +2.8% over 390 by season), where 20+ read -6.9% over 1,631;
  points -3.5% over 574 and assists +9.2% over 301 unchanged. No band is now
  "lost in testing". Picked after seeing the data; no demonstrated edge.
  **The Hot List** (`nhl_betting_lab.hot_list`): every streak and last-five
  setting at every floor (Part 3) loses less than the same players at any
  form and none shows an edge. Chosen by the worse season: points 80+ last
  season with 8+ points in the last five, +0.7% over 360 [-6.6%, +7.6%]
  (live this season +1.2% over 141); assists 60+ with 6+ in the last five,
  -0.6% over 382 [-8.0%, +7.1%] (live +11.4% over 101); goals 40+ on a 2+
  game goal streak, -0.9% over 264 [-15.6%, +14.0%] (live -13.6% over 38).
  Streak and last five are counted over regular-season games dressed,
  across the season boundary. Each listed row is the over 0.5 at the best
  staged price (heavy juice flagged, never hidden; "not posted" never
  filled), the puck-drop guard applies, and it is an UNSTAKED list like
  the Due List: a "Hot List" card section after the Due List,
  `data/outputs/hot_list.json` (in gameday-reports), `games[].hot` on the
  board, a "Due & Hot Lists" board view (`smooth_pages` patches), graded on
  `results.json` as `hotList` and on Record as its own "Hot List" group at
  the prop sizes (0.25u, 0.15u at +200 to +500, 0.1u to +1500, 0.05u
  longer), never in the bets' headline. Nothing reaches the card's
  selections, stakes, fingerprint, snapshot, forward ledger or the
  registered test.
  **Same day, Cooper: "separate the due and hot lists in two different tabs
  under props".** The board's Props tab has three tabs: Model props, Due
  List (`#drought`) and Hot List (`#hot`, propView "hot", drawn from
  `games[].hot`), each counting its own players (`web/smooth_pages.py`
  patches; Board stays pinned). The game panel still shows both lists
  together. Site only.
  **Then, Cooper: "dont show me 1+ point if its for more than -150".** A
  1+ point row (market `points`, over 0.5) on the Due List or the Hot List
  priced shorter than -150 is not listed (`drought_rule.POINT_MAX_JUICE`,
  `drop_short_points`, applied in both builders, the count named in the
  list's notes); -150 itself, longer prices, rows with no price posted and
  every other category are listed as before. Unstaked lists only.
  **2026-12-09, Cooper: "for the hot list, also show what point/goal/assist
  streak they are on not just 'x amount in last x games'".** Every Hot List
  row now names his current streak beside the last-five total, on the card
  ("9 points in his last 5, 4-game point streak"; `hot_list.streak_text`,
  `form_text`) and on the site's row, history line and Streak fact
  (`smooth_pages.HOT_ROW`); a streak of 0 reads "no point last game". Display
  only: who is listed is unchanged.

- **2026-11-19, NOT a defect fix: the prop best-bet bar is 10%, not 12%
  (Cooper, after "why do we never get props on the card anymore": "10%").**
  `gameday_card.BEST_BET_PROP_EDGE` = 0.10; the odds-bracket floor
  (`prop_confidence_floor`, now the bracket's shortest price's break-even
  plus 10 points) and the tiers (A from 15%) read it. Why the card had no
  prop best bet on 11-16 to 11-19: since 2026-10-28 self-learning shrinks
  every prop edge toward the price before the bar is read. Replayed on the
  forward ledger (props with a 12%+ edge before learning, 10-20 to 11-18,
  one wager at the best frozen price): 538 fell under the bar after
  learning, 49 failed the odds-bracket floor, 30 the price range, `points`
  or an excluded side, 49 cleared. What cleared lost (-18.2u over 44 at 1u
  from 11-01), and learned edges of 10-12% lost too (-12.4u over 32 from
  11-01). Replayed at the 10% bar with every other gate: about 4.7 prop
  best bets a day over 20 days, 43-49, -9.8u at 1u (-2.9u at tier stakes),
  -5.6u over 11 from 11-05: no demonstrated edge, and on the record more
  plays rather than better ones. Shots on goal this season: best bets
  74-78, -1.0u at 1u (unders 73-69 +4.9u, overs 1-9 -5.9u); unders on the
  learned edge at the 6% bar +20.2u over 640, by week +8.4, +2.0, +1.8,
  -0.4, -2.1. The snapshot is frozen before `build_card`, so the forward
  ledger, population B and the 2027-04-25 test are unchanged; the CLV
  report's best-bet view follows the new bar. The model, the measurement
  bars, the market list and every other gate are unchanged.

- **2026-11-21: every tracked record and the card's stakes move to a 1u
  base; the ladder keeps its shape (Cooper, decision of 2026-11-21: "Change
  the record/profit to reflect 1u risk/to win and quarter kelly sizing based
  off that for the longer odds", then, minutes later, "okay no i meant use
  the due list ladder style pricing but with 1u as the main instead of
  .25u").** No quarter Kelly: the second message replaced it. The rule, one
  ladder everywhere: up to +199, 1u risked on a plus price and enough to win
  1u on a minus price (a push returns 0); +200 to +500 0.6u, +501 to +1500
  0.4u, longer 0.2u. It is the 2026-11-10 ladder times four
  (0.25 / 0.15 / 0.1 / 0.05). Where it lives: the lab's
  `drought_forward.TRACKED_STAKE` / `TRACKED_STAKE_BRACKETS` (the card's Due
  and Hot List "Tracked at" columns and the Monday scorecard), the site's
  `build_site_json.RECORD_STAKE`, `DUE_LIST_STAKE`, `PROP_STAKE_BRACKETS`
  (tracker.json, the four season records under the board, Results, the Due
  and Hot List records, prop best bets) and `web/prop_leans.py`
  (`LEAN_STAKE`, the prop leans record). The card's best-bet stakes keep
  their proportions from the new base: `TIER_UNITS` A 2u, B 1u, C 0.4u
  (were 0.5 / 0.25 / 0.1), still times the CLV multiplier, so a staked row
  reads 3, 2, 1.5, 1, 0.6, 0.5, 0.25, 0.2 or 0.1 and never an odd size.
  **History is restated:** tracker rows are recomputed from each row's own
  price and result every build, and a kept night whose `summary.money` was
  written at another stake (every night before this, which names none) is
  settled again; if that fails its money is scaled to the new stake
  (`restated_money`, exact, since every record was flat at its stake). The
  site's pages read the new stake (`?? 1` fallbacks, Record and Methods
  wording, `web/SCHEMA.md`), and Publish Site's log prints each record's
  units and units risked. Every figure on the site reads four times what it
  did, to within the rounding of each row to 0.01u. **The X card's profits
  do not change** (Cooper, the same evening: "dont change the twitter
  prpfits"). Nothing is bet; the model, the edge bars, the market list, the
  snapshot, the forward ledger and the registered test are unchanged.
  This lab keeps no separate decision log: this entry is the record.

- **2026-11-21, NOT a defect fix: regulation three-way is no longer a lean,
  and no Due or Hot List row shorter than -130 is listed (Cooper: "reevaluate
  totals, leans, the due list, and the hot list so we can begin to try and
  turn that profit into a positive soon").** Every listed pick this season
  was re-graded from card-feed's cards (first card after 12:00 UTC each day)
  against the forward ledger, best price, at the 1u ladder:
  - **Team leans** (the board's per-game lean): 221 reconstructed, -11.2u
    (the site reads -9.4u over 235). Regulation three-way was 105 of them,
    -10.0u, losing in both halves; the ledger's 3.5%+ regulation opinions
    -12.0u over 233 (-3.6u, -8.4u). Without it the leans read -2.6u over
    182. `gameday_card.LEAN_ONLY_EXCLUDED_MARKETS` sends a regulation lean
    to the passes, reason named; a regulation best bet (+8.6u over 25) is
    still staked.
  - **Totals** (the site's -33.9u): about -32.4u of it is boards graded
    before 2026-11-05 on the old projection-against-line call (115-132-3).
    Under the model's-side rule since then it is about level (-2.9u from
    11-05 to 11-10, +3.0u since 11-11), so the rule is unchanged.
  - **Due and Hot Lists** (Due -16.5u over 351 graded, Hot -5.0u over 13):
    rows priced -110 or shorter hit 47.6% against 60.1% implied (42 rows),
    and rows shorter than -130 lost -13.0u over 38. `drought_rule.
    LIST_MAX_JUICE` (-130) now leaves off every category's row priced
    shorter, on both lists (`drop_short_points`); points' -150 is inside it.
    1+ assist is the Due List's largest loss (-12.2u over 161, most of it
    +200 to +300, -11.4u over 49), left as is: its 55+ at 3 setting won in
    both bought seasons.
  - **Prop leans** are positive since the 11-05 and 11-09 changes (+15.8u
    over 647), so unchanged.
  Chosen on the weeks they are scored on, small samples, every interval
  spans zero: **no demonstrated edge.** Leans and lists only: the snapshot,
  forward ledger, population B, the model, the edge bars, the staking rule
  and the registered test are unchanged. Boards already graded keep their
  grading.
- **2026-11-22: a started or finished game keeps our projected winner and
  total on the site (Cooper: "once games have started/ended on the website
  they need to still show what our projected total and the projected winner
  were based off our line calculations").** Site only. Staged prices cover
  games still to face off, so a build after puck drop had no line for a game
  under way and published it with no total, lines or pick.
  `build_site_json.keep_started_projections` gives such a game, when this
  build did not price it, the projection, lines and pick the day's frozen
  board published (`STARTED_GAME_KEYS`; a side's projected goals and win
  chance only where the build has none). On the board (`smooth_pages`
  patches; Board stays pinned) a started game's row reads "Projected: TOR
  58% · 6.4 goals" in place of "Stats: TOR 58%", and its score box prints
  "Our projection: TOR to win (58%), 6.4 total goals" with the goals so far
  and who leads, or, once final, whether the winner was called right. Nothing
  is repriced or graded differently; the card, snapshot and ledger are
  untouched. `tests/test_started_games_keep_their_projection.py`.

- **2026-11-24, NOT a defect fix: goalie saves overs priced longer than
  +110 are neither listed nor staked (the weekly upgrade, under Cooper's
  standing authorization of 2026-11-12).** The third weekly review (ledger
  2026-10-06 to 11-22, 54 day files; CLV report built 2026-11-23 22:57 UTC)
  found saves overs the card's largest leak on the self-learned edge (6%
  bar, -160 to +600, one wager at the best frozen price, 1u): **-40.7u over
  167 in 35 games, -24.4% [-61.5%, +21.1%]**, +12.8u then -53.5u by half,
  and the card's saves-over best bets 0-4 this season. By price: -160 to
  +110 +1.4u over 44; +111 to +150 -9.5u over 23, +151 to +200 -8.7u over
  30, +201 to +300 -11.1u over 35, +301 to +600 -12.8u over 35 (-42.1u over
  123). Over every frozen saves opinion since `SAVES_CONTEXT_FROM` the over
  is calibrated (33.9% landed against 34.8% modelled, 5,723), so the loss is
  selection: by raw edge, population B saves overs at 12%+ landed 20%
  against a 36% price (47). CLV points the other way (population B saves
  bets beat the close 82.7% over 389 rows in 90 games, mean +5.90%
  [-0.18%, +11.99%] family-wise), so this is a judgement on results, not on
  the close. `LEAN_MAX_PRICE[("goalie_saves", "over")] = 110`, each cap
  now naming its own reason (`LEAN_MAX_PRICE_REASONS`); the weekly review's
  "On the card" column names a cap. Chosen on the weeks it is scored on,
  every interval spans zero: **no demonstrated edge.** The snapshot is
  frozen before `build_card`, so the forward ledger, population B and the
  2027-04-25 test are unchanged; the model, edge bars, market list and
  staking rule are unchanged. Also read and left alone: `blocked_shots`
  unders lose in both halves for a third week (-7.4u over 115, -6.4%
  [-22.8%, +10.3%]); `total_goals` overs +67.6u over 331 and `points` overs
  (listed, never staked) +17.8u over 187 win in both halves; best bets this
  season +20.4u over 347 at 1u, -3.34u over 8 since 11-17. No card on
  2026-11-20: every run that day found no regular-season game on the
  schedule or the board (empty slate, not degraded).
  `tests/test_long_saves_overs_are_off_the_card.py`.

- **2026-11-25, NOT a defect fix: home team totals are never leans, a
  game-total over leans only from a 6% edge, and the site's Totals and Leans
  records say how today's rule has done (Cooper: "We have to improve our
  totals and leans in our model and on the website. Find a way").** Every
  lean on card-feed's first card of each day, 2026-09-29 to 11-23, regraded
  on the forward ledger at the card's price and the 1u ladder: 4,343 graded,
  -106.2u (-52.6u over 901 since 11-05). Two team slices lost steadily:
  1. **Home team totals**: -41.6u over 216 (overs -27.0u over 167, unders
     -14.1u over 49), losing in each of three stretches (to 10-21, 10-22 to
     11-04, from 11-05) both ways, while away team totals made +38.5u over
     174. On every settled team-total opinion from 10-22 the model held the
     home over at 46.2% where 44.7% landed and the away over at 44.7% where
     47.0% landed (about 2,400 opinions each, 231 games); home teams won
     49.4% of those games against the model's 53.7% (the price 55.5%).
     `gameday_card.LEAN_ONLY_EXCLUDED_SIDES` sends a home team-total lean to
     the passes, reason named; a home team-total best bet is still staked.
  2. **Thin game-total overs**: the card listed up to six over rungs a game;
     those with an edge under 6% went -10.2u over 328 (losing in two of the
     three stretches, -18.6u and -17.4u over 116 since 11-05), those from 6%
     +39.9u over 146 (+14.1u, +9.7u, +16.1u). `LEAN_MIN_EDGE` lists a total
     over from 6%, the bar the under already had (`lean_only_reason`,
     `lean_bar`). The ledger's one-wager-per-side view does not show the
     split (3.5-6% +31.6u over 213), so this is a judgement on what the card
     listed.
  Replayed together on the card's team leans: -31.0u over 1,288 graded
  (496-740) to +20.6u over 747 (312-413); the removed rows lost -51.6u over
  541 but won +56.4u from 10-22 to 11-04. The board's one lean a game (no
  regulation three-way): -9.2u over 247 (107-126) to +0.4u over 200 (92-98). The site's
  Totals record (the model's side on the main line) is unchanged: replayed
  on the ledger since 10-22 it reads +13.7u over 153, and about -32u of its
  season figure was graded under the projection-against-the-line call
  retired on 11-05. So `web/build_site_json.CURRENT_RULE_FROM` (totals
  2026-11-05, leans 2026-11-25 since the follow-up below) adds `money[key].since` to the season
  record, and the board strip prints "since Nov 5 (current rule): W-L, Xu"
  under Totals and Leans (`smooth_pages.PL`); the season figures are not
  restated. Prop leans (points overs -19.5u over 234, goals overs -11.0u over
  53 since 11-05) showed no edge or price band that held across the
  stretches, so they are unchanged, as are shots unders (+38.8u over 1,059).
  Chosen on the weeks they are scored on, every interval spans zero: **no
  demonstrated edge.** Leans only: the snapshot, forward ledger, population
  B, the model, the edge bars for best bets, the stakes and the registered
  test are unchanged. `weekly_review.card_status` names both.
  `tests/test_home_team_totals_and_thin_total_overs_are_not_leans.py`,
  `tests/test_records_say_how_todays_rule_has_done.py`.
  **Same evening, Cooper: "i dont want to see the old stuff".** The Totals
  and Leans season records now count only nights on or after
  `CURRENT_RULE_FROM` (totals 2026-11-05; leans moved to 2026-11-25, the
  first card built with this rule), wins, losses and units alike, and the
  strip names the day ("· since Nov 5"). Straight up and best bets keep
  every night. Earlier nights stay in the frozen boards and kept nights,
  unread by the board. Site only.
  **Later that night, Cooper: "can we not re-go through the leans. didnt
  want that to start fresh", then "i want the model to have graded the
  total for every game of the season".** Both records keep every night
  again (`CURRENT_RULE_FROM` is empty). The board calls a total on every
  game (`total_side` returns the under whenever it is the better return,
  no longer "none"), and settlement grades every board's total on the
  model's better-return side at its frozen prices (`graded_total_side`):
  the boards frozen with no call (2026-11-11 to 11-25) and before `side`
  existed (to 11-05) included, falling back to the frozen side, then the
  projection, where a board lacks a chance or a price. Every kept night is
  settled again once (`TOTALS_GRADING` = 2). This restates the Totals
  record's history by one rule. Site only: the card's under listing rule,
  the snapshot and the ledger are unchanged.

- **2026-11-25: the Due List's 1+ assist and 1+ point rules are refined,
  not dropped (Cooper: "dont drop either just refine the bar to or expand
  it to where it is profitable").** This season the list's 1+ assist rows
  read -12.42u over 159 and 1+ point -6.03u over 33 (1u ladder).
  `scripts/run_due_list_refine.py` (Due List Tuning run 45531499409) swept
  floor, drought bar and price window and ranked each setting, with 120+
  bought wagers (40+ a season) and 20+ this season, by the worst of
  2024-25, 2025-26 and this season (1u flat, best price). Shipped:
  **1+ point at 60+ points last season, a 2-game drought, priced +120 to
  +200**: +3.2% over 111, +23.0% over 68, this season +11.3% over 21;
  bought pooled +10.7% over 179 (-6.7% to +27.4%), where today's rule read
  -5.4% over 232. **1+ assist at 60+ assists, a 1-game drought, priced
  +100 or longer**: +2.1% over 180, +4.1% over 62, this season +12.9% over
  24; pooled +2.6% over 242 (-11.1% to +17.3%), where 55+ at today's bar
  read +7.5% over 245 but -4.5% this season. The surprise bar no longer
  applies (`SURPRISE_MARKETS` empty); `PRICE_WINDOWS` and
  `outside_price_window` leave a priced row outside its window off the
  list (unpriced rows stay), and the backtest measures only those prices;
  the committed `drought_rule_backtest.json` is regenerated on the new rule
  (Due List Tuning run 45535385454). Picked after seeing the data, every interval
  spans zero: **no demonstrated edge.** Goals and the big-game categories
  are unchanged. Still an UNSTAKED list: the model, the edge bars, the
  market list, the staking rule, the snapshot, the forward ledger and the
  registered test are unchanged, and nights already recorded are not
  rebuilt.

- **2026-11-25: past Due List results count only entries today's bars
  would list (Cooper: "fix the previous results based on those bars").** The
  1+ point and 1+ assist entries recorded under older bars are left out of
  every tracked record: the site's season Due List record, the by-group
  table, tracker.json and each night's results (`build_site_json.
  meets_due_bars`, `DUE_CURRENT_BARS`, pinned to the lab's), and the lab's
  forward report and Monday scorecard (`drought_rule.meets_current_bars`,
  `drought_forward.current_bars_only`). An entry counts only at 60+ points
  last season, a 2-game drought and a price of +120 to +200 (1+ point), or
  60+ assists, a 1-game drought and +100 or longer (1+ assist); one with no
  price is kept, as the list keeps one. Every other category is unchanged.
  Every kept night is settled again once (`DUE_GRADING` = 1). The dated
  lists and the ledger keep every row; only the records count fewer.
  `tests/test_past_due_list_results_meet_todays_bars.py`.

- **2026-11-25, NOT a defect fix: thin moneyline and away team-total under
  leans, and long goals over leans, are off the leans (Cooper: "also find
  more winning numbers for the totals/leans").** Every lean on card-feed's
  first card of each day, 2026-09-29 to 11-23, regraded on the forward ledger
  at the card's price and the 1u ladder, with every rule already in force
  applied (2,649 graded, +90.8u). Three slices lost in each of the three
  stretches (to 10-21, 10-22 to 11-05, from 11-06): moneyline leans under a
  6% edge, -23.9u over 84 (both sides; from 6% +8.1u over 34); away team-total
  under leans under 6%, -13.6u over 36 (from 6% +8.0u over 13); goals over
  leans longer than +150, -16.3u over 135 (31-104; +150 or shorter +0.3u
  over 11). `LEAN_MIN_EDGE` now holds moneyline home and away and team-total
  away under at 6% (each with its reason in `LEAN_MIN_EDGE_REASONS`), and
  `LEAN_ONLY_MAX_PRICE` caps goals over leans at +150; best bets on all of
  them are still staked, and the Due List's goals rows are unchanged.
  Replayed: team leans +34.4u over 582 to +71.9u over 462, prop leans +56.4u
  over 2,067 to +72.7u over 1,932, all leans +90.8u to +144.6u (2,394), every
  stretch positive. The site's Totals record (every game on the model's
  better-return side, main line, from 10-22) reads +9.6u over 231; calling
  the under only at 6%+ on 5.5 or 6.5 would read +13.2u, inside noise and
  nearly "always the over", so it is unchanged. Chosen on the weeks they are
  scored on, small samples: no demonstrated edge. Leans only: the snapshot,
  forward ledger, population B, the model, the best-bet bars and the stakes
  are unchanged. `tests/test_thin_moneyline_and_long_goal_leans_are_off.py`.

- **2026-11-27: the Due List and Hot List are built at 3 AM New York, and
  the site's leans and Due List records read today's rules (Cooper: "We need
  the due list and hot list to be updated at 3am like the college basketball
  portion of the site does now", then "we need the regraded due
  list/leans/totals/etc all updated on the website with correct profits").**
  Site only: the card, snapshot, forward ledger, model, edge bars and stakes
  are unchanged.
  - **3 AM lists.** Publish Site gains a 3 AM slot (primaries `0 20` and
    `0 21` UTC, eleven hours ahead in `wait_for_round.CRON_LEADS`; backups
    `0 23` and `0 0`), and a soft step before the board: when today's
    `drought_list.json` or `hot_list.json` is missing,
    `scripts/build_early_lists.py --check` says so, the step fetches last
    night's results (free NHL API, 8 minutes at most), rebuilds the tables
    and builds both lists from the logs, rosters and schedule. Prices read
    "not posted" until the card replaces both files at about 9:40 AM. It
    writes no dated list, ledger row or snapshot, and leaves a list already
    built for today alone.
  - **Leans.** A lean a past board or card listed that today's card would
    not is shown with its result and left out of the record: team leans
    (`build_site_json.meets_lean_rules`: no regulation three-way, moneyline
    and total-over leans from 6%, total-under leans only at 5.5 or 6.5 from
    6%) and prop leans (`prop_leans.meets_lean_rules`: no points or assists
    unders, points overs to +200, goals overs to +150, saves overs to +110).
    Both pinned to `reports.gameday_card` by
    `tests/test_past_leans_meet_todays_lean_rules.py`; every kept night is
    settled again once (`LEANS_GRADING` = 1). Replayed on card-feed, the prop
    leans record goes from 1,387-1,747, -21.29u, to 945-1,078, +117.2u (1,134
    leans left out). The team-lean figure is read off the next publish. Home
    team-total leans never reached the board. A game whose top lean is left
    out does not take its next-best lean.
  - **Due List.** The season line read the lab's ledger (+7.33u on 124.20u
    risked) and the All results tracker read the frozen boards (38-158,
    -1.26u on 108.40u), which carry a price only where the board published
    one. The tracker's Due List rows now come from the ledger too
    (`due_ledger_tracker_rows`, today's bars applied), so both read the same.
  - **Totals** are unchanged: every game is graded on the model's
    better-return side since 2026-11-25 (`TOTALS_GRADING` = 2), Cooper's
    rule; -29.56u on 434.89u risked on 2026-11-27.
  No demonstrated edge in any of it: the rules were chosen on the weeks they
  are scored on.

- **2026-11-27: a daily points parlay on the card (Cooper: "Make me a point
  parlay with a player from every game on the slate today", "pick a player
  from each game based on how we think the game will go and who may score",
  then "I want this done everyday for however many games are on the
  slate").** `nhl_betting_lab.points_parlay` picks, for each game on
  tonight's slate, the player whose points over 0.5 the card's own
  probability map rates likeliest (the map already carries the ratings, the
  opponent, home ice, form, posted lines and scoring environment), at his
  best staged price, and prints the card section "Points parlay": each leg
  beside the model's projected winner, the combined price (legs multiplied,
  each at its best book), the model's combined chance (multiplied as if
  independent) and the tracked ladder stake. A game with no points price or
  no opinion has no leg and is named; the puck-drop guard applies. It is a
  LIST: nothing in the best bets, leans, passes, stakes, fingerprint,
  snapshot, forward ledger or registered test. No measurement shows a long
  parlay of short prices makes money: it pays the margin on every leg.
  `tests/test_the_card_carries_a_points_parlay.py`.
  **2026-11-28 (Cooper: "i dont want to always take the favorite on each
  team ... if someone is due or you just have a feeling", then "remove
  oveckin from the due list").** In each game a Due List or Hot List player
  with a 45%+ model chance of a point takes the leg (the likeliest of them),
  else the likeliest scorer; each row names why. Alex Ovechkin is off the Due
  List by name (`drought_rule.EXCLUDED_PLAYERS`), named in its notes. Lists
  only; nothing staked or frozen changes.

- **2026-11-29: the award races read what PostHockey's award models read
  (Cooper: "how can we improve the award projections to be as good as
  PostHockey's?"). Site only.** PostHockey's race is public at
  `posthockey.com/api/v1/awards/race` (no account). Three gaps closed, in
  `web/season_sim/award_fit.py` and `awards.simulated_shares`: **goalies
  are in the Hart field** (every club's starter, `HART_GOALIE_SHARE`,
  rated on simulated wins, goals saved above expected and save percentage
  scored among goalies, with a `goalie` flag; Hart ballots for goalies,
  left out of the fit until now, are matched); **a longer voting record**
  on every award but the Calder (`HISTORY`: votes two to five seasons back,
  seasons with votes in the last three, won last season, wins on file,
  from `award_voting.csv` via `vote_history`); and **more of what voters
  read**: assists and plus-minus for the Norris, plus-minus, faceoffs taken
  and penalty-kill share of ice time for the Selke, goals a game for the
  Hart. Each award is fitted twice, on `BASE_FEATURES` and on everything,
  and the lower held-out loss is the fit, used only when it also beats the
  old hand-set weights held out; `votedFit` and the Season Sim log name the
  variant and both losses. MoneyPuck tables are now fetched for Hart ballot
  seasons too. `docs/posthockey_gap_list.md` lists what still differs.
  No card, snapshot, ledger, model or stake changes.
  `tests/test_award_races_match_the_reference_models.py`.

- **2026-11-29: the Selke is pushed furthest (Cooper: "selke is the most
  important one to me"). Site only.** A third Selke model
  (`award_fit.FULL_EXTRA`) adds 5v5 shot attempts against with him on the
  ice against his teammates (`ca_rel`), ice time away from the power play
  (`toi_no_pp`) and his share of own-end shift starts (`dzone`), all from
  MoneyPuck's free tables; it is used only if it beats the extended model on
  held-out ballots and names at least as many winners. Quality of
  competition has no free table back to 2010-11 and is not read. The Selke
  tracker weighs the simulated model at 0.65, the one book at 0.25 and the
  preseason poll at 0.1 (`awards.SIM_WEIGHTS_BY_AWARD`), because that book
  had not moved a line in weeks and still led with a player who had not
  played. And the page says how often the model's leader at this point of
  past seasons went on to win (`award_fit.leader_record`, the season so far
  rebuilt from the NHL's by-date reports, `fetch.fetch_to_date`; MoneyPuck's
  on-ice numbers are whole seasons only and count as average there). No
  card, snapshot, ledger, model or stake changes.
  `tests/test_the_selke_reads_what_its_voters_read.py`.

- **2026-11-30: the Selke race shows each player's numbers (Cooper: "include
  them on the website so people can see why a certain player is leading").
  Site only.** Each Selke row on the Season page carries `selkeStats`
  (`awards.selke_numbers`): this season alone, not blended, his plus-minus,
  5v5 goals saved against teammates per 82 games, 5v5 shot attempts against
  an hour on against off, penalty-kill minutes, minutes off the power play,
  own-end start share, takeaways less giveaways, hits and blocks (shown, not
  read by the model), his Selke voting record, and each number's rank among
  the ten listed. The page prints one plain line under the name and stars a
  top-3 number. No card, snapshot, ledger, model or stake changes.
  `tests/test_the_selke_race_shows_its_numbers.py`.

- **2026-12-01: the points parlay learns from results (Cooper: "make sure
  the points parlay is learning from past results and adjusting").** Two
  parts, refitted every card (`points_parlay.learn`). (1) Each leg's chance
  is the model's points over 0.5 chance recalibrated on every settled points
  over 0.5 opinion in the forward ledger: logit(hit) = a + b x logit(model) +
  c x logit(price's implied chance), ridge-pulled (10) toward the model
  alone, the model standing under 200 settled opinions
  (`fit_leg_calibration`); it reads the model's own chances, before
  self-learning. Through 2026-11-30 (9,982 opinions) b 0.26, c 0.89: where
  the two disagree the price has been right. Walk-forward on the ledger,
  refit before each day, top chance per game: the learned chance's pick hit
  76.7% of 232 legs to 11-07 and 69.8% of 159 after, the model's 70.7% and
  65.4%, so it holds in both halves; the market's own favourite hit 73.7% and
  67.3%. (2) Every leg is recorded (`data/processed/points_parlay/<day>.csv`,
  first card of the day stands; 11-27 to 12-01 read off card-feed's card
  history into `data/points_parlay/seed.csv`), graded on the ledger, and each
  reason (Due List, Hot List, likeliest scorer) scales its legs' chances by
  (hits + 15) / (recalibrated expected hits + 15), held to 0.85-1.15
  (`fit_reason_factors`); a Due or Hot leg is preferred only when its scaled
  chance clears 45%. The card's table adds a Chance column beside Model and
  prints the record and factors. Record through 11-30: parlays 0-4, legs
  15-13 (54% against 69% the model gave). Learned chances favour shorter
  prices, so the combined price falls. No demonstrated edge: a long parlay
  pays the margin on every leg. Still a LIST: nothing staked, frozen or in
  the forward ledger; the model, edge bars and staking rule are unchanged.
  `tests/test_the_points_parlay_learns_from_results.py`.

- **2026-12-01: stars the books will not parlay at 1+ point are priced at
  2+ (Cooper: "i was only able to get 1.5 point lines for robo, mcdavid, and
  eichel", "just keep that in mind for the future that thats how it usually
  is").** `points_parlay.ONE_POINT_UNPARLAYABLE` (Connor McDavid, Jason
  Robertson, Jack Eichel) never take a points over 0.5 leg. Each is priced
  at his best points over 1.5, on the learned chance (the same calibration
  and reason factor), and takes his game only when chance x decimal price
  beats the leg the game would otherwise have; the card prints "(2+ points)"
  beside him. Legs carry a `line`, and grading reads the ledger at that
  line. `data/points_parlay/as_bet.csv` records legs Cooper bet at another
  line (2026-12-01: those three at 1.5); their price and model chance are
  read off the ledger's frozen best price at that line. The calibration is
  fitted at 0.5 and applied to 1.5 unchanged, an assumption, not a
  measurement. Still a LIST: nothing staked, frozen or in the forward ledger.

- **2026-12-03: GitHub starts crons early too, and the morning odds have
  backups (Cooper: "Need to have multiple back up plans each morning before
  7am so we make sure odds are up").** At 6:50 AM the site showed today's 12
  games with no prices. Publish Site's 7 AM backup cron ("55 3") started at
  03:18 UTC, 37 minutes BEFORE its cron time; `wait_for_round.round_for`
  assumed a run never starts early, read the cron as yesterday's, found that
  round past and published at 10:18 PM New York with the previous day's
  board (the "55 2" cron started 92 minutes early too, and both 11-hour
  primaries never ran). Gameday Refresh's "30 5" backup started at 05:21 for
  05:30 and stood down as yesterday's 13:50 slot. Then the build after that
  stood-down Gameday run asked no odds, since a Gameday-started publish
  assumed the run had staged today's prices. Three fixes: a cron time up to
  `wait_for_round.EARLY_START` (3 hours) after now is today's; a
  Gameday-started publish asks the bulk team markets when the staged featured
  prices hold no game of today's (`scripts/site_odds_check.py staged`); and
  **Site Odds Watch** (`site-odds-watch.yml`, cron every half hour, acting 3
  AM to noon New York) reads the live board (`site_odds_check.py live`) and,
  when it is not today's or a game still to face off has no moneyline,
  dispatches Publish Site (about 6 credits a dispatch, at most one per 20
  minutes). It reads no secret. Re-published by hand at 11:52 UTC: 12 of 12
  games priced. No card, snapshot, ledger, model or stake changed.

- **2026-12-03: no 1.5-line player and nobody out takes a parlay leg
  (Cooper: "bo horvat isnt playing and dont include guys whose typical point
  line is 1.5", then "kaprizov, celebrini, hughes all 1.5 guys ... keller
  too").** Replaces the 2026-12-01 rule that priced such stars at 2+ points.
  `points_parlay.ONE_POINT_UNPARLAYABLE` (McDavid, Robertson, Eichel,
  Kaprizov, Celebrini, Jack Hughes, Keller) never take a leg, and neither
  does anyone whose best points over 0.5 is -175 or shorter
  (`ONE_POINT_SHORTEST`, Cooper's word, not measured). With tonight's Daily
  Faceoff capture (`tonight_availability`), a player listed with an injury
  status, on injured reserve or as a game-time decision is out, and so is
  one missing from his club's posted lines when both clubs posted 16+
  skaters. The card names who was kept off. A day already recorded holding a
  player now ruled out is replaced by the corrected parlay
  (`record_legs(ruled_out=)`). Still a LIST: nothing staked, frozen or in
  the forward ledger.

- **2026-12-03, later: a player Cooper says is out is out, whatever the
  posted lines say.** The 15:37 ET rebuild still put Bo Horvat in the
  parlay: Daily Faceoff had him on the Islanders' posted lines at 19:51
  UTC. `data/points_parlay/out.csv` (date, player, reason) now names
  players reported not playing; `tonight_availability` reads it before the
  capture and rules them out even when they are on the posted lines, and
  with no capture at all. Still a LIST: nothing staked, frozen or in the
  forward ledger.

- **2026-12-04, NOT a defect fix: blocked-shots unders priced longer than
  +100 are neither listed nor staked (the 72-hour upgrade, under Cooper's
  standing authorization of 2026-11-29).** The review read card-feed's
  forward ledger through settled 2026-12-02 (`run_weekly_review.py`, 207,141
  wagers scored on the self-learned edge; 6% prop / 3.5% team bar, -160 to
  +600, one wager at the best frozen price, 1u, split at 2026-11-03).
  `blocked_shots` unders were flagged losing in both halves for the fourth
  review, -8.4u over 118 (-7.2% [-23.8%, +8.8%]); the plus-money ones
  carried it, **-12.1u over 45 in 31 games, -26.9% [-53.0%, -0.0%]**, -7.1u
  over 31 then -5.0u over 14, while +100 and shorter made +3.7u over 73
  (+5.0% [-15.6%, +24.9%]). `LEAN_MAX_PRICE[("blocked_shots", "under")] =
  100`, with its reason, and the site's prop-leans record applies the same
  cap (`web/prop_leans.MAX_PRICE`). Read and left alone: saves overs still
  lead the losses (-31.6u over 182) but all of it is past the +110 cap set
  on 11-24 (+110 and shorter +1.8u over 51); goals overs past +150 (already
  off the leans) -20.4u over 137; the layer scorecard's "last-five team
  form, props" costs -106.8u in population B in both halves but adds +23.9u
  to the staked bets, so its rule keeps it. Best bets this season +26.5u
  over 354 at 1u (+12.5u at the card's stakes), +4.1u over 5 since 11-27.
  Site records (Publish Site run 47222228073): picks +10.96u, leans +2.38u,
  totals -26.88u, straight up +0.97u, Due List +23.41u. Chosen on the weeks
  it is scored on, the interval only touches zero: no demonstrated edge.
  The snapshot is frozen before `build_card`, so the forward ledger,
  population B and the 2027-04-25 test are unchanged; the model, edge bars,
  market list and stakes are unchanged.
  `tests/test_long_blocked_shots_unders_are_off_the_card.py`.

- **2026-12-07: the points parlay is tracked with its own record and profit
  (Cooper: "i want you to start keeping track of the points parlay
  profit/record and learn from each night/legs's success/failures").**
  `points_parlay.parlay_nights` grades each recorded night as one parlay:
  lost on any lost leg, pending while a leg is unsettled and none lost, a
  void leg dropping out as books settle it, at the combined price of the
  legs that stood and tracked on the 1u ladder (a minus price risks what
  wins the stake, as every site record does). `parlay_record` adds units,
  units risked and the nights; the card's learning block prints the record
  with its profit and the last 10 settled nights. Publish Site adds one
  tracker row a settled night (`build_site_json.parlay_tracker_rows`,
  group `parlay`, read from the lab's recorded legs and forward ledger), and
  the Record page shows it as its own "Points parlay" card and filter, kept
  out of the model-bets headline like the Due and Hot Lists. The learning
  already reads every settled leg (each reason's factor) and every settled
  points-over-0.5 opinion (the calibration). Rebuilt from card-feed's card
  history and ledger, 2026-11-27 to 12-06: parlays 0-10, -3.80u on 3.80u
  risked (0.2u-1u a night), legs 42-32 (56.8%) against 61.9% the chances
  gave and 63.9% the prices implied. No demonstrated edge: a long parlay pays
  the margin on every leg. Still a LIST: nothing staked, frozen or in the
  forward ledger; the model, edge bars and staking rule are unchanged.
  `tests/test_the_points_parlay_is_tracked_with_its_profit.py`.

- **2026-12-07, NOT a defect fix: missing players move the team picks
  again, and every game page shows live lines (Cooper: "i want us to start
  including live-up-to-date lines on each game preview for the website",
  "and it turn that should be affecting the models picks like the lightning
  are missing tons of players", then "hagel also out and cernak and
  cirelli").** Three parts.
  1. **The team lineup layer is back on** (`lineups.TEAM_LINEUP_LAYER_ON =
     True`), against the 2026-11-09 Layer Scoring cut (-20.6u over the 88
     wagers it changed, both halves; every interval spans zero: no
     demonstrated edge either way). Tonight's dressed skaters against the
     club's usual eighteen move its attack and defence again, clamped as
     before (attack 0.85-1.10, defence 0.90-1.10). The morning run had TBL
     at attack x0.904, not applied, with Kucherov and Hedman off the posted
     lines.
  2. **A player Cooper reports out counts in the team layer too.**
     `tonight_lineups(..., reported_out=)` drops the players
     `data/points_parlay/out.csv` names for the day from the posted lines
     before anything is read, so they get no prop opinion and count as
     missing in the club's attack and defence even while Daily Faceoff
     lists them (`points_parlay.reported_out_aliases`, one list for the
     parlay and the card). 2026-12-07: Kucherov, Hedman, Hagel, Cernak and
     Cirelli.
  3. **Live lines on the game pages.** Each priced game on the board
     carries `liveLines` (`build_site_json.live_lines`): the best price and
     book for each side of the moneyline, the main puck line and the main
     total, from the staged featured (bulk) prices alone, and `updatedAt`,
     their newest fetch time. `Game.dc.html` shows them under "Live lines"
     with "Updated N min ago" and re-reads the board every two minutes.
     Site Odds Watch now also runs from noon to midnight New York
     (`site_odds_check.py fresh --max-minutes 30`): while a game is still
     to face off and the newest lines are 30 minutes old or more, it starts
     Publish Site, which asks the bulk team markets (about 6 credits). About
     two rebuilds an hour until the last puck drop, roughly 120 credits a
     game day, about 3,600 a month; Cooper's request is the approval for
     this scheduled spend. The board shows the card's best price and book,
     as it already did: no line history or capture reaches the site.
  The re-prices at 20:30 and 22:30 UTC already re-fetch the slate and move
  each opinion with the books since the morning (`price_movement`), and they
  now carry the lineup layer. The snapshot is frozen from the same priced
  frame, so the team opinions the forward ledger records from this card
  carry the lineup layer again, as before 2026-11-09; `TEAM_RATINGS_FROM`
  is not moved (Cooper's call to set aside). The edge bars, market list and
  staking rule are unchanged. `tests/test_game_pages_show_live_lines.py`,
  `tests/test_tonights_lineups_reach_the_card.py`.

- **2026-12-08: every game page shows each club's lines, and the Record
  page ranks the points parlay's players (Cooper: "see i meant like team
  lines like for playing like Line 1 thru Line 4, the D pairs, and
  powerplay pairings", then "make sure that in the record page we can see
  which players [are] treating us the best in these parlays and vice
  versa").** Site only. `build_site_json.read_lineups` reads tonight's
  newest Daily Faceoff capture (`data/processed/line_combinations/<day>.csv`)
  into each club's forward lines (LW-C-RW), D pairs, power-play units and
  who is out or a game-time decision; a player in `data/points_parlay/out.csv`
  that day is off the lines and listed as out. The board carries it as
  `games[].lineup` and `Game.dc.html` shows it under "Lines tonight" with
  how long ago it was read. Publish Site now runs
  `capture_line_combinations.py` on every build (free, soft, 4 minutes), so
  Site Odds Watch's half-hourly rebuilds keep the lines current until puck
  drop. The 2026-12-07 betting-odds section is renamed "Live odds". Each
  parlay tracker row carries `legRows` (every settled leg: player, result,
  the leg alone at its own price on the 1u ladder), and the Record page
  shows "Carrying our parlays" / "Sinking our parlays" (players with 2+
  legs) and a searchable "Points parlay legs by player" table. Nothing is
  bet; the card, snapshot, ledger, model, edge bars and stakes are
  unchanged. `tests/test_game_pages_show_team_lines.py`,
  `tests/test_record_shows_parlay_players.py`.

- **2026-12-08: six improvements to the model and the site (Cooper: "all
  6", on a list of six proposals).**
  1. **A 3-leg points parlay is tracked beside the full one.** The full
     parlay was 0-10 (-3.80u) through 2026-12-06, legs 57% against 62%
     expected. `points_parlay.short_legs` / `short_parlay` take each night's
     three highest learned-chance legs (`SHORT_LEGS`); the card prints the
     short version under the parlay and its record in the learning block,
     and the site tracks it as group `parlay3` ("3-leg parlay" on Record),
     graded back to 2026-11-27 from the recorded legs. A list, not a bet.
  2. **The starting-goalie layer is off the team prices, NOT a defect fix**
     (`team_ratings.TEAM_GOALIE_LAYER_ON = False`). Layer Scoring run
     48080447467 (settled live picks 2026-10-22 to 12-06): taking it out
     improved population B by 35.3u over the 336 wagers it changed (halves
     +2.9u / -38.2u) and the staked bets by 6.4u; the 2026-11-09 run read
     -29.6u (+2.9 / -32.6). The pre-registered rule keeps a layer that does
     not lose in both halves; Cooper's "all 6" approved a proposal that said
     a layer that keeps losing comes off, and this one lost in the later half
     both times. Every interval spans zero: no demonstrated edge either way.
     The starter still picks the strong defences (the game-total under
     check) and still decides the saves stake. The same run read the lineup
     layer at -20.6u over 88 (its verdict "cut"), but those are the
     2026-10-26 to 11-08 wagers again: the layer was off from 11-09 to 12-07,
     so it has no new evidence, and it stays on at Cooper's 12-07 word.
     Last-five team form lost -26.5u over 513 (halves +10.6 / -37.1) and is
     kept by the rule.
  3. **Totals: checked, nothing changed.** On the forward ledger's main line
     (the over price nearest even), the model's over chance tracks the
     market in every stretch (10-01 to 10-27 0.498 vs 0.504, 190 games;
     10-28 to 11-10 0.493 vs 0.502, 94; 11-11 to 11-24 0.507 vs 0.504, 93;
     11-25 to 12-07 0.494 vs 0.505, 100), so the projections are not running
     low; scoring has cooled (6.19 goals a game since 11-25 against a 6.41
     line) and overs went 41%. The model's better-return side at the best
     price, 1u: -28.4u over 485 for the season, -11.6u over 332 from 10-22,
     -18.1u over 100 since 11-25 (overs -15.9u over 69). Edge floors lose
     less but none holds in both halves from 10-22 (2%+: +2.3u / -6.8u; 6%+:
     +4.9u / -5.5u). The site keeps grading every game (Cooper, 2026-11-25);
     the card's under rule is unchanged.
  4. **Game pages say who is missing and what it does.** The card writes
     `team_lineups` (club, the attack and defence multipliers applied, recent
     regulars not on tonight's lines) to `gameday_card.json`; the site
     publishes `games[].missing` (`card_lineup_impact`, percent changes) and
     Game.dc.html shows "Who's missing, and what it does" with the lineup
     step's net move in the win chance.
  5. **Changed lines and goalies are flagged.** `read_lineups` compares each
     club's newest Daily Faceoff read with the day's first
     (`lineup_changes`: line or pair moves, newly out, back in, PP1 changes);
     `flag_changes` adds a starting goalie different from the day's frozen
     board's, for games still to face off, as `games[].changes`. The game page
     shows "Changed since this morning"; the board's row reads "Lines
     changed" (a `smooth_pages` patch; Board stays pinned).
  6. **The Record page carries the closing-line record.** `clv_by_market.json`
     gains `best_bar` (the card's best-bet bar overall: wagers, games, beat
     rate and mean CLV with their intervals), and the site publishes it as
     `tracker.json`'s `closingLine`, one plain line under the headline.
     Counts and rates only, never a price, line or book.
  The snapshot is frozen before `build_card`, so the forward ledger and the
  2027-04-25 test see team opinions without the starter from the next card
  (`TEAM_RATINGS_FROM` is not moved). The edge bars, the market list and the
  staking rule are unchanged. `tests/test_all_six_improvements.py`.

- **2026-12-08, later: five more (Cooper: "all 5").** Measured on card-feed's
  forward ledger through settled 2026-12-06, one wager at the best frozen
  price, 1u; every interval spans zero: **no demonstrated edge** in any of it.
  1. **Last-five team form is off the team markets, NOT a defect fix**
     (`team_ratings.TEAM_FORM_LAYER_ON = False`; `apply_xg_ratings` divides
     the ratings file's `form` back out, so the card, the site board and The
     Lineup's projections all read the ratings without it, and the breakdown's
     form step reads zero). Layer Scoring gained `PARTIAL_LAYERS` (form at
     half and a quarter); on the PR's run 48089744832 (team markets frozen
     2026-10-22 to 12-06, with the goalie layer still on) population B read
     -6.7u over 615 with full form, +5.3u over 535 at half, -5.7u over 555 at
     a quarter and +19.7u over 594 without; taking it out gains 26.5u over the
     513 wagers it changes (halves +10.6 / -37.1) and 4.9u on the staked bets.
     The pre-registered rule keeps it (it helped the first half); Cooper's
     "all 5" approved a proposal that said a layer that keeps losing comes off.
     Props keep their own last-five form (+21.0u on the staked bets).
  2. **The scoring environment reads two weeks, NOT a defect fix**
     (`scoring_env.ENV_DAYS` 21 to 14, `ENV_SHRINKAGE_GAMES` 150 to 75).
     Weekly league scoring this season: 6.47, 5.96, 6.94, 5.94, 6.31 goals a
     game from 11-02. Replayed on game totals from 10-22 (each frozen chance
     inverted to a Poisson mean and scaled by the faster reading over the old
     one, every rung): at the 6% bar +17.5u over 202 against +6.2u over 200,
     better in both halves (split 11-20); at the 3.5% bar +16.1u over 646
     against +12.1u over 581, worse in the second half. Earlier seasons said a
     three-week move carries little into the next two weeks (2026-11-10
     entry), so this chases more noise as well as more signal.
  3. **The points parlay prefers legs priced -130 or shorter**
     (`points_parlay.ONE_POINT_LONGEST`): among a game's plain legs one at
     -130 or shorter wins; a Due or Hot List reason still comes first, and a
     game with no such leg keeps its best one, so every game still has a leg.
     Walk-forward on the ledger, 2026-10-14 to 12-06, top learned chance per
     game: full parlay -34.2u against -47.6u at 1u a night (halves -17.7 /
     -16.5 against -22.6 / -25.0), 3 legs -11.9u against -17.9u. Every version
     lost: legs hit 57.8% against 60.2% implied, and a 2-leg parlay lost least
     (-7.4u over 52 nights). Opposing goalies could not be tested from saved
     data.
  4. **Self-learning on the staked bets: checked, unchanged.** Walk-forward
     from 10-22 at the 10% prop / 9% team bar: learned -13.2u over 213,
     raw +12.5u over 710, but raw lost the first half (-4.2u) and blends in
     between were not monotone (75%: -17.5u, 50%: -28.5u, 25%: -20.0u), while
     population B reads +5.5u learned against -62.6u raw. No setting holds in
     both halves, so nothing moved.
  5. **"Tonight at a glance" on the board** (site only, a `smooth_pages`
     patch; Board stays pinned): one line per game still to face off, best
     bets first: the game's best bet or lean with its price, the side the
     stats favour with its win chance, and "lines changed" or up to two
     players out per club, each linking to its game page.
  The snapshot is frozen from the same priced frame, so team opinions the
  forward ledger records from the next card carry no team form
  (`TEAM_RATINGS_FROM` is not moved). The edge bars, market list and staking
  rule are unchanged. `tests/test_five_more_improvements.py`.

- **2026-12-08, evening: five more (Cooper: "how else can we improve",
  then "all", then "just keep coming up with ideas and keep improving").**
  Replayed on card-feed's forward ledger through settled 2026-12-06, one
  wager at the best frozen price, 1u; every interval spans zero: **no
  demonstrated edge** in any of it.
  1. **A suggested 2-leg points parlay** (`points_parlay.TWO_LEGS`): each
     night's two legs with the highest learned chance, printed on the card
     above the 3-leg version and tracked on Record as group `parlay2`
     ("2-leg parlay"), graded back to 2026-11-27. Walk-forward, 2026-10-14
     to 12-06, 52 nights at 1u: 2 legs -7.4u (17 won; -5.8u / -1.5u by
     half), 3 legs -12.9u, the full parlay -42.7u. Every version still loses
     (legs hit 59.6% against 61.7% implied). The full parlay is still listed.
     A list, not a bet.
  2. **The site calls a game total only at a 4% edge**, from boards of
     2026-12-09 (`build_site_json.TOTAL_CALL_MIN_EDGE`, `TOTAL_CALL_FROM`):
     the better side's expected return at the best price must reach 4%,
     else the board shows no call and that game is not graded. Main lines
     2026-10-22 to 12-06: every game -12.6u over 332 (+0.7u / -13.3u, split
     at 11-15); at 4% -0.8u over 164 (+0.4u / -1.2u). Earlier nights keep
     Cooper's 2026-11-25 every-game grading (`graded_total_side(total,
     day)`), so no past record moves. Site only; the card's total rules are
     unchanged.
  3. **The goalie layer is scored per market** (`run_layer_scoring.py`
     adds `goalies|moneyline` and `goalies|total_goals`), to ask whether
     tonight's starter helps the totals alone (it came off the team prices
     earlier today on the two together). It does not: Layer Scoring run
     48096686651 (team markets frozen 2026-10-22 to 12-06) reads the goalie
     layer costing game totals 43.0u in population B over the 296 wagers it
     changed (halves +4.0 / -47.1) and 5.4u on the staked bets, while on the
     moneyline it added 7.7u over 40 (69 bets, too few). It stays off the
     team prices; nothing moved.
  4. **What a moved price costs, on Record** (`price_moved_record`,
     `tracker.json`'s `priceMoved`): every graded best bet carrying a "bet
     down to" price, its units at the card's price against the same result
     at that floor, the most a moving price could have cost. Counts and units
     only, no book or line.
  5. **The lineup layer is re-checked on 2026-12-21** (a scheduled task in
     the WEEKLY UPGRADES thread). Layer Scoring takes `--window-from` (and a
     `window_from` dispatch input), so it can score only wagers frozen since
     the layer came back on 2026-12-07.
  The model, the card's selections and stakes, the snapshot, the forward
  ledger and the registered test are unchanged.
  `tests/test_next_five_improvements.py`.

- **2026-12-08, later: a "Last night" recap on the card, a home and away
  table in the 72-hour review, and two ideas tested and dropped (Cooper:
  "just keep coming up with ideas and keep improving").** Report only: no
  price, selection, stake, snapshot, ledger row, model or bar moves.
  1. **"Last night" at the top of the card** (`nhl_betting_lab.last_night`,
     `GamedayCard.last_night`): each best bet the previous card day listed
     (the first card to list it, as `pick_timing` counts), in plain words
     ("Anaheim Ducks to win"), with its price, the card's stake, its result
     and units at that stake, then the season's best-bet line. Results come
     from the forward ledger and, for a pick it does not hold yet (last night
     settles after the card), from the box-score logs by the ledger's rules;
     a game not final reads "not settled yet". "Render the card" fetches
     card-feed first (soft: no history, no recap). Read off card-feed and the
     ledger through 2026-12-07: no best bets on 12-06 or 12-07; season
     181-174-4, +14.38u at the card's stakes.
  2. **Home and away in the weekly review** (`weekly_review.venue_trends`):
     team picks above the 3.5% bar on the self-learned edge, game totals and
     the draw left out, by the side of the ice they back. Through 2026-12-07
     (warm-up a week from 10-22): away **+95.1u over 306 wagers in 132 games,
     +31.1% [+8.1%, +52.4%]**, winning in both halves (+30.2u / 68, +64.8u /
     238); home -35.5u over 289, -12.3% [-37.8%, +15.2%] (+5.5u / 154,
     -41.0u / 135). The away interval excludes zero but is uncorrected and
     was found after looking, so it is a lead, not an edge; the card's
     self-learning already fits each side apart. Home teams won 41.6% of
     ledger moneylines from 11-08 to 11-22 and 47.2% since, against about
     54% priced.
  3. **Tested and dropped.** Points parlay legs by the game's main total
     (5.5 to 7.0; legs priced 55%+, by three stretches from 10-22) and game
     total overs by line: no slice held in all three stretches, so nothing
     changed.
  `tests/test_last_night_and_venues.py`.

- **2026-12-09: last night's points parlay is on the card's "Last night"
  recap (Cooper: "okay keep going").** Report only. Under the best bets and
  the season line, `last_night.parlay_recap` grades the last recorded parlay
  night before today (`points_parlay.load_legs`): each leg on the forward
  ledger's points row, else the box-score logs by the ledger's rules
  (`pick_timing._settle_from_logs`), never guessed. It prints the full
  parlay's result at its combined price and the tracked 1u-ladder stake,
  how many legs hit, who missed, and the 2-leg and 3-leg versions the card
  suggests. Read off the seed and card-feed's ledger, 2026-12-01: the
  9-leg parlay at +26665 lost (7 of 9; Robertson and Eichel missed), the
  2-leg (-104) and 3-leg (+199) versions won. Also read and left alone: home
  moneylines this season, model 53.9% against the de-vigged price's 53.2%
  and 51.3% landed over 485 games (no demonstrated bias); assists overs on
  the learned edge +21.8u over 103, winning in both halves (+21.1%
  [-7.2%, +50.0%]): no demonstrated edge, so no bar moved. No price,
  selection, stake, snapshot, ledger row, model or bar changed.
  `tests/test_last_night_and_venues.py`.

- **2026-12-09: "price gone" on the site, last night's Due and Hot Lists on
  the card, and two lean changes tested and not made (Cooper: "all 4").**
  Replayed on card-feed's forward ledger, 2026-10-06 to 12-07, on the
  self-learned edge (one wager at the best frozen price, 1u, -160 to +600,
  split at 11-06). A change was to ship only if the slice it removes lost in
  both halves (or the slice it adds won in both).
  1. **Home leans at a 6% edge: not made.** Moneyline home leans already
     need 6%, and home team totals and regulation three-way are not leans,
     so it would only touch puck-line home leans: 3.5-6% -8.5u over 19
     (-8.7u, then +0.2u over 6). It does not lose in both halves, and the
     moneyline's home side reads the other way (3.5-6% +5.4u over 26, 6%+
     -5.5u over 24). Unchanged.
  2. **Assists overs from a 3% lean bar: not made.** Overs between 3% and
     6% read +30.2u over 527 (+5.7% [-7.0%, +19.0%]) but +39.6u then -9.4u
     by half, and -21.0u over 71 since 11-23. Only the +200 to +600 slice won
     in both halves (+45.2u over 226; +35.1u, +10.1u), found by slicing after
     looking, and it lost -7.1u over 24 since 11-23. The bar stays at 6%;
     assists overs from 6% read +21.8u over 103 (+21.1% [-7.2%, +50.0%]).
     No demonstrated edge either way.
  3. **"Price gone" on the site.** Each board pick carries `priceNow`, the
     best price the staged featured (bulk) lines offer now on its own
     market, side and line (`build_site_json.pick_price_now`; moneyline,
     puck line and game total only), and `priceGone` when that is worse than
     the card's "bet down to" (`price_gone`, as decimal odds). The game page
     prints "now X" or "price gone, now X" beside the pick, and the board's
     row and "Tonight at a glance" read "Price gone", until puck drop. The
     site rebuilds every half hour before puck drop (Site Odds Watch), so it
     follows the books through the day. Props have no live price on the
     site and carry neither field.
  4. **Last night's Due List and Hot List on the card's "Last night"
     recap** (`last_night.list_recap`, `render_list`): the last list
     recorded before today, each row graded by the Due List ledger's own
     rules (`drought_forward.grade_row`, split out of `settle_lists`
     unchanged), the hits named, and units at the tracked sizes; a game not
     final reads "not settled yet". The Due List counts only rows today's
     bars would list. The Hot List is now recorded each card day to
     `data/processed/hot_list/<day>.csv` (first listing stands, carried in
     gameday-state; `record_list(dirname=, ledger_filename=None)`), so its
     recap starts with the first night recorded.
  Report and site only: no price, selection, stake, snapshot, ledger row,
  model or bar moves.
  `tests/test_a_moved_price_reads_price_gone.py`,
  `tests/test_last_night_and_venues.py`.

- **2026-12-09, NOT a defect fix: away best bets are staked half again,
  shots-on-goal unders are listed from 5%, prop best bets read "price gone"
  on the site, and the card names late scratches (Cooper: "all 4").**
  Replayed on card-feed's forward ledger, 2026-10-06 to 12-07, on the
  self-learned edge (one wager at the best frozen price, 1u, -160 to +600,
  split at 11-06); a change ships only if it holds in both halves.
  1. **Away team best bets x1.5** (`gameday_card.away_multiplier`,
     `AWAY_STAKE_MARKETS` moneyline, puck line and team total): away sides
     at 9%+ made +21.6u over 24 in 15 games, +89.8% [+49.6%, +122.2%]
     game-clustered, uncorrected (+6.0u over 5, +15.5u over 19); home sides
     -9.1u over 27. It multiplies the CLV multiplier, held to
     `AWAY_STAKE_CAP` (2.0), and the row's stake reason names it. **Not
     made:** a lower moneyline away lean bar (3.5-6%: +1.2u over 48, -3.0u
     over 3 then +4.2u over 45).
  2. **Shots-on-goal unders listed from 5%** (`LEAN_BAR_OVERRIDES`): 5-6%
     made +38.1u over 326 in 227 games (+11.7u, +26.4u; +12.7u over 62
     since 11-23), interval +0.3% to +23.0%; 3-5% did not hold (4-5% lost
     in both halves, -23.0u over 426). Never staked below the best-bet bar.
  3. **"Price gone" for prop best bets** (site only):
     `build_site_json.prop_price_now` reads the best price the staged
     per-event fetch (`player_props_staging.csv`: the morning card or the
     20:30 / 22:30 UTC re-price) offers on each prop best bet's own player,
     market, side and line, as `props.rows[].priceNow` / `priceGone`; the
     board reads "Now X" or "Price gone, now X" under the stake until puck
     drop (`smooth_pages` patch; Board stays pinned).
  4. **Late scratches** (`nhl_betting_lab.late_scratches`): a later card
     names, above everything, each prop best bet an earlier card today
     listed (card-feed's card history) whose player is now reported out
     (`data/points_parlay/out.csv`), listed injured, or off both clubs'
     posted lines, and that this card no longer stakes. The 6:50 PM update
     posts when its selections changed, which a scratched best bet does.
  Every figure was chosen on the weeks it is scored on: no demonstrated
  edge. The snapshot is frozen before `build_card`, so the forward ledger,
  population B and the 2027-04-25 test are unchanged; the model, the edge
  bars for best bets and the market list are unchanged.
  `tests/test_four_more_ideas.py`.

- **2026-12-09: breakout players are on the Due List (Cooper: "is it
  possible for the due list to include guys who are having breakout seasons
  and becoming these high point producers?", then, after a rule fixed in
  advance failed: "no keep it alive man what. find a way to make it
  profitable").** The first rule was fixed in
  `scripts/run_due_breakout_research.py` before it ran (pace at the base
  qualifier, 1.3x his two-season rate, ice time +60 s and shots x1.1, due at
  the tier bar of his pace): Due Breakout Study run 48323733169 read 28
  wagers, +3.0u over 14 to 2026-11-10 and -0.1u over 14 since, so it failed
  its own switch rule. On Cooper's second word the script searched every
  setting (market, pace 0.8 or 1.0 of the base qualifier, rate 1.15x / 1.3x /
  1.5x, usage none / ice time +60 or +120 s / shots x1.1 / both, drought 0
  to 6 or the pace's tier bar, shortest price -130 to +120, longest none,
  +200 or +300; 15+ wagers in each half) on the forward ledger's frozen
  morning best price, over 0.5, 1u, halves split at 2026-11-11, and ranks by
  the WORSE half (run 48333586979). Shipped, `drought_rule.BREAKOUT`:
  1+ point at a pace of 60+, 1.5x his rate, shots x1.1, any drought, +100 to
  +200 (+2.7u over 47, then **+5.7u over 58 since 11-11**); 1+ goal at a
  pace of 20+, 1.15x, ice time +120 s, 4+ games dry, -130 or longer (+6.8u
  over 24, then **+18.0u over 50**); 1+ assist at a pace of 48+, 1.15x,
  shots x1.1, 1+ game dry, +120 to +200 (+12.0u over 30, then **+12.0u over
  30**). Every breakout also needs 10+ games this season, 40+ over the two
  before, and last season under the category's base qualifier (a regular
  qualifier is the list's already). Picked after seeing the data from a
  large search, so the figures flatter it: **no demonstrated edge**. On the
  cached seasons a breakout kept little of its jump over the rest of a
  season (points 28% backed by usage, 18% without; goals 26% / 9%; assists
  11% / 6%). Rows carry `rule` "breakout", `band` "breakout", the drought bar
  as `tier_bar`, this season's hit rate, and `pace`, `base_pace`, `toi_up`,
  `shots_up`; no band record yet (`cell_record` null). The card prints
  `BREAKOUT_HEADLINE` and "1 (breakout)"; the site publishes `rule`,
  `pace`, `basePace`, `toiUp`, `shotsUp` and the Board shows "Breakout: on
  pace for N" (`smooth_pages` patches). The dated lists and the Due List
  ledger gain a `rule` column, and `meets_current_bars` / the site's
  `meets_due_bars` judge a breakout entry by its own bar and window
  (`DUE_BREAKOUT_BARS`, pinned equal). Still an UNSTAKED list: the model,
  the edge bars, the market list, the staking rule, the snapshot, the
  forward ledger and the registered test are unchanged. The **Due Breakout
  Study** workflow (no credit, aggregates only) re-runs the search.

- **2026-12-10, NOT a defect fix: home team-total overs are neither listed
  nor staked (the 72-hour upgrade, under Cooper's standing authorization of
  2026-11-29).** The review read card-feed's forward ledger through settled
  2026-12-08 (`run_weekly_review.py`, 231,996 wagers scored on the
  self-learned edge; 6% prop / 3.5% team bar, -160 to +600, one wager at
  the best frozen price, 1u, split at 2026-11-06). Team picks backing the
  home side lost in both halves, -26.5u over 293 (-2.9u, -23.5u), and the
  home team-total over carried it: **-28.6u over 137, -20.8% [-51.2%,
  +14.6%] by game, -8.2u then -20.4u**, and **0-13 (-13.0u) at the best-bet
  bar** (9%+; -7.0u, -6.0u). Home team-total overs had been off the leans
  since 2026-11-25; they now go to the passes as best bets too
  (`LEAN_EXCLUDED_SIDES`). Home team-total unders (-0.4u over 20) stay
  staked and off the leans. Away team-total overs made +51.0u over 90 in the
  same window (+14.5u, +36.5u) and keep the away x1.5. Read and left alone:
  game-total overs, +85.7u over 170 then -22.7u over 207 (the leans' 6% bar
  of 11-25 stands; 6-9% won both halves, 9%+ -11.4u over 40); goals overs
  longer than +150 -13.1u over 150 (already off the leans); best bets this
  season +25.1u over 364 at 1u (+11.78u at the card's stakes), -0.72u over
  10 since 12-03. Site records (Publish Site run 48470872030): picks
  +11.06u, leans +7.67u, straight up +8.77u, totals -33.82u, Due List
  +9.97u, Hot List -2.99u, full points parlay 0-12, 2-leg 5-6 +0.15u. Also
  `shadow/xg.py` clips its logit before `exp`, silencing the overflow
  warnings each build printed (a probability that underflowed to 0 now
  reads as about 1e-218). Chosen on the weeks it is scored on, every
  interval spans zero: no demonstrated edge. The snapshot is frozen before
  `build_card`, so the forward ledger, population B and the 2027-04-25 test
  are unchanged; the model, edge bars, market list and stakes are unchanged.

- **2026-12-13: the points parlay leads with the 2-leg play (Cooper: "make
  sure the parlays are learning from past results", then "yes" to leading
  with the 2-leg, then "no i want the full parlay still").** The learning
  was checked and works: each card refits the leg chance on every settled
  points over 0.5 opinion (11,695 through 12-11, price weight 0.89 against
  model 0.27) and each reason's factor on graded legs (Due List 13 of 25
  hit against 15.6 expected, x0.92), and legs hit 58% against the 60% it
  expected. Walk-forward on the forward ledger (2026-10-14 to 12-11, 56
  nights, 1u a night, split at 11-11), every rule lost: top-chance legs
  2 legs -11.4u (17 won; -6.8 / -4.5), 3 legs -16.9u, one a game -46.7u
  (2 won); by learned value 2 legs -6.5u (-0.7 / -5.8), 3 legs -10.7u;
  shortest prices 2 legs -14.3u; value-gated (learned chance x price at
  0.97 or 1.0) about -10.6u. None did better than today's rule in both
  halves, so leg choice is unchanged. On the legs chosen the learned chance
  read 61.4% where 57.6% hit (408 legs), and the plain price scored a
  better log loss in both halves: no demonstrated edge. The card's "Points
  parlay" section now opens with the 2-leg suggested play, then the full
  one-leg-a-game parlay, then the 3-leg version; the learning block opens
  with the 2-leg record. Display only: legs, chances, records, the site's
  tracker and the forward ledger are unchanged.

- **2026-12-15: a missed morning card is started by the watch.** GitHub never
  started Gameday Refresh's 13:30 or 13:50 UTC crons, nor the 15:00 backup,
  and started the afternoon and pre-game crons ("30 9", "30 11", "30 12",
  "30 14") hours early, so every run that day waited for 20:30 or 22:30 UTC
  and card-feed held 2026-12-14's card until about 1:30 PM New York. Site
  Odds Watch's new `card` job reads card-feed's `latest_status.json` every
  half hour from 10:15 AM to 6 PM New York and, when it is not today's card,
  no Gameday Refresh job is building and no dispatch started in the last
  hour, dispatches Gameday Refresh (the run the missed cron would have made,
  at the same budgeted fetch). No card, gate, cap or contract string moved.

- **2026-12-16, a defect fix: the line-unit capture no longer depends on
  the page's team list.** From 07:52 UTC every Line Movement round exited 2
  with "The team list came back empty; nothing captured": Daily Faceoff's
  Toronto page stopped carrying `sortedTeams` in its payload, though each team
  page still served its lines, so five rounds of line units were lost (the
  source keeps no archive). `line_combinations.team_slugs` now falls back, in
  order, to any slugged list in the payload naming 24+ known clubs, the page's
  own `/teams/<slug>/line-combinations` links, and `KNOWN_TEAM_SLUGS` (the 32
  clubs); the capture prints a `::warning::` with the seed page's shape when it
  uses the fixed list. A stale slug is not silent: its page fails and the team
  is named among the lost, under the half-the-teams rule. The Season Sim's
  availability read uses the same function. No card, snapshot, ledger, gate or
  credit changes.

- **2026-12-18: a full review of every market, and two changes (Cooper:
  "reevaluate every part of the model and website and every market to see
  if we can improve anywhere").** Read on card-feed's forward ledger through
  settled 2026-12-17 (`run_weekly_review.py`, 263,391 opinions on the
  self-learned edge; 6% prop / 3.5% team bar, -160 to +600, one wager at the
  best frozen price, 1u), split into three stretches (to 11-09, 11-10 to
  11-30, from 12-01); a change ships only where a slice lost in all three.
  1. **Points overs lean from 6% again, NOT a defect fix**
     (`LEAN_BAR_OVERRIDES` loses its `points` entry, reversing Cooper's
     2026-11-04 3% bar under his request to re-evaluate). Points overs
     between 3% and 6%, to +200: -22.5u over 466 wagers in 273 games, -4.8%
     [-14.8%, +6.1%] by game (-8.6u, -5.4u, -8.6u by stretch); from 6% +4.9u
     over 150. Still never staked.
  2. **The site calls every game total on the side the books price shorter,
     from the 2026-12-19 board** (site only,
     `build_site_json.TOTAL_MARKET_SIDE_FROM`, `market_total_side`). The
     first version of this change stopped calling unders; Cooper, the same
     morning: "i still want us to predict every total just like were
     predicting every winner, just reevalutae our system so we can profit on
     unders and overs". On the ledger's main lines (the line priced nearest
     even, best frozen price, 1u, 558 games from 2026-09-29 to 12-17): the
     books' shorter side +11.6u (overs +11.1u over 310, unders +0.5u over
     248); the model's better-return side, the rule until now, -21.8u
     (unders -13.9u over 170); every over -3.7u; every under -30.1u; the
     model's side corrected walk-forward for its lean to the over -6.6u to
     -17.5u. The books' side read +17.2u to 10-21, then -2.6u, -0.7u and
     -2.2u: the least bad of every rule tried since 10-22 and the only one
     whose unders did not lose. Equal prices fall back to the model's side.
     Earlier boards keep their grading, so the season's Totals figure
     (-32.89u on 552.87u risked) is not restated.
  Read and left alone: away team picks +71.1u over 398 (both halves; the
  away x1.5 stands); saves overs at +110 or shorter level (+1.9u over 51),
  all the loss past the cap; goals overs past +150 (-13.3u over 50 at +201 to
  +300, already off the leans); team-total unders under 6% (-16.5u over 40,
  already off the leans); points overs +111 to +150 lost in all three
  stretches at 6%+ too (-11.2u over 55), too thin to cut alone; puck-line
  home favourites at +201 to +300 (-11.0u over 15), too thin. Site records
  (Publish Site, 2026-12-18): picks +8.76u, leans +8.81u, straight up
  -3.35u, totals -32.89u, Due List -2.99u, Hot List -2.46u, parlays 0-21
  (full), 3-15 (3 legs), 6-14 (2 legs). The CLV report's best-bet bar beats
  the close 71.4% over 1,071 rows (418 games), mean CLV +3.32% [+2.24%,
  +4.40%], EV at the close -0.7% [-1.2%, -0.2%]. Chosen on the weeks they
  are scored on, every interval spans zero: **no demonstrated edge**. The
  snapshot is frozen before `build_card`, so the forward ledger, population
  B and the 2027-04-25 test are unchanged; the model, best-bet bars, market
  list and stakes are unchanged.
  `tests/test_points_overs_lean_at_the_prop_bar.py`,
  `tests/test_the_site_calls_every_total_on_the_market_side.py`.

- **2026-12-22: slumping top-six players join the points parlay (Cooper:
  "if there is anyone who is on the top two lines or is on PP1 and hasnt had
  a point in 3 games on their respective teams, then they should be included
  in the point prop parlay of the day").** Every skater Daily Faceoff lists on
  his club's first or second forward line or first power-play unit tonight
  (`points_parlay.SLUMP_GROUPS`) with no point in each of his last 3
  regular-season games for his current club (`pointless_streaks`, games before
  today only) is a leg, beside his game's own leg, so a game can carry more
  than one. His why reads "Slump: ...", a reason group of its own that the
  learning scales like the others. The 1.5-line and not-playing exclusions
  still apply, a player with no points price posted cannot be a leg, and with
  no line capture nobody is added. A day already recorded is re-recorded when
  the parlay gains a slump leg, so a later card that day can carry it. The
  card says legs from one game are not independent. Not measured: no
  demonstrated edge. Still a LIST: nothing staked, frozen or in the forward
  ledger. `tests/test_slumping_top_six_join_the_parlay.py`.
  **Same day, Cooper: "now work your favorite of those legs from each game
  into the main parlay".** The parlay is one leg a game again: in a game
  with a slumping top-six or PP1 player, the one with the highest learned
  chance takes the game's leg (`points_parlay._leg_rank`), ahead of a Due or
  Hot List leg; a game with none keeps its usual leg. A day recorded with a
  different set of slump legs is re-recorded, so the 29-leg record of
  2026-12-22 is replaced by the next card. Still a LIST: nothing staked,
  frozen or in the forward ledger.

- **2026-12-31: the parlay's learning block prints the slump legs' record.**
  The coordinator noticed, answering Cooper's "update me on how that is
  learning from itself", that `render_learning` printed the hit record and
  factor for Due List, Hot List and likeliest-scorer legs only, while the
  slump factor was already applied to slump legs' chances. It now also prints
  "Slump (top-six or PP1, no point in 3): N of M hit against E expected;
  scaled xF". Display only: legs, chances, factors and records are unchanged.

## Contract strings — never change these

Cooper's local scheduled tasks hard-code these. Renaming any of them silently
breaks his automation, and the breakage looks like the lab going quiet.

| Thing | Exact value |
|:------|:------------|
| Workflow name | `Gameday Refresh` |
| Workflow file | `.github/workflows/gameday-refresh.yml` |
| Operating home issue title | `NHL Betting Lab — Claude Operating Home` |
| Changed-selections marker | `Selections changed` (first paragraph of the comment) |
| Props backtest output | `data/outputs/player_props_backtest.md` |
| Props calibration output | `data/outputs/props_calibration.md` |
| Claims output | `data/outputs/what_we_can_claim.md` |
| Required status check | `Full test suite` — the `name:` of the job in `.github/workflows/tests.yml`; branch protection matches it literally |

The issue title uses an em dash (—), not a hyphen. The marker phrase is matched
literally.

## Hard rules (never break these)

- **Never fabricate odds.** A missing price stays missing. An incomplete market
  is excluded, and **an excluded market is never described as a pass, an avoid,
  or a no-value call**. A blocked card produces no selections rather than
  placeholders.
- **Never place bets** or automate betting in any form. This repository
  produces recommendations and nothing else.
- **No market reaches the card without measurement against real prices plus a
  reviewed human approval.** Shadow runs, checklists, evidence bundles and PR
  gates are *evidence for* a human decision. None of them allowlists anything
  on its own.
- **Calibration is a precondition, not a goal.** It can rule a model out; it can
  never rule one in. Where historical prices exist, a price-based backtest
  decides. A change that improves calibration but loses the backtest does not
  ship. (This is not theoretical: in the EPL lab a change that improved
  calibration on every market cost about 140 units in the backtest.)
- **State the sample size next to every measured number.** An interval that
  includes zero means **"no demonstrated edge"**, and the docs say so in those
  words.
- **Before concluding a prop line "isn't offered", check per-bookmaker coverage
  including alternate lines.** In the EPL lab `total_2_5` was wrongly excluded
  for exactly this mistake: the complete line was absent from the bulk `totals`
  market and present all along in `alternate_totals`. Before writing off a
  market, read `data/outputs/provider_market_discovery.md`: per book, per line,
  alternate ladders included (`reports/market_discovery.discover_coverage`),
  written by `scripts/run_provider_shadow.py`. **Read the free copy first.**
  Every Gameday Refresh run that fetches a slate uploads it in the
  `gameday-reports` artifact (kept 30 days): that day's slate, props and
  ladders asked, no credit beyond the run's own budgeted fetch. That fetch's
  cap buys 16 events (8 until 2026-10-06), so a market that reads
  incomplete on a full slate is not the budget stopping. Offline,
  `scripts/run_provider_shadow.py` with no flags re-assesses whatever is
  already staged and spends nothing. For the whole posted board, the
  Provider Market Discovery workflow's "Fetch and report coverage" step runs
  `scripts/run_provider_shadow.py --live --overwrite-staging --horizon-days 0 --max-events 20 --props --credit-cap 380`
  (the step's line as run by a dispatch with `include_props` ticked and
  `credit_cap` left at its default). **That run spends up to its per-event
  cap, 380 credits by default (about 10 events at 38 credits an event), plus
  a few for the bulk markets, and like every live fetch outside the Gameday
  Refresh budget it is asked of Cooper first.** Without `--props` no prop or ladder is asked and the
  report says "not asked", which is not "not offered"; without
  `--credit-cap` the script falls back to 190 (5 events); without
  `--overwrite-staging` it stops at the first staged file it would replace.
  (Until 2026-09-26 this rule named `run_provider_market_discovery.py
  --line-coverage`, a script and a flag that have never existed.)
- **Never print, write, compare, or commit an API key.** `tests/test_no_secrets_committed.py`
  enforces this; do not weaken it. The production credential is the GitHub
  secret `NHL_ODDS_API_KEY`; `.env` is local-only. The guard scans every
  tracked path, symlink target and text body, keyed on the shape of a key and
  of an assignment rather than on a spelling, and it names what it still
  cannot see in `test_the_gaps_this_guard_still_has_are_the_ones_written_down`
  rather than claiming to be closed. `tests/test_the_guards_exist.py` and the
  collection hook in `tests/conftest.py` make deleting, renaming or
  deselecting it a red build rather than a smaller green one.
- **Never weaken a gate**, and never sign a human acceptance receipt on
  Cooper's behalf.
- **Never merge with failing CI**, and never force-push. This repository is
  public and branch protection requires the status check **`Full test suite`**
  — the `name:` of the job in `.github/workflows/tests.yml` — so nothing merges
  with it red. `tests/test_workflows.py` pins that job to the whole suite:
  it parses the workflow with `yaml.safe_load`, demands exactly one job with
  that name, no `if:`, no `needs:`, no `strategy:`, no `continue-on-error`,
  no shell override, no `if:` on any OTHER job in that file for a `needs:`
  to point at, an unfiltered `pull_request` trigger, `PYTHONSAFEPATH: "1"` in
  effect on every step of that job that starts an interpreter (not the suite
  step alone: `python -m pyflakes` resolves against the working directory too,
  and a `pyflakes.py` at the root was measured to satisfy the lint step), a
  whitelist of the arguments the suite line may carry (`-q`, `-rs`,
  `--color=no` — because `--version` narrows nothing, is in no blocklist, and
  exits 0 having run no test), and every line in `PINNED_TOOL_LINES` pinned as
  a whole command — and then executes every run block under
  stubs and reads the exit code, which is what catches
  `if ! pytest; then echo; fi`, `: python -m coverage report`, and every
  future rewording. Inside the suite, a skip, an xfail or an xpass exits 1,
  including a skip decided during collection (`tests/conftest.py`); a guard
  module that collected nothing exits 1 before a test runs, and so does a
  single guard TEST that was defined but not collected; and a narrowing flag
  is read back off pytest's own configuration rather than looked for in a
  command line, so `PYTEST_ADDOPTS` assembled from pieces is caught too. (Measured
  2026-09-05: all five labs are public and `main` is protected in every one —
  CBB requires the context `Tests`, with `enforce_admins` on and force-pushes
  and deletions refused. This used to name CBB as the exception while it was
  private; it was one for part of 2026-09-04 and is not one now.)
- **Never enable cron** for anything that spends API credits beyond the
  reviewed Gameday Refresh budget, and never run a live provider fetch outside
  that budget without asking.
- **Never edit protected manual files** unless the requested workflow
  explicitly allows it:
  - `data/manual/staging_provider_policy.json`
  - `data/manual/human_acceptance_receipts/*`

## The puck-drop guard

Built in from day one, because the EPL lab had to retrofit it after a card
carried a fixture that had already kicked off.

Every selection is checked against the provider's `commence_time`. A selection
whose game has **started**, or whose start **cannot be confirmed**, is moved
into an **"Already started — no longer plays"** section and its stake is removed
with it. Ambiguity falls on the not-a-play side, always. A missing or
unparseable commence time is not a reason to let a pick through; it is a reason
to pull it.

## Model and betting discipline

- Props are the priority: shots on goal, points, goals (including anytime
  scorer), assists, goalie saves, blocked shots, hits.
- Team markets — moneyline, puck line, totals, and the regulation three-way —
  are priced and modelled so an edge anywhere can be found, but they are not
  the point of the lab.
- Prop edges must clear a **higher** bar than team edges, never a lower one. The
  card is built hours before the lineup, the scratches, and the confirmed
  starting goalie are known, and books reprice on all three. That is a
  structural information deficit on every prop.
- Avoid heavy juice, roughly worse than `-160`. Prefer plus-money props and
  alternate lines over forcing a heavy price.
- Never present a model edge as a guaranteed winner. Separate best bets, leans,
  and passes/avoids.
- Do not change model logic because one slate lost. Require backtest evidence.

## Main commands

```bash
# One-time local setup
/opt/homebrew/opt/python@3.12/bin/python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt && .venv/bin/python -m pip install -e .

# Data
PYTHONPATH=src .venv/bin/python scripts/fetch_nhl_data.py
PYTHONPATH=src .venv/bin/python scripts/build_datasets.py

# Measurement
PYTHONPATH=src .venv/bin/python scripts/run_props_calibration.py
PYTHONPATH=src .venv/bin/python scripts/run_player_props_backtest.py
PYTHONPATH=src .venv/bin/python scripts/run_what_we_can_claim.py

# Card (gated; produces nothing unless every gate passes)
PYTHONPATH=src .venv/bin/python scripts/run_gameday_card.py

# Tests
PYTHONPATH=src .venv/bin/python -m pytest -q
PYTHONPATH=src .venv/bin/python -m compileall -q -f src scripts tests web
.venv/bin/python -m pyflakes src scripts tests web
```

## Provider automation

Provider automation is **not trusted** unless the provider policy
(`data/manual/staging_provider_policy.json`), the acceptance checklist, and the
human acceptance receipt say it is. The shipped policy allowlists
`the_odds_api` for twelve markets under the receipt the operating state
names (the 2026-08-27 receipt for eleven,
`odds_api-20260827T165300-0400-cooperross399`, was withdrawn on 2026-08-29); the PR
gate re-verifies that
paperwork — receipt, coverage, evidence checksums — on every policy change.
Shadow runs still write to `data/staging/`, which the card reads directly
(Gameday Refresh fetches into it and cards from it in one job); eligibility
(allowlist and completeness) and freshness gate what the card may price from
there. Evidence checksums are the PR gate's check, not the card's
(`docs/provider_allowlist_approval.md`).

## What Claude decides, and what Cooper decides

Claude works autonomously on: data, models, measurement, reports, tests,
workflows, docs, and opening PRs with green CI.

Claude stops and asks for: **provider/market allowlisting approvals**, and
**anything spending API credits beyond a small measurement budget**. Those two
are Cooper's alone.

## Design drops

- Branches named design/** come from Claude Design. They may change only page files (see .github/workflows/design-drop-guard.yml) and auto-merge on green. Never rebase or edit them by hand; ask Claude Design for a new drop instead. Design Drop (`.github/workflows/design-drop.yml`) pins a changed shared page to a new tag of `cooperross399/betting-lab-shared`, merges the drop once Tests and the guard pass on its head, and moves the EPL lab, the CBB lab and the hub to that tag through `shared-sync/<tag>` pull requests merged on green. It needs the `DESIGN_DROP_TOKEN` secret. A drop that changes `web/DROP_NOTE.md` is labelled `needs-builder`: the feed change it asks for is made by a Claude Code run, never on the design branch. Claude Design has no push tool, so it uploads each drop zip to one fixed URL per site, which it overwrites: `https://cold-forest-6e14.cooperross399.workers.dev/drop/<nhl|epl|cbb>` (PUT with the drop key, which lives only as the worker secret `DROP_KEY`; GET serves the zip, `/meta` its sha256, bytes and upload time; KV namespace `DROPS`; added 2026-10-29). Design Drop Intake (`.github/workflows/design-drop-intake.yml`) reads each site's `/meta` hourly (and on dispatch), skips a sha already in that lab's `.design-drops/seen.txt`, and turns a new zip into a design/<date>-<slug>-<hash> branch and pull request in that lab (slug from the zip's `MANIFEST.json`), appending the sha to `seen.txt` in the same pull request. It serves the EPL and CBB labs too, because only this lab holds `DESIGN_DROP_TOKEN`: there it never writes a file their lock pins (shared pages reach them by shared-sync), and it merges their pull request itself when every check passes and starts their publish. Dispatched with `zip_url` and `site`, it takes that zip instead. It refuses a drop whose page sits closer to an earlier version on main than to the current one (`design_drop.py stale`): a drop built on old copies would undo newer work, as the first game-pages drop of 2026-10-26 would have.
