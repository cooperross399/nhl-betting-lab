# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-03T15:16:57+00:00
- Opinions considered: **242833**; matched to a closing price: **233304**; no closing price found: **9529**.
- Within that count, priced before face-off but no close near face-off: **9193** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **269** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **6261** opinion(s), 300 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 233304 | 72903 | 73686 | 45.7% [45.2%, 46.2%] | +0.46% [+0.29%, +0.62%] | -4.4% [-4.5%, -4.4%] (148791) | 435 |

9529 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 10763 | 5212 | 2487 | 63.0% [61.3%, 64.7%] | +2.30% [+1.84%, +2.75%] | -1.7% [-2.1%, -1.3%] (9256) | 434 |

422 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 867 | 502 | 169 | 71.9% [67.4%, 76.0%] | +3.47% [+2.15%, +4.79%] | -0.7% [-1.3%, -0.1%] (801) | 332 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 25587 | 8298 | 7506 | 45.9% [44.6%, 47.2%] | -0.42% [-0.77%, -0.06%] | -4.1% [-4.2%, -4.0%] (16033) | 429 |
| `assists` | bets | 1247 | 541 | 334 | 59.3% [54.2%, 64.1%] | +0.90% [+0.58%, +1.21%] | -2.0% [-2.3%, -1.7%] (1242) | 409 |
| `assists` | best-bet bar | 81 | 30 | 22 | 50.8% [32.5%, 69.0%] | +0.70% [-0.56%, +1.96%] | -1.8% [-3.2%, -0.5%] (81) | 74 |
| `blocked_shots` | opinions | 1617 | 259 | 991 | 41.4% [35.3%, 47.8%] | -0.29% [-0.56%, -0.02%] | -7.9% [-8.2%, -7.5%] (823) | 207 |
| `blocked_shots` | bets | 158 | 35 | 99 | 59.3% [40.6%, 75.7%] | +0.80% [-0.17%, +1.78%] | -6.8% [-7.5%, -6.0%] (149) | 114 |
| `blocked_shots` | best-bet bar | 31 | 13 | 16 | 86.7% [49.7%, 97.7%] | +1.96% [+0.24%, +3.68%] | -5.4% [-6.9%, -3.9%] (31) | 29 |
| `goalie_saves` | opinions | 8740 | 2398 | 3679 | 47.4% [42.5%, 52.3%] | -0.50% [-1.17%, +0.17%] | -3.6% [-4.0%, -3.1%] (1634) | 275 |
| `goalie_saves` | bets | 519 | 288 | 158 | 79.8% [67.3%, 88.3%] | +5.27% [+0.39%, +10.15%] | +0.2% [-2.5%, +2.9%] (168) | 115 |
| `goalie_saves` | best-bet bar | 45 | 38 | 5 | 95.0% [74.8%, 99.2%] | +17.50% [-12.86%, +47.86%] | +8.8% [-10.1%, +27.6%] (20) | 15 |
| `goals` | opinions | 56686 | 14835 | 25063 | 46.9% [45.6%, 48.2%] | +0.87% [+0.56%, +1.18%] | -3.8% [-4.0%, -3.7%] (26398) | 429 |
| `goals` | bets | 371 | 201 | 90 | 71.5% [62.4%, 79.1%] | +2.72% [+1.70%, +3.74%] | -1.9% [-2.8%, -1.0%] (348) | 220 |
| `goals` | best-bet bar | 10 | 5 | 1 | 55.6% [18.5%, 87.3%] | -0.23% [-7.35%, +6.88%] | -4.7% [-10.8%, +1.5%] (10) | 10 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 860 | 372 | 109 | 49.5% [44.3%, 54.7%] | -0.25% [-0.59%, +0.09%] | -2.1% [-2.4%, -1.7%] (860) | 430 |
| `moneyline` | bets | 118 | 60 | 13 | 57.1% [43.3%, 70.0%] | +0.46% [-0.61%, +1.53%] | -1.4% [-2.4%, -0.3%] (118) | 118 |
| `moneyline` | best-bet bar | 10 | 4 | 2 | 50.0% [14.4%, 85.6%] | -0.30% [-5.21%, +4.61%] | -2.5% [-7.4%, +2.3%] (10) | 10 |
| `points` | opinions | 49408 | 15485 | 12652 | 42.1% [41.1%, 43.2%] | +1.07% [+0.26%, +1.88%] | -5.2% [-5.4%, -5.0%] (37672) | 429 |
| `points` | bets | 2315 | 1053 | 534 | 59.1% [55.0%, 63.1%] | +2.50% [+0.09%, +4.92%] | -0.5% [-2.9%, +1.9%] (2313) | 425 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 7169 | 2787 | 1775 | 51.7% [49.7%, 53.6%] | +0.37% [+0.10%, +0.64%] | -2.9% [-3.1%, -2.6%] (6290) | 435 |
| `puck_line` | bets | 434 | 221 | 100 | 66.2% [56.4%, 74.7%] | +0.87% [+0.09%, +1.66%] | -2.2% [-2.9%, -1.4%] (433) | 240 |
| `puck_line` | best-bet bar | 18 | 13 | 2 | 81.2% [43.7%, 96.0%] | +2.23% [-0.44%, +4.90%] | -0.3% [-2.2%, +1.6%] (18) | 14 |
| `regulation_3_way` | opinions | 1287 | 467 | 308 | 47.7% [43.2%, 52.3%] | -0.21% [-0.51%, +0.10%] | — | 429 |
| `regulation_3_way` | bets | 279 | 125 | 61 | 57.3% [47.6%, 66.5%] | +0.40% [-0.42%, +1.22%] | — | 279 |
| `regulation_3_way` | best-bet bar | 35 | 17 | 5 | 56.7% [32.2%, 78.2%] | +1.17% [-1.52%, +3.86%] | — | 35 |
| `shots_on_goal` | opinions | 51566 | 17344 | 13102 | 45.1% [43.6%, 46.6%] | +0.31% [-0.01%, +0.63%] | -4.6% [-4.7%, -4.5%] (29161) | 429 |
| `shots_on_goal` | bets | 3715 | 1939 | 755 | 65.5% [62.1%, 68.7%] | +3.24% [+2.57%, +3.90%] | -1.1% [-1.5%, -0.7%] (2878) | 428 |
| `shots_on_goal` | best-bet bar | 471 | 303 | 72 | 75.9% [68.9%, 81.8%] | +3.85% [+2.90%, +4.81%] | +1.0% [+0.1%, +1.9%] (465) | 270 |
| `team_total` | opinions | 19283 | 6843 | 5255 | 48.8% [47.6%, 50.0%] | +0.05% [-0.06%, +0.16%] | -4.8% [-4.9%, -4.7%] (19052) | 429 |
| `team_total` | bets | 796 | 373 | 174 | 60.0% [48.5%, 70.4%] | +0.79% [-0.15%, +1.74%] | -4.3% [-5.2%, -3.4%] (796) | 189 |
| `team_total` | best-bet bar | 50 | 28 | 10 | 70.0% [34.9%, 91.0%] | +1.62% [-1.56%, +4.80%] | -4.0% [-6.9%, -1.0%] (50) | 22 |
| `total_goals` | opinions | 10727 | 3681 | 3140 | 48.5% [46.9%, 50.2%] | +0.11% [-0.07%, +0.28%] | -3.5% [-3.6%, -3.3%] (10494) | 435 |
| `total_goals` | bets | 691 | 319 | 135 | 57.4% [46.1%, 67.9%] | +0.88% [-0.03%, +1.79%] | -3.0% [-3.8%, -2.1%] (691) | 144 |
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
