# Daily JSON contract for the NHL Projections page

The page reads two files that `Gameday Refresh` should write and commit alongside the static site:

- `data/board.json` — tonight's slate (board + graphic view)
- `data/results.json` — yesterday's settled slate (results page)

and the Season page reads a third, written by `Season Sim` and laid over the committed baseline by Publish Site:

- `data/season.json` — the season simulation (season page)

All times are UTC ISO-8601; the page renders them in the viewer's local zone. American odds are integers (`-150`, `135`). Probabilities are 0–1. `teams` is a lookup keyed by abbreviation so team colors and names ship with the data.

## board.json

```
generatedAt      ISO instant the card was built
season           "2026–27"
phase            "preseason" | "regular"  — preseason games carry schedule fields only; the page renders dashes and "model abstains"
notice           optional sentence shown under the headline (why the board is thin, degraded run, etc.)
boardDate        "YYYY-MM-DD" (league date of the slate)
cardGeneratedAt  ISO instant the Gameday card this board was built from was generated; null when no card was restored.
                 A regular-season board with games whose card was generated on an earlier New York day is shown but
                 never frozen into history/ (web/site_history.py::built_on_stale_state)
ratings          "xg" | "goals" | null — what every projection below is rated on. "xg": recent shooter-adjusted expected
                 goals with a goaltending (GSAx(sh)) factor, each team's own home ice (since 2026-10-21) and its last-five form (from 2026-10-22), from data/processed/shadow_team_ratings.json, which Publish
                 Site builds from the NHL play-by-play (web/build_site_json.py::rate_on_xg). "goals": that file was
                 missing or stale and the card's goals ratings were used. null: nothing was projected. The pick is
                 always the card's, whose team markets are priced on the same xG ratings (models/team_ratings.py).
record
  straightUp     {w, l} | null        — the season so far (season_record); null until a night has settled
  picks          {w, l, p} | null     — best bets, the season so far; absent/null until a night has settled
  leans          {w, l, p} | null     — leans, the season so far, kept apart from picks
  puckLine       {w, l, p} | null     — null: nothing grades the model's puck line
  totals         {w, l, p} | null     — the season so far; null until a night has settled
  season         {nights, firstDate, lastDate, missingNights, ...the four tallies}  — absent until a night has settled
  forward        {sealed: true, decisionDate, wagers, rows, markets, firstDate, lastDate, unsettleable}
                 wagers = forward_evidence.json's `wagers`: one per selection at the best price, on slates
                 whose games have all finished (null when an older report carries no wager count);
                 rows = ledger rows, one per book quote, not rendered. The return (ROI, interval, CLV) is
                 sealed until the decision date and is never in this file. The page does not show this
                 block (owner's call, 2026-10-05).
teams[ABBR]      {name, short, color, fg, logo?}  — logo "./logos/<ABBR>.png", written only when web/logos/<ABBR>.png exists at build time
                 (web/fetch_logos.py fills the folder); absent otherwise, and the page falls back to that path, then to the abbreviation
games[]
  id, startUtc, venue, city, tv
  gameType       the NHL API's game type (1 preseason, 2 regular season, 3 playoffs). Anything but 2 is published as
                 schedule only — no projection, no market figure, no pick — even on a "regular" night, and is never
                 settled; the page renders 1 as "Exhibition · model abstains"
  priced         true when this build attached market prices to the game; false renders "Not priced", never a pass
  away | home    {abbr, record, projGoals, winProb, b2b, goalie:{name, status:"confirmed"|"projected"}}  — everything after abbr optional;
                 b2b is the schedule fact (played the previous league day) and is published under either
                 verdict; projGoals, winProb and the market figures below include the back-to-back
                 adjustment only while the recorded team_b2b verdict ships it.
                 goalie is tonight's starter from Daily Faceoff (data/processed/starting_goalies.csv,
                 fetched by every Gameday Refresh pass and re-read on every build): status "confirmed"
                 for the site's Confirmed label, "projected" for Likely, Expected, Unconfirmed or any
                 other label on a named goalie. Absent when the file is missing, lists another date,
                 or names no goalie for that team — never guessed, never yesterday's
  moneyline      {open:{away,home} | null, current:{away,home}, fair:{away,home}}  — open is the game's moneyline at the first capture in
                 line_movement/<day>.csv that held it (one capture, never the day pooled); null when none was captured (a day
                 captured before the capture asked the bulk h2h, or a build with no line_movement restored)
  puckLine       {favorite, line, price, coverProb}
  total          {open | null, current, overPrice, underPrice, proj, overProb, side}  — current is the most common line among the
                 staged bulk (featured) totals, never an alternate-ladder rung; open is null, because a capture's totals mix
                 alternate_totals rungs with the featured line and the board does not tell them apart; side ("over" | "under",
                 since 2026-11-05) is the side the Totals record grades: the one overProb beats its price on by more
                 (build_site_json.total_side). A board without it was graded on proj against current. Since 2026-11-11
                 side is "under" only on a 5.5 or 6.5 line with the under's edge at 6 points or more (the card's
                 rule for game-total unders), and "none" where the model sides with any other under: the board
                 makes no totals call there and the game is not graded into the Totals record. From the 2026-12-19
                 board side is the side the books price shorter at that line (build_site_json.market_total_side),
                 every game, over or under; equal prices fall back to the model's better-return side.
  regulation     {away, draw, home, prices:{away,draw,home}}
  pick           {kind:"bet"|"lean", market, label, price, betDownTo, edgePct, priceNow, priceGone} | null   ← one market per game: the card's highest-edge best bet, or
                 its highest-edge lean only when the game holds no best bet; null on a priced game means nothing cleared the edge bar,
                 on an unpriced game it means nothing was assessed. A pick without `kind` (frozen before it existed) reads as "bet"
```

