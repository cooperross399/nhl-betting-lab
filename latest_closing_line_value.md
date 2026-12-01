# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-01T13:58:01+00:00
- Opinions considered: **236869**; matched to a closing price: **227409**; no closing price found: **9460**.
- Within that count, priced before face-off but no close near face-off: **9128** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **265** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **4358** opinion(s), 215 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 227409 | 70851 | 72208 | 45.7% [45.2%, 46.1%] | +0.35% [+0.21%, +0.50%] | -4.4% [-4.5%, -4.4%] (145809) | 423 |

9460 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 10468 | 5066 | 2424 | 63.0% [61.2%, 64.7%] | +2.27% [+1.80%, +2.74%] | -1.7% [-2.1%, -1.2%] (9041) | 422 |

416 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 846 | 490 | 166 | 72.1% [67.5%, 76.2%] | +3.49% [+2.15%, +4.84%] | -0.7% [-1.3%, -0.1%] (783) | 324 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 24872 | 8068 | 7336 | 46.0% [44.7%, 47.4%] | -0.41% [-0.77%, -0.04%] | -4.1% [-4.2%, -3.9%] (15586) | 417 |
| `assists` | bets | 1212 | 523 | 326 | 59.0% [53.9%, 63.9%] | +0.88% [+0.56%, +1.21%] | -2.0% [-2.3%, -1.6%] (1207) | 398 |
| `assists` | best-bet bar | 77 | 28 | 22 | 50.9% [31.9%, 69.6%] | +0.78% [-0.53%, +2.08%] | -1.7% [-3.1%, -0.3%] (77) | 70 |
| `blocked_shots` | opinions | 1561 | 248 | 959 | 41.2% [35.0%, 47.7%] | -0.30% [-0.57%, -0.02%] | -7.8% [-8.2%, -7.5%] (787) | 198 |
| `blocked_shots` | bets | 151 | 34 | 95 | 60.7% [41.5%, 77.1%] | +0.80% [-0.20%, +1.80%] | -6.8% [-7.5%, -6.0%] (142) | 109 |
| `blocked_shots` | best-bet bar | 29 | 12 | 15 | 85.7% [47.5%, 97.6%] | +1.74% [+0.12%, +3.35%] | -5.6% [-7.0%, -4.1%] (29) | 27 |
| `goalie_saves` | opinions | 8370 | 2291 | 3535 | 47.4% [42.4%, 52.5%] | -0.49% [-1.18%, +0.19%] | -3.5% [-3.9%, -3.1%] (1573) | 266 |
| `goalie_saves` | bets | 483 | 277 | 139 | 80.5% [67.7%, 89.1%] | +5.55% [+0.35%, +10.74%] | +0.3% [-2.4%, +3.1%] (164) | 110 |
| `goalie_saves` | best-bet bar | 45 | 38 | 5 | 95.0% [74.8%, 99.2%] | +17.50% [-12.86%, +47.86%] | +8.8% [-10.1%, +27.6%] (20) | 15 |
| `goals` | opinions | 55382 | 14514 | 24579 | 47.1% [45.8%, 48.4%] | +0.90% [+0.59%, +1.21%] | -3.8% [-4.0%, -3.7%] (26186) | 417 |
| `goals` | bets | 358 | 196 | 88 | 72.6% [63.3%, 80.3%] | +2.63% [+1.62%, +3.64%] | -1.8% [-2.7%, -0.9%] (340) | 211 |
| `goals` | best-bet bar | 9 | 5 | 1 | 62.5% [21.1%, 91.2%] | -0.13% [-8.08%, +7.82%] | -4.6% [-11.5%, +2.3%] (9) | 9 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 836 | 360 | 108 | 49.5% [44.2%, 54.7%] | -0.25% [-0.60%, +0.10%] | -2.1% [-2.4%, -1.7%] (836) | 418 |
| `moneyline` | bets | 115 | 58 | 13 | 56.9% [42.8%, 69.9%] | +0.45% [-0.64%, +1.54%] | -1.4% [-2.5%, -0.3%] (115) | 115 |
| `moneyline` | best-bet bar | 10 | 4 | 2 | 50.0% [14.4%, 85.6%] | -0.30% [-5.21%, +4.61%] | -2.5% [-7.4%, +2.3%] (10) | 10 |
| `points` | opinions | 48062 | 14892 | 12412 | 41.8% [40.8%, 42.8%] | +0.59% [-0.08%, +1.25%] | -5.2% [-5.4%, -5.0%] (36632) | 417 |
| `points` | bets | 2250 | 1019 | 525 | 59.1% [54.9%, 63.2%] | +2.54% [+0.05%, +5.02%] | -0.4% [-2.9%, +2.0%] (2249) | 413 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 6996 | 2730 | 1740 | 51.9% [50.0%, 53.9%] | +0.41% [+0.14%, +0.69%] | -2.9% [-3.1%, -2.6%] (6139) | 423 |
| `puck_line` | bets | 421 | 214 | 95 | 65.6% [55.7%, 74.4%] | +0.84% [+0.04%, +1.64%] | -2.2% [-3.0%, -1.5%] (420) | 231 |
| `puck_line` | best-bet bar | 18 | 13 | 2 | 81.2% [43.7%, 96.0%] | +2.23% [-0.44%, +4.90%] | -0.3% [-2.2%, +1.6%] (18) | 14 |
| `regulation_3_way` | opinions | 1251 | 458 | 300 | 48.2% [43.6%, 52.8%] | -0.19% [-0.49%, +0.12%] | — | 417 |
| `regulation_3_way` | bets | 272 | 121 | 60 | 57.1% [47.3%, 66.4%] | +0.38% [-0.46%, +1.21%] | — | 272 |
| `regulation_3_way` | best-bet bar | 33 | 16 | 5 | 57.1% [31.9%, 79.1%] | +1.11% [-1.70%, +3.93%] | — | 33 |
| `shots_on_goal` | opinions | 50278 | 16799 | 12855 | 44.9% [43.4%, 46.4%] | +0.22% [-0.09%, +0.54%] | -4.6% [-4.7%, -4.5%] (28721) | 417 |
| `shots_on_goal` | bets | 3624 | 1890 | 742 | 65.6% [62.2%, 68.8%] | +3.14% [+2.49%, +3.79%] | -1.1% [-1.5%, -0.7%] (2822) | 416 |
| `shots_on_goal` | best-bet bar | 461 | 297 | 70 | 76.0% [68.8%, 81.9%] | +3.86% [+2.89%, +4.83%] | +1.1% [+0.2%, +2.0%] (456) | 264 |
| `team_total` | opinions | 18951 | 6760 | 5200 | 49.2% [47.9%, 50.4%] | +0.09% [-0.02%, +0.20%] | -4.8% [-4.9%, -4.7%] (18726) | 417 |
| `team_total` | bets | 786 | 367 | 174 | 60.0% [48.4%, 70.5%] | +0.81% [-0.15%, +1.76%] | -4.3% [-5.2%, -3.4%] (786) | 185 |
| `team_total` | best-bet bar | 48 | 26 | 10 | 68.4% [32.8%, 90.6%] | +1.58% [-1.74%, +4.90%] | -4.1% [-7.1%, -1.0%] (48) | 21 |
| `total_goals` | opinions | 10476 | 3597 | 3078 | 48.6% [47.0%, 50.3%] | +0.12% [-0.05%, +0.30%] | -3.4% [-3.6%, -3.3%] (10249) | 423 |
| `total_goals` | bets | 676 | 310 | 133 | 57.1% [45.7%, 67.8%] | +0.88% [-0.05%, +1.82%] | -3.0% [-3.9%, -2.1%] (676) | 140 |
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
