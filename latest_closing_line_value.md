# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-16T20:44:26+00:00
- Opinions considered: **294492**; matched to a closing price: **284422**; no closing price found: **10070**.
- Within that count, priced before face-off but no close near face-off: **9699** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **304** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **2086** opinion(s), 107 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 284422 | 89512 | 89607 | 45.9% [45.5%, 46.4%] | +0.58% [+0.42%, +0.73%] | -4.4% [-4.4%, -4.3%] (175063) | 534 |

10070 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 13406 | 6537 | 3057 | 63.2% [61.6%, 64.7%] | +2.31% [+1.92%, +2.69%] | -1.8% [-2.2%, -1.4%] (11320) | 533 |

439 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1053 | 604 | 208 | 71.5% [67.4%, 75.3%] | +3.34% [+2.24%, +4.43%] | -0.7% [-1.2%, -0.2%] (962) | 408 |

33 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 31412 | 10287 | 9277 | 46.5% [45.3%, 47.7%] | -0.35% [-0.66%, -0.04%] | -4.0% [-4.1%, -3.8%] (19410) | 528 |
| `assists` | bets | 1610 | 700 | 434 | 59.5% [55.1%, 63.8%] | +0.88% [+0.61%, +1.15%] | -2.0% [-2.3%, -1.7%] (1603) | 506 |
| `assists` | best-bet bar | 116 | 48 | 31 | 56.5% [40.2%, 71.5%] | +1.26% [+0.11%, +2.41%] | -1.4% [-2.6%, -0.2%] (116) | 104 |
| `blocked_shots` | opinions | 2077 | 358 | 1280 | 44.9% [36.9%, 53.2%] | -0.13% [-0.53%, +0.26%] | -7.8% [-8.1%, -7.5%] (949) | 239 |
| `blocked_shots` | bets | 181 | 40 | 114 | 59.7% [41.8%, 75.4%] | +0.57% [-0.46%, +1.60%] | -6.8% [-7.4%, -6.1%] (164) | 130 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 11079 | 3070 | 4516 | 46.8% [42.4%, 51.2%] | -0.46% [-1.04%, +0.13%] | -3.7% [-4.1%, -3.4%] (2020) | 346 |
| `goalie_saves` | bets | 714 | 411 | 194 | 79.0% [68.0%, 87.0%] | +5.65% [+1.87%, +9.43%] | +0.0% [-2.4%, +2.4%] (197) | 146 |
| `goalie_saves` | best-bet bar | 51 | 42 | 6 | 93.3% [73.9%, 98.6%] | +17.19% [-9.50%, +43.87%] | +8.1% [-10.0%, +26.1%] (21) | 19 |
| `goals` | opinions | 67457 | 17589 | 29596 | 46.5% [45.2%, 47.7%] | +0.93% [+0.64%, +1.21%] | -3.8% [-4.0%, -3.7%] (28110) | 528 |
| `goals` | bets | 451 | 237 | 110 | 69.5% [61.3%, 76.6%] | +2.74% [+1.71%, +3.78%] | -1.9% [-2.7%, -1.1%] (400) | 268 |
| `goals` | best-bet bar | 16 | 8 | 2 | 57.1% [24.3%, 84.7%] | +0.56% [-4.26%, +5.37%] | -3.7% [-8.0%, +0.7%] (16) | 16 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1058 | 462 | 129 | 49.7% [45.1%, 54.4%] | -0.25% [-0.56%, +0.07%] | -2.0% [-2.3%, -1.7%] (1058) | 529 |
| `moneyline` | bets | 161 | 86 | 19 | 60.6% [48.5%, 71.4%] | +0.63% [-0.29%, +1.55%] | -1.1% [-2.0%, -0.2%] (161) | 161 |
| `moneyline` | best-bet bar | 14 | 6 | 2 | 50.0% [18.1%, 81.9%] | +0.37% [-3.64%, +4.38%] | -1.8% [-5.8%, +2.2%] (14) | 14 |
| `points` | opinions | 60750 | 19532 | 15653 | 43.3% [42.3%, 44.3%] | +1.47% [+0.75%, +2.20%] | -5.2% [-5.3%, -5.0%] (46375) | 528 |
| `points` | bets | 2897 | 1334 | 648 | 59.3% [55.6%, 62.9%] | +2.20% [+0.25%, +4.14%] | -0.9% [-2.8%, +1.0%] (2894) | 524 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 8688 | 3401 | 2086 | 51.5% [49.8%, 53.3%] | +0.35% [+0.11%, +0.59%] | -2.8% [-3.0%, -2.6%] (7595) | 534 |
| `puck_line` | bets | 576 | 293 | 122 | 64.5% [55.9%, 72.3%] | +0.87% [+0.18%, +1.56%] | -1.9% [-2.6%, -1.3%] (575) | 309 |
| `puck_line` | best-bet bar | 22 | 14 | 3 | 73.7% [39.3%, 92.4%] | +1.88% [-0.48%, +4.24%] | -0.4% [-2.2%, +1.3%] (22) | 18 |
| `regulation_3_way` | opinions | 1584 | 575 | 375 | 47.6% [43.5%, 51.7%] | -0.19% [-0.46%, +0.08%] | — | 528 |
| `regulation_3_way` | bets | 363 | 164 | 77 | 57.3% [48.9%, 65.4%] | +0.50% [-0.21%, +1.21%] | — | 363 |
| `regulation_3_way` | best-bet bar | 46 | 22 | 6 | 55.0% [33.6%, 74.7%] | +1.07% [-1.36%, +3.50%] | — | 46 |
| `shots_on_goal` | opinions | 63437 | 21153 | 16680 | 45.2% [43.9%, 46.6%] | +0.36% [+0.07%, +0.66%] | -4.5% [-4.6%, -4.4%] (33237) | 528 |
| `shots_on_goal` | bets | 4508 | 2355 | 934 | 65.9% [62.9%, 68.8%] | +3.42% [+2.78%, +4.06%] | -1.1% [-1.5%, -0.7%] (3381) | 526 |
| `shots_on_goal` | best-bet bar | 573 | 364 | 92 | 75.7% [69.2%, 81.2%] | +3.65% [+2.82%, +4.49%] | +0.8% [+0.0%, +1.6%] (558) | 325 |
| `team_total` | opinions | 23286 | 8330 | 6170 | 48.7% [47.6%, 49.8%] | +0.03% [-0.08%, +0.13%] | -4.8% [-4.9%, -4.7%] (23012) | 528 |
| `team_total` | bets | 985 | 464 | 209 | 59.8% [49.7%, 69.1%] | +0.80% [-0.03%, +1.62%] | -4.3% [-5.0%, -3.5%] (985) | 239 |
| `team_total` | best-bet bar | 58 | 31 | 11 | 66.0% [35.3%, 87.3%] | +1.63% [-1.24%, +4.50%] | -3.7% [-6.4%, -1.0%] (58) | 26 |
| `total_goals` | opinions | 13220 | 4621 | 3739 | 48.7% [47.3%, 50.2%] | +0.13% [-0.03%, +0.28%] | -3.4% [-3.5%, -3.3%] (12923) | 534 |
| `total_goals` | bets | 840 | 396 | 162 | 58.4% [48.1%, 68.0%] | +0.76% [-0.06%, +1.59%] | -3.0% [-3.8%, -2.2%] (840) | 179 |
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