## results.json

```
generatedAt, season, phase, notice (shown when games is empty)
resultsDate      "YYYY-MM-DD"
summary          {straightUp:{w,l}, picks:{w,l,p}, leans:{w,l,p}, totals:{w,l,p}}   ← picks counts best bets only; leans are tallied apart
                 + money {straightUp|picks|leans|totals: {units, staked, stake, unpriced?}}: each record's profit at `stake`
                   a bet (1u since 2026-11-21, 0.25u before: risk 1u on plus odds, enough to win 1u on minus odds;
                   straight up at the board's moneyline for the projected winner, totals at the projected side's price),
                   since 2026-11-03. A kept night written at another stake is settled again.
seasonRecord     the same object as board.json's record.season: every frozen board before today, settled and summed.
                 Before a night has settled it is {nights: 0, firstDate: null, lastDate: null, missingNights} with no tallies
                 money {straightUp|picks|leans|totals: {units, staked, stake: 1, unpriced?, nightsWithoutUnits?}}
                   summed from each night's summary.money; the board strip prints it under each record
teams[ABBR]      {name, short, color, fg, logo?}  — as board.json
games[]
  id, startUtc
  away | home    {abbr, projGoals, final}
  finish         "REG" | "OT" | "SO"
  projWinner     ABBR
  total          {line, proj, side:"over"|"under" (the side graded), result:"over"|"under"|"push"}
  priced         the frozen board's `priced` for this game (a board frozen before that flag: whether it carried a moneyline)
  pick           {kind, market, label, price, betDownTo, edgePct, result:"win"|"loss"|"push"} | null  ← null when the board carried no pick for the game;
                 the page renders it "Not priced" unless priced is true, "No play" when it is, and grades neither and shows no price
```

`web/build_site_json.py` is the reference writer. Source mapping in nhl-betting-lab: `projGoals`/`winProb`/`moneyline`/`puckLine`/`total`/`regulation` come from `models/team_model.TeamModel`, called directly rather than through `reports/card_pricing.price_team_markets`; the back-to-back adjustment reaches them only while `verdicts.ships("team_b2b")`, read from the lab's `data/outputs` as the card reads it, says it ships, so the board and the card price under one policy. `pick` is read from `data/outputs/gameday_card.json`, which `reports/gameday_card.save_card` writes from `build_card`'s card: the highest-edge team-market best bet or lean it holds for a game the staged prices matched. `record.forward` is `load_record` over `data/outputs/forward_evidence.json`, which `forward_evidence.save_forward_report` writes from `build_forward_report`'s report: the ledger's size (wagers, markets, first and last date, unsettleable), never its return. Results finals (`final`, `finish`) are fetched live by `settle()` through `schedule_for`, a GET of the NHL schedule endpoint `api-web.nhle.com/v1/schedule/<date>` keeping games whose `gameState` is `OFF` or `FINAL`. Without the network the build fails outright: `fetch_json` does not catch the error, `build_board` calls `schedule_for` first, and neither `board.json` nor `results.json` is written. The lab's game history (`build_datasets.load_team_games`) fits the model above, dates the published `b2b` chip (`rest.last_played_dates`) and decides the thin-history gate behind the schedule-only board; it is never read to settle a game.

## season.json

Written by `web/build_season_json.py` (model under `web/season_sim/`). Every figure is a projection over `sims` simulated seasons; nothing in it is a price or a pick.

