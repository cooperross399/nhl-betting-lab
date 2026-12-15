# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-15T20:29:05+00:00
- Opinions considered: **288011**; matched to a closing price: **278018**; no closing price found: **9993**.
- Within that count, priced before face-off but no close near face-off: **9627** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **299** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **6481** opinion(s), 329 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 278018 | 87591 | 87030 | 45.9% [45.4%, 46.3%] | +0.58% [+0.42%, +0.74%] | -4.4% [-4.4%, -4.3%] (171939) | 523 |

9993 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 13079 | 6365 | 2974 | 63.0% [61.4%, 64.5%] | +2.28% [+1.89%, +2.67%] | -1.8% [-2.1%, -1.4%] (11084) | 522 |

437 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1028 | 592 | 201 | 71.6% [67.4%, 75.4%] | +3.33% [+2.22%, +4.45%] | -0.7% [-1.2%, -0.2%] (943) | 399 |

33 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 30647 | 10042 | 8995 | 46.4% [45.1%, 47.6%] | -0.37% [-0.68%, -0.06%] | -4.0% [-4.1%, -3.9%] (19019) | 517 |
| `assists` | bets | 1572 | 686 | 421 | 59.6% [55.2%, 63.9%] | +0.89% [+0.61%, +1.16%] | -2.0% [-2.3%, -1.7%] (1565) | 495 |
| `assists` | best-bet bar | 113 | 47 | 30 | 56.6% [40.1%, 71.8%] | +1.29% [+0.11%, +2.47%] | -1.3% [-2.5%, -0.2%] (113) | 101 |
| `blocked_shots` | opinions | 1995 | 339 | 1233 | 44.5% [36.2%, 53.1%] | -0.15% [-0.56%, +0.26%] | -7.8% [-8.1%, -7.5%] (914) | 230 |
| `blocked_shots` | bets | 180 | 40 | 113 | 59.7% [41.8%, 75.4%] | +0.57% [-0.46%, +1.60%] | -6.8% [-7.4%, -6.1%] (163) | 129 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 10648 | 2872 | 4437 | 46.2% [41.8%, 50.7%] | -0.55% [-1.15%, +0.04%] | -3.7% [-4.1%, -3.4%] (1949) | 335 |
| `goalie_saves` | bets | 662 | 369 | 191 | 78.3% [66.9%, 86.6%] | +5.02% [+1.06%, +8.99%] | +0.1% [-2.4%, +2.5%] (190) | 138 |
| `goalie_saves` | best-bet bar | 47 | 39 | 6 | 95.1% [75.3%, 99.2%] | +17.34% [-11.67%, +46.34%] | +8.1% [-10.0%, +26.1%] (21) | 17 |
| `goals` | opinions | 66223 | 17323 | 28884 | 46.4% [45.1%, 47.7%] | +0.92% [+0.63%, +1.20%] | -3.8% [-4.0%, -3.7%] (27904) | 517 |
| `goals` | bets | 439 | 232 | 106 | 69.7% [61.4%, 76.9%] | +2.72% [+1.70%, +3.75%] | -1.9% [-2.8%, -1.1%] (392) | 260 |
| `goals` | best-bet bar | 15 | 7 | 2 | 53.8% [21.3%, 83.4%] | -0.07% [-4.84%, +4.70%] | -4.4% [-8.5%, -0.2%] (15) | 15 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1036 | 453 | 122 | 49.6% [44.8%, 54.3%] | -0.26% [-0.58%, +0.06%] | -2.0% [-2.3%, -1.7%] (1036) | 518 |
| `moneyline` | bets | 156 | 84 | 17 | 60.4% [48.3%, 71.4%] | +0.60% [-0.34%, +1.54%] | -1.1% [-2.0%, -0.2%] (156) | 156 |
| `moneyline` | best-bet bar | 12 | 5 | 2 | 50.0% [16.4%, 83.6%] | +0.48% [-4.20%, +5.16%] | -1.7% [-6.4%, +3.0%] (12) | 12 |
| `points` | opinions | 59405 | 19135 | 15125 | 43.2% [42.2%, 44.2%] | +1.51% [+0.77%, +2.25%] | -5.2% [-5.3%, -5.0%] (45379) | 517 |
| `points` | bets | 2832 | 1302 | 631 | 59.2% [55.4%, 62.8%] | +2.23% [+0.24%, +4.21%] | -0.8% [-2.8%, +1.1%] (2829) | 513 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 8524 | 3347 | 2041 | 51.6% [49.8%, 53.4%] | +0.37% [+0.12%, +0.61%] | -2.8% [-3.0%, -2.6%] (7455) | 523 |
| `puck_line` | bets | 561 | 288 | 118 | 65.0% [56.3%, 72.8%] | +0.89% [+0.18%, +1.59%] | -1.9% [-2.6%, -1.3%] (560) | 302 |
| `puck_line` | best-bet bar | 21 | 14 | 3 | 77.8% [42.4%, 94.3%] | +2.07% [-0.32%, +4.46%] | -0.3% [-2.0%, +1.5%] (21) | 17 |
| `regulation_3_way` | opinions | 1551 | 564 | 364 | 47.5% [43.4%, 51.7%] | -0.19% [-0.47%, +0.09%] | — | 517 |
| `regulation_3_way` | bets | 354 | 162 | 73 | 57.7% [49.1%, 65.8%] | +0.52% [-0.20%, +1.25%] | — | 354 |
| `regulation_3_way` | best-bet bar | 44 | 22 | 5 | 56.4% [34.6%, 76.0%] | +1.27% [-1.23%, +3.76%] | — | 44 |
| `shots_on_goal` | opinions | 61896 | 20681 | 16061 | 45.1% [43.7%, 46.5%] | +0.37% [+0.07%, +0.67%] | -4.5% [-4.6%, -4.4%] (32752) | 517 |
| `shots_on_goal` | bets | 4426 | 2309 | 911 | 65.7% [62.7%, 68.6%] | +3.43% [+2.77%, +4.08%] | -1.1% [-1.5%, -0.7%] (3332) | 515 |
| `shots_on_goal` | best-bet bar | 563 | 358 | 88 | 75.4% [68.8%, 80.9%] | +3.67% [+2.82%, +4.52%] | +0.8% [+0.0%, +1.7%] (548) | 321 |
| `team_total` | opinions | 22775 | 8165 | 6016 | 48.7% [47.6%, 49.8%] | +0.03% [-0.08%, +0.13%] | -4.8% [-4.9%, -4.7%] (22503) | 517 |
| `team_total` | bets | 953 | 450 | 202 | 59.9% [49.6%, 69.4%] | +0.80% [-0.05%, +1.64%] | -4.2% [-5.1%, -3.4%] (953) | 233 |
| `team_total` | best-bet bar | 56 | 31 | 10 | 67.4% [36.0%, 88.4%] | +1.72% [-1.24%, +4.68%] | -3.6% [-6.4%, -0.8%] (56) | 25 |
| `total_goals` | opinions | 12944 | 4536 | 3646 | 48.8% [47.3%, 50.3%] | +0.13% [-0.03%, +0.29%] | -3.4% [-3.5%, -3.3%] (12654) | 523 |
| `total_goals` | bets | 824 | 386 | 157 | 57.9% [47.5%, 67.6%] | +0.76% [-0.08%, +1.61%] | -3.0% [-3.8%, -2.2%] (824) | 175 |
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
