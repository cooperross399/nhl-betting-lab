# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-28T22:46:10+00:00
- Opinions considered: **334279**; matched to a closing price: **323038**; no closing price found: **11241**.
- Within that count, priced before face-off but no close near face-off: **10848** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **326** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **3261** opinion(s), 135 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 323038 | 101643 | 102606 | 46.1% [45.7%, 46.5%] | +0.65% [+0.50%, +0.79%] | -4.3% [-4.4%, -4.3%] (194416) | 605 |

11241 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 15239 | 7428 | 3486 | 63.2% [61.8%, 64.6%] | +2.32% [+1.97%, +2.67%] | -1.8% [-2.1%, -1.5%] (12712) | 604 |

487 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1179 | 673 | 237 | 71.4% [67.5%, 75.1%] | +3.63% [+2.44%, +4.81%] | -0.6% [-1.1%, -0.1%] (1072) | 466 |

35 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 35649 | 11675 | 10621 | 46.6% [45.5%, 47.8%] | -0.32% [-0.60%, -0.04%] | -3.9% [-4.0%, -3.8%] (21960) | 599 |
| `assists` | bets | 1856 | 807 | 491 | 59.1% [55.0%, 63.1%] | +0.86% [+0.60%, +1.11%] | -2.1% [-2.3%, -1.8%] (1849) | 574 |
| `assists` | best-bet bar | 138 | 58 | 36 | 56.9% [42.2%, 70.4%] | +1.22% [+0.22%, +2.21%] | -1.6% [-2.6%, -0.6%] (138) | 123 |
| `blocked_shots` | opinions | 2409 | 383 | 1550 | 44.6% [37.0%, 52.5%] | -0.12% [-0.46%, +0.22%] | -7.8% [-8.1%, -7.5%] (1083) | 273 |
| `blocked_shots` | bets | 207 | 43 | 137 | 61.4% [43.7%, 76.6%] | +0.56% [-0.35%, +1.47%] | -6.9% [-7.5%, -6.3%] (189) | 148 |
| `blocked_shots` | best-bet bar | 36 | 13 | 21 | 86.7% [49.7%, 97.7%] | +1.69% [+0.18%, +3.20%] | -5.7% [-7.1%, -4.4%] (36) | 34 |
| `goalie_saves` | opinions | 13425 | 3582 | 5624 | 45.9% [41.9%, 50.0%] | -0.47% [-0.98%, +0.04%] | -3.8% [-4.1%, -3.4%] (2392) | 411 |
| `goalie_saves` | bets | 845 | 483 | 240 | 79.8% [70.0%, 87.1%] | +5.81% [+2.08%, +9.53%] | +0.2% [-2.2%, +2.7%] (225) | 173 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 75072 | 19733 | 32806 | 46.7% [45.5%, 47.9%] | +1.05% [+0.77%, +1.33%] | -3.8% [-4.0%, -3.7%] (29175) | 599 |
| `goals` | bets | 505 | 261 | 121 | 68.0% [60.4%, 74.7%] | +2.72% [+1.76%, +3.69%] | -1.9% [-2.7%, -1.2%] (432) | 301 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1200 | 523 | 145 | 49.6% [45.2%, 54.0%] | -0.24% [-0.54%, +0.05%] | -2.0% [-2.3%, -1.7%] (1200) | 600 |
| `moneyline` | bets | 181 | 97 | 19 | 59.9% [48.6%, 70.2%] | +0.59% [-0.29%, +1.46%] | -1.1% [-2.0%, -0.3%] (181) | 181 |
| `moneyline` | best-bet bar | 15 | 7 | 2 | 53.8% [21.3%, 83.4%] | +1.20% [-3.22%, +5.61%] | -0.9% [-5.4%, +3.5%] (15) | 15 |
| `points` | opinions | 69049 | 22326 | 18039 | 43.8% [42.8%, 44.7%] | +1.60% [+0.93%, +2.27%] | -5.1% [-5.3%, -5.0%] (52715) | 599 |
| `points` | bets | 3306 | 1504 | 744 | 58.7% [55.2%, 62.1%] | +1.98% [+0.27%, +3.69%] | -1.1% [-2.8%, +0.6%] (3302) | 592 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 9775 | 3817 | 2319 | 51.2% [49.5%, 52.9%] | +0.36% [+0.13%, +0.58%] | -2.7% [-2.9%, -2.5%] (8531) | 605 |
| `puck_line` | bets | 659 | 330 | 142 | 63.8% [55.7%, 71.2%] | +0.81% [+0.18%, +1.44%] | -1.9% [-2.5%, -1.3%] (658) | 352 |
| `puck_line` | best-bet bar | 25 | 15 | 3 | 68.2% [36.4%, 88.9%] | +1.69% [-0.63%, +4.01%] | -0.5% [-2.2%, +1.3%] (25) | 21 |
| `regulation_3_way` | opinions | 1797 | 648 | 433 | 47.5% [43.7%, 51.4%] | -0.17% [-0.43%, +0.08%] | — | 599 |
| `regulation_3_way` | bets | 417 | 189 | 85 | 56.9% [49.1%, 64.5%] | +0.53% [-0.13%, +1.18%] | — | 417 |
| `regulation_3_way` | best-bet bar | 51 | 26 | 6 | 57.8% [37.1%, 76.0%] | +1.41% [-0.91%, +3.74%] | — | 51 |
| `shots_on_goal` | opinions | 73053 | 24205 | 19783 | 45.4% [44.1%, 46.7%] | +0.43% [+0.15%, +0.71%] | -4.4% [-4.5%, -4.3%] (36400) | 599 |
| `shots_on_goal` | bets | 5174 | 2721 | 1077 | 66.4% [63.6%, 69.1%] | +3.50% [+2.89%, +4.11%] | -1.1% [-1.4%, -0.7%] (3787) | 596 |
| `shots_on_goal` | best-bet bar | 643 | 406 | 110 | 76.2% [70.0%, 81.4%] | +3.69% [+2.90%, +4.48%] | +0.8% [+0.1%, +1.6%] (624) | 371 |
| `team_total` | opinions | 26216 | 9336 | 6952 | 48.5% [47.4%, 49.5%] | +0.03% [-0.06%, +0.13%] | -4.7% [-4.8%, -4.6%] (25907) | 599 |
| `team_total` | bets | 1062 | 500 | 227 | 59.9% [50.3%, 68.8%] | +0.88% [+0.08%, +1.68%] | -4.2% [-4.9%, -3.4%] (1062) | 262 |
| `team_total` | best-bet bar | 65 | 33 | 13 | 63.5% [34.1%, 85.3%] | +1.67% [-1.07%, +4.41%] | -3.6% [-6.2%, -1.0%] (65) | 28 |
| `total_goals` | opinions | 15019 | 5281 | 4228 | 48.9% [47.6%, 50.3%] | +0.14% [-0.02%, +0.29%] | -3.4% [-3.5%, -3.2%] (14679) | 605 |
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