```
generatedAt        ISO instant the simulation ran
season             "2026–27"
games              games per team in this season's schedule (84 from 2026-27)
sims               simulated seasons
asOf               league date the standings were read at
phase              "preseason" | "regular"  — preseason: nothing played, the whole schedule simulated
leagueGamesPlayed  games final league-wide; remainingGames = games simulated; pctPlayed = share of the season played
notice             optional sentence shown under the headline
teams[]            sorted by projected points
  abbr, name, short, color, fg, conf ("E"|"W"), div
  now              {gp, w, l, otl, pts, gf, ga, rw, row}   — the standings to date (all zero in preseason)
  proj             {pts, p10, p90, sd, w, l, otl, gf, ga}  — full-season mean and 10th/90th percentiles
  odds             {playoff, div, conf1, pres, last, bottom5, divRankDist[8], avgDivRank,
                    round1, confFinal, final, cup}  — shares of simulated seasons; round1 = won a first-round series,
                   confFinal = reached the conference final, final = reached the Stanley Cup Final, cup = won it.
                   The four round fields sum to 8, 4, 2 and 1 over the league and shrink round by round for every team.
                   Absent from files written before 2026-10-26 (the committed baseline); the page then omits the section.
  lastSeason       {pts, gp, gf, ga} | null  — the previous season's final line, for the "vs last" column
  rating           {off, ga, diff, tdOff, buOff, onIceXgf, tdXga, onIceXga, goalieGsax,
                    ownOff, ownGa, phOff, phGa, homeIce}  — goals per game, the model's components. off/ga are what the
                   season is played on; ownOff/ownGa the model's own ratings; phOff/phGa the card's PostHockey-style
                   ratings (data/processed/shadow_team_ratings.json, five-game form taken out, re-centred on the league)
                   or null when that file was missing or stale; off = (1 - w) × own + w × ph with w = method.ratings.phWeight.
                   homeIce is the club's own home edge from that file (a log deviation from the league's, applied as
                   exp((home's + away's) / 2) on home goals and its inverse on away goals, as the card does), 0 without it.
  scorers[]        top five by projected points: {name, pos, age, gp, g, a, p, now:{gp,g,a,p}, last:{gp,g,a,p}|null}
  goalies[]        {name, team, age, share, starts, wins, p10, p90, p30, p35, p40, gsax60, sv3, now:{gs,w,sv}, last:{gs,w,sv}|null}
leaders            {points[30], goals[20], wins[20]}  — the same player and goalie shapes, each with `team`
notes              {asOf, returning[], out[], unknown[]}  — the availability list as read from data/season_sim/roster_notes.json,
                   and any name in it the stats API did not know (published so a typo is visible, never silently dropped)
playoffs           the bracket, played inside the same simulated seasons (NHL format: top three per division and two wild
                   cards per conference; the better division winner meets the second wild card; 2 v 3 in each division;
                   fixed bracket by division through the conference final; best of seven, 2-2-1-1-1, home ice to the
                   better regular-season record; no ties; strength gap shrunk to method.playoffShrink)
  slots[8]         {conf ("Eastern"|"Western"), label ("Atlantic 1 v wild card", "Atlantic 2 v Atlantic 3", ...),
                    matchups[≤3]: {a, b, p}}  — the slot's most frequent first-round pairings, a the slot's higher seed
                    (the division winner, or the division's second), p the share of simulated seasons
  conferenceFinals[] {conf, matchups[≤5]: {a, b, p}}  — most frequent conference finals (a, b alphabetical)
  finals[≤10]      {a (Eastern champion), b (Western champion), p}  — most frequent Stanley Cup Finals
trophies           each award's leading candidates by the share of simulated seasons they finish first (ties split)
  artRoss[≤10], rocket[≤10], wins[≤10], calder[≤10] | null
                   {name, team, pos ("G" for goalies), age, p, proj, p10, p90, now}  — proj/p10/p90 the season total
                   (points, goals or wins). Scorers' remaining goals and assists are drawn from their team's simulated
                   goals at their projected share, with method.playerSigma rate jitter and an availability draw; goalie
                   wins from the team's simulated wins and a drawn share of its starts. calder is the rookie points
                   race (the trophy is voted), rookies read off the NHL's eligibility rule against the three seasons on
                   file; null when no birth dates were available.
  calderNote       the sentence the page prints under the awards about how rookies were identified
  voted            {hart, norris, selke, vezina, calder} | null  — one ranking per voted award (web/season_sim/awards.py), read
                   from the hand-kept data/season_sim/award_inputs.json; null when that file is missing. Each:
                   {label, rows[≤10], weights:{market, poll, model}, sources[], noPoll, stale, modelNote, modelKind}
    rows[]         {name, team, tracker, market, poll, model, odds, pollRank, pollPoints, projP, trend, change7,
                   selkeStats?}
                   selkeStats  Selke rows only (awards.selke_numbers), this season alone, null without stats:
                            {gp, plusMinus, goalsPrevented (5v5 xG against vs. teammates, per 82 games), shotsAgainst
                            (5v5 attempts against per 60, off-ice minus on-ice), pkMin, pkShare, toiNoPP, toi, dzone,
                            takeGive (takeaways less giveaways a game), hits, blocks (a game; not read by the model),
                            lastVote, timesWon, yearsVoted, wonLast, ranks {key: rank among the rows, 1 = best}}
                   market   the odds consensus: each book's or prediction market's implied probability with its own
                            margin removed (normalised over its listed field), averaged across the sources (a player a
                            source does not list counts 0), renormalised; a source over 14 days old sits out while a
                            fresher one exists
                   poll     the player's points over the poll's total (a winner-only poll counts a vote as a point)
                   model    the award simulated (modelKind "sim", awards.simulated_shares): in each simulated season
                            the candidates' final points (goalies: wins) are drawn as the trophy tables draw them, the
                            award's model rates the field on them (Hart: (points ÷ the leader's)^6 × (0.25 + 0.75 if his
                            club makes the playoffs that season); Norris, Selke: exp(2.2 × weighted z-score) with the
                            simulated points a game; Vezina: exp(2.2 × z) of wins, GSAx/60 and blended save %, goalies
                            with two fifths of their club's starts; Calder: rookies' (points ÷ the rookie leader's)^6),
                            and the chance is the mean over seasons of each one's share. The weights are
                            season_sim/award_fit.py's: fitted to past ballots (data/season_sim/award_voting.csv) and
                            used only where they beat the hand-set ones on held-out seasons (see votedFit); each
                            model also rates his share of games played (season so far plus games he is expected to
                            be fit for), so an injury costs ground. Without the simulation's
                            arrays (modelKind "stats"):
                            this season's stats over the field (awards.award_stats: NHL and MoneyPuck rates blended
                            with last season's by games played, shift-chart defence ratings when the card's ratings
                            file has them): Hart, (points ÷ the leader's)^6 × (0.25 + 0.75 × club playoff odds), the
                            points being the sim's projection pulled toward his pace; Norris and Selke,
                            exp(2.2 × weighted z-score) over defensemen / forwards (awards.NORRIS_PARTS, SELKE_PARTS).
                            A build without those stats falls back to projected points, and the Selke to none (null)
                   tracker  weights.market × market + weights.poll × poll + weights.model × model; a player a signal
                            does not name counts 0 in it. Each signal is null when the award has none
                   odds     the longest American price any counted book quotes | null; pollRank/pollPoints | null; projP projected points | null
                   The candidates are the players a book or a poll names, plus the model's top three; rows
                   sorted by tracker.
                   trend    his tracker share on each of the last 30 recorded days, oldest first (null on a day he
                            was not ranked); change7 his move since the entry a week back | null
                   Odds blocks with live: true are Kalshi's and Polymarket's award markets read from their public
                   APIs during the build (season_sim/live_markets.py), replacing a hand-kept block from the same venue.
  votedHistory     {award: [{date, chance:{name: tracker}}]} | null  — each day's ranking, carried from the last
                   build's season.json (Season Sim restores it), at most 200 days
  votedFit         {award: {features[], default[], beta[]?, used:"fitted"|"default", reason?, seasons, firstSeason,
                   lastSeason, heldOut:{fittedLoss, defaultLoss, fittedWinners, defaultWinners}?, ballotNames,
                   ballotNamesUnmatched}} | null  — each award model's fit to past ballots; heldOut is the
                   leave-one-season-out check (loss is minus the mean log-likelihood of the vote shares)
    weights        market / poll / model 0.45 / 0.2 / 0.35 with the simulated model, 0.5 / 0.3 / 0.2 with the stats
                   model, renormalised over the signals the award has (0 for a missing one)
    sources[]      {kind ("odds"|"poll"), date, url, ageDays, stale (ageDays > 14 or undated), book, source, used (in the
                    consensus)} for each odds source,
                   {…, outlet, voters, scoring} for a poll. noPoll true prints "no poll yet". stale true when any source
                   the tracker uses is stale (the page flags it)
method             {sigma, sigmaMode ("fixed"|"shrink"), hfa, tieRate, leagueAvgPts, playoffShrink, playerSigma,
                    ratings: {phWeight, phThrough, phStatus}}  — the engine's calibration, printed on the page;
                   phWeight 0 means the card's ratings were not used and phStatus says why
```

