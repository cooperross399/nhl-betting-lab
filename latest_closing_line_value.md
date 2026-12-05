# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-05T14:55:11+00:00
- Opinions considered: **251903**; matched to a closing price: **242265**; no closing price found: **9638**.
- Within that count, priced before face-off but no close near face-off: **9294** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **277** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **6005** opinion(s), 284 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 242265 | 75635 | 76726 | 45.7% [45.2%, 46.2%] | +0.45% [+0.29%, +0.61%] | -4.4% [-4.5%, -4.4%] (153351) | 451 |

9638 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 11209 | 5407 | 2603 | 62.8% [61.1%, 64.5%] | +2.27% [+1.82%, +2.71%] | -1.7% [-2.2%, -1.3%] (9619) | 450 |

426 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 892 | 514 | 177 | 71.9% [67.5%, 75.9%] | +3.43% [+2.15%, +4.71%] | -0.7% [-1.3%, -0.1%] (824) | 346 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 26615 | 8628 | 7812 | 45.9% [44.6%, 47.2%] | -0.44% [-0.79%, -0.10%] | -4.1% [-4.2%, -3.9%] (16669) | 445 |
| `assists` | bets | 1314 | 574 | 350 | 59.5% [54.7%, 64.2%] | +0.89% [+0.59%, +1.20%] | -2.0% [-2.3%, -1.7%] (1309) | 425 |
| `assists` | best-bet bar | 87 | 33 | 25 | 53.2% [35.0%, 70.7%] | +0.84% [-0.38%, +2.06%] | -1.7% [-3.0%, -0.4%] (87) | 80 |
| `blocked_shots` | opinions | 1904 | 317 | 1183 | 44.0% [35.3%, 53.0%] | -0.17% [-0.58%, +0.24%] | -7.9% [-8.2%, -7.5%] (876) | 217 |
| `blocked_shots` | bets | 172 | 39 | 109 | 61.9% [43.7%, 77.3%] | +0.80% [-0.10%, +1.70%] | -6.7% [-7.4%, -6.1%] (158) | 122 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 9282 | 2527 | 3883 | 46.8% [42.1%, 51.6%] | -0.53% [-1.18%, +0.12%] | -3.6% [-4.0%, -3.2%] (1723) | 291 |
| `goalie_saves` | bets | 541 | 296 | 164 | 78.5% [65.8%, 87.4%] | +5.08% [+0.38%, +9.78%] | +0.1% [-2.5%, +2.8%] (171) | 120 |
| `goalie_saves` | best-bet bar | 45 | 38 | 5 | 95.0% [74.8%, 99.2%] | +17.50% [-12.86%, +47.86%] | +8.8% [-10.1%, +27.6%] (20) | 15 |
| `goals` | opinions | 58432 | 15309 | 25825 | 47.0% [45.7%, 48.2%] | +0.92% [+0.61%, +1.22%] | -3.8% [-4.0%, -3.7%] (26679) | 445 |
| `goals` | bets | 380 | 205 | 93 | 71.4% [62.5%, 79.0%] | +2.67% [+1.67%, +3.67%] | -1.9% [-2.8%, -1.0%] (355) | 225 |
| `goals` | best-bet bar | 10 | 5 | 1 | 55.6% [18.5%, 87.3%] | -0.23% [-7.35%, +6.88%] | -4.7% [-10.8%, +1.5%] (10) | 10 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 892 | 386 | 112 | 49.5% [44.4%, 54.6%] | -0.24% [-0.58%, +0.10%] | -2.1% [-2.4%, -1.7%] (892) | 446 |
| `moneyline` | bets | 123 | 64 | 14 | 58.7% [45.1%, 71.1%] | +0.49% [-0.54%, +1.51%] | -1.3% [-2.4%, -0.3%] (123) | 123 |
| `moneyline` | best-bet bar | 10 | 4 | 2 | 50.0% [14.4%, 85.6%] | -0.30% [-5.21%, +4.61%] | -2.5% [-7.4%, +2.3%] (10) | 10 |
| `points` | opinions | 51288 | 16082 | 13243 | 42.3% [41.2%, 43.3%] | +1.03% [+0.24%, +1.81%] | -5.2% [-5.4%, -5.0%] (39114) | 445 |
| `points` | bets | 2412 | 1092 | 561 | 59.0% [55.0%, 62.9%] | +2.43% [+0.11%, +4.75%] | -0.6% [-2.9%, +1.7%] (2410) | 441 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 7416 | 2894 | 1810 | 51.6% [49.7%, 53.5%] | +0.36% [+0.09%, +0.63%] | -2.9% [-3.1%, -2.6%] (6501) | 451 |
| `puck_line` | bets | 449 | 232 | 101 | 66.7% [57.1%, 75.0%] | +0.87% [+0.11%, +1.63%] | -2.1% [-2.8%, -1.5%] (448) | 248 |
| `puck_line` | best-bet bar | 18 | 13 | 2 | 81.2% [43.7%, 96.0%] | +2.23% [-0.44%, +4.90%] | -0.3% [-2.2%, +1.6%] (18) | 14 |
| `regulation_3_way` | opinions | 1335 | 486 | 316 | 47.7% [43.2%, 52.2%] | -0.20% [-0.49%, +0.10%] | — | 445 |
| `regulation_3_way` | bets | 290 | 131 | 62 | 57.5% [48.0%, 66.4%] | +0.44% [-0.36%, +1.23%] | — | 290 |
| `regulation_3_way` | best-bet bar | 36 | 17 | 5 | 54.8% [31.0%, 76.6%] | +1.09% [-1.53%, +3.71%] | — | 36 |
| `shots_on_goal` | opinions | 53593 | 17928 | 13779 | 45.0% [43.6%, 46.5%] | +0.29% [-0.02%, +0.60%] | -4.6% [-4.7%, -4.5%] (29873) | 445 |
| `shots_on_goal` | bets | 3845 | 2004 | 784 | 65.5% [62.2%, 68.6%] | +3.27% [+2.59%, +3.95%] | -1.1% [-1.5%, -0.7%] (2962) | 444 |
| `shots_on_goal` | best-bet bar | 487 | 312 | 75 | 75.7% [68.8%, 81.5%] | +3.81% [+2.88%, +4.74%] | +1.0% [+0.1%, +1.9%] (480) | 279 |
| `team_total` | opinions | 20021 | 7122 | 5430 | 48.8% [47.6%, 50.0%] | +0.04% [-0.07%, +0.15%] | -4.8% [-4.9%, -4.7%] (19781) | 445 |
| `team_total` | bets | 836 | 385 | 190 | 59.6% [48.4%, 69.9%] | +0.74% [-0.17%, +1.65%] | -4.4% [-5.2%, -3.5%] (836) | 197 |
| `team_total` | best-bet bar | 50 | 28 | 10 | 70.0% [34.9%, 91.0%] | +1.62% [-1.56%, +4.80%] | -4.0% [-6.9%, -1.0%] (50) | 22 |
| `total_goals` | opinions | 11113 | 3822 | 3227 | 48.5% [46.9%, 50.1%] | +0.09% [-0.09%, +0.26%] | -3.5% [-3.6%, -3.3%] (10869) | 451 |
| `total_goals` | bets | 727 | 328 | 141 | 56.0% [45.0%, 66.4%] | +0.78% [-0.13%, +1.69%] | -3.0% [-3.9%, -2.2%] (727) | 153 |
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
