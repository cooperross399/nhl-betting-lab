# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-12T13:55:17+00:00
- Opinions considered: **277501**; matched to a closing price: **267617**; no closing price found: **9884**.
- Within that count, priced before face-off but no close near face-off: **9519** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **298** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **5898** opinion(s), 331 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 267617 | 84230 | 83947 | 45.9% [45.4%, 46.3%] | +0.59% [+0.43%, +0.75%] | -4.4% [-4.5%, -4.3%] (166413) | 501 |

9884 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 12521 | 6086 | 2866 | 63.0% [61.4%, 64.6%] | +2.30% [+1.89%, +2.71%] | -1.8% [-2.2%, -1.4%] (10627) | 500 |

433 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 995 | 576 | 198 | 72.3% [68.1%, 76.1%] | +3.38% [+2.22%, +4.53%] | -0.7% [-1.2%, -0.1%] (916) | 386 |

32 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 29437 | 9614 | 8629 | 46.2% [45.0%, 47.5%] | -0.39% [-0.71%, -0.07%] | -4.0% [-4.2%, -3.9%] (18342) | 495 |
| `assists` | bets | 1489 | 646 | 401 | 59.4% [54.9%, 63.7%] | +0.88% [+0.59%, +1.16%] | -2.0% [-2.3%, -1.7%] (1482) | 474 |
| `assists` | best-bet bar | 107 | 44 | 29 | 56.4% [39.5%, 71.9%] | +1.22% [+0.02%, +2.42%] | -1.4% [-2.6%, -0.2%] (107) | 96 |
| `blocked_shots` | opinions | 1990 | 339 | 1228 | 44.5% [36.2%, 53.1%] | -0.15% [-0.56%, +0.27%] | -7.8% [-8.1%, -7.5%] (912) | 229 |
| `blocked_shots` | bets | 179 | 40 | 112 | 59.7% [41.8%, 75.4%] | +0.57% [-0.47%, +1.61%] | -6.8% [-7.4%, -6.1%] (162) | 128 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 10483 | 2831 | 4335 | 46.0% [41.6%, 50.5%] | -0.59% [-1.19%, +0.02%] | -3.7% [-4.1%, -3.4%] (1910) | 326 |
| `goalie_saves` | bets | 650 | 360 | 188 | 77.9% [66.4%, 86.3%] | +4.84% [+0.84%, +8.83%] | -0.1% [-2.5%, +2.4%] (188) | 136 |
| `goalie_saves` | best-bet bar | 46 | 38 | 6 | 95.0% [74.8%, 99.2%] | +17.12% [-12.60%, +46.84%] | +8.1% [-10.0%, +26.1%] (21) | 16 |
| `goals` | opinions | 63903 | 16706 | 27956 | 46.5% [45.2%, 47.8%] | +0.90% [+0.61%, +1.19%] | -3.8% [-4.0%, -3.7%] (27556) | 495 |
| `goals` | bets | 423 | 224 | 103 | 70.0% [61.5%, 77.3%] | +2.77% [+1.73%, +3.82%] | -1.9% [-2.7%, -1.0%] (384) | 247 |
| `goals` | best-bet bar | 14 | 7 | 2 | 58.3% [23.3%, 86.6%] | +0.05% [-5.06%, +5.16%] | -4.2% [-8.7%, +0.2%] (14) | 14 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 992 | 434 | 119 | 49.7% [44.9%, 54.5%] | -0.25% [-0.57%, +0.08%] | -2.0% [-2.3%, -1.7%] (992) | 496 |
| `moneyline` | bets | 144 | 78 | 15 | 60.5% [47.9%, 71.8%] | +0.55% [-0.43%, +1.52%] | -1.2% [-2.2%, -0.3%] (144) | 144 |
| `moneyline` | best-bet bar | 11 | 5 | 2 | 55.6% [18.5%, 87.3%] | +0.59% [-4.53%, +5.70%] | -1.6% [-6.7%, +3.5%] (11) | 11 |
| `points` | opinions | 57029 | 18281 | 14574 | 43.1% [42.0%, 44.1%] | +1.56% [+0.79%, +2.33%] | -5.2% [-5.3%, -5.0%] (43459) | 495 |
| `points` | bets | 2697 | 1234 | 609 | 59.1% [55.3%, 62.8%] | +2.29% [+0.20%, +4.37%] | -0.8% [-2.8%, +1.3%] (2694) | 491 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 8185 | 3217 | 1971 | 51.8% [50.0%, 53.6%] | +0.38% [+0.13%, +0.63%] | -2.8% [-3.0%, -2.6%] (7162) | 501 |
| `puck_line` | bets | 519 | 270 | 110 | 66.0% [57.1%, 73.9%] | +0.93% [+0.18%, +1.68%] | -1.9% [-2.6%, -1.2%] (518) | 283 |
| `puck_line` | best-bet bar | 20 | 14 | 3 | 82.4% [46.0%, 96.2%] | +2.24% [-0.20%, +4.68%] | -0.1% [-1.9%, +1.7%] (20) | 16 |
| `regulation_3_way` | opinions | 1485 | 544 | 345 | 47.7% [43.5%, 52.0%] | -0.20% [-0.48%, +0.09%] | — | 495 |
| `regulation_3_way` | bets | 333 | 154 | 69 | 58.3% [49.5%, 66.6%] | +0.53% [-0.22%, +1.28%] | — | 333 |
| `regulation_3_way` | best-bet bar | 41 | 21 | 5 | 58.3% [35.5%, 78.1%] | +1.42% [-1.14%, +3.98%] | — | 41 |
| `shots_on_goal` | opinions | 59394 | 19936 | 15348 | 45.3% [43.9%, 46.7%] | +0.42% [+0.11%, +0.73%] | -4.5% [-4.6%, -4.4%] (31896) | 495 |
| `shots_on_goal` | bets | 4256 | 2227 | 876 | 65.9% [62.8%, 68.8%] | +3.45% [+2.77%, +4.12%] | -1.1% [-1.5%, -0.7%] (3224) | 493 |
| `shots_on_goal` | best-bet bar | 546 | 348 | 86 | 75.7% [69.0%, 81.3%] | +3.72% [+2.85%, +4.59%] | +0.9% [+0.1%, +1.7%] (533) | 311 |
| `team_total` | opinions | 21964 | 7871 | 5834 | 48.8% [47.7%, 49.9%] | +0.04% [-0.07%, +0.14%] | -4.8% [-4.9%, -4.7%] (21703) | 495 |
| `team_total` | bets | 918 | 431 | 198 | 59.9% [49.3%, 69.6%] | +0.81% [-0.06%, +1.68%] | -4.3% [-5.1%, -3.4%] (918) | 221 |
| `team_total` | best-bet bar | 53 | 30 | 10 | 69.8% [36.3%, 90.3%] | +1.83% [-1.27%, +4.94%] | -3.6% [-6.6%, -0.7%] (53) | 24 |
| `total_goals` | opinions | 12381 | 4323 | 3502 | 48.7% [47.2%, 50.2%] | +0.11% [-0.05%, +0.28%] | -3.4% [-3.6%, -3.3%] (12107) | 501 |
| `total_goals` | bets | 793 | 365 | 151 | 56.9% [46.3%, 66.8%] | +0.75% [-0.11%, +1.61%] | -3.0% [-3.8%, -2.2%] (793) | 168 |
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