The engine is scored on completed seasons by `scripts/backtest_season_sim.py` (Actions → Season Sim Backtest), which writes `data/outputs/season_sim_backtest.md`.

Standings to date come from the NHL standings endpoint (`api-web.nhle.com/v1/standings/<date>`) and finals from each club's season schedule (`club-schedule-season`); the previous season's line is read at the last standings day the API states for it. The page never recomputes a record: in season, `now` is the league's own table and `proj` adds the simulated remainder to it.


## Additions (props and live scores)

### board.json
```
unitDollars      number — dollars per unit for the stake line ("1 unit · $25"); default 25
games[].pick     + side   "away" | "home" | "over" | "under"  — which side the pick is on; drives the live winning/losing status
                 + line   number | null — the total's or puck line's number; null for moneyline and regulation
                 Written by build_site_json.py::pick_side_and_line from the card candidate's own selection and line.
games[].drought  [] on every regular-season game — Cooper's Due List (2026-10-07; that evening the two bars below replaced
                 the flat 5-game rule of #307), an unstaked list he picks from: 60+ points, 25+ goals or 55+ assists (70 / 25 / 60 until 2026-11-10; assists 40+ 2026-11-10 to 11-17; goals 20+ 2026-11-10 to 11-19) last regular
                 season, and a drought in that category (games dressed without one, carried across the season boundary) that
                 has reached EITHER bar. Since 2026-11-04 also the big games: "two_goals" (2+ goals, line 1.5) and
                 "hat_trick" (3+ goals, line 2.5) for a 40+ goal scorer 25 games / 50 games without one, since 2026-11-17 "two_points"
                 (2+ points, line 1.5) for a 100+ point scorer 3 games without one, and "shutout" (a goalie
                 with 4+ shutouts last season, 12 starts without one; lastSeason is shutouts, drought is starts, price is
                 always null: no book in the feed prices one; graded won on a start with no goal against, void when he
                 did not start). Their tierBar is that bar and surpriseBar is null. Rows come in the card's order: points,
                 goals, assists, two_goals, hat_trick, two_points, shutout; then rarity ascending (rarest first); then drought
                 descending; then name.
  []             {player, playerId, team, market ("points"|"goals"|"assists"|"two_goals"|"hat_trick"|"shutout"), line
                 (0.5; 1.5 for two_goals, 2.5 for hat_trick), lastSeason (that category's total),
                 drought (games in a row without one, entering tonight), price (best American odds | null: not posted),
                 book (string | null), heavyJuice (bool: shorter than -160),
                 tierBar      int | null — the bar his last-season total sets: points 100+ 3, 85-99 4, 70-84 5;
                              goals 40+ 5, 25-39 10; assists 60+ 3 (45-59 4 and 30-44 5 until 2026-10-31)
                 surpriseBar  int | null — his own equal-surprise bar, the smallest n >= 1 with (1 - hitRate)^n <= 0.05;
                              null when hitRate is 0 (that bar never lists him; 1 when hitRate is 1), and on every
                              goals row (goals left the surprise bar on 2026-10-10)
                 hitRate      float | null — prior-season regular-season games with one in the category over games dressed
                 rarity       float | null — (1 - hitRate)^drought, rounded to 4 dp: how unlikely a drought this long is for HIM
                 oneIn        int | null — N in "1 in N for him", round(1 / (1 - hitRate)^drought) from the UNROUNDED figure
                              (the card's one_in), so the rarest rows are not quantised by rarity's 4 dp (0.25^7 is 1 in
                              16,384, where rarity 0.0001 would read 1 in 10,000); null when the figure is 0 (hitRate 1).
                              The page prints "1 in N for him" from it, with a thousands separator. A row without it (written
                              before the field existed) reads N = round(1 / rarity) instead, and a rarity of exactly 0 prints
                              the card's two spellings: "never last season" when hitRate is 1, otherwise "rarer than 1 in
                              10,000 for him". The line is omitted only when oneIn and rarity are both null.
                 droughtShots float | null — shots on goal a game during the drought (2026-10-31); null when unknown
                 usualShots   float | null — his shots on goal a game in up to 82 games before the drought
                 modelChance  float | null — the card's own chance of the over (0-1); null when the card has no opinion
                 modelEdge    float | null — modelChance minus the best price's implied chance (information, never a stake)
                 lineTonight  string | null — his even-strength line in tonight's posted lines, "F1".."F4", "D1".."D4"
                              (2026-10-31); null when his club has posted none. A player his club's posted lines leave
                              out is not listed at all; the card names him in the list's notes.
                 ppTonight    string | null — "PP1" or "PP2"; null when he is on neither unit or nothing is posted
                 lineBefore   string | null — his line in the latest earlier capture that posted his club
                 ppBefore     string | null — his unit in that capture
                 lineMove     "up" | "down" | "same" | "mixed" | null — line and unit against that capture ("mixed": one
                              better, one worse); null with nothing to compare
                 status       string | null — Daily Faceoff's injury or game-time note on him, as written
                 oppGoalie    string | null — the opponent's listed starter tonight (Daily Faceoff), null when none listed
                 oppGoalieStatus string | null — that listing's strength: "Confirmed", "Likely", "Expected", "Unconfirmed"
                 oppGoalieBackup bool | null — true when he is not the goalie with the most starts in his club's last 20
                              games; null when the logs cannot say
                 oppGoalieVsExpected float | null — his goals allowed against expected goals from the ratings file,
                              regressed, minus 1: +0.06 is 6% more goals than the shots were worth. Information only.
                 rule         "tier" | "surprise" | "both" | "breakout" | null — which bars his drought has reached;
                              "breakout" (2026-12-09) is a player under the list's bar last season scoring at its pace now
                 pace, basePace, toiUp int | null — breakout rows only: his pace this season (per 82 games), his usual pace
                              over the two seasons before, and his ice time up in seconds a game
                 shotsUp      float | null — breakout rows only: his shots on goal a game this season over his usual
                 band         string | null — the tier band label: "100+", "85-99", "70-84", "40+", ..., "60+", "45-59", "30-44"
                 stake        number | null — what the season record tracks this entry at, by its price
                              (build_site_json.prop_stake: 1u, +200 to +500 0.6u, +501 to +1500 0.4u, longer 0.2u, since 2026-11-21);
                              null with no price. Information only (2026-11-10).
                 lostInTesting  bool — the band's cellRecord interval sits wholly below zero (highPct < 0); the
                              page tags the row. The row stays on the list (2026-11-10).
                 cellRecord   {wagers, returnPct, lowPct, highPct} | null — that band's measured record from
                              data/outputs/drought_rule_backtest.json (card window, both seasons, bucket "TIER <band> @<bar>"):
                              wagers, the return and its 95% interval as percents rounded to 1 dp (the card's roi, ci_low,
                              ci_high × 100); null when the file lacks the cell, and the page then says "no record for this
                              cell". The page prints it as "This cell <droughtWindow>: ..." (the window from the board, below),
                              a number beside a number, never coloured good or bad. The keys are
                              not the forward ledger's spellings (roiPct, ciLow, ciHigh): this is the historical
                              backtest's cell, the same measurement droughtNote prints, not the forward return.}
                 Each field past heavyJuice is read from the card's drought_list.json row (tier_bar, surprise_bar, hit_rate,
                 rarity, one_in, rule, band, cell_record) and is null when the row lacks it — a list the flat-rule card wrote still
                 publishes, with nulls. Nothing is computed or filled in here, and a missing price still renders "price not
                 posted". The page guards every one of these reads: a board without the drought field (EPL, CBB) and an NHL
                 board frozen before they existed render exactly as before.
games[].hot      [] | absent — Cooper's Hot List (2026-11-19; nhl_betting_lab.hot_list): players on a streak, the Due List's
                 opposite. Present on every regular-season game when the card's data/outputs/hot_list.json is for this day,
                 empty when nobody qualifies or the game has started. Rules: 80+ points last season and 8+ points in his
                 last 5 games; 60+ assists and 6+ assists in his last 5; 40+ goals and a goal in each of his last 2+ games.
                 Each row: player, playerId, team, market (points | goals | assists, over 0.5), line, lastSeason, last5
                 (his last 5 games' total in the stat | null under 5 games), streak (games in a row with one), bar, rule
                 ("last5" | "streak" | null), price (best American odds | null: not posted), book, heavyJuice, stake (the
                 notional size the site records it at, prop_stake | null), modelChance, modelEdge (the card's own chance
                 of the over and its gap to the price | null). Graded the next morning like the Due List into
                 results.json hotList and tracker.json rows of group "hot". Unstaked: never a pick, never given units.
games[].lineup   {away, home} | absent — tonight's team lines (Cooper, 2026-12-08), from the newest Daily Faceoff capture
                 (data/processed/line_combinations/<day>.csv; Publish Site captures it on every build). Each side is null or
                 {updatedAt (when this lab read the page), forwards: [[LW, C, RW] x up to 4], defence: [[LD, RD] x up to 3],
                 powerPlay: [[names] x up to 2], out: [{name, status}]}. A player Cooper reports out (data/points_parlay/out.csv)
                 is off the lines and listed as out. Read by Game.dc.html's "Lines tonight". No price.
                 The Board draws it inside the Due List view and panel through web/smooth_pages.py, rows labelled "Hot".
droughtNote      one sentence shown above each game's list: the Due List rule (both bars, either lists him) and the
                 backtest headline, read from data/outputs/drought_rule_backtest.json
droughtWindow    string | null — the seasons the cell records were measured on, as the page's label ("2024-26": the first
                 season start to the last season's end), read from that file's card-window buckets by
                 build_site_json.py::drought_window; null when the file is missing or names no season, and the page then
                 prints "This cell:" with no window rather than a season the record was not measured on
props            {status, note, marketNotes, rows[]} | absent (absent renders "Props are not on this board")
  status         "ok" | "no_lines" | "abstain"
  note           optional sentence under the heading (or the body of the empty state)
  marketNotes    {[market]: string} — honesty badge per market, e.g. "Tested as a loss over two seasons"
  rows[]         gameId, player, playerId, team, opp, position, market, line, side ("over"|"under"), price, betDownTo, book,
                 projection, modelProb, fairPrice, edgePct, kind ("bet"|"lean"|"pass"), tier ("A"|"B"|null), units (number|null),
                 allowlisted (bool), starterConfirmed (true|false|null — null: not a goalie market),
                 priceNow (int|null — the best price the latest staged prop fetch offers on this row now), priceGone (bool —
                 priceNow is worse than betDownTo; the board reads "Price gone, now X" until puck drop; 2026-12-09),
                 espnId (optional — ESPN athlete id; the live tracker matches on it before falling back to name + team)
                 A row with starterConfirmed false is never written as kind "bet".
                 Written by build_site_json.py::build_props (2026-10-09) from gameday_card.json's best bets only
                 (Cooper, 2026-10-09: leans and passes are counted in `note`, never listed; boards frozen before
                 that may still carry lean rows, which are graded as before)
                 in the seven prop markets, for the board's own league day, joined to a game through the same provider
                 team names as `pick`. Every figure is the card's: price = american_odds, book, modelProb =
                 model_probability, fairPrice = fair_american, edgePct = edge x 100, tier and units (best bets only;
                 null on a lean). projection is null (the card carries no projected count). playerId, team, opp and
                 position come from the player's newest row in data/processed/player_game_logs.csv, and are null
                 (position "") when the logs name no one player on either club. Passes are never listed; the note
                 counts them. A market the card excluded is named in marketNotes as excluded, never as a pass.
```

