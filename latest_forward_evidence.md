# Forward evidence

The opinion the live card actually held, written down before puck drop, settled against the boxscore after, never revised. This is the only possible price evidence for the regulation three-way, which has never been bought historically (it is per-event only and was never requested), and the accumulating out-of-sample test for everything else.

- Generated: 2026-12-11T14:30:43+00:00
- Ledger rows: 1,541,735 — one per book — on 275,464 wager(s), each counted once at the best price the card could have taken (5,455 void, 0 unsettleable)
- Set aside: 67,873 team-market ledger row(s) frozen before 2026-10-22, priced on the goals ratings or the first xG ratings. From that day the team markets are priced on shooter-adjusted xG with each team's own home ice, and only those are measured here (Cooper's decision, 2026-10-21).
- Set aside: 192 goalie-saves ledger row(s) frozen before 2026-10-21, priced on the props model's own saves mean. From that day saves are priced on the game-context model, and only those are measured here (Cooper's decision, 2026-10-20).

## Accumulated so far, at the shipped edge bars

**What the Bets column counts.** A bet here is an opinion whose edge clears the measurement bar (6% for a prop, 3.5% for a team market — the bar the historical backtest measures at). These are not the card's staked bets, and they are not what a bankroll following the card would have done. The card stakes only best bets, at an edge of 10% for a prop or 9% for a team market; an edge between the two bars is a lean, recorded and not staked. It also stakes nothing priced shorter than -160 or longer than +600, nothing in a stake-excluded market (`points`), and no moneyline, puck line or regulation side the model gives under a 40% chance to win, and no prop whose model hit chance falls short of what the shortest price in its odds bracket would need, whatever the edge. Some reasons are not about the price at all: the snapshot is frozen from the unfiltered prices before the card is built, so this also counts every rung of a ladder after the one that took the outcome's single stake (one stake per outcome), markets the card could not use that day (not allowlisted, or incomplete on a night the per-event fetch was capped), and the opinions of a day whose card was blocked. Every such opinion is still counted here. A game that had already started, or whose start cannot be confirmed, when the snapshot was frozen is the other way round: it is withheld from the snapshot by the same puck-drop rule the card's guard applies, so it appears in neither population — not among the opinions and not among these bets.

| Market | Opinions | Bets | Profit | ROI | 95% interval, uncorrected | Corrected interval | Survives correction |
|:-------|---------:|-----:|-------:|----:|:--|:--|:--|
| `assists` | 30,002 | 1,501 | -2.4u | -0.2% | -4.6% .. +4.3% | -6.7% .. +6.3% | no |
| `blocked_shots` | 2,037 | 184 | +6.4u | +3.5% | -11.3% .. +18.2% | -18.1% .. +25.0% | no |
| `goalie_saves` | 9,989 | 581 | +45.4u | +7.8% | -18.8% .. +34.5% | -31.2% .. +46.8% | no |
| `goals` | 62,930 | 423 | -11.6u | -2.7% | -22.1% .. +16.6% | -31.0% .. +25.5% | no |
| `hits` | 436 | 138 | +13.8u | +10.0% | -5.8% .. +25.8% | -13.1% .. +33.1% | no |
| `moneyline` | 712 | 94 | +1.7u | +1.8% | -21.4% .. +25.0% | -32.1% .. +35.7% | no |
| `points` | 57,726 | 2,697 | -92.5u | -3.4% | -7.8% .. +1.0% | -9.8% .. +3.0% | no |
| `puck_line` | 5,545 | 354 | +28.5u | +8.1% | -9.9% .. +26.1% | -18.3% .. +34.4% | no |
| `regulation_3_way` | 1,068 | 238 | -0.0u | -0.0% | -16.8% .. +16.8% | -24.6% .. +24.6% | no |
| `shots_on_goal` | 60,533 | 4,319 | +84.6u | +2.0% | -5.2% .. +9.1% | -8.4% .. +12.4% | no |
| `team_total` | 15,552 | 616 | -43.2u | -7.0% | -24.3% .. +10.3% | -32.3% .. +18.3% | no |
| `total_goals` | 8,954 | 628 | +6.6u | +1.1% | -21.3% .. +23.4% | -31.7% .. +33.8% | no |

The corrected interval is the 95% interval widened (Bonferroni) for the 12 markets measured on the same data — the interval docs/when_this_ends.md registers the decision on. "Survives correction" reads it: yes when it excludes zero, no when it spans zero, and too few below 30 bets, where nothing survives whatever the interval says. The uncorrected interval is shown beside it for reference only. Both are clustered on the game: the rungs, sides and players of one game settle on one boxscore, so they count as one draw, never as independent bets.

