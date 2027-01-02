# Closing-line value

Did the card take prices the market later disagreed with, in our
favour? This answers that on a far smaller sample than the price
backtest needs, which is the whole reason it exists — but it answers
a *narrower* question. Beating the close is evidence of finding
something; it is not profit, and this file never calls it profit.

- Generated: 2027-01-02T13:50:09+00:00
- Opinions considered: **353593**; matched to a closing price: **342110**; no closing price found: **11483**.
- Within that count, priced before face-off but no close near face-off: **11077** — no capture was taken within 150 minutes of face-off (a round missed, or none is scheduled that close). An older price is an intraday price, not the market's last word, so they are not scored.
- Of those, **67** are in a market the store holds no price for, in their game, from before face-off: `blocked_shots` (15), `goalie_saves` (42), `moneyline` (10). No book pulled these. The capture never priced that market for that game — its request for that market failed or was not yet made (the bulk moneyline, puck line and total joined the capture after its first rounds), or no capture ran before face-off — so they are a gap in what is captured and say nothing about the model.
- The other **339** are in a market that was captured for their game, but their own line or side never was before face-off: the books pulled or moved it, or the capture's ladders did not carry that line.
- Not yet played: **7709** opinion(s), 452 of them clearing the measurement bar (not the card's staked bets), whose game starts after this report was built. None has a closing price yet and none is counted above; each is scored against its close once its game has started.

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
| 342110 | 107876 | 108425 | 46.2% [45.7%, 46.6%] | +0.70% [+0.55%, +0.84%] | -4.3% [-4.4%, -4.3%] (203970) | 640 |

11483 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## All bets

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 16211 | 7865 | 3722 | 63.0% [61.6%, 64.4%] | +2.26% [+1.93%, +2.59%] | -1.8% [-2.2%, -1.5%] (13480) | 639 |

502 bet(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## The card's best-bet bar

The opinions that clear the card's best-bet bar as far as a frozen opinion shows it: an edge of 10% for a prop or 9% for a team market, priced -160 to +600, not in `points`, a moneyline side the model gives at least 40%, and a prop clearing its odds-bracket floor. It approximates the bets the card stakes and is not a list of them: the card stakes on the self-learned edge, applied after the snapshot is frozen, and also applies the win-chance floor to puck lines and regulation sides, the saves starter check and one stake per outcome, none of which a frozen row carries.

| Rows | Beat close | Tied | Beat rate [95%] | Mean CLV% [95%] | EV at close [95%] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- |
| 1241 | 708 | 251 | 71.5% [67.7%, 75.0%] | +3.59% [+2.46%, +4.72%] | -0.6% [-1.1%, -0.1%] (1122) | 491 |

36 opinion(s) had no closing price and are not in this table.

The interval excludes zero on the positive side.

On expected value at the close — the money figure: The interval excludes zero on the negative side: the market moved against these opinions more often than not.

## By market

Every interval here is corrected for the 12 markets that
share the table (Bonferroni: z = 2.865 in place of 1.960), because a
row that only looks remarkable among a dozen is not remarkable.

| Market | View | Rows | Beat close | Tied | Beat rate [95% family-wise, 12 markets] | Mean CLV% [95% family-wise, 12 markets] | EV at close [95% family-wise, 12 markets] (n) | Games |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `assists` | opinions | 37740 | 12361 | 11181 | 46.5% [45.4%, 47.7%] | -0.33% [-0.60%, -0.06%] | -3.9% [-4.0%, -3.8%] (23207) | 634 |
| `assists` | bets | 1990 | 859 | 520 | 58.4% [54.5%, 62.3%] | +0.81% [+0.57%, +1.05%] | -2.1% [-2.4%, -1.9%] (1983) | 609 |
| `assists` | best-bet bar | 150 | 65 | 38 | 58.0% [44.0%, 70.9%] | +1.18% [+0.24%, +2.12%] | -1.7% [-2.7%, -0.7%] (150) | 134 |
| `blocked_shots` | opinions | 2639 | 419 | 1707 | 45.0% [37.7%, 52.5%] | -0.13% [-0.46%, +0.19%] | -7.8% [-8.0%, -7.5%] (1185) | 291 |
| `blocked_shots` | bets | 226 | 47 | 150 | 61.8% [45.0%, 76.3%] | +0.63% [-0.23%, +1.48%] | -6.8% [-7.4%, -6.3%] (208) | 161 |
| `blocked_shots` | best-bet bar | 42 | 15 | 25 | 88.2% [53.6%, 98.0%] | +1.77% [+0.29%, +3.26%] | -5.7% [-7.0%, -4.4%] (42) | 39 |
| `goalie_saves` | opinions | 14408 | 3781 | 6061 | 45.3% [41.4%, 49.3%] | -0.60% [-1.10%, -0.10%] | -3.8% [-4.1%, -3.5%] (2531) | 441 |
| `goalie_saves` | bets | 882 | 494 | 256 | 78.9% [69.1%, 86.2%] | +5.56% [+1.98%, +9.15%] | +0.1% [-2.3%, +2.4%] (234) | 182 |
| `goalie_saves` | best-bet bar | 60 | 51 | 6 | 94.4% [77.5%, 98.8%] | +21.71% [-3.71%, +47.12%] | +11.4% [-7.4%, +30.3%] (23) | 21 |
| `goals` | opinions | 78881 | 20797 | 34330 | 46.7% [45.5%, 47.9%] | +1.07% [+0.79%, +1.35%] | -3.8% [-4.0%, -3.7%] (29716) | 634 |
| `goals` | bets | 534 | 276 | 129 | 68.1% [60.8%, 74.7%] | +2.73% [+1.80%, +3.66%] | -2.0% [-2.7%, -1.2%] (455) | 322 |
| `goals` | best-bet bar | 18 | 8 | 3 | 53.3% [22.5%, 81.8%] | +0.39% [-3.89%, +4.67%] | -3.7% [-7.6%, +0.2%] (18) | 18 |
| `hits` | opinions | 374 | 134 | 106 | 50.0% [41.4%, 58.6%] | +0.01% [-0.70%, +0.73%] | -7.9% [-8.6%, -7.3%] (374) | 67 |
| `hits` | bets | 120 | 57 | 34 | 66.3% [47.1%, 81.3%] | +1.07% [-0.29%, +2.43%] | -7.0% [-8.2%, -5.8%] (120) | 59 |
| `hits` | best-bet bar | 68 | 38 | 18 | 76.0% [52.1%, 90.2%] | +2.27% [+0.59%, +3.94%] | -5.9% [-7.4%, -4.4%] (68) | 42 |
| `moneyline` | opinions | 1270 | 558 | 150 | 49.8% [45.6%, 54.1%] | -0.23% [-0.52%, +0.05%] | -2.0% [-2.3%, -1.7%] (1270) | 635 |
| `moneyline` | bets | 194 | 106 | 20 | 60.9% [50.1%, 70.8%] | +0.65% [-0.19%, +1.48%] | -1.1% [-1.9%, -0.2%] (194) | 194 |
| `moneyline` | best-bet bar | 17 | 9 | 2 | 60.0% [27.1%, 85.8%] | +1.40% [-2.52%, +5.33%] | -0.7% [-4.7%, +3.2%] (17) | 17 |
| `points` | opinions | 73209 | 23831 | 19077 | 44.0% [43.1%, 45.0%] | +1.83% [+1.17%, +2.49%] | -5.1% [-5.3%, -5.0%] (55847) | 634 |
| `points` | bets | 3536 | 1590 | 814 | 58.4% [55.0%, 61.7%] | +1.89% [+0.29%, +3.50%] | -1.2% [-2.8%, +0.3%] (3532) | 627 |
| `points` | best-bet bar | 0 | 0 | 0 | — | — | — | 0 |
| `puck_line` | opinions | 10310 | 4038 | 2440 | 51.3% [49.7%, 52.9%] | +0.39% [+0.17%, +0.61%] | -2.7% [-2.9%, -2.5%] (8982) | 640 |
| `puck_line` | bets | 703 | 347 | 155 | 63.3% [55.5%, 70.5%] | +0.77% [+0.17%, +1.37%] | -1.9% [-2.5%, -1.4%] (702) | 375 |
| `puck_line` | best-bet bar | 27 | 15 | 4 | 65.2% [34.3%, 87.1%] | +1.50% [-0.69%, +3.70%] | -0.6% [-2.3%, +1.1%] (27) | 23 |
| `regulation_3_way` | opinions | 1902 | 689 | 454 | 47.6% [43.8%, 51.3%] | -0.17% [-0.42%, +0.08%] | — | 634 |
| `regulation_3_way` | bets | 442 | 198 | 90 | 56.2% [48.6%, 63.6%] | +0.46% [-0.18%, +1.10%] | — | 442 |
| `regulation_3_way` | best-bet bar | 57 | 30 | 7 | 60.0% [40.1%, 77.0%] | +1.62% [-0.51%, +3.74%] | — | 57 |
| `shots_on_goal` | opinions | 77745 | 25776 | 21089 | 45.5% [44.2%, 46.8%] | +0.45% [+0.17%, +0.72%] | -4.4% [-4.5%, -4.3%] (37922) | 634 |
| `shots_on_goal` | bets | 5497 | 2886 | 1135 | 66.2% [63.4%, 68.8%] | +3.43% [+2.84%, +4.01%] | -1.1% [-1.4%, -0.8%] (3965) | 631 |
| `shots_on_goal` | best-bet bar | 670 | 419 | 116 | 75.6% [69.6%, 80.8%] | +3.65% [+2.86%, +4.43%] | +0.8% [+0.1%, +1.5%] (645) | 388 |
| `team_total` | opinions | 27725 | 9893 | 7350 | 48.6% [47.6%, 49.6%] | +0.03% [-0.06%, +0.13%] | -4.7% [-4.8%, -4.6%] (27393) | 634 |
| `team_total` | bets | 1142 | 544 | 245 | 60.6% [51.4%, 69.2%] | +0.92% [+0.16%, +1.69%] | -4.1% [-4.9%, -3.4%] (1142) | 278 |
| `team_total` | best-bet bar | 68 | 36 | 13 | 65.5% [36.6%, 86.1%] | +1.74% [-0.88%, +4.36%] | -3.5% [-6.0%, -1.0%] (68) | 30 |
| `total_goals` | opinions | 15907 | 5599 | 4480 | 49.0% [47.7%, 50.3%] | +0.14% [-0.01%, +0.29%] | -3.4% [-3.5%, -3.2%] (15543) | 640 |
| `total_goals` | bets | 945 | 461 | 174 | 59.8% [50.0%, 68.8%] | +1.00% [+0.11%, +1.88%] | -2.8% [-3.6%, -2.0%] (945) | 204 |
| `total_goals` | best-bet bar | 64 | 22 | 19 | 48.9% [19.6%, 78.9%] | +0.33% [-2.81%, +3.47%] | -3.7% [-6.5%, -0.8%] (64) | 19 |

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
