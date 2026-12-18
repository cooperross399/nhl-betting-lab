# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-18T15:58:20+00:00
- Opinions considered: **300657**; matched to a closing price: **290487**; no closing price found: **10170**.
- Within that count, priced before face-off but no close near face-off: **9799** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **304** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **4038** opinion(s), 194 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

A closing price is the last price captured **strictly before** the
listed start, and no more than 150 minutes before it.
An opinion with none is counted here, never dropped:
a selection the books pulled before puck drop is exactly the one
most likely to have been wrong, and silently excluding it would
flatter the model precisely where it deserves scrutiny.

Every interval below is clustered by game. One game brings both
sides of a market, every rung of a ladder and every player, and
they all move with that game's news, so they are not independent
trials. `Games` is the count each interval rests on. No interval
here is narrower than one on the rows would be, and one game
cannot bound an interval at all.

## All opinions

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 290487 | 91590 | 91413 | 46.0% [45.6%, 46.5%] | +0.61% [+0.45%, +0.76%] | -4.4% [-4.4%, -4.3%] (178110) | 546 |

10170 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 13704 | 6702 | 3122 | 63.3% [61.8%, 64.8%] | +2.31% [+1.93%, +2.69%] | -1.8% [-2.2%, -1.4%] (11553) | 545 |

439 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1071 | 613 | 213 | 71.4% [67.4%, 75.2%] | +3.32% [+2.24%, +4.40%] | -0.7% [-1.2%, -0.2%] (979) | 418 |

33 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 32098 | 10548 | 9472 | 46.6% [45.4%, 47.8%] | -0.34% [-0.64%, -0.04%] | -3.9% [-4.1%, -3.8%] (19812) | 540 |
| `assists` | bets | 1659 | 724 | 448 | 59.8% [55.5%, 63.9%] | +0.91% [+0.64%, +1.18%] | -2.0% [-2.3%, -1.7%] (1652) | 518 |
| `assists` | best-bet bar | 123 | 52 | 32 | 57.1% [41.5%, 71.4%] | +1.31% [+0.21%, +2.40%] | -1.4% [-2.5%, -0.3%] (123) | 110 |
| `blocked_shots` | opinions | 2090 | 360 | 1290 | 45.0% [37.0%, 53.3%] | -0.13% [-0.52%, +0.26%] | -7.8% [-8.1%, -7.5%] (959) | 242 |
| `blocked_shots` | bets | 182 | 40 | 115 | 59.7% [41.8%, 75.4%] | +0.56% [-0.46%, +1.59%] | -6.8% [-7.4%, -6.1%] (165) | 131 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 11468 | 3149 | 4721 | 46.7% [42.3%, 51.1%] | -0.47% [-1.04%, +0.11%] | -3.8% [-4.1%, -3.4%] (2082) | 358 |
| `goalie_saves` | bets | 741 | 429 | 201 | 79.4% [68.6%, 87.2%] | +5.51% [+1.86%, +9.16%] | -0.1% [-2.5%, +2.3%] (201) | 153 |
| `goalie_saves` | best-bet bar | 52 | 43 | 6 | 93.5% [74.4%, 98.6%] | +16.90% [-9.29%, +43.10%] | +8.1% [-10.0%, +26.1%] (21) | 20 |
| `goals` | opinions | 68739 | 17934 | 30144 | 46.5% [45.2%, 47.7%] | +0.95% [+0.66%, +1.24%] | -3.8% [-4.0%, -3.7%] (28299) | 540 |
| `goals` | bets | 462 | 240 | 112 | 68.6% [60.5%, 75.6%] | +2.72% [+1.70%, +3.74%] | -2.0% [-2.8%, -1.2%] (406) | 272 |
| `goals` | best-bet bar | 17 | 8 | 3 | 57.1% [24.3%, 84.7%] | +0.52% [-4.00%, +5.04%] | -3.6% [-7.7%, +0.5%] (17) | 17 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1082 | 471 | 132 | 49.6% [45.0%, 54.2%] | -0.25% [-0.56%, +0.06%] | -2.0% [-2.3%, -1.7%] (1082) | 541 |
| `moneyline` | bets | 164 | 89 | 19 | 61.4% [49.5%, 72.1%] | +0.67% [-0.24%, +1.58%] | -1.0% [-1.9%, -0.1%] (164) | 164 |
| `moneyline` | best-bet bar | 14 | 6 | 2 | 50.0% [18.1%, 81.9%] | +0.37% [-3.64%, +4.38%] | -1.8% [-5.8%, +2.2%] (14) | 14 |
| `points` | opinions | 62071 | 20058 | 15950 | 43.5% [42.5%, 44.5%] | +1.57% [+0.86%, +2.29%] | -5.2% [-5.3%, -5.0%] (47415) | 540 |
| `points` | bets | 2972 | 1369 | 667 | 59.4% [55.7%, 63.0%] | +2.15% [+0.26%, +4.05%] | -1.0% [-2.8%, +0.9%] (2969) | 536 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 8876 | 3474 | 2120 | 51.4% [49.7%, 53.2%] | +0.36% [+0.12%, +0.60%] | -2.8% [-3.0%, -2.6%] (7760) | 546 |
| `puck_line` | bets | 590 | 302 | 124 | 64.8% [56.3%, 72.5%] | +0.86% [+0.18%, +1.54%] | -1.9% [-2.6%, -1.3%] (589) | 316 |
| `puck_line` | best-bet bar | 22 | 14 | 3 | 73.7% [39.3%, 92.4%] | +1.88% [-0.48%, +4.24%] | -0.4% [-2.2%, +1.3%] (22) | 18 |
| `regulation_3_way` | opinions | 1620 | 584 | 384 | 47.2% [43.2%, 51.3%] | -0.20% [-0.47%, +0.07%] | — | 540 |
| `regulation_3_way` | bets | 372 | 170 | 79 | 58.0% [49.7%, 66.0%] | +0.54% [-0.16%, +1.24%] | — | 372 |
| `regulation_3_way` | best-bet bar | 46 | 22 | 6 | 55.0% [33.6%, 74.7%] | +1.07% [-1.36%, +3.50%] | — | 46 |
| `shots_on_goal` | opinions | 64906 | 21680 | 17029 | 45.3% [43.9%, 46.6%] | +0.38% [+0.09%, +0.67%] | -4.5% [-4.6%, -4.4%] (33744) | 540 |
| `shots_on_goal` | bets | 4597 | 2409 | 950 | 66.1% [63.1%, 68.9%] | +3.45% [+2.82%, +4.09%] | -1.1% [-1.4%, -0.7%] (3442) | 538 |
| `shots_on_goal` | best-bet bar | 582 | 368 | 95 | 75.6% [69.1%, 81.0%] | +3.64% [+2.81%, +4.46%] | +0.8% [+0.0%, +1.6%] (567) | 332 |
| `team_total` | opinions | 23641 | 8449 | 6249 | 48.6% [47.5%, 49.7%] | +0.03% [-0.07%, +0.14%] | -4.7% [-4.9%, -4.6%] (23365) | 540 |
| `team_total` | bets | 997 | 470 | 211 | 59.8% [49.9%, 69.0%] | +0.81% [-0.00%, +1.62%] | -4.2% [-5.0%, -3.5%] (997) | 244 |
| `team_total` | best-bet bar | 58 | 31 | 11 | 66.0% [35.3%, 87.3%] | +1.63% [-1.24%, +4.50%] | -3.7% [-6.4%, -1.0%] (58) | 26 |
| `total_goals` | opinions | 13522 | 4749 | 3816 | 48.9% [47.5%, 50.4%] | +0.14% [-0.02%, +0.30%] | -3.4% [-3.5%, -3.2%] (13218) | 546 |
| `total_goals` | bets | 848 | 403 | 162 | 58.7% [48.5%, 68.3%] | +0.78% [-0.04%, +1.60%] | -3.0% [-3.8%, -2.2%] (848) | 181 |
| `total_goals` | best-bet bar | 56 | 18 | 19 | 48.6% [18.4%, 79.9%] | -0.22% [-2.36%, +1.92%] | -4.1% [-6.0%, -2.2%] (56) | 17 |

