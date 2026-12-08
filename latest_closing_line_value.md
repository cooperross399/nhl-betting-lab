# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-08T00:57:01+00:00
- Opinions considered: **262913**; matched to a closing price: **253161**; no closing price found: **9752**.
- Within that count, priced before face-off but no close near face-off: **9393** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **292** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **531** opinion(s), 36 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 253161 | 78967 | 80073 | 45.6% [45.2%, 46.1%] | +0.42% [+0.27%, +0.58%] | -4.4% [-4.5%, -4.4%] (158943) | 472 |

9752 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 11740 | 5669 | 2738 | 63.0% [61.3%, 64.6%] | +2.26% [+1.83%, +2.69%] | -1.7% [-2.2%, -1.3%] (10008) | 471 |

430 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 929 | 536 | 183 | 71.8% [67.6%, 75.8%] | +3.42% [+2.19%, +4.66%] | -0.7% [-1.2%, -0.1%] (859) | 360 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 27877 | 9042 | 8170 | 45.9% [44.6%, 47.1%] | -0.44% [-0.77%, -0.11%] | -4.1% [-4.2%, -3.9%] (17428) | 466 |
| `assists` | bets | 1400 | 611 | 375 | 59.6% [54.9%, 64.1%] | +0.90% [+0.60%, +1.19%] | -2.0% [-2.3%, -1.7%] (1394) | 446 |
| `assists` | best-bet bar | 97 | 40 | 26 | 56.3% [38.8%, 72.4%] | +1.05% [-0.13%, +2.24%] | -1.5% [-2.8%, -0.3%] (97) | 88 |
| `blocked_shots` | opinions | 1943 | 330 | 1205 | 44.7% [36.2%, 53.5%] | -0.12% [-0.53%, +0.29%] | -7.8% [-8.1%, -7.5%] (893) | 224 |
| `blocked_shots` | bets | 175 | 40 | 111 | 62.5% [44.4%, 77.7%] | +0.80% [-0.09%, +1.68%] | -6.7% [-7.4%, -6.1%] (160) | 125 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 9884 | 2670 | 4145 | 46.5% [42.0%, 51.2%] | -0.56% [-1.19%, +0.06%] | -3.7% [-4.0%, -3.3%] (1818) | 308 |
| `goalie_saves` | bets | 618 | 335 | 185 | 77.4% [65.4%, 86.1%] | +4.69% [+0.51%, +8.88%] | -0.1% [-2.5%, +2.4%] (186) | 130 |
| `goalie_saves` | best-bet bar | 46 | 38 | 6 | 95.0% [74.8%, 99.2%] | +17.12% [-12.60%, +46.84%] | +8.1% [-10.0%, +26.1%] (21) | 16 |
| `goals` | opinions | 60729 | 15811 | 26713 | 46.5% [45.2%, 47.8%] | +0.87% [+0.57%, +1.16%] | -3.8% [-4.0%, -3.7%] (27052) | 466 |
| `goals` | bets | 396 | 211 | 96 | 70.3% [61.5%, 77.9%] | +2.70% [+1.66%, +3.74%] | -1.9% [-2.8%, -1.0%] (366) | 234 |
| `goals` | best-bet bar | 12 | 6 | 1 | 54.5% [20.0%, 85.2%] | -0.26% [-6.18%, +5.66%] | -4.6% [-9.7%, +0.5%] (12) | 12 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 934 | 407 | 115 | 49.7% [44.7%, 54.7%] | -0.22% [-0.55%, +0.12%] | -2.0% [-2.4%, -1.7%] (934) | 467 |
| `moneyline` | bets | 128 | 67 | 14 | 58.8% [45.4%, 71.0%] | +0.52% [-0.49%, +1.53%] | -1.3% [-2.3%, -0.3%] (128) | 128 |
| `moneyline` | best-bet bar | 10 | 4 | 2 | 50.0% [14.4%, 85.6%] | -0.30% [-5.21%, +4.61%] | -2.5% [-7.4%, +2.3%] (10) | 10 |
| `points` | opinions | 53668 | 16931 | 13837 | 42.5% [41.5%, 43.5%] | +1.02% [+0.27%, +1.78%] | -5.2% [-5.3%, -5.0%] (40913) | 466 |
| `points` | bets | 2536 | 1156 | 584 | 59.2% [55.3%, 63.1%] | +2.37% [+0.15%, +4.58%] | -0.7% [-2.8%, +1.5%] (2534) | 462 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 7738 | 3022 | 1897 | 51.7% [49.9%, 53.6%] | +0.35% [+0.09%, +0.61%] | -2.8% [-3.1%, -2.6%] (6779) | 472 |
| `puck_line` | bets | 470 | 245 | 104 | 66.9% [57.6%, 75.1%] | +0.87% [+0.14%, +1.61%] | -2.1% [-2.8%, -1.4%] (469) | 259 |
| `puck_line` | best-bet bar | 18 | 13 | 2 | 81.2% [43.7%, 96.0%] | +2.23% [-0.44%, +4.90%] | -0.3% [-2.2%, +1.6%] (18) | 14 |
| `regulation_3_way` | opinions | 1398 | 511 | 331 | 47.9% [43.5%, 52.3%] | -0.18% [-0.48%, +0.11%] | — | 466 |
| `regulation_3_way` | bets | 309 | 142 | 68 | 58.9% [49.7%, 67.6%] | +0.55% [-0.22%, +1.32%] | — | 309 |
| `regulation_3_way` | best-bet bar | 37 | 17 | 5 | 53.1% [29.9%, 75.0%] | +0.83% [-1.82%, +3.49%] | — | 37 |
| `shots_on_goal` | opinions | 56107 | 18643 | 14576 | 44.9% [43.5%, 46.3%] | +0.25% [-0.06%, +0.55%] | -4.6% [-4.7%, -4.5%] (30750) | 466 |
| `shots_on_goal` | bets | 3993 | 2076 | 831 | 65.7% [62.5%, 68.7%] | +3.30% [+2.64%, +3.97%] | -1.1% [-1.5%, -0.7%] (3056) | 464 |
| `shots_on_goal` | best-bet bar | 510 | 326 | 79 | 75.6% [68.9%, 81.3%] | +3.83% [+2.92%, +4.74%] | +1.0% [+0.2%, +1.9%] (502) | 291 |
| `team_total` | opinions | 20861 | 7433 | 5628 | 48.8% [47.6%, 50.0%] | +0.04% [-0.07%, +0.14%] | -4.8% [-4.9%, -4.7%] (20612) | 466 |
| `team_total` | bets | 849 | 391 | 192 | 59.5% [48.5%, 69.7%] | +0.73% [-0.17%, +1.63%] | -4.4% [-5.2%, -3.5%] (849) | 204 |
| `team_total` | best-bet bar | 50 | 28 | 10 | 70.0% [34.9%, 91.0%] | +1.62% [-1.56%, +4.80%] | -4.0% [-6.9%, -1.0%] (50) | 22 |
| `total_goals` | opinions | 11648 | 4033 | 3350 | 48.6% [47.0%, 50.2%] | +0.09% [-0.08%, +0.26%] | -3.4% [-3.6%, -3.3%] (11390) | 472 |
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
