# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-31T13:49:06+00:00
- Opinions considered: **346602**; matched to a closing price: **335186**; no closing price found: **11416**.
- Within that count, priced before face-off but no close near face-off: **11015** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **334** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **3968** opinion(s), 202 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 335186 | 105467 | 106257 | 46.1% [45.6%, 46.5%] | +0.65% [+0.51%, +0.79%] | -4.3% [-4.4%, -4.3%] (200398) | 627 |

11416 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 15838 | 7686 | 3624 | 62.9% [61.5%, 64.3%] | +2.27% [+1.93%, +2.61%] | -1.8% [-2.2%, -1.5%] (13182) | 626 |

499 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1212 | 690 | 244 | 71.3% [67.4%, 74.8%] | +3.61% [+2.45%, +4.76%] | -0.6% [-1.1%, -0.1%] (1098) | 481 |

36 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 36992 | 12094 | 10938 | 46.4% [45.3%, 47.6%] | -0.35% [-0.62%, -0.08%] | -3.9% [-4.0%, -3.8%] (22745) | 621 |
| `assists` | bets | 1949 | 845 | 506 | 58.6% [54.6%, 62.5%] | +0.82% [+0.58%, +1.07%] | -2.1% [-2.3%, -1.8%] (1942) | 596 |
| `assists` | best-bet bar | 146 | 62 | 38 | 57.4% [43.1%, 70.5%] | +1.18% [+0.23%, +2.14%] | -1.7% [-2.7%, -0.7%] (146) | 130 |
| `blocked_shots` | opinions | 2523 | 399 | 1626 | 44.5% [37.1%, 52.1%] | -0.14% [-0.48%, +0.20%] | -7.8% [-8.1%, -7.5%] (1133) | 285 |
| `blocked_shots` | bets | 216 | 46 | 141 | 61.3% [44.4%, 75.9%] | +0.64% [-0.25%, +1.54%] | -6.8% [-7.4%, -6.2%] (198) | 155 |
| `blocked_shots` | best-bet bar | 38 | 14 | 22 | 87.5% [51.7%, 97.9%] | +1.91% [+0.28%, +3.53%] | -5.6% [-7.0%, -4.1%] (38) | 36 |
| `goalie_saves` | opinions | 14151 | 3734 | 5975 | 45.7% [41.7%, 49.7%] | -0.56% [-1.05%, -0.06%] | -3.8% [-4.1%, -3.5%] (2494) | 433 |
| `goalie_saves` | bets | 872 | 494 | 249 | 79.3% [69.5%, 86.5%] | +5.64% [+2.02%, +9.25%] | +0.1% [-2.3%, +2.5%] (232) | 180 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 77472 | 20390 | 33733 | 46.6% [45.4%, 47.8%] | +1.07% [+0.79%, +1.35%] | -3.8% [-4.0%, -3.7%] (29515) | 621 |
| `goals` | bets | 521 | 269 | 127 | 68.3% [60.8%, 74.9%] | +2.74% [+1.79%, +3.68%] | -1.9% [-2.7%, -1.2%] (444) | 313 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1244 | 546 | 148 | 49.8% [45.5%, 54.1%] | -0.23% [-0.52%, +0.06%] | -2.0% [-2.3%, -1.7%] (1244) | 622 |
| `moneyline` | bets | 187 | 101 | 20 | 60.5% [49.4%, 70.6%] | +0.62% [-0.23%, +1.48%] | -1.1% [-1.9%, -0.2%] (187) | 187 |
| `moneyline` | best-bet bar | 16 | 8 | 2 | 57.1% [24.3%, 84.7%] | +1.21% [-2.93%, +5.34%] | -0.9% [-5.1%, +3.2%] (16) | 16 |
| `points` | opinions | 71665 | 23240 | 18675 | 43.9% [42.9%, 44.8%] | +1.65% [+1.00%, +2.31%] | -5.1% [-5.3%, -5.0%] (54666) | 621 |
| `points` | bets | 3463 | 1566 | 785 | 58.5% [55.0%, 61.8%] | +1.92% [+0.29%, +3.56%] | -1.2% [-2.8%, +0.4%] (3459) | 614 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 10111 | 3958 | 2389 | 51.3% [49.6%, 52.9%] | +0.38% [+0.15%, +0.60%] | -2.7% [-2.9%, -2.5%] (8815) | 627 |
| `puck_line` | bets | 684 | 340 | 149 | 63.6% [55.6%, 70.8%] | +0.79% [+0.18%, +1.39%] | -1.9% [-2.5%, -1.4%] (683) | 366 |
| `puck_line` | best-bet bar | 26 | 15 | 3 | 65.2% [34.3%, 87.1%] | +1.56% [-0.71%, +3.83%] | -0.6% [-2.4%, +1.1%] (26) | 22 |
| `regulation_3_way` | opinions | 1863 | 675 | 445 | 47.6% [43.8%, 51.4%] | -0.17% [-0.42%, +0.08%] | — | 621 |
| `regulation_3_way` | bets | 430 | 195 | 87 | 56.9% [49.1%, 64.3%] | +0.50% [-0.14%, +1.15%] | — | 430 |
| `regulation_3_way` | best-bet bar | 54 | 28 | 6 | 58.3% [38.2%, 76.0%] | +1.51% [-0.71%, +3.73%] | — | 54 |
| `shots_on_goal` | opinions | 76040 | 25122 | 20646 | 45.4% [44.1%, 46.6%] | +0.41% [+0.13%, +0.68%] | -4.4% [-4.5%, -4.3%] (37341) | 621 |
| `shots_on_goal` | bets | 5375 | 2823 | 1113 | 66.2% [63.5%, 68.9%] | +3.45% [+2.85%, +4.05%] | -1.1% [-1.4%, -0.7%] (3896) | 618 |
| `shots_on_goal` | best-bet bar | 661 | 415 | 114 | 75.9% [69.8%, 81.0%] | +3.70% [+2.91%, +4.48%] | +0.8% [+0.1%, +1.6%] (638) | 382 |
| `team_total` | opinions | 27174 | 9696 | 7197 | 48.5% [47.5%, 49.5%] | +0.03% [-0.07%, +0.12%] | -4.7% [-4.8%, -4.6%] (26850) | 621 |
| `team_total` | bets | 1099 | 510 | 240 | 59.4% [50.0%, 68.1%] | +0.83% [+0.05%, +1.61%] | -4.2% [-5.0%, -3.5%] (1099) | 270 |
| `team_total` | best-bet bar | 65 | 33 | 13 | 63.5% [34.1%, 85.3%] | +1.67% [-1.07%, +4.41%] | -3.6% [-6.2%, -1.0%] (65) | 28 |
| `total_goals` | opinions | 15577 | 5479 | 4379 | 48.9% [47.6%, 50.3%] | +0.12% [-0.03%, +0.27%] | -3.4% [-3.5%, -3.3%] (15221) | 627 |
| `total_goals` | bets | 922 | 440 | 173 | 58.7% [48.9%, 67.9%] | +0.79% [-0.01%, +1.58%] | -3.0% [-3.7%, -2.3%] (922) | 200 |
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
