# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-04T14:59:51+00:00
- Opinions considered: **249788**; matched to a closing price: **240164**; no closing price found: **9624**.
- Within that count, priced before face-off but no close near face-off: **9281** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **276** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **1958** opinion(s), 113 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 240164 | 74930 | 76077 | 45.7% [45.2%, 46.1%] | +0.45% [+0.29%, +0.61%] | -4.4% [-4.5%, -4.4%] (152228) | 447 |

9624 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 11085 | 5340 | 2578 | 62.8% [61.1%, 64.5%] | +2.27% [+1.82%, +2.72%] | -1.7% [-2.2%, -1.3%] (9518) | 446 |

425 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 888 | 512 | 177 | 72.0% [67.6%, 76.0%] | +3.44% [+2.16%, +4.73%] | -0.7% [-1.3%, -0.1%] (820) | 342 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 26343 | 8530 | 7738 | 45.8% [44.6%, 47.1%] | -0.43% [-0.78%, -0.09%] | -4.1% [-4.2%, -3.9%] (16505) | 441 |
| `assists` | bets | 1291 | 558 | 348 | 59.2% [54.3%, 63.9%] | +0.89% [+0.58%, +1.19%] | -2.0% [-2.3%, -1.7%] (1286) | 421 |
| `assists` | best-bet bar | 85 | 31 | 25 | 51.7% [33.3%, 69.6%] | +0.77% [-0.46%, +2.01%] | -1.8% [-3.1%, -0.4%] (85) | 78 |
| `blocked_shots` | opinions | 1886 | 312 | 1179 | 44.1% [35.4%, 53.3%] | -0.17% [-0.58%, +0.25%] | -7.9% [-8.2%, -7.5%] (868) | 215 |
| `blocked_shots` | bets | 171 | 38 | 109 | 61.3% [43.0%, 76.9%] | +0.79% [-0.12%, +1.70%] | -6.8% [-7.5%, -6.1%] (157) | 121 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 9144 | 2506 | 3807 | 47.0% [42.2%, 51.8%] | -0.54% [-1.20%, +0.11%] | -3.6% [-4.0%, -3.2%] (1703) | 287 |
| `goalie_saves` | bets | 530 | 296 | 159 | 79.8% [67.6%, 88.2%] | +5.22% [+0.44%, +10.00%] | +0.2% [-2.5%, +2.9%] (169) | 117 |
| `goalie_saves` | best-bet bar | 45 | 38 | 5 | 95.0% [74.8%, 99.2%] | +17.50% [-12.86%, +47.86%] | +8.8% [-10.1%, +27.6%] (20) | 15 |
| `goals` | opinions | 58002 | 15173 | 25658 | 46.9% [45.6%, 48.2%] | +0.90% [+0.60%, +1.21%] | -3.8% [-4.0%, -3.7%] (26609) | 441 |
| `goals` | bets | 380 | 205 | 93 | 71.4% [62.5%, 79.0%] | +2.67% [+1.67%, +3.67%] | -1.9% [-2.8%, -1.0%] (355) | 225 |
| `goals` | best-bet bar | 10 | 5 | 1 | 55.6% [18.5%, 87.3%] | -0.23% [-7.35%, +6.88%] | -4.7% [-10.8%, +1.5%] (10) | 10 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 884 | 382 | 112 | 49.5% [44.4%, 54.6%] | -0.23% [-0.57%, +0.10%] | -2.1% [-2.4%, -1.7%] (884) | 442 |
| `moneyline` | bets | 120 | 61 | 14 | 57.5% [43.7%, 70.3%] | +0.46% [-0.59%, +1.51%] | -1.4% [-2.4%, -0.3%] (120) | 120 |
| `moneyline` | best-bet bar | 10 | 4 | 2 | 50.0% [14.4%, 85.6%] | -0.30% [-5.21%, +4.61%] | -2.5% [-7.4%, +2.3%] (10) | 10 |
| `points` | opinions | 50817 | 15916 | 13110 | 42.2% [41.2%, 43.3%] | +1.03% [+0.24%, +1.82%] | -5.2% [-5.4%, -5.0%] (38742) | 441 |
| `points` | bets | 2384 | 1079 | 553 | 58.9% [54.9%, 62.8%] | +2.45% [+0.10%, +4.80%] | -0.5% [-2.9%, +1.8%] (2382) | 437 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 7352 | 2867 | 1807 | 51.7% [49.8%, 53.6%] | +0.36% [+0.10%, +0.63%] | -2.9% [-3.1%, -2.6%] (6447) | 447 |
| `puck_line` | bets | 444 | 227 | 101 | 66.2% [56.6%, 74.6%] | +0.86% [+0.09%, +1.62%] | -2.2% [-2.9%, -1.5%] (443) | 245 |
| `puck_line` | best-bet bar | 18 | 13 | 2 | 81.2% [43.7%, 96.0%] | +2.23% [-0.44%, +4.90%] | -0.3% [-2.2%, +1.6%] (18) | 14 |
| `regulation_3_way` | opinions | 1323 | 481 | 314 | 47.7% [43.2%, 52.2%] | -0.20% [-0.50%, +0.10%] | — | 441 |
| `regulation_3_way` | bets | 287 | 128 | 62 | 56.9% [47.4%, 65.9%] | +0.41% [-0.39%, +1.21%] | — | 287 |
| `regulation_3_way` | best-bet bar | 36 | 17 | 5 | 54.8% [31.0%, 76.6%] | +1.09% [-1.53%, +3.71%] | — | 36 |
| `shots_on_goal` | opinions | 53177 | 17792 | 13647 | 45.0% [43.5%, 46.5%] | +0.29% [-0.02%, +0.60%] | -4.6% [-4.7%, -4.5%] (29714) | 441 |
| `shots_on_goal` | bets | 3813 | 1991 | 777 | 65.6% [62.3%, 68.7%] | +3.28% [+2.59%, +3.96%] | -1.1% [-1.5%, -0.7%] (2941) | 440 |
| `shots_on_goal` | best-bet bar | 485 | 312 | 75 | 76.1% [69.2%, 81.9%] | +3.83% [+2.90%, +4.77%] | +1.0% [+0.1%, +1.9%] (478) | 277 |
| `team_total` | opinions | 19838 | 7048 | 5394 | 48.8% [47.6%, 50.0%] | +0.04% [-0.07%, +0.15%] | -4.8% [-4.9%, -4.7%] (19599) | 441 |
| `team_total` | bets | 824 | 376 | 187 | 59.0% [47.8%, 69.4%] | +0.70% [-0.22%, +1.63%] | -4.4% [-5.3%, -3.5%] (824) | 194 |
| `team_total` | best-bet bar | 50 | 28 | 10 | 70.0% [34.9%, 91.0%] | +1.62% [-1.56%, +4.80%] | -4.0% [-6.9%, -1.0%] (50) | 22 |
| `total_goals` | opinions | 11024 | 3789 | 3205 | 48.5% [46.8%, 50.1%] | +0.09% [-0.08%, +0.26%] | -3.5% [-3.6%, -3.3%] (10783) | 447 |
| `total_goals` | bets | 721 | 324 | 141 | 55.9% [44.8%, 66.4%] | +0.77% [-0.15%, +1.68%] | -3.1% [-3.9%, -2.2%] (721) | 151 |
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
