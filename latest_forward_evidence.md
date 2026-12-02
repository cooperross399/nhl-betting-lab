# Forward evidence

The opinion the live card actually held, written down before puck drop, settled against the boxscore after, never revised. This is the only possible price evidence for the regulation three-way, which has never been bought historically (it is per-event only and was never requested), and the accumulating out-of-sample test for everything else.

- Generated: 2026-12-02T09:25:40+00:00
- Ledger rows: 1,328,475 — one per book — on 241,581 wager(s), each counted once at the best price the card could have taken (4,585 void, 0 unsettleable)
- Set aside: 67,873 team-market ledger row(s) frozen before 2026-10-22, priced on the goals ratings or the first xG ratings. From that day the team markets are priced on shooter-adjusted xG with each team's own home ice, and only those are measured here (Cooper's decision, 2026-10-21).
- Set aside: 192 goalie-saves ledger row(s) frozen before 2026-10-21, priced on the props model's own saves mean. From that day saves are priced on the game-context model, and only those are measured here (Cooper's decision, 2026-10-20).

## Accumulated so far, at the shipped edge bars

**What the Bets column counts.** A bet here is an opinion whose edge clears the measurement bar (6% for a prop, 3.5% for a team market — the bar the historical backtest measures at). These are not the card's staked bets, and they are not what a bankroll following the card would have done. The card stakes only best bets, at an edge of 10% for a prop or 9% for a team market; an edge between the two bars is a lean, recorded and not staked. It also stakes nothing priced shorter than -160 or longer than +600, nothing in a stake-excluded market (`points`), and no moneyline, puck line or regulation side the model gives under a 40% chance to win, and no prop whose model hit chance falls short of what the shortest price in its odds bracket would need, whatever the edge. Some reasons are not about the price at all: the snapshot is frozen from the unfiltered prices before the card is built, so this also counts every rung of a ladder after the one that took the outcome's single stake (one stake per outcome), markets the card could not use that day (not allowlisted, or incomplete on a night the per-event fetch was capped), and the opinions of a day whose card was blocked. Every such opinion is still counted here. A game that had already started, or whose start cannot be confirmed, when the snapshot was frozen is the other way round: it is withheld from the snapshot by the same puck-drop rule the card's guard applies, so it appears in neither population — not among the opinions and not among these bets.

| Market | Opinions | Bets | Profit | ROI | 95% interval, uncorrected | Corrected interval | Survives correction |
|:-------|---------:|-----:|-------:|----:|:--|:--|:--|
| `assists` | 26,211 | 1,274 | -11.7u | -0.9% | -5.8% .. +3.9% | -8.0% .. +6.2% | no |
| `blocked_shots` | 1,651 | 161 | +3.8u | +2.4% | -13.2% .. +18.0% | -20.4% .. +25.1% | no |
| `goalie_saves` | 8,502 | 477 | +40.7u | +8.5% | -20.0% .. +37.1% | -33.2% .. +50.3% | no |
| `goals` | 56,146 | 373 | -28.5u | -7.7% | -25.5% .. +10.2% | -33.7% .. +18.4% | no |
| `hits` | 436 | 138 | +13.8u | +10.0% | -5.8% .. +25.8% | -13.1% .. +33.1% | no |
| `moneyline` | 582 | 68 | +9.0u | +13.2% | -14.3% .. +40.7% | -27.1% .. +53.5% | no |
| `points` | 50,320 | 2,338 | -77.2u | -3.3% | -8.1% .. +1.5% | -10.3% .. +3.7% | no |
| `puck_line` | 4,549 | 270 | +8.6u | +3.2% | -8.5% .. +14.8% | -13.9% .. +20.2% | no |
| `regulation_3_way` | 873 | 184 | -0.2u | -0.1% | -19.4% .. +19.2% | -28.3% .. +28.2% | no |
| `shots_on_goal` | 52,984 | 3,819 | +155.3u | +4.1% | -3.8% .. +11.9% | -7.4% .. +15.6% | no |
| `team_total` | 12,904 | 493 | -11.0u | -2.2% | -22.1% .. +17.7% | -31.3% .. +26.9% | no |
| `total_goals` | 7,313 | 522 | +23.6u | +4.5% | -21.3% .. +30.3% | -33.2% .. +42.2% | no |

