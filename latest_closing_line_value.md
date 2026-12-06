# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-06T14:10:24+00:00
- Opinions considered: **258207**; matched to a closing price: **248516**; no closing price found: **9691**.
- Within that count, priced before face-off but no close near face-off: **9338** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **286** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **3051** opinion(s), 135 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 248516 | 77481 | 78688 | 45.6% [45.1%, 46.1%] | +0.42% [+0.27%, +0.58%] | -4.4% [-4.5%, -4.4%] (156492) | 463 |

9691 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 11514 | 5543 | 2692 | 62.8% [61.2%, 64.5%] | +2.24% [+1.80%, +2.67%] | -1.8% [-2.2%, -1.3%] (9844) | 462 |

428 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 911 | 525 | 181 | 71.9% [67.6%, 75.9%] | +3.41% [+2.15%, +4.66%] | -0.7% [-1.3%, -0.1%] (843) | 353 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 27365 | 8872 | 8018 | 45.9% [44.6%, 47.1%] | -0.43% [-0.77%, -0.10%] | -4.1% [-4.2%, -4.0%] (17123) | 457 |
| `assists` | bets | 1359 | 592 | 366 | 59.6% [54.8%, 64.2%] | +0.88% [+0.58%, +1.18%] | -2.0% [-2.3%, -1.7%] (1354) | 437 |
| `assists` | best-bet bar | 93 | 37 | 26 | 55.2% [37.2%, 71.9%] | +0.89% [-0.26%, +2.05%] | -1.7% [-2.9%, -0.5%] (93) | 84 |
| `blocked_shots` | opinions | 1924 | 325 | 1195 | 44.6% [36.0%, 53.5%] | -0.13% [-0.54%, +0.29%] | -7.8% [-8.1%, -7.5%] (883) | 220 |
| `blocked_shots` | bets | 173 | 39 | 110 | 61.9% [43.7%, 77.3%] | +0.79% [-0.10%, +1.69%] | -6.7% [-7.4%, -6.1%] (158) | 123 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 9627 | 2592 | 4055 | 46.5% [41.9%, 51.2%] | -0.55% [-1.18%, +0.08%] | -3.7% [-4.0%, -3.3%] (1781) | 301 |
| `goalie_saves` | bets | 589 | 313 | 180 | 76.5% [64.1%, 85.6%] | +4.61% [+0.23%, +9.00%] | -0.0% [-2.6%, +2.5%] (180) | 125 |
| `goalie_saves` | best-bet bar | 46 | 38 | 6 | 95.0% [74.8%, 99.2%] | +17.12% [-12.60%, +46.84%] | +8.1% [-10.0%, +26.1%] (21) | 16 |
| `goals` | opinions | 59755 | 15587 | 26319 | 46.6% [45.3%, 47.9%] | +0.88% [+0.58%, +1.19%] | -3.8% [-4.0%, -3.7%] (26896) | 457 |
| `goals` | bets | 389 | 207 | 96 | 70.6% [61.7%, 78.2%] | +2.59% [+1.60%, +3.57%] | -1.9% [-2.8%, -1.0%] (362) | 230 |
| `goals` | best-bet bar | 11 | 5 | 1 | 50.0% [16.4%, 83.6%] | -0.43% [-6.89%, +6.04%] | -4.8% [-10.4%, +0.8%] (11) | 11 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 916 | 398 | 113 | 49.6% [44.5%, 54.6%] | -0.22% [-0.56%, +0.11%] | -2.0% [-2.4%, -1.7%] (916) | 458 |
| `moneyline` | bets | 127 | 67 | 14 | 59.3% [45.9%, 71.5%] | +0.56% [-0.45%, +1.58%] | -1.3% [-2.3%, -0.3%] (127) | 127 |
| `moneyline` | best-bet bar | 10 | 4 | 2 | 50.0% [14.4%, 85.6%] | -0.30% [-5.21%, +4.61%] | -2.5% [-7.4%, +2.3%] (10) | 10 |
| `points` | opinions | 52646 | 16574 | 13569 | 42.4% [41.4%, 43.5%] | +0.99% [+0.23%, +1.75%] | -5.2% [-5.3%, -5.0%] (40137) | 457 |
| `points` | bets | 2481 | 1125 | 573 | 59.0% [55.0%, 62.8%] | +2.37% [+0.11%, +4.63%] | -0.6% [-2.9%, +1.6%] (2479) | 453 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 7600 | 2967 | 1852 | 51.6% [49.7%, 53.5%] | +0.36% [+0.09%, +0.62%] | -2.9% [-3.1%, -2.6%] (6659) | 463 |
| `puck_line` | bets | 462 | 243 | 103 | 67.7% [58.3%, 75.8%] | +0.92% [+0.18%, +1.66%] | -2.1% [-2.7%, -1.4%] (461) | 255 |
| `puck_line` | best-bet bar | 18 | 13 | 2 | 81.2% [43.7%, 96.0%] | +2.23% [-0.44%, +4.90%] | -0.3% [-2.2%, +1.6%] (18) | 14 |
| `regulation_3_way` | opinions | 1371 | 504 | 320 | 48.0% [43.6%, 52.4%] | -0.18% [-0.47%, +0.11%] | — | 457 |
| `regulation_3_way` | bets | 302 | 140 | 64 | 58.8% [49.5%, 67.5%] | +0.58% [-0.21%, +1.36%] | — | 302 |
| `regulation_3_way` | best-bet bar | 36 | 17 | 5 | 54.8% [31.0%, 76.6%] | +1.09% [-1.53%, +3.71%] | — | 36 |
| `shots_on_goal` | opinions | 55078 | 18322 | 14299 | 44.9% [43.5%, 46.4%] | +0.25% [-0.06%, +0.55%] | -4.6% [-4.7%, -4.5%] (30363) | 457 |
| `shots_on_goal` | bets | 3926 | 2039 | 816 | 65.6% [62.3%, 68.7%] | +3.28% [+2.61%, +3.95%] | -1.1% [-1.5%, -0.7%] (3017) | 456 |
| `shots_on_goal` | best-bet bar | 498 | 319 | 77 | 75.8% [68.9%, 81.5%] | +3.79% [+2.88%, +4.71%] | +1.0% [+0.1%, +1.9%] (491) | 284 |
| `team_total` | opinions | 20442 | 7268 | 5535 | 48.8% [47.6%, 49.9%] | +0.04% [-0.07%, +0.15%] | -4.8% [-4.9%, -4.7%] (20196) | 457 |
| `team_total` | bets | 845 | 388 | 192 | 59.4% [48.3%, 69.6%] | +0.73% [-0.17%, +1.64%] | -4.4% [-5.2%, -3.5%] (845) | 202 |
| `team_total` | best-bet bar | 50 | 28 | 10 | 70.0% [34.9%, 91.0%] | +1.62% [-1.56%, +4.80%] | -4.0% [-6.9%, -1.0%] (50) | 22 |
| `total_goals` | opinions | 11418 | 3938 | 3307 | 48.6% [47.0%, 50.1%] | +0.08% [-0.09%, +0.25%] | -3.5% [-3.6%, -3.3%] (11164) | 463 |
| `total_goals` | bets | 741 | 333 | 144 | 55.8% [44.9%, 66.1%] | +0.72% [-0.19%, +1.63%] | -3.1% [-3.9%, -2.2%] (741) | 158 |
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
