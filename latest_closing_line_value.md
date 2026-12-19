# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2026-12-19T20:48:03+00:00
- Opinions considered: **306531**; matched to a closing price: **295835**; no closing price found: **10696**.
- Within that count, priced before face-off but no close near face-off: **10320** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **309** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **3256** opinion(s), 145 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 295835 | 93308 | 93131 | 46.0% [45.6%, 46.5%] | +0.64% [+0.49%, +0.79%] | -4.4% [-4.4%, -4.3%] (180817) | 556 |

10696 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 13956 | 6842 | 3174 | 63.5% [61.9%, 64.9%] | +2.34% [+1.96%, +2.72%] | -1.8% [-2.1%, -1.4%] (11738) | 555 |

472 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1092 | 628 | 216 | 71.7% [67.7%, 75.4%] | +3.70% [+2.43%, +4.96%] | -0.6% [-1.1%, -0.1%] (993) | 426 |

35 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 32633 | 10721 | 9666 | 46.7% [45.5%, 47.9%] | -0.33% [-0.63%, -0.03%] | -3.9% [-4.1%, -3.8%] (20131) | 550 |
| `assists` | bets | 1689 | 741 | 453 | 60.0% [55.7%, 64.0%] | +0.91% [+0.65%, +1.18%] | -2.0% [-2.3%, -1.7%] (1682) | 527 |
| `assists` | best-bet bar | 125 | 53 | 32 | 57.0% [41.6%, 71.2%] | +1.29% [+0.22%, +2.37%] | -1.4% [-2.5%, -0.4%] (125) | 112 |
| `blocked_shots` | opinions | 2152 | 366 | 1333 | 44.7% [36.9%, 52.8%] | -0.13% [-0.51%, +0.25%] | -7.8% [-8.1%, -7.5%] (985) | 247 |
| `blocked_shots` | bets | 188 | 41 | 120 | 60.3% [42.5%, 75.8%] | +0.56% [-0.43%, +1.55%] | -6.8% [-7.4%, -6.2%] (171) | 134 |
| `blocked_shots` | best-bet bar | 33 | 13 | 18 | 86.7% [49.7%, 97.7%] | +1.84% [+0.21%, +3.47%] | -5.6% [-7.0%, -4.1%] (33) | 31 |
| `goalie_saves` | opinions | 11785 | 3229 | 4796 | 46.2% [41.9%, 50.5%] | -0.44% [-1.01%, +0.12%] | -3.7% [-4.1%, -3.4%] (2129) | 367 |
| `goalie_saves` | bets | 771 | 453 | 206 | 80.2% [69.7%, 87.7%] | +6.19% [+2.14%, +10.24%] | +0.4% [-2.3%, +3.0%] (206) | 157 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 69811 | 18199 | 30675 | 46.5% [45.2%, 47.8%] | +0.96% [+0.68%, +1.24%] | -3.8% [-4.0%, -3.7%] (28451) | 550 |
| `goals` | bets | 471 | 242 | 114 | 67.8% [59.8%, 74.9%] | +2.63% [+1.63%, +3.64%] | -2.0% [-2.8%, -1.2%] (410) | 278 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1102 | 482 | 132 | 49.7% [45.1%, 54.3%] | -0.25% [-0.55%, +0.06%] | -2.0% [-2.3%, -1.7%] (1102) | 551 |
| `moneyline` | bets | 167 | 91 | 19 | 61.5% [49.7%, 72.1%] | +0.67% [-0.23%, +1.56%] | -1.0% [-1.9%, -0.2%] (167) | 167 |
| `moneyline` | best-bet bar | 14 | 6 | 2 | 50.0% [18.1%, 81.9%] | +0.37% [-3.64%, +4.38%] | -1.8% [-5.8%, +2.2%] (14) | 14 |
| `points` | opinions | 63237 | 20477 | 16269 | 43.6% [42.6%, 44.6%] | +1.68% [+0.97%, +2.40%] | -5.2% [-5.3%, -5.0%] (48313) | 550 |
| `points` | bets | 3023 | 1389 | 677 | 59.2% [55.6%, 62.7%] | +2.13% [+0.26%, +3.99%] | -1.0% [-2.8%, +0.9%] (3020) | 546 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 9030 | 3535 | 2149 | 51.4% [49.6%, 53.1%] | +0.36% [+0.12%, +0.59%] | -2.8% [-3.0%, -2.6%] (7890) | 556 |
| `puck_line` | bets | 601 | 308 | 127 | 65.0% [56.6%, 72.6%] | +0.86% [+0.19%, +1.52%] | -1.9% [-2.5%, -1.3%] (600) | 323 |
| `puck_line` | best-bet bar | 23 | 14 | 3 | 70.0% [36.6%, 90.4%] | +1.74% [-0.56%, +4.04%] | -0.6% [-2.3%, +1.2%] (23) | 19 |
| `regulation_3_way` | opinions | 1650 | 597 | 389 | 47.3% [43.3%, 51.4%] | -0.20% [-0.46%, +0.07%] | — | 550 |
| `regulation_3_way` | bets | 379 | 174 | 79 | 58.0% [49.7%, 65.8%] | +0.56% [-0.13%, +1.25%] | — | 379 |
| `regulation_3_way` | best-bet bar | 47 | 23 | 6 | 56.1% [34.8%, 75.4%] | +1.14% [-1.25%, +3.53%] | — | 47 |
| `shots_on_goal` | opinions | 66175 | 22114 | 17383 | 45.3% [44.0%, 46.7%] | +0.40% [+0.11%, +0.69%] | -4.5% [-4.6%, -4.3%] (34149) | 550 |
| `shots_on_goal` | bets | 4680 | 2454 | 971 | 66.2% [63.3%, 68.9%] | +3.43% [+2.80%, +4.06%] | -1.1% [-1.4%, -0.7%] (3495) | 547 |
| `shots_on_goal` | best-bet bar | 590 | 373 | 98 | 75.8% [69.4%, 81.2%] | +3.68% [+2.86%, +4.50%] | +0.8% [+0.1%, +1.6%] (575) | 338 |
| `team_total` | opinions | 24107 | 8617 | 6351 | 48.5% [47.5%, 49.6%] | +0.03% [-0.07%, +0.14%] | -4.7% [-4.9%, -4.6%] (23823) | 550 |
| `team_total` | bets | 1010 | 480 | 212 | 60.2% [50.3%, 69.2%] | +0.85% [+0.04%, +1.66%] | -4.2% [-5.0%, -3.4%] (1010) | 247 |
| `team_total` | best-bet bar | 58 | 31 | 11 | 66.0% [35.3%, 87.3%] | +1.63% [-1.24%, +4.50%] | -3.7% [-6.4%, -1.0%] (58) | 26 |
| `total_goals` | opinions | 13779 | 4837 | 3882 | 48.9% [47.4%, 50.3%] | +0.14% [-0.02%, +0.30%] | -3.4% [-3.5%, -3.2%] (13470) | 556 |
| `total_goals` | bets | 857 | 412 | 162 | 59.3% [49.1%, 68.7%] | +0.85% [+0.02%, +1.68%] | -2.9% [-3.7%, -2.2%] (857) | 183 |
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
