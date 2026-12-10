# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-10T00:28:57+00:00
- Opinions considered: **269039**; matched to a closing price: **259229**; no closing price found: **9810**.
- Within that count, priced before face-off but no close near face-off: **9447** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **296** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **1122** opinion(s), 71 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 259229 | 81122 | 81642 | 45.7% [45.2%, 46.1%] | +0.50% [+0.34%, +0.65%] | -4.4% [-4.5%, -4.4%] (161977) | 484 |

9810 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 12036 | 5835 | 2779 | 63.0% [61.4%, 64.6%] | +2.27% [+1.85%, +2.69%] | -1.7% [-2.2%, -1.3%] (10238) | 483 |

430 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 961 | 556 | 191 | 72.2% [68.0%, 76.1%] | +3.42% [+2.22%, +4.61%] | -0.6% [-1.2%, -0.1%] (889) | 371 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 28518 | 9271 | 8341 | 45.9% [44.7%, 47.2%] | -0.42% [-0.74%, -0.09%] | -4.0% [-4.2%, -3.9%] (17798) | 478 |
| `assists` | bets | 1425 | 619 | 382 | 59.3% [54.7%, 63.8%] | +0.87% [+0.58%, +1.17%] | -2.0% [-2.3%, -1.7%] (1419) | 458 |
| `assists` | best-bet bar | 100 | 40 | 28 | 55.6% [38.2%, 71.7%] | +1.01% [-0.14%, +2.16%] | -1.6% [-2.8%, -0.3%] (100) | 91 |
| `blocked_shots` | opinions | 1980 | 334 | 1226 | 44.3% [35.9%, 53.0%] | -0.15% [-0.57%, +0.26%] | -7.8% [-8.1%, -7.5%] (908) | 228 |
| `blocked_shots` | bets | 178 | 40 | 112 | 60.6% [42.5%, 76.2%] | +0.59% [-0.46%, +1.63%] | -6.8% [-7.4%, -6.1%] (161) | 127 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 10266 | 2781 | 4273 | 46.4% [41.9%, 50.9%] | -0.55% [-1.16%, +0.06%] | -3.7% [-4.1%, -3.3%] (1880) | 319 |
| `goalie_saves` | bets | 644 | 354 | 188 | 77.6% [66.0%, 86.1%] | +4.76% [+0.73%, +8.79%] | -0.1% [-2.5%, +2.4%] (188) | 135 |
| `goalie_saves` | best-bet bar | 46 | 38 | 6 | 95.0% [74.8%, 99.2%] | +17.12% [-12.60%, +46.84%] | +8.1% [-10.0%, +26.1%] (21) | 16 |
| `goals` | opinions | 62059 | 16163 | 27221 | 46.4% [45.1%, 47.7%] | +0.86% [+0.57%, +1.16%] | -3.8% [-4.0%, -3.7%] (27268) | 478 |
| `goals` | bets | 404 | 216 | 96 | 70.1% [61.5%, 77.6%] | +2.71% [+1.69%, +3.74%] | -1.9% [-2.8%, -1.0%] (371) | 239 |
| `goals` | best-bet bar | 12 | 6 | 1 | 54.5% [20.0%, 85.2%] | -0.26% [-6.18%, +5.66%] | -4.6% [-9.7%, +0.5%] (12) | 12 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 958 | 418 | 116 | 49.6% [44.7%, 54.6%] | -0.22% [-0.55%, +0.11%] | -2.0% [-2.4%, -1.7%] (958) | 479 |
| `moneyline` | bets | 134 | 72 | 14 | 60.0% [46.9%, 71.8%] | +0.63% [-0.37%, +1.62%] | -1.2% [-2.2%, -0.2%] (134) | 134 |
| `moneyline` | best-bet bar | 11 | 5 | 2 | 55.6% [18.5%, 87.3%] | +0.59% [-4.53%, +5.70%] | -1.6% [-6.7%, +3.5%] (11) | 11 |
| `points` | opinions | 55063 | 17487 | 14117 | 42.7% [41.7%, 43.7%] | +1.26% [+0.50%, +2.02%] | -5.2% [-5.3%, -5.0%] (41967) | 478 |
| `points` | bets | 2586 | 1179 | 592 | 59.1% [55.2%, 63.0%] | +2.33% [+0.16%, +4.50%] | -0.7% [-2.8%, +1.4%] (2584) | 474 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 7922 | 3099 | 1932 | 51.7% [49.9%, 53.6%] | +0.36% [+0.10%, +0.62%] | -2.8% [-3.1%, -2.6%] (6935) | 484 |
| `puck_line` | bets | 492 | 258 | 106 | 66.8% [57.7%, 74.8%] | +0.99% [+0.22%, +1.77%] | -1.9% [-2.6%, -1.2%] (491) | 270 |
| `puck_line` | best-bet bar | 19 | 14 | 2 | 82.4% [46.0%, 96.2%] | +2.36% [-0.18%, +4.90%] | -0.1% [-1.9%, +1.8%] (19) | 15 |
| `regulation_3_way` | opinions | 1434 | 522 | 339 | 47.7% [43.4%, 52.0%] | -0.20% [-0.48%, +0.09%] | — | 478 |
| `regulation_3_way` | bets | 320 | 149 | 69 | 59.4% [50.3%, 67.8%] | +0.61% [-0.15%, +1.36%] | — | 320 |
| `regulation_3_way` | best-bet bar | 38 | 18 | 5 | 54.5% [31.4%, 75.9%] | +1.12% [-1.59%, +3.83%] | — | 38 |
| `shots_on_goal` | opinions | 57455 | 19178 | 14856 | 45.0% [43.6%, 46.4%] | +0.33% [+0.02%, +0.64%] | -4.6% [-4.7%, -4.4%] (31211) | 478 |
| `shots_on_goal` | bets | 4076 | 2125 | 841 | 65.7% [62.5%, 68.7%] | +3.33% [+2.67%, +3.98%] | -1.1% [-1.5%, -0.7%] (3113) | 476 |
| `shots_on_goal` | best-bet bar | 525 | 336 | 82 | 75.8% [69.2%, 81.5%] | +3.82% [+2.92%, +4.71%] | +1.0% [+0.2%, +1.8%] (516) | 299 |
| `team_total` | opinions | 21245 | 7578 | 5700 | 48.7% [47.6%, 49.9%] | +0.04% [-0.07%, +0.15%] | -4.8% [-4.9%, -4.7%] (20988) | 478 |
| `team_total` | bets | 883 | 412 | 196 | 60.0% [49.2%, 69.9%] | +0.81% [-0.08%, +1.70%] | -4.3% [-5.1%, -3.4%] (883) | 212 |
| `team_total` | best-bet bar | 53 | 30 | 10 | 69.8% [36.3%, 90.3%] | +1.83% [-1.27%, +4.94%] | -3.6% [-6.6%, -0.7%] (53) | 24 |
| `total_goals` | opinions | 11955 | 4157 | 3415 | 48.7% [47.1%, 50.2%] | +0.10% [-0.06%, +0.27%] | -3.4% [-3.6%, -3.3%] (11690) | 484 |
| `total_goals` | bets | 774 | 354 | 149 | 56.6% [45.9%, 66.8%] | +0.76% [-0.11%, +1.64%] | -3.0% [-3.8%, -2.2%] (774) | 163 |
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