### results.json
```
props            {status, note, summary, season, rows[]} | absent
  summary        {w, l, p, units, ungraded} — best bets only, this date; units = profit in units
  season         {w, l, p, units, nights}   — best bets only, every settled night so far
  rows[]         the board row's gameId, player, team, opp, position, market, line, side, price, betDownTo, book, kind, tier, units, plus
                 actual (number | null — the player's final stat; null when he did not play),
                 result ("win"|"loss"|"push"|"void"|null), profitUnits (number, best bets only)
```
Props are never counted in `summary.picks` or `record`; team picks are never counted in `props.summary`.
Graded by build_site_json.py::grade_props on the frozen board's rows and the box-score logs, by the forward
ledger's rules: a player with no row in a game the logs hold is void; a saves prop on a goalie under 2,400 seconds
of ice time is void; a game not final or not yet in the logs is result null (ungraded, and the night is settled
again); profitUnits = the profit at the tracked stake (1u since 2026-11-21, to win 1u on a minus price, smaller at +200 and longer; 0.25u from 2026-11-04), whatever `units` the card gave it; 0 on a push or void.

### Live scores (browser only, not written by the pipeline)
The Board reads ESPN's public scoreboard (`site.api.espn.com/apis/site/v2/sports/hockey/nhl/scoreboard?dates=YYYYMMDD`, from `boardDate`) and, for open live games, the game summary (`.../summary?event=ID`). Mapping tables live in `lib/live.js`: `ESPN_TO_BOARD` (team codes) and `PROP_STATS` (prop market → box-score column).


