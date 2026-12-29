# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-29T13:45:30+00:00
- Opinions considered: **337540**; matched to a closing price: **326281**; no closing price found: **11259**.
- Within that count, priced before face-off but no close near face-off: **10866** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **326** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **6035** opinion(s), 307 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 326281 | 102672 | 103591 | 46.1% [45.7%, 46.5%] | +0.64% [+0.50%, +0.78%] | -4.3% [-4.4%, -4.3%] (195999) | 611 |

11259 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 15373 | 7500 | 3515 | 63.2% [61.8%, 64.7%] | +2.31% [+1.96%, +2.66%] | -1.8% [-2.1%, -1.5%] (12820) | 610 |

488 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1187 | 680 | 237 | 71.6% [67.7%, 75.2%] | +3.63% [+2.46%, +4.81%] | -0.6% [-1.1%, -0.1%] (1079) | 471 |

35 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 36080 | 11808 | 10719 | 46.6% [45.4%, 47.7%] | -0.34% [-0.61%, -0.06%] | -3.9% [-4.0%, -3.8%] (22180) | 605 |
| `assists` | bets | 1888 | 823 | 495 | 59.1% [55.1%, 63.0%] | +0.85% [+0.60%, +1.10%] | -2.1% [-2.3%, -1.8%] (1881) | 580 |
| `assists` | best-bet bar | 141 | 60 | 36 | 57.1% [42.7%, 70.5%] | +1.23% [+0.24%, +2.21%] | -1.6% [-2.6%, -0.6%] (141) | 126 |
| `blocked_shots` | opinions | 2419 | 385 | 1553 | 44.5% [36.9%, 52.3%] | -0.12% [-0.46%, +0.22%] | -7.8% [-8.1%, -7.5%] (1087) | 274 |
| `blocked_shots` | bets | 208 | 43 | 137 | 60.6% [43.0%, 75.8%] | +0.55% [-0.36%, +1.46%] | -6.9% [-7.5%, -6.3%] (190) | 149 |
| `blocked_shots` | best-bet bar | 36 | 13 | 21 | 86.7% [49.7%, 97.7%] | +1.69% [+0.18%, +3.20%] | -5.7% [-7.1%, -4.4%] (36) | 34 |
| `goalie_saves` | opinions | 13599 | 3623 | 5695 | 45.8% [41.8%, 49.9%] | -0.50% [-1.01%, +0.01%] | -3.8% [-4.1%, -3.4%] (2420) | 417 |
| `goalie_saves` | bets | 851 | 484 | 245 | 79.9% [70.0%, 87.1%] | +5.77% [+2.07%, +9.47%] | +0.2% [-2.2%, +2.6%] (227) | 174 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 75740 | 19910 | 33085 | 46.7% [45.4%, 47.9%] | +1.06% [+0.78%, +1.34%] | -3.8% [-4.0%, -3.7%] (29262) | 605 |
| `goals` | bets | 507 | 262 | 121 | 67.9% [60.3%, 74.6%] | +2.71% [+1.75%, +3.67%] | -1.9% [-2.7%, -1.2%] (434) | 303 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1212 | 529 | 146 | 49.6% [45.3%, 54.0%] | -0.24% [-0.54%, +0.05%] | -2.0% [-2.3%, -1.7%] (1212) | 606 |
| `moneyline` | bets | 181 | 97 | 19 | 59.9% [48.6%, 70.2%] | +0.59% [-0.29%, +1.46%] | -1.1% [-2.0%, -0.3%] (181) | 181 |
| `moneyline` | best-bet bar | 15 | 7 | 2 | 53.8% [21.3%, 83.4%] | +1.20% [-3.22%, +5.61%] | -0.9% [-5.4%, +3.5%] (15) | 15 |
| `points` | opinions | 69790 | 22573 | 18219 | 43.8% [42.8%, 44.7%] | +1.59% [+0.93%, +2.25%] | -5.1% [-5.3%, -5.0%] (53244) | 605 |
| `points` | bets | 3347 | 1526 | 753 | 58.8% [55.4%, 62.2%] | +1.98% [+0.29%, +3.67%] | -1.1% [-2.8%, +0.5%] (3343) | 598 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 9868 | 3857 | 2339 | 51.2% [49.6%, 52.9%] | +0.36% [+0.14%, +0.59%] | -2.7% [-2.9%, -2.5%] (8611) | 611 |
| `puck_line` | bets | 666 | 332 | 146 | 63.8% [55.8%, 71.2%] | +0.80% [+0.18%, +1.42%] | -1.9% [-2.5%, -1.3%] (665) | 357 |
| `puck_line` | best-bet bar | 25 | 15 | 3 | 68.2% [36.4%, 88.9%] | +1.69% [-0.63%, +4.01%] | -0.5% [-2.2%, +1.3%] (25) | 21 |
| `regulation_3_way` | opinions | 1815 | 652 | 438 | 47.3% [43.5%, 51.2%] | -0.18% [-0.43%, +0.07%] | — | 605 |
| `regulation_3_way` | bets | 418 | 189 | 86 | 56.9% [49.1%, 64.5%] | +0.52% [-0.13%, +1.18%] | — | 418 |
| `regulation_3_way` | best-bet bar | 51 | 26 | 6 | 57.8% [37.1%, 76.0%] | +1.41% [-0.91%, +3.74%] | — | 51 |
| `shots_on_goal` | opinions | 73713 | 24428 | 19998 | 45.5% [44.2%, 46.8%] | +0.43% [+0.16%, +0.71%] | -4.4% [-4.5%, -4.3%] (36594) | 605 |
| `shots_on_goal` | bets | 5218 | 2751 | 1083 | 66.5% [63.8%, 69.2%] | +3.50% [+2.90%, +4.11%] | -1.1% [-1.4%, -0.7%] (3810) | 602 |
| `shots_on_goal` | best-bet bar | 648 | 411 | 110 | 76.4% [70.3%, 81.6%] | +3.71% [+2.93%, +4.49%] | +0.9% [+0.1%, +1.6%] (628) | 375 |
| `team_total` | opinions | 26495 | 9438 | 7018 | 48.5% [47.4%, 49.5%] | +0.03% [-0.07%, +0.13%] | -4.7% [-4.8%, -4.6%] (26184) | 605 |
| `team_total` | bets | 1062 | 500 | 227 | 59.9% [50.3%, 68.8%] | +0.88% [+0.08%, +1.68%] | -4.2% [-4.9%, -3.4%] (1062) | 262 |
| `team_total` | best-bet bar | 65 | 33 | 13 | 63.5% [34.1%, 85.3%] | +1.67% [-1.07%, +4.41%] | -3.6% [-6.2%, -1.0%] (65) | 28 |
| `total_goals` | opinions | 15176 | 5335 | 4275 | 48.9% [47.6%, 50.3%] | +0.14% [-0.01%, +0.29%] | -3.4% [-3.5%, -3.2%] (14831) | 611 |
| `total_goals` | bets | 907 | 436 | 169 | 59.1% [49.2%, 68.3%] | +0.82% [+0.02%, +1.62%] | -3.0% [-3.7%, -2.2%] (907) | 196 |
| `total_goals` | best-bet bar | 60 | 18 | 19 | 43.9% [16.5%, 75.6%] | -0.49% [-2.58%, +1.60%] | -4.4% [-6.3%, -2.5%] (60) | 18 |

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
