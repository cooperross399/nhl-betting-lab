# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-08T14:57:36+00:00
- Opinions considered: **263444**; matched to a closing price: **253687**; no closing price found: **9757**.
- Within that count, priced before face-off but no close near face-off: **9396** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **294** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **4752** opinion(s), 215 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 253687 | 79131 | 80245 | 45.6% [45.2%, 46.1%] | +0.43% [+0.27%, +0.58%] | -4.4% [-4.5%, -4.4%] (159232) | 473 |

9757 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 11776 | 5674 | 2746 | 62.8% [61.2%, 64.5%] | +2.24% [+1.82%, +2.67%] | -1.8% [-2.2%, -1.3%] (10036) | 472 |

430 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 934 | 536 | 185 | 71.6% [67.3%, 75.5%] | +3.40% [+2.17%, +4.62%] | -0.7% [-1.2%, -0.1%] (864) | 361 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 27935 | 9056 | 8187 | 45.9% [44.6%, 47.1%] | -0.44% [-0.77%, -0.11%] | -4.1% [-4.2%, -3.9%] (17460) | 467 |
| `assists` | bets | 1403 | 612 | 375 | 59.5% [54.9%, 64.0%] | +0.89% [+0.59%, +1.19%] | -2.0% [-2.3%, -1.7%] (1397) | 447 |
| `assists` | best-bet bar | 98 | 40 | 26 | 55.6% [38.2%, 71.7%] | +1.03% [-0.14%, +2.21%] | -1.6% [-2.8%, -0.3%] (98) | 89 |
| `blocked_shots` | opinions | 1951 | 332 | 1205 | 44.5% [36.1%, 53.3%] | -0.15% [-0.57%, +0.27%] | -7.8% [-8.1%, -7.5%] (897) | 225 |
| `blocked_shots` | bets | 177 | 40 | 111 | 60.6% [42.5%, 76.2%] | +0.59% [-0.46%, +1.64%] | -6.7% [-7.4%, -6.1%] (160) | 126 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 9906 | 2674 | 4152 | 46.5% [41.9%, 51.1%] | -0.57% [-1.19%, +0.06%] | -3.7% [-4.1%, -3.3%] (1823) | 309 |
| `goalie_saves` | bets | 623 | 335 | 186 | 76.7% [64.6%, 85.5%] | +4.64% [+0.48%, +8.80%] | -0.1% [-2.5%, +2.4%] (186) | 131 |
| `goalie_saves` | best-bet bar | 46 | 38 | 6 | 95.0% [74.8%, 99.2%] | +17.12% [-12.60%, +46.84%] | +8.1% [-10.0%, +26.1%] (21) | 16 |
| `goals` | opinions | 60832 | 15841 | 26754 | 46.5% [45.2%, 47.8%] | +0.87% [+0.57%, +1.16%] | -3.8% [-4.0%, -3.7%] (27067) | 467 |
| `goals` | bets | 397 | 211 | 96 | 70.1% [61.3%, 77.6%] | +2.69% [+1.66%, +3.73%] | -1.9% [-2.8%, -1.0%] (367) | 235 |
| `goals` | best-bet bar | 12 | 6 | 1 | 54.5% [20.0%, 85.2%] | -0.26% [-6.18%, +5.66%] | -4.6% [-9.7%, +0.5%] (12) | 12 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 936 | 409 | 115 | 49.8% [44.8%, 54.8%] | -0.21% [-0.54%, +0.12%] | -2.0% [-2.3%, -1.7%] (936) | 468 |
| `moneyline` | bets | 129 | 68 | 14 | 59.1% [45.8%, 71.2%] | +0.54% [-0.46%, +1.54%] | -1.3% [-2.3%, -0.3%] (129) | 129 |
| `moneyline` | best-bet bar | 10 | 4 | 2 | 50.0% [14.4%, 85.6%] | -0.30% [-5.21%, +4.61%] | -2.5% [-7.4%, +2.3%] (10) | 10 |
| `points` | opinions | 53797 | 16970 | 13876 | 42.5% [41.5%, 43.5%] | +1.04% [+0.29%, +1.79%] | -5.2% [-5.3%, -5.0%] (41011) | 467 |
| `points` | bets | 2543 | 1158 | 585 | 59.1% [55.2%, 63.0%] | +2.36% [+0.15%, +4.56%] | -0.7% [-2.9%, +1.5%] (2541) | 463 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 7755 | 3029 | 1902 | 51.8% [49.9%, 53.6%] | +0.35% [+0.09%, +0.61%] | -2.8% [-3.1%, -2.6%] (6795) | 473 |
| `puck_line` | bets | 472 | 245 | 104 | 66.6% [57.2%, 74.8%] | +0.86% [+0.12%, +1.59%] | -2.1% [-2.8%, -1.4%] (471) | 260 |
| `puck_line` | best-bet bar | 18 | 13 | 2 | 81.2% [43.7%, 96.0%] | +2.23% [-0.44%, +4.90%] | -0.3% [-2.2%, +1.6%] (18) | 14 |
| `regulation_3_way` | opinions | 1401 | 511 | 333 | 47.8% [43.5%, 52.2%] | -0.18% [-0.47%, +0.10%] | — | 467 |
| `regulation_3_way` | bets | 310 | 142 | 69 | 58.9% [49.7%, 67.6%] | +0.55% [-0.22%, +1.32%] | — | 310 |
| `regulation_3_way` | best-bet bar | 37 | 17 | 5 | 53.1% [29.9%, 75.0%] | +0.83% [-1.82%, +3.49%] | — | 37 |
| `shots_on_goal` | opinions | 56217 | 18686 | 14612 | 44.9% [43.5%, 46.4%] | +0.26% [-0.05%, +0.56%] | -4.6% [-4.7%, -4.5%] (30793) | 467 |
| `shots_on_goal` | bets | 4002 | 2077 | 834 | 65.6% [62.4%, 68.6%] | +3.29% [+2.63%, +3.96%] | -1.1% [-1.5%, -0.7%] (3065) | 465 |
| `shots_on_goal` | best-bet bar | 514 | 326 | 81 | 75.3% [68.5%, 81.0%] | +3.79% [+2.88%, +4.70%] | +1.0% [+0.1%, +1.8%] (506) | 292 |
| `team_total` | opinions | 20909 | 7447 | 5645 | 48.8% [47.6%, 49.9%] | +0.04% [-0.07%, +0.14%] | -4.8% [-4.9%, -4.7%] (20660) | 467 |
| `team_total` | bets | 854 | 391 | 194 | 59.2% [48.2%, 69.4%] | +0.72% [-0.18%, +1.61%] | -4.4% [-5.2%, -3.5%] (854) | 205 |
| `team_total` | best-bet bar | 50 | 28 | 10 | 70.0% [34.9%, 91.0%] | +1.62% [-1.56%, +4.80%] | -4.0% [-6.9%, -1.0%] (50) | 22 |
| `total_goals` | opinions | 11674 | 4042 | 3358 | 48.6% [47.0%, 50.2%] | +0.09% [-0.08%, +0.26%] | -3.4% [-3.6%, -3.3%] (11416) | 473 |
| `total_goals` | bets | 746 | 338 | 144 | 56.1% [45.3%, 66.4%] | +0.73% [-0.17%, +1.63%] | -3.1% [-3.9%, -2.2%] (746) | 159 |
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
