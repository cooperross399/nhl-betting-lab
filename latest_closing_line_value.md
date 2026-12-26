# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-26T13:42:57+00:00
- Opinions considered: **323117**; matched to a closing price: **312025**; no closing price found: **11092**.
- Within that count, priced before face-off but no close near face-off: **10710** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **315** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **6487** opinion(s), 325 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 312025 | 98475 | 98389 | 46.1% [45.7%, 46.5%] | +0.66% [+0.51%, +0.81%] | -4.4% [-4.4%, -4.3%] (189030) | 586 |

11092 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 14702 | 7229 | 3322 | 63.5% [62.1%, 65.0%] | +2.37% [+2.01%, +2.73%] | -1.8% [-2.1%, -1.4%] (12285) | 585 |

486 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1137 | 654 | 225 | 71.7% [67.8%, 75.3%] | +3.69% [+2.47%, +4.91%] | -0.5% [-1.0%, -0.0%] (1033) | 448 |

35 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 34362 | 11276 | 10206 | 46.7% [45.5%, 47.9%] | -0.32% [-0.60%, -0.03%] | -3.9% [-4.0%, -3.8%] (21200) | 580 |
| `assists` | bets | 1782 | 780 | 471 | 59.5% [55.3%, 63.5%] | +0.88% [+0.62%, +1.14%] | -2.0% [-2.3%, -1.8%] (1775) | 555 |
| `assists` | best-bet bar | 133 | 55 | 35 | 56.1% [41.2%, 70.0%] | +1.21% [+0.18%, +2.24%] | -1.6% [-2.6%, -0.5%] (133) | 119 |
| `blocked_shots` | opinions | 2310 | 377 | 1466 | 44.7% [36.9%, 52.7%] | -0.12% [-0.48%, +0.23%] | -7.8% [-8.1%, -7.5%] (1039) | 260 |
| `blocked_shots` | bets | 196 | 41 | 128 | 60.3% [42.5%, 75.8%] | +0.54% [-0.41%, +1.49%] | -6.8% [-7.5%, -6.2%] (179) | 140 |
| `blocked_shots` | best-bet bar | 34 | 13 | 19 | 86.7% [49.7%, 97.7%] | +1.79% [+0.20%, +3.37%] | -5.6% [-7.0%, -4.2%] (34) | 32 |
| `goalie_saves` | opinions | 12722 | 3409 | 5250 | 45.6% [41.5%, 49.8%] | -0.47% [-1.00%, +0.07%] | -3.7% [-4.1%, -3.4%] (2273) | 393 |
| `goalie_saves` | bets | 813 | 472 | 223 | 80.0% [69.9%, 87.4%] | +6.01% [+2.15%, +9.86%] | +0.4% [-2.1%, +2.9%] (217) | 166 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 73027 | 19160 | 31916 | 46.6% [45.4%, 47.8%] | +1.03% [+0.74%, +1.31%] | -3.8% [-4.0%, -3.7%] (28905) | 580 |
| `goals` | bets | 493 | 253 | 119 | 67.6% [59.9%, 74.6%] | +2.68% [+1.70%, +3.66%] | -2.0% [-2.8%, -1.2%] (422) | 292 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1162 | 505 | 140 | 49.4% [45.0%, 53.9%] | -0.25% [-0.55%, +0.04%] | -2.0% [-2.3%, -1.7%] (1162) | 581 |
| `moneyline` | bets | 174 | 95 | 19 | 61.3% [49.8%, 71.7%] | +0.62% [-0.25%, +1.49%] | -1.1% [-1.9%, -0.2%] (174) | 174 |
| `moneyline` | best-bet bar | 14 | 6 | 2 | 50.0% [18.1%, 81.9%] | +0.37% [-3.64%, +4.38%] | -1.8% [-5.8%, +2.2%] (14) | 14 |
| `points` | opinions | 66597 | 21568 | 17194 | 43.7% [42.7%, 44.6%] | +1.66% [+0.97%, +2.35%] | -5.2% [-5.3%, -5.0%] (50973) | 580 |
| `points` | bets | 3177 | 1458 | 705 | 59.0% [55.4%, 62.4%] | +2.04% [+0.26%, +3.82%] | -1.1% [-2.8%, +0.7%] (3173) | 574 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 9486 | 3705 | 2239 | 51.1% [49.4%, 52.8%] | +0.35% [+0.12%, +0.58%] | -2.7% [-2.9%, -2.5%] (8281) | 586 |
| `puck_line` | bets | 634 | 320 | 136 | 64.3% [56.1%, 71.7%] | +0.80% [+0.16%, +1.44%] | -1.9% [-2.5%, -1.4%] (633) | 341 |
| `puck_line` | best-bet bar | 23 | 14 | 3 | 70.0% [36.6%, 90.4%] | +1.74% [-0.56%, +4.04%] | -0.6% [-2.3%, +1.2%] (23) | 19 |
| `regulation_3_way` | opinions | 1740 | 628 | 413 | 47.3% [43.4%, 51.3%] | -0.19% [-0.45%, +0.07%] | — | 580 |
| `regulation_3_way` | bets | 402 | 183 | 82 | 57.2% [49.2%, 64.8%] | +0.51% [-0.15%, +1.17%] | — | 402 |
| `regulation_3_way` | best-bet bar | 48 | 23 | 6 | 54.8% [33.8%, 74.1%] | +1.10% [-1.24%, +3.44%] | — | 48 |
| `shots_on_goal` | opinions | 70311 | 23525 | 18685 | 45.6% [44.3%, 46.9%] | +0.47% [+0.18%, +0.75%] | -4.4% [-4.5%, -4.3%] (35519) | 580 |
| `shots_on_goal` | bets | 4989 | 2651 | 1020 | 66.8% [64.0%, 69.5%] | +3.59% [+2.96%, +4.21%] | -1.0% [-1.4%, -0.7%] (3670) | 577 |
| `shots_on_goal` | best-bet bar | 625 | 397 | 103 | 76.1% [69.9%, 81.3%] | +3.74% [+2.93%, +4.54%] | +0.9% [+0.1%, +1.7%] (606) | 359 |
| `team_total` | opinions | 25400 | 9071 | 6689 | 48.5% [47.4%, 49.5%] | +0.03% [-0.07%, +0.13%] | -4.7% [-4.8%, -4.6%] (25100) | 580 |
| `team_total` | bets | 1032 | 488 | 219 | 60.0% [50.3%, 69.0%] | +0.84% [+0.05%, +1.63%] | -4.2% [-5.0%, -3.4%] (1032) | 255 |
| `team_total` | best-bet bar | 58 | 31 | 11 | 66.0% [35.3%, 87.3%] | +1.63% [-1.24%, +4.50%] | -3.7% [-6.4%, -1.0%] (58) | 26 |
| `total_goals` | opinions | 14534 | 5117 | 4085 | 49.0% [47.6%, 50.4%] | +0.14% [-0.02%, +0.29%] | -3.4% [-3.5%, -3.2%] (14204) | 586 |
| `total_goals` | bets | 890 | 431 | 166 | 59.5% [49.7%, 68.7%] | +0.85% [+0.05%, +1.65%] | -2.9% [-3.7%, -2.2%] (890) | 193 |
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
