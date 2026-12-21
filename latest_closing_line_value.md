# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-21T22:54:09+00:00
- Opinions considered: **314429**; matched to a closing price: **303634**; no closing price found: **10795**.
- Within that count, priced before face-off but no close near face-off: **10415** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **313** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **2167** opinion(s), 87 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 303634 | 95615 | 95791 | 46.0% [45.6%, 46.5%] | +0.62% [+0.47%, +0.77%] | -4.4% [-4.4%, -4.3%] (184737) | 571 |

10795 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 14305 | 7010 | 3269 | 63.5% [62.0%, 65.0%] | +2.33% [+1.96%, +2.70%] | -1.8% [-2.1%, -1.4%] (11990) | 570 |

479 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1115 | 639 | 222 | 71.6% [67.6%, 75.2%] | +3.67% [+2.43%, +4.91%] | -0.6% [-1.1%, -0.1%] (1013) | 438 |

35 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 33480 | 10993 | 9971 | 46.8% [45.6%, 48.0%] | -0.31% [-0.60%, -0.02%] | -3.9% [-4.0%, -3.8%] (20637) | 565 |
| `assists` | bets | 1734 | 758 | 466 | 59.8% [55.6%, 63.8%] | +0.89% [+0.63%, +1.15%] | -2.0% [-2.3%, -1.7%] (1727) | 540 |
| `assists` | best-bet bar | 130 | 55 | 34 | 57.3% [42.1%, 71.2%] | +1.28% [+0.24%, +2.32%] | -1.5% [-2.5%, -0.4%] (130) | 116 |
| `blocked_shots` | opinions | 2175 | 367 | 1353 | 44.6% [36.8%, 52.7%] | -0.13% [-0.51%, +0.25%] | -7.8% [-8.1%, -7.5%] (989) | 250 |
| `blocked_shots` | bets | 190 | 41 | 122 | 60.3% [42.5%, 75.8%] | +0.55% [-0.43%, +1.53%] | -6.8% [-7.4%, -6.2%] (173) | 136 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 12211 | 3308 | 5013 | 46.0% [41.8%, 50.2%] | -0.44% [-0.98%, +0.11%] | -3.7% [-4.1%, -3.4%] (2195) | 378 |
| `goalie_saves` | bets | 796 | 459 | 219 | 79.5% [69.2%, 87.1%] | +6.01% [+2.07%, +9.94%] | +0.3% [-2.3%, +2.9%] (213) | 162 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 71408 | 18610 | 31303 | 46.4% [45.2%, 47.7%] | +0.95% [+0.67%, +1.23%] | -3.8% [-4.0%, -3.7%] (28666) | 565 |
| `goals` | bets | 482 | 245 | 118 | 67.3% [59.4%, 74.3%] | +2.64% [+1.65%, +3.64%] | -2.0% [-2.8%, -1.2%] (416) | 285 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1132 | 495 | 134 | 49.6% [45.1%, 54.1%] | -0.25% [-0.55%, +0.06%] | -2.0% [-2.3%, -1.7%] (1132) | 566 |
| `moneyline` | bets | 168 | 92 | 19 | 61.7% [50.0%, 72.3%] | +0.69% [-0.20%, +1.58%] | -1.0% [-1.9%, -0.1%] (168) | 168 |
| `moneyline` | best-bet bar | 14 | 6 | 2 | 50.0% [18.1%, 81.9%] | +0.37% [-3.64%, +4.38%] | -1.8% [-5.8%, +2.2%] (14) | 14 |
| `points` | opinions | 64968 | 21029 | 16787 | 43.6% [42.7%, 44.6%] | +1.64% [+0.94%, +2.34%] | -5.2% [-5.3%, -5.0%] (49623) | 565 |
| `points` | bets | 3094 | 1420 | 698 | 59.3% [55.7%, 62.8%] | +2.09% [+0.26%, +3.91%] | -1.0% [-2.8%, +0.8%] (3090) | 559 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 9257 | 3629 | 2189 | 51.3% [49.6%, 53.0%] | +0.36% [+0.12%, +0.59%] | -2.7% [-3.0%, -2.5%] (8083) | 571 |
| `puck_line` | bets | 615 | 316 | 130 | 65.2% [56.8%, 72.6%] | +0.84% [+0.18%, +1.49%] | -1.9% [-2.5%, -1.3%] (614) | 331 |
| `puck_line` | best-bet bar | 23 | 14 | 3 | 70.0% [36.6%, 90.4%] | +1.74% [-0.56%, +4.04%] | -0.6% [-2.3%, +1.2%] (23) | 19 |
| `regulation_3_way` | opinions | 1695 | 616 | 397 | 47.5% [43.5%, 51.4%] | -0.19% [-0.45%, +0.08%] | — | 565 |
| `regulation_3_way` | bets | 390 | 181 | 80 | 58.4% [50.3%, 66.1%] | +0.58% [-0.09%, +1.26%] | — | 390 |
| `regulation_3_way` | best-bet bar | 47 | 23 | 6 | 56.1% [34.8%, 75.4%] | +1.14% [-1.25%, +3.53%] | — | 47 |
| `shots_on_goal` | opinions | 68078 | 22643 | 18043 | 45.3% [43.9%, 46.6%] | +0.36% [+0.08%, +0.65%] | -4.4% [-4.5%, -4.3%] (34789) | 565 |
| `shots_on_goal` | bets | 4825 | 2533 | 1003 | 66.3% [63.4%, 69.0%] | +3.43% [+2.81%, +4.04%] | -1.1% [-1.4%, -0.7%] (3578) | 562 |
| `shots_on_goal` | best-bet bar | 608 | 382 | 102 | 75.5% [69.2%, 80.9%] | +3.65% [+2.84%, +4.46%] | +0.8% [+0.1%, +1.6%] (590) | 349 |
| `team_total` | opinions | 24701 | 8819 | 6500 | 48.5% [47.4%, 49.5%] | +0.03% [-0.07%, +0.13%] | -4.7% [-4.8%, -4.6%] (24412) | 565 |
| `team_total` | bets | 1017 | 485 | 214 | 60.4% [50.6%, 69.4%] | +0.85% [+0.05%, +1.66%] | -4.2% [-4.9%, -3.4%] (1017) | 250 |
| `team_total` | best-bet bar | 58 | 31 | 11 | 66.0% [35.3%, 87.3%] | +1.63% [-1.24%, +4.50%] | -3.7% [-6.4%, -1.0%] (58) | 26 |
| `total_goals` | opinions | 14155 | 4972 | 3995 | 48.9% [47.5%, 50.4%] | +0.13% [-0.02%, +0.29%] | -3.4% [-3.5%, -3.2%] (13837) | 571 |
| `total_goals` | bets | 874 | 423 | 166 | 59.7% [49.7%, 69.0%] | +0.87% [+0.06%, +1.68%] | -2.9% [-3.7%, -2.2%] (874) | 189 |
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
