# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-13T14:04:40+00:00
- Opinions considered: **283563**; matched to a closing price: **273605**; no closing price found: **9958**.
- Within that count, priced before face-off but no close near face-off: **9593** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **298** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **2061** opinion(s), 103 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 273605 | 86021 | 85835 | 45.8% [45.3%, 46.3%] | +0.57% [+0.41%, +0.73%] | -4.4% [-4.4%, -4.3%] (169553) | 514 |

9958 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 12863 | 6261 | 2937 | 63.1% [61.5%, 64.6%] | +2.29% [+1.89%, +2.69%] | -1.8% [-2.1%, -1.4%] (10907) | 513 |

435 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1017 | 585 | 201 | 71.7% [67.5%, 75.5%] | +3.34% [+2.21%, +4.47%] | -0.7% [-1.2%, -0.1%] (934) | 392 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 30100 | 9841 | 8841 | 46.3% [45.1%, 47.5%] | -0.38% [-0.69%, -0.06%] | -4.0% [-4.1%, -3.9%] (18724) | 508 |
| `assists` | bets | 1536 | 669 | 413 | 59.6% [55.1%, 63.9%] | +0.88% [+0.60%, +1.16%] | -2.0% [-2.3%, -1.7%] (1529) | 486 |
| `assists` | best-bet bar | 110 | 45 | 30 | 56.2% [39.6%, 71.6%] | +1.21% [+0.04%, +2.39%] | -1.4% [-2.6%, -0.2%] (110) | 99 |
| `blocked_shots` | opinions | 1995 | 339 | 1233 | 44.5% [36.2%, 53.1%] | -0.15% [-0.56%, +0.26%] | -7.8% [-8.1%, -7.5%] (914) | 230 |
| `blocked_shots` | bets | 180 | 40 | 113 | 59.7% [41.8%, 75.4%] | +0.57% [-0.46%, +1.60%] | -6.8% [-7.4%, -6.1%] (163) | 129 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 10632 | 2869 | 4435 | 46.3% [41.9%, 50.8%] | -0.55% [-1.15%, +0.05%] | -3.7% [-4.1%, -3.3%] (1933) | 331 |
| `goalie_saves` | bets | 662 | 369 | 191 | 78.3% [66.9%, 86.6%] | +5.02% [+1.06%, +8.99%] | +0.1% [-2.4%, +2.5%] (190) | 138 |
| `goalie_saves` | best-bet bar | 47 | 39 | 6 | 95.1% [75.3%, 99.2%] | +17.34% [-11.67%, +46.34%] | +8.1% [-10.0%, +26.1%] (21) | 17 |
| `goals` | opinions | 65274 | 17041 | 28532 | 46.4% [45.1%, 47.7%] | +0.90% [+0.61%, +1.19%] | -3.8% [-4.0%, -3.7%] (27776) | 508 |
| `goals` | bets | 434 | 228 | 106 | 69.5% [61.1%, 76.8%] | +2.70% [+1.67%, +3.73%] | -1.9% [-2.8%, -1.1%] (389) | 255 |
| `goals` | best-bet bar | 15 | 7 | 2 | 53.8% [21.3%, 83.4%] | -0.07% [-4.84%, +4.70%] | -4.4% [-8.5%, -0.2%] (15) | 15 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1018 | 444 | 122 | 49.6% [44.8%, 54.3%] | -0.25% [-0.57%, +0.07%] | -2.0% [-2.3%, -1.7%] (1018) | 509 |
| `moneyline` | bets | 152 | 81 | 17 | 60.0% [47.7%, 71.2%] | +0.53% [-0.40%, +1.47%] | -1.2% [-2.1%, -0.3%] (152) | 152 |
| `moneyline` | best-bet bar | 12 | 5 | 2 | 50.0% [16.4%, 83.6%] | +0.48% [-4.20%, +5.16%] | -1.7% [-6.4%, +3.0%] (12) | 12 |
| `points` | opinions | 58412 | 18748 | 14914 | 43.1% [42.1%, 44.1%] | +1.50% [+0.75%, +2.26%] | -5.2% [-5.3%, -5.0%] (44591) | 508 |
| `points` | bets | 2780 | 1278 | 624 | 59.3% [55.5%, 63.0%] | +2.25% [+0.23%, +4.27%] | -0.8% [-2.8%, +1.2%] (2777) | 504 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 8386 | 3294 | 2016 | 51.7% [49.9%, 53.5%] | +0.38% [+0.13%, +0.63%] | -2.8% [-3.0%, -2.6%] (7337) | 514 |
| `puck_line` | bets | 545 | 280 | 114 | 65.0% [56.1%, 72.9%] | +0.88% [+0.16%, +1.60%] | -2.0% [-2.6%, -1.3%] (544) | 294 |
| `puck_line` | best-bet bar | 21 | 14 | 3 | 77.8% [42.4%, 94.3%] | +2.07% [-0.32%, +4.46%] | -0.3% [-2.0%, +1.5%] (21) | 17 |
| `regulation_3_way` | opinions | 1524 | 555 | 358 | 47.6% [43.4%, 51.8%] | -0.19% [-0.48%, +0.09%] | — | 508 |
| `regulation_3_way` | bets | 345 | 158 | 71 | 57.7% [49.0%, 65.9%] | +0.51% [-0.23%, +1.24%] | — | 345 |
| `regulation_3_way` | best-bet bar | 43 | 21 | 5 | 55.3% [33.3%, 75.3%] | +1.12% [-1.39%, +3.64%] | — | 43 |
| `shots_on_goal` | opinions | 60835 | 20312 | 15756 | 45.1% [43.7%, 46.5%] | +0.37% [+0.06%, +0.67%] | -4.5% [-4.6%, -4.4%] (32383) | 508 |
| `shots_on_goal` | bets | 4357 | 2279 | 899 | 65.9% [62.9%, 68.8%] | +3.43% [+2.77%, +4.09%] | -1.1% [-1.4%, -0.7%] (3291) | 506 |
| `shots_on_goal` | best-bet bar | 556 | 354 | 88 | 75.6% [69.0%, 81.2%] | +3.70% [+2.84%, +4.55%] | +0.9% [+0.1%, +1.7%] (542) | 316 |
| `team_total` | opinions | 22348 | 7997 | 5940 | 48.7% [47.6%, 49.9%] | +0.04% [-0.07%, +0.14%] | -4.8% [-4.9%, -4.7%] (22079) | 508 |
| `team_total` | bets | 939 | 439 | 202 | 59.6% [49.2%, 69.2%] | +0.79% [-0.06%, +1.65%] | -4.3% [-5.1%, -3.4%] (939) | 229 |
| `team_total` | best-bet bar | 56 | 31 | 10 | 67.4% [36.0%, 88.4%] | +1.72% [-1.24%, +4.68%] | -3.6% [-6.4%, -0.8%] (56) | 25 |
| `total_goals` | opinions | 12707 | 4447 | 3582 | 48.7% [47.2%, 50.2%] | +0.12% [-0.04%, +0.28%] | -3.4% [-3.5%, -3.3%] (12424) | 514 |
| `total_goals` | bets | 813 | 383 | 153 | 58.0% [47.5%, 67.8%] | +0.80% [-0.04%, +1.64%] | -3.0% [-3.8%, -2.2%] (813) | 172 |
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
