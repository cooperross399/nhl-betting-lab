# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-27T22:44:37+00:00
- Opinions considered: **331209**; matched to a closing price: **320020**; no closing price found: **11189**.
- Within that count, priced before face-off but no close near face-off: **10801** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **321** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **2514** opinion(s), 126 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 320020 | 100716 | 101593 | 46.1% [45.7%, 46.5%] | +0.65% [+0.51%, +0.80%] | -4.4% [-4.4%, -4.3%] (192921) | 599 |

11189 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 15086 | 7370 | 3449 | 63.3% [61.9%, 64.8%] | +2.33% [+1.98%, +2.69%] | -1.8% [-2.1%, -1.5%] (12587) | 598 |

487 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1159 | 663 | 234 | 71.7% [67.8%, 75.2%] | +3.67% [+2.47%, +4.87%] | -0.6% [-1.1%, -0.0%] (1054) | 460 |

35 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 35326 | 11563 | 10527 | 46.6% [45.5%, 47.8%] | -0.32% [-0.60%, -0.04%] | -3.9% [-4.0%, -3.8%] (21769) | 593 |
| `assists` | bets | 1836 | 801 | 487 | 59.4% [55.3%, 63.4%] | +0.87% [+0.61%, +1.12%] | -2.1% [-2.3%, -1.8%] (1829) | 568 |
| `assists` | best-bet bar | 137 | 57 | 36 | 56.4% [41.7%, 70.1%] | +1.21% [+0.21%, +2.22%] | -1.6% [-2.6%, -0.6%] (137) | 122 |
| `blocked_shots` | opinions | 2400 | 383 | 1541 | 44.6% [37.0%, 52.5%] | -0.12% [-0.46%, +0.22%] | -7.8% [-8.1%, -7.5%] (1079) | 272 |
| `blocked_shots` | bets | 206 | 43 | 136 | 61.4% [43.7%, 76.6%] | +0.57% [-0.35%, +1.48%] | -6.9% [-7.5%, -6.3%] (188) | 147 |
| `blocked_shots` | best-bet bar | 36 | 13 | 21 | 86.7% [49.7%, 97.7%] | +1.69% [+0.18%, +3.20%] | -5.7% [-7.1%, -4.4%] (36) | 34 |
| `goalie_saves` | opinions | 13252 | 3485 | 5609 | 45.6% [41.5%, 49.7%] | -0.46% [-0.98%, +0.05%] | -3.7% [-4.1%, -3.4%] (2366) | 405 |
| `goalie_saves` | bets | 834 | 475 | 240 | 80.0% [69.9%, 87.3%] | +5.86% [+2.09%, +9.63%] | +0.3% [-2.2%, +2.7%] (223) | 171 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 74422 | 19562 | 32532 | 46.7% [45.5%, 47.9%] | +1.04% [+0.76%, +1.33%] | -3.8% [-4.0%, -3.7%] (29091) | 593 |
| `goals` | bets | 503 | 259 | 121 | 67.8% [60.2%, 74.6%] | +2.69% [+1.73%, +3.65%] | -2.0% [-2.8%, -1.2%] (430) | 299 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1188 | 517 | 143 | 49.5% [45.1%, 53.9%] | -0.24% [-0.54%, +0.05%] | -2.0% [-2.3%, -1.7%] (1188) | 594 |
| `moneyline` | bets | 178 | 96 | 19 | 60.4% [49.0%, 70.7%] | +0.62% [-0.26%, +1.50%] | -1.1% [-1.9%, -0.2%] (178) | 178 |
| `moneyline` | best-bet bar | 15 | 7 | 2 | 53.8% [21.3%, 83.4%] | +1.20% [-3.22%, +5.61%] | -0.9% [-5.4%, +3.5%] (15) | 15 |
| `points` | opinions | 68369 | 22141 | 17819 | 43.8% [42.8%, 44.8%] | +1.63% [+0.95%, +2.30%] | -5.1% [-5.3%, -5.0%] (52199) | 593 |
| `points` | bets | 3276 | 1493 | 735 | 58.8% [55.3%, 62.2%] | +1.99% [+0.26%, +3.72%] | -1.1% [-2.8%, +0.6%] (3272) | 587 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 9683 | 3787 | 2290 | 51.2% [49.6%, 52.9%] | +0.36% [+0.13%, +0.59%] | -2.7% [-2.9%, -2.5%] (8451) | 599 |
| `puck_line` | bets | 648 | 326 | 138 | 63.9% [55.8%, 71.3%] | +0.81% [+0.18%, +1.45%] | -1.9% [-2.5%, -1.3%] (647) | 348 |
| `puck_line` | best-bet bar | 25 | 15 | 3 | 68.2% [36.4%, 88.9%] | +1.69% [-0.63%, +4.01%] | -0.5% [-2.2%, +1.3%] (25) | 21 |
| `regulation_3_way` | opinions | 1779 | 641 | 425 | 47.3% [43.5%, 51.2%] | -0.18% [-0.44%, +0.08%] | — | 593 |
| `regulation_3_way` | bets | 412 | 187 | 82 | 56.7% [48.8%, 64.2%] | +0.52% [-0.14%, +1.18%] | — | 412 |
| `regulation_3_way` | best-bet bar | 49 | 24 | 6 | 55.8% [35.0%, 74.8%] | +1.37% [-1.05%, +3.79%] | — | 49 |
| `shots_on_goal` | opinions | 72349 | 24001 | 19528 | 45.4% [44.1%, 46.8%] | +0.44% [+0.15%, +0.72%] | -4.4% [-4.5%, -4.3%] (36167) | 593 |
| `shots_on_goal` | bets | 5126 | 2700 | 1065 | 66.5% [63.7%, 69.2%] | +3.51% [+2.90%, +4.13%] | -1.1% [-1.4%, -0.7%] (3753) | 590 |
| `shots_on_goal` | best-bet bar | 635 | 399 | 109 | 75.9% [69.7%, 81.1%] | +3.67% [+2.88%, +4.46%] | +0.8% [+0.1%, +1.6%] (616) | 366 |
| `team_total` | opinions | 26009 | 9272 | 6882 | 48.5% [47.4%, 49.5%] | +0.04% [-0.06%, +0.13%] | -4.7% [-4.8%, -4.6%] (25705) | 593 |
| `team_total` | bets | 1049 | 497 | 223 | 60.2% [50.5%, 69.1%] | +0.90% [+0.10%, +1.70%] | -4.1% [-4.9%, -3.4%] (1049) | 259 |
| `team_total` | best-bet bar | 60 | 33 | 11 | 67.3% [37.1%, 87.8%] | +1.90% [-0.97%, +4.78%] | -3.4% [-6.1%, -0.7%] (60) | 27 |
| `total_goals` | opinions | 14869 | 5230 | 4191 | 49.0% [47.6%, 50.4%] | +0.14% [-0.01%, +0.29%] | -3.4% [-3.5%, -3.2%] (14532) | 599 |
| `total_goals` | bets | 898 | 436 | 169 | 59.8% [50.0%, 68.9%] | +0.87% [+0.07%, +1.66%] | -2.9% [-3.7%, -2.2%] (898) | 195 |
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
