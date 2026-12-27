# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-27T13:45:55+00:00
- Opinions considered: **330173**; matched to a closing price: **318991**; no closing price found: **11182**.
- Within that count, priced before face-off but no close near face-off: **10794** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **321** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **3405** opinion(s), 154 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 318991 | 100433 | 101179 | 46.1% [45.7%, 46.5%] | +0.66% [+0.51%, +0.80%] | -4.4% [-4.4%, -4.3%] (192363) | 597 |

11182 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 15056 | 7356 | 3440 | 63.3% [61.9%, 64.7%] | +2.34% [+1.98%, +2.69%] | -1.8% [-2.1%, -1.5%] (12562) | 596 |

487 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1157 | 663 | 232 | 71.7% [67.8%, 75.2%] | +3.68% [+2.47%, +4.88%] | -0.5% [-1.1%, -0.0%] (1052) | 458 |

35 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 35226 | 11526 | 10488 | 46.6% [45.4%, 47.8%] | -0.32% [-0.60%, -0.04%] | -3.9% [-4.0%, -3.8%] (21711) | 591 |
| `assists` | bets | 1832 | 800 | 485 | 59.4% [55.3%, 63.4%] | +0.87% [+0.61%, +1.12%] | -2.1% [-2.3%, -1.8%] (1825) | 566 |
| `assists` | best-bet bar | 137 | 57 | 36 | 56.4% [41.7%, 70.1%] | +1.21% [+0.21%, +2.22%] | -1.6% [-2.6%, -0.6%] (137) | 122 |
| `blocked_shots` | opinions | 2395 | 383 | 1539 | 44.7% [37.1%, 52.6%] | -0.11% [-0.46%, +0.23%] | -7.8% [-8.1%, -7.5%] (1077) | 271 |
| `blocked_shots` | bets | 205 | 43 | 135 | 61.4% [43.7%, 76.6%] | +0.57% [-0.35%, +1.49%] | -6.9% [-7.5%, -6.3%] (187) | 146 |
| `blocked_shots` | best-bet bar | 35 | 13 | 20 | 86.7% [49.7%, 97.7%] | +1.74% [+0.19%, +3.28%] | -5.7% [-7.1%, -4.3%] (35) | 33 |
| `goalie_saves` | opinions | 13205 | 3483 | 5570 | 45.6% [41.6%, 49.7%] | -0.46% [-0.98%, +0.05%] | -3.8% [-4.1%, -3.4%] (2356) | 404 |
| `goalie_saves` | bets | 834 | 475 | 240 | 80.0% [69.9%, 87.3%] | +5.86% [+2.09%, +9.63%] | +0.3% [-2.2%, +2.7%] (223) | 171 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 74196 | 19521 | 32433 | 46.7% [45.5%, 48.0%] | +1.05% [+0.77%, +1.34%] | -3.8% [-4.0%, -3.7%] (29052) | 591 |
| `goals` | bets | 502 | 259 | 120 | 67.8% [60.2%, 74.6%] | +2.70% [+1.73%, +3.66%] | -2.0% [-2.8%, -1.2%] (430) | 298 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1184 | 515 | 143 | 49.5% [45.1%, 53.9%] | -0.24% [-0.54%, +0.05%] | -2.0% [-2.3%, -1.7%] (1184) | 592 |
| `moneyline` | bets | 178 | 96 | 19 | 60.4% [49.0%, 70.7%] | +0.62% [-0.26%, +1.50%] | -1.1% [-1.9%, -0.2%] (178) | 178 |
| `moneyline` | best-bet bar | 15 | 7 | 2 | 53.8% [21.3%, 83.4%] | +1.20% [-3.22%, +5.61%] | -0.9% [-5.4%, +3.5%] (15) | 15 |
| `points` | opinions | 68128 | 22078 | 17719 | 43.8% [42.8%, 44.8%] | +1.64% [+0.96%, +2.31%] | -5.1% [-5.3%, -5.0%] (52013) | 591 |
| `points` | bets | 3268 | 1489 | 734 | 58.8% [55.3%, 62.2%] | +2.00% [+0.27%, +3.73%] | -1.1% [-2.8%, +0.6%] (3264) | 585 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 9655 | 3772 | 2285 | 51.2% [49.5%, 52.8%] | +0.36% [+0.13%, +0.58%] | -2.7% [-2.9%, -2.5%] (8427) | 597 |
| `puck_line` | bets | 646 | 324 | 138 | 63.8% [55.6%, 71.2%] | +0.81% [+0.17%, +1.45%] | -1.9% [-2.5%, -1.3%] (645) | 347 |
| `puck_line` | best-bet bar | 25 | 15 | 3 | 68.2% [36.4%, 88.9%] | +1.69% [-0.63%, +4.01%] | -0.5% [-2.2%, +1.3%] (25) | 21 |
| `regulation_3_way` | opinions | 1773 | 639 | 423 | 47.3% [43.5%, 51.2%] | -0.18% [-0.44%, +0.07%] | — | 591 |
| `regulation_3_way` | bets | 410 | 187 | 82 | 57.0% [49.1%, 64.6%] | +0.54% [-0.13%, +1.20%] | — | 410 |
| `regulation_3_way` | best-bet bar | 49 | 24 | 6 | 55.8% [35.0%, 74.8%] | +1.37% [-1.05%, +3.79%] | — | 49 |
| `shots_on_goal` | opinions | 72121 | 23932 | 19442 | 45.4% [44.1%, 46.7%] | +0.44% [+0.15%, +0.72%] | -4.4% [-4.5%, -4.3%] (36075) | 591 |
| `shots_on_goal` | bets | 5116 | 2695 | 1061 | 66.5% [63.7%, 69.1%] | +3.52% [+2.90%, +4.13%] | -1.1% [-1.4%, -0.7%] (3745) | 588 |
| `shots_on_goal` | best-bet bar | 634 | 399 | 108 | 75.9% [69.7%, 81.1%] | +3.68% [+2.89%, +4.47%] | +0.8% [+0.1%, +1.6%] (615) | 365 |
| `team_total` | opinions | 25916 | 9237 | 6856 | 48.5% [47.4%, 49.5%] | +0.03% [-0.07%, +0.13%] | -4.7% [-4.8%, -4.6%] (25612) | 591 |
| `team_total` | bets | 1049 | 497 | 223 | 60.2% [50.5%, 69.1%] | +0.90% [+0.10%, +1.70%] | -4.1% [-4.9%, -3.4%] (1049) | 259 |
| `team_total` | best-bet bar | 60 | 33 | 11 | 67.3% [37.1%, 87.8%] | +1.90% [-0.97%, +4.78%] | -3.4% [-6.1%, -0.7%] (60) | 27 |
| `total_goals` | opinions | 14818 | 5213 | 4175 | 49.0% [47.6%, 50.4%] | +0.14% [-0.02%, +0.29%] | -3.4% [-3.5%, -3.2%] (14482) | 597 |
| `total_goals` | bets | 896 | 434 | 169 | 59.7% [49.8%, 68.8%] | +0.85% [+0.05%, +1.65%] | -2.9% [-3.7%, -2.2%] (896) | 194 |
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
