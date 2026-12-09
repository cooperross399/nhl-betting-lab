# Forward evidence

The opinion the live card actually held, written down before puck drop, settled against the boxscore after, never revised. This is the only possible price evidence for the regulation three-way, which has never been bought historically (it is per-event only and was never requested), and the accumulating out-of-sample test for everything else.

- Generated: 2026-12-09T13:57:34+00:00
- Ledger rows: 1,496,071 — one per book — on 268,547 wager(s), each counted once at the best price the card could have taken (5,345 void, 0 unsettleable)
- Set aside: 67,873 team-market ledger row(s) frozen before 2026-10-22, priced on the goals ratings or the first xG ratings. From that day the team markets are priced on shooter-adjusted xG with each team's own home ice, and only those are measured here (Cooper's decision, 2026-10-21).
- Set aside: 192 goalie-saves ledger row(s) frozen before 2026-10-21, priced on the props model's own saves mean. From that day saves are priced on the game-context model, and only those are measured here (Cooper's decision, 2026-10-20).

## Accumulated so far, at the shipped edge bars

**What the Bets column counts.** A bet here is an opinion whose edge clears the measurement bar (6% for a prop, 3.5% for a team market — the bar the historical backtest measures at). These are not the card's staked bets, and they are not what a bankroll following the card would have done. The card stakes only best bets, at an edge of 10% for a prop or 9% for a team market; an edge between the two bars is a lean, recorded and not staked. It also stakes nothing priced shorter than -160 or longer than +600, nothing in a stake-excluded market (`points`), and no moneyline, puck line or regulation side the model gives under a 40% chance to win, and no prop whose model hit chance falls short of what the shortest price in its odds bracket would need, whatever the edge. Some reasons are not about the price at all: the snapshot is frozen from the unfiltered prices before the card is built, so this also counts every rung of a ladder after the one that took the outcome's single stake (one stake per outcome), markets the card could not use that day (not allowlisted, or incomplete on a night the per-event fetch was capped), and the opinions of a day whose card was blocked. Every such opinion is still counted here. A game that had already started, or whose start cannot be confirmed, when the snapshot was frozen is the other way round: it is withheld from the snapshot by the same puck-drop rule the card's guard applies, so it appears in neither population — not among the opinions and not among these bets.

| Market | Opinions | Bets | Profit | ROI | 95% interval, uncorrected | Corrected interval | Survives correction |
|:-------|---------:|-----:|-------:|----:|:--|:--|:--|
| `assists` | 29,246 | 1,455 | -6.4u | -0.4% | -5.0% .. +4.1% | -7.1% .. +6.2% | no |
| `blocked_shots` | 2,027 | 183 | +5.1u | +2.8% | -12.0% .. +17.6% | -18.8% .. +24.4% | no |
| `goalie_saves` | 9,853 | 581 | +45.4u | +7.8% | -18.8% .. +34.5% | -31.2% .. +46.8% | no |
| `goals` | 61,483 | 407 | -1.4u | -0.4% | -20.3% .. +19.6% | -29.5% .. +28.8% | no |
| `hits` | 436 | 138 | +13.8u | +10.0% | -5.8% .. +25.8% | -13.1% .. +33.1% | no |
| `moneyline` | 684 | 85 | +6.6u | +7.8% | -16.8% .. +32.5% | -28.2% .. +43.8% | no |
| `points` | 56,130 | 2,614 | -100.6u | -3.9% | -8.3% .. +0.6% | -10.4% .. +2.7% | no |
| `puck_line` | 5,327 | 330 | +39.3u | +11.9% | -7.0% .. +30.8% | -15.7% .. +39.5% | no |
| `regulation_3_way` | 1,026 | 226 | +4.9u | +2.2% | -15.2% .. +19.5% | -23.2% .. +27.6% | no |
| `shots_on_goal` | 58,966 | 4,186 | +118.7u | +2.8% | -4.5% .. +10.1% | -7.9% .. +13.5% | no |
| `team_total` | 14,900 | 570 | -11.2u | -2.0% | -20.0% .. +16.0% | -28.3% .. +24.4% | no |
| `total_goals` | 8,599 | 609 | +19.9u | +3.3% | -19.7% .. +26.2% | -30.3% .. +36.8% | no |