## Additions (season tracking: props leans, Due List)

board.json
```
record.props       {w, l, p, units, nights}  — prop best bets, the season so far
record.propLeans   {w, l, p, void, units, staked, nights, stake} — prop leans, the season so far, from prop_leans.json at 1u a lean (to win 1u on minus odds; smaller at +200 and longer); built with --card-feed, else the nightly boards' {w, l, p, nights}
record.dueList     {w, l, p, nights, stake, units, staked} — the Due List (games[].drought), the season so far, tracked as if `stake` (1u) were bet on every priced entry, plus-money entries smaller by price (`stakes`; nothing is bet)
```
results.json
```
props.seasonLeans  {w, l, p, void, units, staked, nights, stake} (as record.propLeans)
dueList            {summary, season, rows[]} | absent (absent hides the section)
  summary          {w, l, p}  — this date
  season           {w, l, p, nights, impliedPct, stake, units, staked, returnPct, byMarket: {points|goals|assists: {w, l, units?}},
                    source ("ledger"|"boards"), and from the ledger: firstDate, lastDate, wagers, unpriced, void,
                    backfilledNights[], cardPriced}
                   impliedPct = mean implied probability of the posted prices graded (optional)
                   units = profit as if `stake` (1u, to win 1u on a minus price) were bet on every priced entry, an entry priced +200 or longer at the stake `stakes` gives its price ([{from, to, stake}]: +200 to +500 0.6u, +501 to +1500 0.4u, longer 0.2u, since 2026-11-21 and applied to every past entry; four times the 2026-11-10 ladder of 0.25u / 0.15u / 0.1u / 0.05u, which had replaced the hat-trick 0.1u of 2026-11-09); staked = what that risked
                   source "ledger": read from data/processed/drought_forward.csv (the lab's Due List ledger) and
                   data/processed/drought_list/sources.json; source "boards": summed from the frozen boards
  rows[]           the board's drought entry (player, team, opp, market, line, lastSeason, drought, price, book, heavyJuice)
                   + actual (number | null), result ("win"|"loss"|"push"|"void"|null), units (number | null),
                   priceSource ("card" when the entry was published with no price and takes the card's frozen
                   price from that morning, as the lab's ledger settled it; absent otherwise)
```
Every entry on a frozen board's Due List is graded, whether or not it had a price. An entry with no price at all is graded and counted in w/l but carries no units; it shows "price not posted". Units are notional: nothing on the Due List is bet, and none of it is in `summary.picks`, `record.picks` or the props tallies.

