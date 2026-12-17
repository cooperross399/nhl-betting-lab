# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-17T22:46:07+00:00
- Opinions considered: **296578**; matched to a closing price: **286467**; no closing price found: **10111**.
- Within that count, priced before face-off but no close near face-off: **9740** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **304** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **4079** opinion(s), 191 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 286467 | 90253 | 90241 | 46.0% [45.5%, 46.5%] | +0.59% [+0.44%, +0.74%] | -4.4% [-4.4%, -4.3%] (176118) | 538 |

10111 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 13513 | 6587 | 3085 | 63.2% [61.6%, 64.7%] | +2.30% [+1.92%, +2.69%] | -1.8% [-2.2%, -1.4%] (11391) | 537 |

439 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1058 | 608 | 208 | 71.5% [67.5%, 75.3%] | +3.34% [+2.25%, +4.43%] | -0.7% [-1.2%, -0.2%] (966) | 411 |

33 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 31649 | 10385 | 9347 | 46.6% [45.3%, 47.8%] | -0.34% [-0.64%, -0.03%] | -4.0% [-4.1%, -3.8%] (19553) | 532 |
| `assists` | bets | 1626 | 707 | 439 | 59.6% [55.2%, 63.8%] | +0.88% [+0.61%, +1.15%] | -2.0% [-2.3%, -1.7%] (1619) | 510 |
| `assists` | best-bet bar | 117 | 49 | 31 | 57.0% [40.8%, 71.8%] | +1.26% [+0.12%, +2.40%] | -1.4% [-2.6%, -0.3%] (117) | 105 |
| `blocked_shots` | opinions | 2090 | 360 | 1290 | 45.0% [37.0%, 53.3%] | -0.13% [-0.52%, +0.26%] | -7.8% [-8.1%, -7.5%] (959) | 242 |
| `blocked_shots` | bets | 182 | 40 | 115 | 59.7% [41.8%, 75.4%] | +0.56% [-0.46%, +1.59%] | -6.8% [-7.4%, -6.1%] (165) | 131 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 11190 | 3105 | 4549 | 46.8% [42.4%, 51.2%] | -0.46% [-1.04%, +0.12%] | -3.8% [-4.1%, -3.4%] (2041) | 350 |
| `goalie_saves` | bets | 733 | 425 | 198 | 79.4% [68.5%, 87.3%] | +5.55% [+1.87%, +9.24%] | -0.1% [-2.4%, +2.3%] (200) | 149 |
| `goalie_saves` | best-bet bar | 52 | 43 | 6 | 93.5% [74.4%, 98.6%] | +16.90% [-9.29%, +43.10%] | +8.1% [-10.0%, +26.1%] (21) | 20 |
| `goals` | opinions | 67892 | 17725 | 29775 | 46.5% [45.2%, 47.8%] | +0.94% [+0.65%, +1.22%] | -3.8% [-4.0%, -3.7%] (28177) | 532 |
| `goals` | bets | 452 | 237 | 110 | 69.3% [61.1%, 76.4%] | +2.73% [+1.70%, +3.77%] | -1.9% [-2.7%, -1.1%] (401) | 269 |
| `goals` | best-bet bar | 16 | 8 | 2 | 57.1% [24.3%, 84.7%] | +0.56% [-4.26%, +5.37%] | -3.7% [-8.0%, +0.7%] (16) | 16 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1066 | 464 | 131 | 49.6% [45.0%, 54.3%] | -0.25% [-0.56%, +0.06%] | -2.0% [-2.3%, -1.7%] (1066) | 533 |
| `moneyline` | bets | 161 | 86 | 19 | 60.6% [48.5%, 71.4%] | +0.63% [-0.29%, +1.55%] | -1.1% [-2.0%, -0.2%] (161) | 161 |
| `moneyline` | best-bet bar | 14 | 6 | 2 | 50.0% [18.1%, 81.9%] | +0.37% [-3.64%, +4.38%] | -1.8% [-5.8%, +2.2%] (14) | 14 |
| `points` | opinions | 61188 | 19705 | 15766 | 43.4% [42.4%, 44.4%] | +1.52% [+0.79%, +2.24%] | -5.2% [-5.3%, -5.0%] (46722) | 532 |
| `points` | bets | 2925 | 1342 | 657 | 59.2% [55.5%, 62.8%] | +2.18% [+0.26%, +4.11%] | -0.9% [-2.8%, +1.0%] (2922) | 528 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 8753 | 3418 | 2107 | 51.4% [49.7%, 53.2%] | +0.35% [+0.11%, +0.59%] | -2.8% [-3.0%, -2.6%] (7653) | 538 |
| `puck_line` | bets | 580 | 293 | 124 | 64.3% [55.6%, 72.1%] | +0.84% [+0.15%, +1.53%] | -1.9% [-2.6%, -1.3%] (579) | 311 |
| `puck_line` | best-bet bar | 22 | 14 | 3 | 73.7% [39.3%, 92.4%] | +1.88% [-0.48%, +4.24%] | -0.4% [-2.2%, +1.3%] (22) | 18 |
| `regulation_3_way` | opinions | 1596 | 576 | 381 | 47.4% [43.3%, 51.5%] | -0.20% [-0.47%, +0.07%] | — | 532 |
| `regulation_3_way` | bets | 365 | 164 | 79 | 57.3% [48.9%, 65.4%] | +0.49% [-0.21%, +1.20%] | — | 365 |
| `regulation_3_way` | best-bet bar | 46 | 22 | 6 | 55.0% [33.6%, 74.7%] | +1.07% [-1.36%, +3.50%] | — | 46 |
| `shots_on_goal` | opinions | 63939 | 21361 | 16807 | 45.3% [44.0%, 46.7%] | +0.38% [+0.08%, +0.67%] | -4.5% [-4.6%, -4.4%] (33416) | 532 |
| `shots_on_goal` | bets | 4543 | 2376 | 938 | 65.9% [62.9%, 68.8%] | +3.43% [+2.79%, +4.07%] | -1.1% [-1.5%, -0.7%] (3398) | 530 |
| `shots_on_goal` | best-bet bar | 576 | 366 | 92 | 75.6% [69.2%, 81.1%] | +3.66% [+2.83%, +4.49%] | +0.8% [+0.0%, +1.6%] (561) | 327 |
| `team_total` | opinions | 23405 | 8364 | 6203 | 48.6% [47.5%, 49.7%] | +0.03% [-0.08%, +0.13%] | -4.8% [-4.9%, -4.7%] (23130) | 532 |
| `team_total` | bets | 986 | 464 | 210 | 59.8% [49.7%, 69.1%] | +0.79% [-0.03%, +1.61%] | -4.3% [-5.0%, -3.5%] (986) | 240 |
| `team_total` | best-bet bar | 58 | 31 | 11 | 66.0% [35.3%, 87.3%] | +1.63% [-1.24%, +4.50%] | -3.7% [-6.4%, -1.0%] (58) | 26 |
| `total_goals` | opinions | 13325 | 4656 | 3779 | 48.8% [47.3%, 50.2%] | +0.13% [-0.03%, +0.29%] | -3.4% [-3.5%, -3.3%] (13027) | 538 |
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