## How to read this

- **Beat close** counts opinions taken at a longer price than the
  market's last. A rate meaningfully above 50% on a real sample is
  the earliest honest sign a model is finding something.
- **CLV%** is `decimal_taken / decimal_close - 1`, vig included on
  both sides, so it compares across bets and markets.
- **EV at close** de-vigs the closing pair proportionally and asks
  what the bet is worth *if the closing line is right*. It is the
  money figure, and it is the most assumption-laden: it is computed
  only where the opposite side also closed, and the regulation
  three-way is excluded entirely because a three-outcome market
  cannot be de-vigged as a pair.
- **Bets**: A bet here is an opinion whose edge clears the measurement bar (6% for a prop, 3.5% for a team market — the bar the historical backtest measures at). These are not the card's staked bets, and they are not what a bankroll following the card would have done. The card stakes only best bets, at an edge of 10% for a prop or 9% for a team market; an edge between the two bars is a lean, recorded and not staked. It also stakes nothing priced shorter than -160 or longer than +600, nothing in a stake-excluded market (`points`), and no moneyline, puck line or regulation side the model gives under a 40% chance to win, and no prop whose model hit chance falls short of what the shortest price in its odds bracket would need, whatever the edge. Some reasons are not about the price at all: the snapshot is frozen from the unfiltered prices before the card is built, so this also counts every rung of a ladder after the one that took the outcome's single stake (one stake per outcome), markets the card could not use that day (not allowlisted, or incomplete on a night the per-event fetch was capped), and the opinions of a day whose card was blocked. Every such opinion is still counted here. A game that had already started, or whose start cannot be confirmed, when the snapshot was frozen is the other way round: it is withheld from the snapshot by the same puck-drop rule the card's guard applies, so it appears in neither population — not among the opinions and not among these bets.
- **Best-bet bar**: The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.
- **Games** is the sample each interval counts. A thousand rows
  from ten games are ten games of evidence, not a thousand.
- Positive CLV with a losing record is variance against us; a
  winning record with negative CLV is variance *for* us, and this
  lab treats the second as the more dangerous of the two.