- `assists`: -0.2% over 1501 bets, 95% interval -4.6% to +4.3%. The interval includes zero, which means **no demonstrated edge**.
- `blocked_shots`: +3.5% over 184 bets, 95% interval -11.3% to +18.2%. The interval includes zero, which means **no demonstrated edge**.
- `goalie_saves`: +7.8% over 581 bets, 95% interval -18.8% to +34.5%. The interval includes zero, which means **no demonstrated edge**.
- `goals`: -2.7% over 423 bets, 95% interval -22.1% to +16.6%. The interval includes zero, which means **no demonstrated edge**.
- `hits`: +10.0% over 138 bets, 95% interval -5.8% to +25.8%. The interval includes zero, which means **no demonstrated edge**.
- `moneyline`: +1.8% over 94 bets, 95% interval -21.4% to +25.0%. The interval includes zero, which means **no demonstrated edge**.
- `points`: -3.4% over 2697 bets, 95% interval -7.8% to +1.0%. The interval includes zero, which means **no demonstrated edge**.
- `puck_line`: +8.1% over 354 bets, 95% interval -9.9% to +26.1%. The interval includes zero, which means **no demonstrated edge**.
- `regulation_3_way`: -0.0% over 238 bets, 95% interval -16.8% to +16.8%. The interval includes zero, which means **no demonstrated edge**.
- `shots_on_goal`: +2.0% over 4319 bets, 95% interval -5.2% to +9.1%. The interval includes zero, which means **no demonstrated edge**.
- `team_total`: -7.0% over 616 bets, 95% interval -24.3% to +10.3%. The interval includes zero, which means **no demonstrated edge**.
- `total_goals`: +1.1% over 628 bets, 95% interval -21.3% to +23.4%. The interval includes zero, which means **no demonstrated edge**.

## Registered decision statistic

docs/when_this_ends.md registers the stop/continue decision on "the forward ledger's pooled return on frozen opinions, one bet per wager at the best price the card could have taken, corrected across the markets measured", against a floor of 3,000 settled opinions. The registration could be read as two populations: every settled opinion (A), which pools both sides of every priced line and so carries the whole margin, or the opinions clearing the measurement bar (B) — not the card's staked bets. **On 2026-11-09 Cooper decided that the registration means B, the opinions clearing the measurement bar. B is the registered statistic; A is shown for reference only.** The note under the table says how the two differ. Both are computed below the same way: one per wager after the best-price collapse, pooled across markets, the 95% interval clustered on the game (every rung, side and player of one game settles on one boxscore, so a game is one draw, and the interval is never narrower than one counting each wager on its own) and widened (Bonferroni) for the markets measured, and each counted against the floor in its own settled opinions.

**No reading here is the decision.** The decision is read on population B under docs/when_this_ends.md, and it is not due until 2027-04-25; a reading before then decides nothing: "If a mid-season result looks strong, the correct action is nothing." No registered outcome is attached to either population before that date, and none is ever attached to A.

| Population | Settled opinions | Pooled return | 95% interval, uncorrected | Corrected interval | Against zero |
|:--|:--|:--|:--|:--|:--|
| A. Every settled opinion (reference only) | 255,484, against the floor of 3,000 — floor met | -19.0% (-48584.5u) | -21.0% .. -17.0% | -21.9% .. -16.1% | excludes zero, negative |
| B. Opinions clearing the edge bar (registered) | 11,773, against the floor of 3,000 — floor met | +0.3% (+37.2u) | -3.9% .. +4.6% | -5.9% .. +6.5% | spans zero (no demonstrated edge) |

- **A. Every settled opinion (reference only)**: every settled opinion in every market, whatever its edge.
- **B. Opinions clearing the edge bar (registered)**: the settled opinions whose edge clears the measurement bar for their market — 6% for a prop, 3.5% for a team market, the bar the historical backtest measures at and the same filter as the per-market Bets column. These are not the card's staked bets; the note below says how they differ.

**What population B counts.** A bet here is an opinion whose edge clears the measurement bar (6% for a prop, 3.5% for a team market — the bar the historical backtest measures at). These are not the card's staked bets, and they are not what a bankroll following the card would have done. The card stakes only best bets, at an edge of 10% for a prop or 9% for a team market; an edge between the two bars is a lean, recorded and not staked. It also stakes nothing priced shorter than -160 or longer than +600, nothing in a stake-excluded market (`points`), and no moneyline, puck line or regulation side the model gives under a 40% chance to win, and no prop whose model hit chance falls short of what the shortest price in its odds bracket would need, whatever the edge. Some reasons are not about the price at all: the snapshot is frozen from the unfiltered prices before the card is built, so this also counts every rung of a ladder after the one that took the outcome's single stake (one stake per outcome), markets the card could not use that day (not allowlisted, or incomplete on a night the per-event fetch was capped), and the opinions of a day whose card was blocked. Every such opinion is still counted here. A game that had already started, or whose start cannot be confirmed, when the snapshot was frozen is the other way round: it is withheld from the snapshot by the same puck-drop rule the card's guard applies, so it appears in neither population — not among the opinions and not among these bets.

## How far along the road this is

Separating a true +8% edge from zero takes about 601 bets per market. Every interval that includes zero means **no demonstrated edge** — those words, for as long as they are true.

## What this stream is and is not

- Frozen before the games: nothing here was repriced after the fact, which the historical backtest cannot claim.
- Settled by the same identity join and settlement rules as the historical backtest — one copy of each, on purpose.
- A void is a player who never entered (stake returned, as books do), or a goalie with under 40 minutes of ice time — the backtest's start rule, not a book's: it also voids a starter pulled early, whom a book would grade. An unsettleable row is a game that produced no final result inside the 14-day patience window, or a row that could not be settled against a game that was found and final (a name matching two players, a goalie's ice time not recorded, a missing line or stat, an unknown selection, a level final) — counted, never guessed.
- Recommendations were never placed as bets. This ledger prices a paper record of the shipped policy, nothing more.
