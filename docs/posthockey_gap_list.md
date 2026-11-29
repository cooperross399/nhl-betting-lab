# PostHockey against this lab: what it does, what we took, what still differs

Read 2026-10-25 from posthockey.com (Glossary & Methods, the Writeups tab,
the changelog, About, and the live game pages and their public endpoint).
Cooper asked for the gaps to be wired into the card; the earlier pass
(2026-10-08, `shadow/`) took the glossary's shot model and talent filter.

## What PostHockey's model is

| Piece | How PostHockey builds it | In this lab |
|:--|:--|:--|
| Expected goals | Logistic fit on every Fenwick shot: distance and signed angle, a 26-column distance-by-angle spline, shot type, strength, prior-event context; two eras (pre-chip, chip from 2023-24); a season scoring-environment term E | Context xG (`shadow/xg.py`), one era, no E term |
| Shooter and goalie talent | Bayesian walk updated shot by shot; age drift at season boundaries (full for goalies, half for shooters); re-centred each season | Same walk (`shadow/talent.py`); no age drift, no re-centring |
| Team xGF/xGA | Shooter-adjusted on both sides | Same, on the card since 2026-10-22 |
| Score and venue adjustment | Each attempt weighted by score state, venue and strength, weights fitted per season with team strength controlled | Even-strength attempts weighted by score state per season, textbook shares (since 2026-10-25); no talent control |
| Goaltending | GSAx(sh); a season forecast per goalie (decayed history, age spline, an unseen goalie starts at -1.40 goals per 1,000 shots) | Tonight's listed starter's own GSAx(sh), regressed toward an unseen goalie's 1.02, aged on PostHockey's curve by his own record's share (since 2026-10-25) |
| Player value | Net Rating (Luszczyszyn game score split into offence and defence, per 84) and Estimated Net Rating (Marcel-style, aged, bucket-shrunk, updated game by game) | Offensive half only: a Marcel-style offensive game score per skater, and tonight's posted sheet against the usual eighteen sets attack, each past season aged on a fitted curve (since 2026-10-25); no defensive half |
| Game probability | The expected roster's Estimated Net Rating, the listed goalies' forecasts, home ice and back-to-backs, as P(home wins), with a calibration record per bucket | **Now blended into the card** (below) |
| Team ratings | Pythagorean and xW%, SRS, Massey (home 0.288 goals), Elo (K 8, home 25, carry 0.65), Colley, Keener, Markov, OD | Not used; the Poisson team model stands |
| Playoffs | Strength gap shrunk to 0.479 in playoff games | Not relevant until April |
| Microstats and badges | Contact %, rebounds over expected, FO value, burst speed, A3Z tracking (patrons only), badges, iWPA, implied purpose, linemates | Not on the card: none prices a market this lab bets, or the data is licensed |

## What went on the card (2026-10-25)

PostHockey's pre-game win probability (`posthockey.py`,
`scripts/fetch_posthockey_pregame.py`). Gameday Refresh records it for every
game not yet started, before the card and again at the pre-game update, and
`TeamModel` moves goals between the sides, the total held, until its
moneyline is half way from its own number to PostHockey's. The puck line and
team totals follow; game totals do not move. That one number carries the
three things above this lab lacked: the dressed lineup's player ratings, the
listed starting goalies, and PostHockey's own calibration. The weight (0.5)
is this lab's choice, made before any price was read.

## Still different, and why

* **Score-state weights without talent control**: PostHockey fits each
  state's home share with team strength held out; ours are the raw shares.
* **The defensive half of player ratings**: Net Rating's defence needs each
  skater's on-ice xG against from shift charts, which this lab does not
  build; PostHockey's blend carries it.
* **Age drift inside the shot-by-shot talent walk**: skater ratings and
  starting goalies are aged (2026-10-25), the walk's posteriors are not.
* **The E term and the era split**: E moves every team together and the
  ratings divide by the league mean, so it would change no price; the lab's
  play-by-play starts in 2023-24, inside PostHockey's chip era, so there is
  no second era to split.
* **Props**: PostHockey publishes no per-game player projection; its
  xPts and luck columns describe the past and are not on the card.

Nothing here is measured against prices. A forward row frozen from
2026-10-26 on carries the blended number.

## Award races (read 2026-11-29)

PostHockey's award race (`/api/v1/awards/race`, public, no account) rates
the Hart, Norris, Vezina, Selke and Lady Byng from season stats into a
projected share of the vote, fitted to past ballots; it publishes the share
and withholds a win probability, which failed its own pre-registered check.

| Piece | PostHockey | This lab |
|:--|:--|:--|
| Hart field | Skaters and goalies (Wallstedt 3rd, Oettinger 6th on 2026-11-29) | Goalies rated too since 2026-11-29 (wins, goals saved above expected, save percentage, scored among goalies) |
| Voting history | Last season's share; for Vezina, Selke, Lady Byng also votes two to five seasons back, seasons with votes in the last three, a win last season, wins in all | All of those, on every award but the Calder, since 2026-11-29 |
| Norris | Assists, ice time, points, plus-minus, Net Rating | Points, ice time, 5v5 chances allowed against teammates, club record; plus assists and plus-minus since 2026-11-29 |
| Selke | Plus-minus, faceoffs taken, PK share of ice time, ice time off the PP, 5v5 attempts against per 60, quality of competition | Faceoff net, PK minutes, takeaways less giveaways, 5v5 chances allowed, capped scoring; plus plus-minus, faceoffs taken and PK share since 2026-11-29 |
| Season to come | Pace and a full-season forecast | 10,000 simulated seasons |
| Markets and polls | Not used | Blended in (odds, prediction markets, media polls) |
| Calder | Not modelled | Modelled |
| A leader's track record | "Through game N the leader has gone on to win X% of the last 16" | Not built: needs each past season's standings at game N |

Each new feature is used only through the held-out gate: every award is
fitted with and without them, and the extended model runs only when it
predicts the held-out seasons' ballots better (`award_fit.fit_award`).
Not built: Net Rating's defensive half beyond the shift-chart rating
already read, ice time off the power play, quality of competition, GAA and
share of the team's shots faced.