`backfilledNights` are nights of the season before the list was first recorded (2026-10-07), rebuilt by the lab (`drought_forward.backfill_lists`) with today's rule from the games before each night and priced at the card's frozen prices that morning. `cardPriced` counts entries recorded with no price that the lab graded at the card's frozen price (`drought_forward.fill_prices`).

## Additions (game pages, track record, methods — 2026-10-26)

NHL only, read by four pages (`Game.dc.html`, `Record.dc.html`, `Methods.dc.html`, `Tracker.dc.html`); the shared
`.dc.html` pages link to them from the NHL tabs and from each game card.

board.json, per regular-season game:

```
factors[]        optional. The card's home win chance layer by layer (gameday_card.json `team_factors`, written by
                 nhl_betting_lab.factor_breakdown.slate_breakdowns), in the order the card applies them:
                 strength (xG ratings, form divided out), home_ice, form, rest, lineup, goalies, referees, posthockey.
                 {key, label, homeWin, delta, homeGoals, awayGoals}; the last homeWin is the card's moneyline before
                 line movement. Absent when the card did not price the game's moneyline.
ratings          optional. {home|away: {attack, defence, goaltending, formAttack, formDefence, homeIce}} from
                 data/processed/shadow_team_ratings.json: multipliers on the league (1.00); homeIce a log deviation.
```