The corrected interval is the 95% interval widened (Bonferroni) for the 12 markets measured on the same data — the interval docs/when_this_ends.md registers the decision on. "Survives correction" reads it: yes when it excludes zero, no when it spans zero, and too few below 30 bets, where nothing survives whatever the interval says. The uncorrected interval is shown beside it for reference only. Both are clustered on the game: the rungs, sides and players of one game settle on one boxscore, so they count as one draw, never as independent bets.

- `assists`: -0.9% over 1274 bets, 95% interval -5.8% to +3.9%. The interval includes zero, which means **no demonstrated edge**.
- `blocked_shots`: +2.4% over 161 bets, 95% interval -13.2% to +18.0%. The interval includes zero, which means **no demonstrated edge**.
- `goalie_saves`: +8.5% over 477 bets, 95% interval -20.0% to +37.1%. The interval includes zero, which means **no demonstrated edge**.
- `goals`: -7.7% over 373 bets, 95% interval -25.5% to +10.2%. The interval includes zero, which means **no demonstrated edge**.
- `hits`: +10.0% over 138 bets, 95% interval -5.8% to +25.8%. The interval includes zero, which means **no demonstrated edge**.
- `moneyline`: +13.2% over 68 bets, 95% interval -14.3% to +40.7%. The interval includes zero, which means **no demonstrated edge**.
- `points`: -3.3% over 2338 bets, 95% interval -8.1% to +1.5%. The interval includes zero, which means **no demonstrated edge**.
- `puck_line`: +3.2% over 270 bets, 95% interval -8.5% to +14.8%. The interval includes zero, which means **no demonstrated edge**.
- `regulation_3_way`: -0.1% over 184 bets, 95% interval -19.4% to +19.2%. The interval includes zero, which means **no demonstrated edge**.
- `shots_on_goal`: +4.1% over 3819 bets, 95% interval -3.8% to +11.9%. The interval includes zero, which means **no demonstrated edge**.
- `team_total`: -2.2% over 493 bets, 95% interval -22.1% to +17.7%. The interval includes zero, which means **no demonstrated edge**.
- `total_goals`: +4.5% over 522 bets, 95% interval -21.3% to +30.3%. The interval includes zero, which means **no demonstrated edge**.

## Registered decision statistic

docs/when_this_ends.md registers the stop/continue decision on "the forward ledger's pooled return on frozen opinions, one bet per wager at the best price the card could have taken, corrected across the markets measured", against a floor of 3,000 settled opinions. The registration could be read as two populations: every settled opinion (A), which pools both sides of every priced line and so carries the whole margin, or the opinions clearing the measurement bar (B) — not the card's staked bets. **On 2026-11-09 Cooper decided that the registration means B, the opinions clearing the measurement bar. B is the registered statistic; A is shown for reference only.** The note under the table says how the two differ. Both are computed below the same way: one per wager after the best-price collapse, pooled across markets, the 95% interval clustered on the game (every rung, side and player of one game settles on one boxscore, so a game is one draw, and the interval is never narrower than one counting each wager on its own) and widened (Bonferroni) for the markets measured, and each counted against the floor in its own settled opinions.

**No reading here is the decision.** The decision is read on population B under docs/when_this_ends.md, and it is not due until 2027-04-25; a reading before then decides nothing: "If a mid-season result looks strong, the correct action is nothing." No registered outcome is attached to either population before that date, and none is ever attached to A.

| Population | Settled opinions | Pooled return | 95% interval, uncorrected | Corrected interval | Against zero |
|:--|:--|:--|:--|:--|:--|
| A. Every settled opinion (reference only) | 222,471, against the floor of 3,000 — floor met | -19.4% (-43131.2u) | -21.5% .. -17.3% | -22.4% .. -16.3% | excludes zero, negative |
| B. Opinions clearing the edge bar (registered) | 10,117, against the floor of 3,000 — floor met | +1.2% (+126.1u) | -3.4% .. +5.9% | -5.5% .. +8.0% | spans zero (no demonstrated edge) |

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