The corrected interval is the 95% interval widened (Bonferroni) for the 12 markets measured on the same data — the interval docs/when_this_ends.md registers the decision on. "Survives correction" reads it: yes when it excludes zero, no when it spans zero, and too few below 30 bets, where nothing survives whatever the interval says. The uncorrected interval is shown beside it for reference only. Both are clustered on the game: the rungs, sides and players of one game settle on one boxscore, so they count as one draw, never as independent bets.

- `assists`: -0.4% over 1455 bets, 95% interval -5.0% to +4.1%. The interval includes zero, which means **no demonstrated edge**.
- `blocked_shots`: +2.8% over 183 bets, 95% interval -12.0% to +17.6%. The interval includes zero, which means **no demonstrated edge**.
- `goalie_saves`: +7.8% over 581 bets, 95% interval -18.8% to +34.5%. The interval includes zero, which means **no demonstrated edge**.
- `goals`: -0.4% over 407 bets, 95% interval -20.3% to +19.6%. The interval includes zero, which means **no demonstrated edge**.
- `hits`: +10.0% over 138 bets, 95% interval -5.8% to +25.8%. The interval includes zero, which means **no demonstrated edge**.
- `moneyline`: +7.8% over 85 bets, 95% interval -16.8% to +32.5%. The interval includes zero, which means **no demonstrated edge**.
- `points`: -3.9% over 2614 bets, 95% interval -8.3% to +0.6%. The interval includes zero, which means **no demonstrated edge**.
- `puck_line`: +11.9% over 330 bets, 95% interval -7.0% to +30.8%. The interval includes zero, which means **no demonstrated edge**.
- `regulation_3_way`: +2.2% over 226 bets, 95% interval -15.2% to +19.5%. The interval includes zero, which means **no demonstrated edge**.
- `shots_on_goal`: +2.8% over 4186 bets, 95% interval -4.5% to +10.1%. The interval includes zero, which means **no demonstrated edge**.
- `team_total`: -2.0% over 570 bets, 95% interval -20.0% to +16.0%. The interval includes zero, which means **no demonstrated edge**.
- `total_goals`: +3.3% over 609 bets, 95% interval -19.7% to +26.2%. The interval includes zero, which means **no demonstrated edge**.

## Registered decision statistic

docs/when_this_ends.md registers the stop/continue decision on "the forward ledger's pooled return on frozen opinions, one bet per wager at the best price the card could have taken, corrected across the markets measured", against a floor of 3,000 settled opinions. The registration could be read as two populations: every settled opinion (A), which pools both sides of every priced line and so carries the whole margin, or the opinions clearing the measurement bar (B) — not the card's staked bets. **On 2026-11-09 Cooper decided that the registration means B, the opinions clearing the measurement bar. B is the registered statistic; A is shown for reference only.** The note under the table says how the two differ. Both are computed below the same way: one per wager after the best-price collapse, pooled across markets, the 95% interval clustered on the game (every rung, side and player of one game settles on one boxscore, so a game is one draw, and the interval is never narrower than one counting each wager on its own) and widened (Bonferroni) for the markets measured, and each counted against the floor in its own settled opinions.

**No reading here is the decision.** The decision is read on population B under docs/when_this_ends.md, and it is not due until 2027-04-25; a reading before then decides nothing: "If a mid-season result looks strong, the correct action is nothing." No registered outcome is attached to either population before that date, and none is ever attached to A.

| Population | Settled opinions | Pooled return | 95% interval, uncorrected | Corrected interval | Against zero |
|:--|:--|:--|:--|:--|:--|
| A. Every settled opinion (reference only) | 248,677, against the floor of 3,000 — floor met | -18.9% (-46953.3u) | -20.9% .. -16.9% | -21.8% .. -15.9% | excludes zero, negative |
| B. Opinions clearing the edge bar (registered) | 11,384, against the floor of 3,000 — floor met | +1.2% (+134.0u) | -3.2% .. +5.5% | -5.2% .. +7.5% | spans zero (no demonstrated edge) |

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