`data/record.json` (`track_record`): `{generatedAt, nights, games, buckets[{low, high, games, predicted, actual,
interval}], brier{games, model, market} | null, movement{toward, against, flat, picks}}`. Every frozen board before
today with a published `winProb`, against finals from the NHL schedule endpoint (`schedule_for`), kept once a night is
all final under `history/finals/<day>.json`. `brier.market` is the frozen board's no-vig moneyline. `movement` reads
`history/lines/<day>.json` (the board's own published prices): whether a moneyline pick's home price at the day's last
build moved toward the picked side. Accuracy only; never a return. With nothing settled (opening day) `buckets` is
`[]` and `brier` null.

`data/ratings.json` (`ratings_page`): `{generatedAt, through, teams[{abbr, name, attack, defence, formAttack,
formDefence, homeIce, goaltending}], unseenGoalie, defence{best[], worst[], rated, games}}`, the defence rows
`{player, team, goalsPrevented}` from the ratings file's `skater_defence`, named from the player logs. `defence` is
null until a skater is rated (no shift charts cached). Neither file carries a return, a unit, a profit or a stake
(`tests/test_record_json_carries_no_units.py`). Units and return are on `tracker.json` only.

results.json, per settled game: `final {away, home, finish: "REG"|"OT"|"SO", pickResult: win|loss|push|void|null}`,
for the game page's "After the game" (`Game.dc.html?id=&date=`). Because that page opens a past game from the
archive, the same finals are kept as `history/graded/<day>.json` (`{game id: final}`, `stamp_finals`). The frozen board
under `history/<day>.json` is never rewritten.

## tracker.json (All results, Tracker.dc.html — 2026-10-26)

Every graded best bet and priced Due List entry of the season, one row each,
and the same rows summed. Written by `build_site_json.tracker` from each
settled night's `bets` (`tracker_rows`), kept in `history/settled/<day>.json`.

- `rows[]`: `{date, group: "team"|"props"|"due", market, price, result:
  "win"|"loss"|"push", staked, units}` plus, for a team pick, `label`, `team`
  (the side picked, null for a total), `opp` and `teams` [away, home]; for a prop or Due List entry, `propType`, `side`,
  `line`, `player`, `playerId`, `team`, `opp`; a Due List entry also `band`
  (the last-season band it was listed in that night, when its board carried
  one; kept nights saved before 2026-11-10 take it from their frozen board). Newest first. Leans, voids,
  unpriced Due List entries and ungraded rows are never rows.
- `overall`, and `byGroup`, `byMarket`, `byPropType`, `byTeam`, `byPlayer`,
  `byPrice`, `byMonth`, `byDueGroup` (Due List entries by category and
  band, key "goals:20-24", label "Goals · 20-24 last season"; Due rows
  without a band are in no group): `{key, label, w, l, p, bets, staked, units,
  returnPct}`. Every split adds back to `overall` except `byTeam` (a total
  counts under both clubs) and `byPropType`/`byPlayer` (props or players only).
- `nights`, `firstDate`, `lastDate`, `teamPickDefaultUnits` (unused since
  2026-11-04), `dueStake`, `dueStakes` and `propStakes` (the price brackets every tracked prop is staked at: [{from, to, stake}], +200 to +500 0.6u, +501 to +1500 0.4u, longer than +1500 0.2u; Due List entries, prop best bets and prop leans, past rows included; team picks stay 1u), `stake` (1) and `stakeRule`.

Since 2026-11-04 (Cooper: "every bet weve tracked on the website in records
and stuff is all .25u or to win .25u for -odds") every row is staked at one
base on a plus price and enough to win it on a minus price, whatever the card
staked; the base is 1u since 2026-11-21 (Cooper: "use the due list ladder
style pricing but with 1u as the main instead of .25u"), 0.25u before, and
every past row is restated at it
staked (`restake`). `staked` is what was risked; a row kept at the card's
stake is restated from its own price and result when tracker.json is built.
The same rule settles `props.rows[].profitUnits`, the Due List's `units` and
`staked`, and the season's props and Due List units.

A frozen board's `games[].pick` now carries `units`, the card's stake, on a
best bet.

## Bet down to (2026-11-01)

Cooper: "always include a bet down to number". Every team `pick` and every
prop row of kind `bet` or `lean` carries `betDownTo`: the worst American price
at which it still clears the bar its section was decided on (the best-bet bar
for a best bet, the card's edge bar for a lean), floored at the card's -160
juice limit. It is the card's own `bet_down_to` from `gameday_card.json`
(`reports/gameday_card.bet_down_to`), never computed here, and null on a card
written before the field or when no price the card would take clears.
`results.json` carries it on the graded pick and prop rows, and the tracker's
`team` and `props` rows carry it too.

## prop_leans.json (All results' "Prop leans" — 2026-11-03)

Cooper: "track the prop leans record/profit on the website". Every player
prop the card listed under Leans (never bet), graded as if 1u were on each (on a minus
price, enough to win 1u; +200 and longer smaller; 0.25u until 2026-11-21) at the price the card listed. Written by `web/prop_leans.py` from the public
`card-feed` branch every Publish Site run, whole season each time:

- Which leans: each league day's first card in the history of
  `latest_card_comment.md` that lists a prop lean (the morning card).
- Result: that day's `forward_evidence/<day>.csv`, matched on game, market,
  player, side and line. No ledger file yet is `pending`; a lean the ledger
  does not hold is `unmatched` (2026-10-06's afternoon card priced props the
  morning snapshot never froze), never guessed.

Fields: `stake` (1.0), `note`, `source`, `nights`, `firstDate`, `lastDate`;
`season`, `byMarket[]`, `bySide[]`, `byNight[]` each `{listed, w, l, p, void,
pending, unmatched, graded, staked, units, returnPct, winPct}` with
`w + l + p + void + pending + unmatched = listed` (the build raises if not);
`rows[]` the graded leans in tracker.json's row shape with `group: "leans"`,
`staked: 1.0`, plus `teams`, `book`, `modelProb`, `edge`. Tracker.dc.html
adds them as their own group, card and filter; they are never in its
headline or "Everything", which are the bets. A run that cannot read
card-feed writes `{status: "unavailable", note, rows: []}`.

games[].lineup.<side>.changes  [string] — how the club's lines moved since the day's first Daily Faceoff read (2026-12-08)
games[].changes  [string] | absent — a game still to face off whose lines or starting goalie changed since the morning
                 ("TBL: Point L2 to L1", "TBL: X now starting in net, not Y"); the board's row reads "Lines changed"
games[].missing  {away, home} | absent — each side's {absent: [names], attackPct, defencePct} from the card's
                 `team_lineups`: recent regulars not on tonight's lines and the percent change the card applied

tracker.json.closingLine  {wagers, games, beatRate, beatLow, beatHigh, meanClv, clvLow, clvHigh} | absent —
                 the card's best-bet bar against the closing line, from clv_by_market.json's `best_bar` (counts and
                 rates only). Group "parlay3" rows: each night's three highest-chance legs of the points parlay;
                 group "parlay2" the two highest (the suggested play).
