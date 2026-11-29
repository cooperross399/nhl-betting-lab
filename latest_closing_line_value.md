# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-11-29T13:51:23+00:00
- Opinions considered: **232573**; matched to a closing price: **223185**; no closing price found: **9388**.
- Within that count, priced before face-off but no close near face-off: **9060** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **261** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **1036** opinion(s), 58 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 223185 | 69585 | 70931 | 45.7% [45.2%, 46.2%] | +0.36% [+0.21%, +0.51%] | -4.4% [-4.5%, -4.4%] (143624) | 415 |

9388 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 10251 | 4973 | 2367 | 63.1% [61.3%, 64.8%] | +2.30% [+1.82%, +2.78%] | -1.7% [-2.1%, -1.2%] (8863) | 414 |

410 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 836 | 487 | 163 | 72.4% [67.8%, 76.5%] | +3.52% [+2.16%, +4.88%] | -0.7% [-1.3%, -0.0%] (773) | 318 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 24402 | 7918 | 7211 | 46.1% [44.7%, 47.4%] | -0.39% [-0.76%, -0.02%] | -4.1% [-4.2%, -3.9%] (15291) | 409 |
| `assists` | bets | 1178 | 510 | 318 | 59.3% [54.1%, 64.3%] | +0.88% [+0.56%, +1.20%] | -2.0% [-2.3%, -1.6%] (1173) | 390 |
| `assists` | best-bet bar | 73 | 27 | 21 | 51.9% [32.3%, 71.0%] | +0.65% [-0.55%, +1.86%] | -1.8% [-3.2%, -0.4%] (73) | 67 |
| `blocked_shots` | opinions | 1536 | 244 | 940 | 40.9% [34.7%, 47.5%] | -0.30% [-0.58%, -0.02%] | -7.8% [-8.2%, -7.5%] (775) | 195 |
| `blocked_shots` | bets | 147 | 34 | 92 | 61.8% [42.4%, 78.1%] | +0.83% [-0.19%, +1.86%] | -6.7% [-7.5%, -6.0%] (138) | 106 |
| `blocked_shots` | best-bet bar | 28 | 12 | 14 | 85.7% [47.5%, 97.6%] | +1.80% [+0.14%, +3.46%] | -5.5% [-7.0%, -4.1%] (28) | 26 |
| `goalie_saves` | opinions | 8146 | 2235 | 3451 | 47.6% [42.6%, 52.7%] | -0.43% [-1.10%, +0.25%] | -3.5% [-3.9%, -3.0%] (1538) | 259 |
| `goalie_saves` | bets | 468 | 273 | 133 | 81.5% [68.7%, 89.8%] | +5.71% [+0.36%, +11.06%] | +0.4% [-2.4%, +3.3%] (159) | 106 |
| `goalie_saves` | best-bet bar | 45 | 38 | 5 | 95.0% [74.8%, 99.2%] | +17.50% [-12.86%, +47.86%] | +8.8% [-10.1%, +27.6%] (20) | 15 |
| `goals` | opinions | 54516 | 14281 | 24266 | 47.2% [45.9%, 48.5%] | +0.87% [+0.56%, +1.18%] | -3.8% [-4.0%, -3.7%] (26043) | 409 |
| `goals` | bets | 349 | 192 | 86 | 73.0% [63.6%, 80.7%] | +2.67% [+1.64%, +3.69%] | -1.8% [-2.7%, -0.9%] (332) | 207 |
| `goals` | best-bet bar | 9 | 5 | 1 | 62.5% [21.1%, 91.2%] | -0.13% [-8.08%, +7.82%] | -4.6% [-11.5%, +2.3%] (9) | 9 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 820 | 354 | 105 | 49.5% [44.2%, 54.8%] | -0.24% [-0.60%, +0.11%] | -2.1% [-2.4%, -1.7%] (820) | 410 |
| `moneyline` | bets | 113 | 57 | 13 | 57.0% [42.8%, 70.1%] | +0.50% [-0.59%, +1.60%] | -1.4% [-2.4%, -0.3%] (113) | 113 |
| `moneyline` | best-bet bar | 10 | 4 | 2 | 50.0% [14.4%, 85.6%] | -0.30% [-5.21%, +4.61%] | -2.5% [-7.4%, +2.3%] (10) | 10 |
| `points` | opinions | 47159 | 14593 | 12167 | 41.7% [40.7%, 42.7%] | +0.60% [-0.08%, +1.27%] | -5.2% [-5.4%, -5.0%] (35951) | 409 |
| `points` | bets | 2190 | 988 | 513 | 58.9% [54.6%, 63.1%] | +2.55% [-0.00%, +5.10%] | -0.4% [-2.9%, +2.1%] (2189) | 405 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 6875 | 2686 | 1710 | 52.0% [50.0%, 54.0%] | +0.41% [+0.13%, +0.69%] | -2.9% [-3.1%, -2.6%] (6035) | 415 |
| `puck_line` | bets | 413 | 212 | 90 | 65.6% [55.7%, 74.4%] | +0.85% [+0.04%, +1.67%] | -2.2% [-3.0%, -1.5%] (412) | 227 |
| `puck_line` | best-bet bar | 18 | 13 | 2 | 81.2% [43.7%, 96.0%] | +2.23% [-0.44%, +4.90%] | -0.3% [-2.2%, +1.6%] (18) | 14 |
| `regulation_3_way` | opinions | 1227 | 452 | 292 | 48.3% [43.7%, 53.0%] | -0.17% [-0.49%, +0.14%] | — | 409 |
| `regulation_3_way` | bets | 266 | 119 | 58 | 57.2% [47.3%, 66.6%] | +0.38% [-0.46%, +1.23%] | — | 266 |
| `regulation_3_way` | best-bet bar | 33 | 16 | 5 | 57.1% [31.9%, 79.1%] | +1.11% [-1.70%, +3.93%] | — | 33 |
| `shots_on_goal` | opinions | 49265 | 16510 | 12573 | 45.0% [43.5%, 46.5%] | +0.27% [-0.05%, +0.58%] | -4.6% [-4.8%, -4.5%] (28374) | 409 |
| `shots_on_goal` | bets | 3557 | 1864 | 724 | 65.8% [62.4%, 69.1%] | +3.20% [+2.55%, +3.86%] | -1.1% [-1.5%, -0.6%] (2777) | 408 |
| `shots_on_goal` | best-bet bar | 456 | 295 | 69 | 76.2% [69.1%, 82.2%] | +3.90% [+2.92%, +4.88%] | +1.1% [+0.2%, +2.0%] (451) | 260 |
| `team_total` | opinions | 18574 | 6636 | 5089 | 49.2% [48.0%, 50.4%] | +0.09% [-0.02%, +0.21%] | -4.8% [-4.9%, -4.7%] (18355) | 409 |
| `team_total` | bets | 778 | 360 | 174 | 59.6% [47.9%, 70.3%] | +0.79% [-0.17%, +1.75%] | -4.3% [-5.3%, -3.4%] (778) | 182 |
| `team_total` | best-bet bar | 48 | 26 | 10 | 68.4% [32.8%, 90.6%] | +1.58% [-1.74%, +4.90%] | -4.1% [-7.1%, -1.0%] (48) | 21 |
| `total_goals` | opinions | 10291 | 3542 | 3021 | 48.7% [47.0%, 50.4%] | +0.13% [-0.05%, +0.31%] | -3.4% [-3.6%, -3.3%] (10068) | 415 |
| `total_goals` | bets | 672 | 307 | 132 | 56.9% [45.4%, 67.6%] | +0.88% [-0.06%, +1.82%] | -3.0% [-3.9%, -2.1%] (672) | 139 |
| `total_goals` | best-bet bar | 48 | 13 | 16 | 40.6% [13.3%, 75.4%] | -0.50% [-2.86%, +1.87%] | -4.5% [-6.5%, -2.5%] (48) | 15 |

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
