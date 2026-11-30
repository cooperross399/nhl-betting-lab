"""Trackers for the voted awards: the Hart, the Norris and the Selke.

These trophies are voted by the PHWA, so no simulation can count them. Each
tracker instead reads three signals and shows them side by side:

* **market**: the award odds published by every book and prediction market on
  file, as hand-kept in ``data/season_sim/award_inputs.json``. Each source is
  turned into probabilities with its own margin taken out (each implied
  probability divided by their sum over that source's listed field), and the
  sources are averaged into one consensus, a player a source does not list
  counting zero in it. A source older than :data:`STALE_DAYS` sits out the
  consensus while a fresher one exists;
* **poll**: the latest media poll's points for each player over the poll's
  total (a winner-only poll counts each vote as a point);
* **model**: what the season so far says, from :func:`award_stats` (NHL
  season-to-date stats, MoneyPuck's on-ice and faceoff tables, and the card's
  shift-chart defence ratings). Each stat is this season's per-game rate
  blended with last season's by games played (``gp / (gp + PRIOR_GAMES)``),
  so ten games in a hot start counts but does not yet decide. Hart: the
  player's points (the sim's season projection blended with his scoring pace)
  raised to the sixth power, times 0.25 + 0.75 x his club's playoff odds.
  Norris and Selke: a weighted sum of z-scores across the position
  (:data:`NORRIS_PARTS`, :data:`SELKE_PARTS`), turned into shares with
  ``exp(TEMPERATURE x score)``. Without those stats (an old build) the model
  falls back to projected points, and the Selke has none.

When the season simulation's arrays reach the build, the **model** signal is
the award simulated instead (:func:`simulated_shares`): in every simulated
season each candidate's final points (and, for a goalie, wins) are drawn, the
award's own model rates the field on those final numbers, and his chance is
the mean over seasons of his share of that season's vote. The Vezina and the
voted Calder have only this model. Then :data:`SIM_WEIGHTS` replaces
:data:`WEIGHTS`, because the simulated model already carries the rest of the
season, which the stats model could not.

The simulated models' weights are fitted to past ballots where that fit
beats the old hand-set weights on held-out seasons
(:mod:`season_sim.award_fit`), and each rates a player's share of games
played, so an injured candidate loses ground.

The tracker share, one ranking per award, is the weighted mean of the signals
that exist, with the weights renormalised over them; a player missing from a signal counts
as zero in it. It is a projection of the vote, not a forecast of it, and the
page says so. Nothing here reads a sportsbook, spends a credit or places a bet.
"""
from __future__ import annotations

import json
import math

import numpy as np
import unicodedata
from datetime import date
from pathlib import Path

#: How much each signal counts in the tracker share (renormalised over the
#: signals an award has). The book is the most informed, the poll is what the
#: voters themselves say, the model is a points projection voters only partly
#: follow. Chosen, not fitted: three seasons of trackers is too few to fit.
WEIGHTS = {"market": 0.5, "poll": 0.3, "model": 0.2}
#: The weights when the model is the simulated award. Chosen, not fitted.
SIM_WEIGHTS = {"market": 0.45, "poll": 0.2, "model": 0.35}
#: Awards whose simulated model leans harder than :data:`SIM_WEIGHTS`. The
#: Selke (Cooper, 2026-11-29: "selke is the most important one to me"): one
#: soft book prices it and has not moved a line in weeks, the only poll is
#: preseason, and both still lead with a player who had not played this
#: season, while the model is fitted to sixteen seasons of Selke ballots and
#: rates games played. Chosen, not fitted.
SIM_WEIGHTS_BY_AWARD = {"selke": {"market": 0.25, "poll": 0.1, "model": 0.65}}
#: Candidates the simulation rates per award (the top of each field by
#: projected points; every starting goalie for the Vezina).
SIM_POOL = {"hart": 60, "norris": 40, "selke": 80, "calder": 25, "lady_byng": 150}
#: A goalie rated for the Vezina has at least this share of his club's starts
#: (a tandem's two halves both qualify).
VEZINA_MIN_SHARE = 0.4
#: Starts of the three-year save percentage a goalie's season-to-date rate is
#: blended with.
SV_PRIOR_STARTS = 20
#: Projected points are raised to this power so the model signal is as
#: top-heavy as a real vote (the leader is far likelier than the tenth man).
MODEL_POWER = 6
#: Games of last season's rate a player's season-to-date rate is blended with.
PRIOR_GAMES = 15
#: The Norris and Selke composites: z-scores across the position, weighted.
#: Chosen, not fitted, to read like the vote: the Norris goes to a scoring
#: defenseman who plays big minutes and is not beaten at 5v5; the Selke to a
#: centre who wins draws, kills penalties, suppresses chances and still scores.
NORRIS_PARTS = {"points": 0.5, "toi": 0.2, "defence": 0.3}
SELKE_PARTS = {"defence": 0.3, "faceoffs": 0.2, "pk": 0.15, "puck": 0.1, "points": 0.25}
#: How top-heavy the composite shares are: exp(TEMPERATURE x score).
TEMPERATURE = 2.2
#: Fewest games played this season (or last, early on) to be rated at all.
MIN_GAMES = 5
#: Model leaders added to a field the books and polls have not priced.
MODEL_ADDS = 3
#: An input older than this is flagged stale on the page.
STALE_DAYS = 14

#: A media poll is published every few weeks, not daily, so an older poll is
#: not a stale feed: it counts in full for :data:`POLL_FULL_DAYS`, then its
#: weight fades in a straight line to nothing at :data:`POLL_GONE_DAYS`, and
#: its share goes to the odds and the model, which update every build
#: (Cooper, 2026-11-08: "find a way to make this live and updating every day").
POLL_FULL_DAYS = 14
POLL_GONE_DAYS = 45


def poll_fade(age: int | None) -> float:
    """How much of its weight a poll this many days old keeps (0 to 1)."""
    if age is None:
        return 0.0
    if age <= POLL_FULL_DAYS:
        return 1.0
    if age >= POLL_GONE_DAYS:
        return 0.0
    return round((POLL_GONE_DAYS - age) / (POLL_GONE_DAYS - POLL_FULL_DAYS), 4)
#: Rows published per award.
ROWS = 10

AWARDS = ("hart", "norris", "selke", "vezina", "calder", "lady_byng")
LABELS = {"hart": "Hart Trophy", "norris": "Norris Trophy", "selke": "Selke Trophy",
          "vezina": "Vezina Trophy", "calder": "Calder Trophy", "lady_byng": "Lady Byng Trophy"}
#: What each award is for, in a reader's words.
FOR = {"hart": "Most valuable player to his team", "norris": "Best defenseman", "selke": "Best defensive forward",
       "vezina": "Best goalie", "calder": "Best rookie", "lady_byng": "Sportsmanship with skill"}
SIM_NOTES = {
    "hart": "Sim: in each simulated season, final points over the leader's, to the sixth power, times 0.25 + 0.75 if his club makes the playoffs that season; every club's starting goalie is rated too.",
    "norris": "Sim: in each simulated season, final points a game 50%, ice time 20%, 5v5 chances allowed against his teammates 30%.",
    "selke": "Sim: in each simulated season, 5v5 chances allowed against his teammates 30%, final points a game 25%, faceoffs 20%, penalty kill time 15%, takeaways less giveaways 10%.",
    "vezina": "Sim: in each simulated season, final wins 35%, goals saved above expected per 60 45%, save percentage 20%, among goalies with two fifths of their club's starts.",
    "calder": "Sim: in each simulated season, a rookie's final points over the rookie leader's, to the sixth power.",
    "lady_byng": "Sim: in each simulated season, final points a game against penalty minutes a game.",
}
FALLBACK_VEZINA = "No model signal: the simulation did not reach this build, so this tracker is the odds and the poll."
FALLBACK_CALDER = FALLBACK_VEZINA
MODEL_NOTES = {
    "hart": "Model: this season's points (pace blended with the projection), to the sixth power, times 0.25 + 0.75 x the club's playoff odds.",
    "norris": "Model: points 50%, ice time 20%, 5v5 chances allowed against his teammates 30%, this season blended with last.",
    "selke": "Model: 5v5 chances allowed against his teammates 30%, points 25%, faceoffs 20%, penalty kill time 15%, takeaways less giveaways 10%.",
    "vezina": FALLBACK_VEZINA,
    "calder": FALLBACK_CALDER,
    "lady_byng": FALLBACK_CALDER,
}
#: Notes for a build that has no season-to-date stats (the old projection).
FALLBACK_NOTES = {
    "hart": "Model: projected points to the sixth power, times 0.25 + 0.75 x the club's playoff odds.",
    "norris": "Model: a defenseman's projected points to the sixth power.",
    "selke": "No model signal: no defensive stats reached this build, so this tracker is the odds and the poll.",
    "vezina": "No model signal: the simulation did not reach this build, so this tracker is the odds and the poll.",
    "calder": "No model signal: the simulation did not reach this build, so this tracker is the odds and the poll.",
    "lady_byng": "No model signal: the simulation did not reach this build.",
}


def name_key(name: str) -> str:
    """Accent-free lower-case name, so 'Pastrňák' meets 'Pastrnak'."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return " ".join(plain.lower().replace(".", " ").replace("-", " ").split())


def implied(american: float) -> float:
    """The probability an American price implies, margin still in."""
    a = float(american)
    return 100.0 / (a + 100.0) if a > 0 else -a / (-a + 100.0)


def load_inputs(path: Path) -> dict | None:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _age_days(when: str | None, today: date) -> int | None:
    if not when:
        return None
    try:
        return (today - date.fromisoformat(when)).days
    except ValueError:
        return None


def _line_prob(x: dict) -> float | None:
    """A line's probability, margin still in: an American price, or a
    prediction market's printed chance in percent."""
    if x.get("american") is not None:
        return implied(x["american"])
    if x.get("chance") is not None:
        return float(x["chance"]) / 100.0
    return None


def _market(block: dict | None) -> dict[str, float]:
    lines = (block or {}).get("lines") or []
    raw = {name_key(x["name"]): p for x in lines if (p := _line_prob(x)) is not None}
    total = sum(raw.values())
    return {k: v / total for k, v in raw.items()} if total > 0 else {}


def odds_blocks(spec: dict) -> list[dict]:
    """An award's odds sources: ``odds`` is one block or a list of them."""
    odds = spec.get("odds")
    if not odds:
        return []
    return [b for b in (odds if isinstance(odds, list) else [odds]) if b]


def _in_consensus(blocks: list[dict], today: date) -> list[bool]:
    """Which sources the consensus averages: every fresh one, or all of them
    when none is fresh (an old price beats no price, and the page flags it)."""
    fresh = [(a := _age_days(b.get("date"), today)) is not None and a <= STALE_DAYS for b in blocks]
    return fresh if any(fresh) else [True] * len(blocks)


def _consensus(blocks: list[dict]) -> dict[str, float]:
    """The mean of each source's margin-free shares, renormalised."""
    shares = [m for m in (_market(b) for b in blocks) if m]
    if not shares:
        return {}
    keys = {k for m in shares for k in m}
    mean = {k: sum(m.get(k, 0.0) for m in shares) / len(shares) for k in keys}
    total = sum(mean.values())
    return {k: v / total for k, v in mean.items()} if total > 0 else {}


def _poll(block: dict | None) -> tuple[dict[str, float], dict[str, int], dict[str, float]]:
    entries = (block or {}).get("entries") or []
    pts = {name_key(e["name"]): float(e.get("points") or 0) for e in entries}
    total = sum(pts.values())
    share = {k: v / total for k, v in pts.items()} if total > 0 else {}
    ordered = sorted(pts.values(), reverse=True)
    rank = {k: 1 + ordered.index(v) for k, v in pts.items()}
    return share, rank, pts


def _blend(now: float | None, gp_now: float, prior: float | None) -> float | None:
    """This season's per-game rate, leaning on last season's until games pile up."""
    if now is None and prior is None:
        return None
    if prior is None:
        return now
    if now is None or gp_now <= 0:
        return prior
    w = gp_now / (gp_now + PRIOR_GAMES)
    return w * now + (1 - w) * prior


def _z(values: dict[str, float]) -> dict[str, float]:
    if len(values) < 2:
        return {k: 0.0 for k in values}
    mean = sum(values.values()) / len(values)
    sd = (sum((v - mean) ** 2 for v in values.values()) / len(values)) ** 0.5
    return {k: ((v - mean) / sd if sd > 0 else 0.0) for k, v in values.items()}


def _composite(pool: list[dict], parts: dict[str, float]) -> dict[str, float]:
    """Shares from a weighted z-score sum; a missing stat counts as average."""
    if not pool:
        return {}
    keys = [name_key(p["name"]) for p in pool]
    score = {k: 0.0 for k in keys}
    for part, weight in parts.items():
        have = {k: float(p["stats"][part]) for k, p in zip(keys, pool) if p["stats"].get(part) is not None}
        for k, z in _z(have).items():
            score[k] += weight * z
    raw = {k: math.exp(TEMPERATURE * v) for k, v in score.items()}
    total = sum(raw.values())
    return {k: v / total for k, v in raw.items()}


def _model(award: str, players: list[dict], playoff: dict[str, float]) -> dict[str, float]:
    if award not in ("hart", "norris", "selke"):
        return {}
    rated = [p for p in players if p.get("stats") and p["stats"].get("gp", 0) >= MIN_GAMES]
    if award == "selke":
        pool = [p for p in rated if p.get("pos") in ("C", "L", "R") and p["stats"].get("toi", 0) >= 14.0]
        return _composite(pool, SELKE_PARTS)
    if award == "norris" and rated:
        pool = [p for p in rated if p.get("pos") == "D" and p["stats"].get("toi", 0) >= 17.0]
        return _composite(pool, NORRIS_PARTS)
    pool = [p for p in players if p.get("pos") != "G" and (award != "norris" or p.get("pos") == "D")]
    if not pool:
        return {}

    def points(p: dict) -> float:
        st = p.get("stats") or {}
        if award == "hart" and st.get("points") is not None and st.get("gp", 0) > 0:
            # The season projection, pulled toward his pace by games played.
            w = st["gp_now"] / (st["gp_now"] + 20) if st.get("gp_now") else 0.0
            return (1 - w) * p["p"] + w * st["points"] * 82
        return p["p"]

    top = max(points(p) for p in pool) or 1.0
    raw = {}
    for p in pool:
        w = (max(points(p), 0.0) / top) ** MODEL_POWER
        if award == "hart":
            w *= 0.25 + 0.75 * playoff.get(p["team"], 0.0)
        k = name_key(p["name"])
        raw[k] = max(raw.get(k, 0.0), w)
    total = sum(raw.values())
    return {k: v / total for k, v in raw.items()} if total > 0 else {}


def _f(row: dict | None, key: str) -> float:
    try:
        return float((row or {}).get(key) or 0.0)
    except (TypeError, ValueError):
        return 0.0


def award_stats(bundle: dict, *, defence: dict[str, float] | None = None) -> dict[int, dict]:
    """Per-game award stats for every skater, keyed by NHL id.

    ``bundle`` is :func:`season_sim.fetch.fetch_bundle`'s. Rates are this
    season's blended with last season's (:func:`_blend`): points, ice time a
    game, faceoffs won less lost a game, penalty-kill minutes a game,
    takeaways less giveaways a game, and ``defence``, the goals a game a
    player prevents at 5v5 against his teammates. ``defence`` comes from the
    card's shift-chart ratings (``skater_defence``) when given; otherwise
    from MoneyPuck's 5v5 on- and off-ice expected goals against.
    """
    from .model import _read_csv  # local: keeps this module light for the page tests

    season = bundle["season"]
    years = [season, *[s for s in bundle["skaters"] if s != season]]
    prior = years[1] if len(years) > 1 else None
    nhl = {s: {q["playerId"]: q for q in bundle["skaters"].get(s, [])} for s in (season, prior) if s}
    mp: dict[str, dict[tuple[int, str], dict]] = {}
    mp_team: dict[str, dict[tuple[str, str], dict]] = {}
    for s in (season, prior):
        files = (bundle.get("moneypuck") or {}).get(s) or {}
        mp[s] = {(int(r["playerId"]), r["situation"]): r for r in _read_csv(files.get("skaters"))}
        mp_team[s] = {(r["team"], r["situation"]): r for r in _read_csv(files.get("teams"))}

    def rates(s: str | None, pid: int) -> tuple[float, dict]:
        q = nhl.get(s, {}).get(pid) if s else None
        gp = float((q or {}).get("gamesPlayed") or 0)
        if gp <= 0:
            return 0.0, {}
        m_all = mp.get(s, {}).get((pid, "all"))
        m_pk = mp.get(s, {}).get((pid, "4on5"))
        m_ev = mp.get(s, {}).get((pid, "5on5"))
        m_pp = mp.get(s, {}).get((pid, "5on4"))
        out = dict(points=float(q.get("points") or 0) / gp, toi=float(q.get("timeOnIcePerGame") or 0) / 60.0,
                   pim=float(q.get("penaltyMinutes") or 0) / gp, goals=float(q.get("goals") or 0) / gp,
                   assists=float(q.get("assists") or 0) / gp)
        if q.get("plusMinus") not in (None, ""):
            out["pm"] = float(q["plusMinus"]) / gp
        if m_all:
            mgp = _f(m_all, "games_played") or gp
            out["faceoffs"] = (_f(m_all, "faceoffsWon") - _f(m_all, "faceoffsLost")) / mgp
            out["puck"] = (_f(m_all, "I_F_takeaways") - _f(m_all, "I_F_giveaways")) / mgp
            out["pk"] = _f(m_pk, "icetime") / 60.0 / mgp if m_pk else 0.0
            # Read by no model; printed in the Selke race's log line only.
            out["hits"] = _f(m_all, "I_F_hits") / mgp
            out["blocks"] = _f(m_all, "shotsBlockedByPlayer") / mgp
            out["fo_taken"] = (_f(m_all, "faceoffsWon") + _f(m_all, "faceoffsLost")) / mgp
            if out["toi"] > 0:
                out["pk_share"] = out["pk"] / out["toi"]
            # Ice time a game away from the power play: what a coach trusts
            # him with at even strength and shorthanded.
            pp = _f(m_pp, "icetime") / 60.0 / mgp if m_pp else 0.0
            if _f(m_all, "icetime") > 0:
                out["toi_no_pp"] = _f(m_all, "icetime") / 60.0 / mgp - pp
            # His share of shifts started in his own end (on-the-fly starts left out).
            zs = [_f(m_all, k) for k in ("I_F_dZoneShiftStarts", "I_F_oZoneShiftStarts", "I_F_neutralZoneShiftStarts")]
            if sum(zs) > 0:
                out["dzone"] = zs[0] / sum(zs)
        if m_ev and _f(m_ev, "icetime") >= 1800:
            it = _f(m_ev, "icetime")
            team = mp_team.get(s, {}).get((m_ev.get("team"), "5on5"))
            if team and _f(team, "games_played") > 0:
                team_it = _f(team, "iceTime") * _f(m_ev, "games_played") / _f(team, "games_played")
                off_it = max(team_it - it, 3600.0)
                rel = _f(m_ev, "OnIce_A_xGoals") / it - _f(m_ev, "OffIce_A_xGoals") / off_it
                out["defence"] = -rel * it / max(_f(m_ev, "games_played"), 1.0)
                # 5v5 shot attempts against an hour with him on the ice, less
                # with him off it, sign flipped so more is better.
                if _f(m_ev, "OnIce_A_shotAttempts") > 0:
                    out["ca_rel"] = -(_f(m_ev, "OnIce_A_shotAttempts") / it - _f(m_ev, "OffIce_A_shotAttempts") / off_it) * 3600.0
        return gp, out

    stats: dict[int, dict] = {}
    for pid in set(nhl.get(season, {})) | set(nhl.get(prior, {}) if prior else {}):
        gp_now, now = rates(season, pid)
        gp_prior, before = rates(prior, pid)
        row: dict = dict(gp=max(gp_now, gp_prior if gp_now < MIN_GAMES else 0), gp_now=gp_now)
        for key in ("points", "toi", "faceoffs", "pk", "puck", "defence", "pim", "goals", "assists", "pm",
                    "fo_taken", "pk_share", "toi_no_pp", "dzone", "ca_rel"):
            row[key] = _blend(now.get(key), gp_now, before.get(key))
        # The season so far, as it stands, for the page's plain-English line.
        q = nhl.get(season, {}).get(pid) or {}
        row["now"] = dict(gp=int(q.get("gamesPlayed") or 0), g=int(q.get("goals") or 0), a=int(q.get("assists") or 0),
                          p=int(q.get("points") or 0), pim=int(q.get("penaltyMinutes") or 0),
                          toi=round(float(q.get("timeOnIcePerGame") or 0) / 60.0, 1),
                          fo=(round(float(q["faceoffWinPct"]), 3) if q.get("faceoffWinPct") not in (None, "") else None))
        # This season's rates alone (before the blend with last season), and
        # his plus-minus as it stands, for the Selke race's log line.
        row["season_rates"] = dict(now)
        if q.get("plusMinus") not in (None, ""):
            row["now"]["pm"] = int(q["plusMinus"])
        if defence and str(pid) in defence:
            row["defence"] = float(defence[str(pid)])
        stats[pid] = row
    return stats


def _source(block: dict | None, kind: str, today: date, used: bool | None = None) -> dict | None:
    if not block:
        return None
    age = _age_days(block.get("date"), today)
    out = dict(kind=kind, date=block.get("date"), url=block.get("url"), ageDays=age,
               stale=age is None or age > STALE_DAYS)
    if kind == "odds":
        out.update(book=block.get("book"), source=block.get("source"))
        if used is not None:
            out["used"] = used
    else:
        out.update(outlet=block.get("outlet"), voters=block.get("voters"), scoring=block.get("scoring"))
    return out


def _ordinal(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _sv(x) -> str:
    return f".{round(float(x) * 1000):03d}" if x is not None else ""


def why_line(award: str, player: dict | None, goalie: dict | None, *, mates: list[dict], playoff: float | None,
             games: float) -> str:
    """One plain-English line on why a candidate is where he is: the numbers
    the award's voters look at, as they stand tonight. Facts only."""
    if award == "vezina":
        g = (goalie or {}).get("now") or {}
        if not g.get("gs"):
            return ""
        bits = [f"{g.get('w', 0)} wins in {g['gs']} starts"]
        if g.get("sv") is not None:
            bits.append(f"{_sv(g['sv'])} save percentage")
        if (goalie or {}).get("gsax60") is not None:
            gs = float(goalie["gsax60"])
            bits.append(f"rated {abs(gs):.2f} goals a game {'better' if gs >= 0 else 'worse'} than an average goalie")
        return ", ".join(bits)
    if award == "hart" and goalie and not (player or {}).get("stats"):
        g = goalie.get("now") or {}
        if not g.get("gs"):
            return ""
        bits = [f"goalie: {g.get('w', 0)} wins in {g['gs']} starts"]
        if g.get("sv") is not None:
            bits.append(f"{_sv(g['sv'])} save percentage")
        if playoff is not None:
            bits.append(f"team {round(playoff * 100)}% to make the playoffs")
        return ", ".join(bits)
    st = (player or {}).get("stats") or {}
    now = st.get("now") or {}
    gp = now.get("gp") or 0
    if not gp:
        return ""
    pace = round(now["p"] / gp * games)
    if award == "hart":
        bits = [f"{now['p']} points in {gp} games, on pace for {pace}"]
        others = sorted((m for m in mates if m is not player), key=lambda m: -((m.get("stats") or {}).get("now") or {}).get("p", 0))
        best = ((others[0].get("stats") or {}).get("now") or {}).get("p", 0) if others else 0
        if now["p"] > best:
            bits.append(f"leads his team by {now['p'] - best}")
        elif now["p"] == best:
            bits.append("tied for his team's lead")
        else:
            bits.append(f"{best - now['p']} behind {others[0]['name'].split(' ')[-1]} on his own team")
        if playoff is not None:
            bits.append(f"team {round(playoff * 100)}% to make the playoffs")
        return ", ".join(bits)
    if award == "norris":
        bits = [f"{now['p']} points in {gp} games", f"{now['toi']:.1f} minutes a night"]
        if st.get("defence") is not None and st["defence"] > 0.02:
            bits.append("fewer chances against than his teammates")
        return ", ".join(bits)
    if award == "selke":
        bits = []
        if now.get("fo") is not None:
            bits.append(f"{round(now['fo'] * 100)}% on faceoffs")
        if st.get("pk") is not None and st["pk"] >= 1.0:
            bits.append(f"{st['pk']:.1f} penalty-kill minutes a game")
        if st.get("defence") is not None and st["defence"] > 0.02:
            bits.append("fewer chances against than his teammates")
        bits.append(f"{now['p']} points")
        return ", ".join(bits)
    if award == "calder":
        return f"{now['g']} goals, {now['p']} points in {gp} games, on pace for {pace}"
    if award == "lady_byng":
        return f"{now['p']} points and {now['pim']} penalty minutes in {gp} games"
    return ""


# The Selke race's numbers shown on the page, this season alone: (key, how a
# reader is told it, which way is better). Hits and blocks are shown for
# context; the voter model does not read them.
SELKE_SHOWN = (
    ("plusMinus", "plus-minus", 1),
    ("goalsPrevented", "5v5 goals prevented vs. teammates, per 82 games", 1),
    ("shotsAgainst", "fewer 5v5 shot attempts against per hour vs. teammates", 1),
    ("pkMin", "penalty-kill minutes a game", 1),
    ("toiNoPP", "minutes a game off the power play", 1),
    ("dzone", "share of starts in his own end", 1),
    ("takeGive", "takeaways minus giveaways a game", 1),
    ("hits", "hits a game", 1),
    ("blocks", "blocked shots a game", 1),
)


def selke_numbers(player: dict | None, record: dict | None = None) -> dict | None:
    """One Selke candidate's numbers this season, plus his voting record; None without stats."""
    st = (player or {}).get("stats") or {}
    se, now = st.get("season_rates") or {}, st.get("now") or {}
    if not se and not now:
        return None

    def r(v, nd):
        return None if v is None else round(float(v), nd)
    rec = record or {}
    out = dict(
        gp=now.get("gp"), plusMinus=now.get("pm"),
        goalsPrevented=r(se["defence"] * 82, 1) if se.get("defence") is not None else None,
        shotsAgainst=r(se.get("ca_rel"), 1), pkMin=r(se.get("pk"), 2),
        pkShare=r(se.get("pk_share"), 3), toiNoPP=r(se.get("toi_no_pp"), 1), toi=now.get("toi"),
        dzone=r(se.get("dzone"), 3), takeGive=r(se.get("puck"), 2),
        hits=r(se.get("hits"), 2), blocks=r(se.get("blocks"), 2),
        lastVote=r(rec.get("prior_vote"), 3), timesWon=int(rec.get("times_won") or 0),
        yearsVoted=int(rec.get("vote_years3") or 0), wonLast=bool(rec.get("won_last")),
    )
    return out


def _rank_shown(rows: list[dict]) -> None:
    """Each shown number's rank among the race's listed players (1 = best)."""
    for key, _, sign in SELKE_SHOWN:
        have = [(r["selkeStats"][key], r) for r in rows if r.get("selkeStats") and r["selkeStats"].get(key) is not None]
        for i, (_, r) in enumerate(sorted(have, key=lambda x: -sign * x[0])):
            r["selkeStats"].setdefault("ranks", {})[key] = i + 1


def tracker(award: str, inputs: dict, players: list[dict], playoff: dict[str, float], *, today: date,
            sim: dict | None = None, goalies: list[dict] | None = None, games: float = 84,
            vote_record: dict | None = None) -> dict:
    """One award's tracker: rows, the sources with their age, the weights used."""
    spec = inputs.get(award) or {}
    blocks, poll_block = odds_blocks(spec), spec.get("poll")
    used = _in_consensus(blocks, today)
    counted = [b for b, u in zip(blocks, used) if u]
    market = _consensus(counted)
    poll, poll_rank, poll_pts = _poll(poll_block)
    simulated = (sim or {}).get(award) or {}
    model = dict(simulated.get("share") or {}) or _model(award, players, playoff)
    base = dict(SIM_WEIGHTS_BY_AWARD.get(award, SIM_WEIGHTS) if simulated.get("share") else WEIGHTS)
    fade = poll_fade(_age_days((poll_block or {}).get("date"), today)) if poll_block else 0.0
    base["poll"] = base["poll"] * fade
    have = {"market": bool(market), "poll": bool(poll) and fade > 0, "model": bool(model)}
    wsum = sum(base[k] for k, on in have.items() if on)
    weights = {k: (round(base[k] / wsum, 4) if on and wsum else 0.0) for k, on in have.items()}

    # The candidates are the people a book or a poll names; the model only
    # re-weights them, so a points leader no one has priced is not invented
    # into the race. Their model share is renormalised over that field.
    names: dict[str, tuple[str, str]] = {}
    for blk, key in [*((b, "lines") for b in counted), (poll_block, "entries")]:
        for x in (blk or {}).get(key) or []:
            names.setdefault(name_key(x["name"]), (x["name"], x.get("team")))
    # A field the books and polls have not caught up with: the model's own
    # leaders join it, so a breakout season is on the page before it is priced.
    # An award no book or poll covers (the Lady Byng): the model names the field.
    if not names and model:
        who = dict(simulated.get("who") or {})
        by_key0 = {name_key(p["name"]): p for p in players}
        for k in sorted(model, key=lambda k: -model[k])[:ROWS]:
            if k in who:
                names[k] = who[k]
            elif k in by_key0:
                names[k] = (by_key0[k]["name"], by_key0[k].get("team"))
    elif names and (any(p.get("stats") for p in players) or simulated.get("share")):
        by_key = {name_key(p["name"]): p for p in players}
        by_key.update({k: dict(name=n, team=t) for k, (n, t) in (simulated.get("who") or {}).items() if k not in by_key})
        for k in sorted(model, key=lambda k: -model[k])[:MODEL_ADDS]:
            if k not in names and k in by_key:
                names[k] = (by_key[k]["name"], by_key[k].get("team"))
    field_model = {k: model.get(k, 0.0) for k in names}
    mtot = sum(field_model.values())
    field_model = {k: v / mtot for k, v in field_model.items()} if mtot > 0 else {}
    if have["model"] and not field_model:
        weights = {k: (round(base[k] / (wsum - base["model"]), 4) if k != "model" and have[k] else 0.0)
                   for k in have}
    # The longest American price any counted book quotes (the one a bettor
    # would take); a prediction market prints a chance, not a price.
    odds_by: dict[str, float] = {}
    for b in counted:
        for x in b.get("lines") or []:
            k, a = name_key(x["name"]), x.get("american")
            if a is not None and (k not in odds_by or implied(a) < implied(odds_by[k])):
                odds_by[k] = a
    proj_by = {}
    for p in players:
        proj_by.setdefault(name_key(p["name"]), p)

    rows = []
    for k, (name, team) in names.items():
        m, q, s = market.get(k, 0.0), poll.get(k, 0.0), field_model.get(k, 0.0)
        share = weights["market"] * m + weights["poll"] * q + weights["model"] * s
        proj = proj_by.get(k)
        rows.append(dict(
            name=name, team=(proj or {}).get("team") or team or (simulated.get("who") or {}).get(k, (None, None))[1],
            tracker=round(share, 4),
            market=round(m, 4) if market else None, poll=round(q, 4) if poll else None,
            model=round(s, 4) if field_model else None,
            odds=odds_by.get(k), pollRank=poll_rank.get(k), pollPoints=(int(poll_pts[k]) if k in poll_pts else None),
            projP=(round(proj["p"], 1) if proj else None),
        ))
    goalie_by = {name_key(g["name"]): g for g in goalies or []}
    team_of: dict[str, list[dict]] = {}
    for p in players:
        team_of.setdefault(p.get("team"), []).append(p)
    for r in rows:
        k = name_key(r["name"])
        pl = proj_by.get(k)
        r["why"] = why_line(award, pl, goalie_by.get(k), mates=team_of.get((pl or {}).get("team"), []),
                            playoff=playoff.get(r["team"]) if r.get("team") else None, games=games) or None
        if award == "selke":
            r["selkeStats"] = selke_numbers(pl, ((vote_record or {}).get("selke") or {}).get(k))
    rows.sort(key=lambda r: (-r["tracker"], r["name"]))
    if award == "selke":
        _rank_shown(rows[:ROWS])
    sources = [_source(b, "odds", today, used=u) for b, u in zip(blocks, used)]
    poll_src = _source(poll_block, "poll", today)
    if poll_src:
        # An aging poll fades rather than flags the race as stale.
        poll_src.update(stale=False, used=fade > 0, fade=fade)
        sources.append(poll_src)
    return dict(
        label=LABELS[award], rows=rows[:ROWS], weights=weights, sources=sources,
        noPoll=poll_block is None,
        stale=any(s["stale"] for s in sources if s["kind"] == "odds" and s.get("used", True))
              or (not any(s["kind"] == "odds" and s.get("used", True) for s in sources) and not model),
        about=FOR[award],
        modelNote=simulated.get("note") or (SIM_NOTES if simulated.get("share") else
                   MODEL_NOTES if any(p.get("stats") for p in players) else FALLBACK_NOTES)[award],
        modelKind="sim" if simulated.get("share") else ("stats" if model else None),
    )


def trackers(inputs: dict | None, players: list[dict], playoff: dict[str, float], *, today: date,
             sim: dict | None = None, goalies: list[dict] | None = None, games: float = 84,
             vote_record: dict | None = None) -> dict | None:
    """Every award's tracker, or None when there is no inputs file. An award
    with no odds, poll or model (the Lady Byng on an old build) is left out."""
    if not inputs:
        return None
    out = {a: tracker(a, inputs, players, playoff, today=today, sim=sim, goalies=goalies, games=games,
                      vote_record=vote_record) for a in AWARDS}
    return {a: t for a, t in out.items() if t["rows"]}


# ----------------------------------------------------------------------
# the awards, simulated
# ----------------------------------------------------------------------
def _fit_note(award: str, report: dict | None) -> str | None:
    """The page's line on what the simulated award model runs on."""
    from .award_fit import FEATURE_LABELS, FEATURES

    r = (report or {}).get(award)
    if not r:
        return None
    from .award_fit import BASE_FEATURES

    used = r.get("featuresUsed") or (BASE_FEATURES[award] if r.get("used") != "fitted" else FEATURES[award])
    feats = ", ".join(FEATURE_LABELS[f] for f in used if f in FEATURE_LABELS)
    span = f"{_season_label(r['firstSeason'])} to {_season_label(r['lastSeason'])}" if r.get("firstSeason") else ""
    held = r.get("heldOut") or {}
    check = (f" Held out one season at a time, the fitted model picked {held['fittedWinners']} of {r['seasons']} winners,"
             f" the old hand-set one {held['defaultWinners']}.") if held else ""
    lead = r.get("leaderRecord") or {}
    if lead:
        check += (f" In past seasons, the model's leader about {round(lead['games'])} games in went on to win"
                  f" {lead['leaderWon']} of {lead['seasons']} times, and the winner was in its top three"
                  f" {lead['winnerTop3']} of {lead['seasons']} times.")
    if r.get("used") == "fitted":
        return (f"Sim: in each simulated season the field is rated on {feats}, with the weights fitted to how the "
                f"voters actually voted, {span} ({r['seasons']} seasons of ballots).{check}"
                + (" Goalies are in this race." if award == "hart" else ""))
    return (f"Sim: in each simulated season the field is rated on {feats}, on the old hand-set weights "
            f"({r.get('reason') or 'no fit'}; {r.get('seasons', 0)} seasons of ballots checked).{check}")


def _season_label(season: str | None) -> str:
    return f"{season[:4]}-{season[6:]}" if season else ""


def simulated_shares(model: dict, result: dict, stats_by_id: dict | None = None, *, seed: int = 20262028,
                     fit: dict | None = None, prior_votes: dict | None = None,
                     vote_record: dict | None = None) -> dict:
    """Every award, simulated: {award: {"share": {key: p}, "who": {key: (name, team)}, "note": str}}.

    ``result`` is :func:`season_sim.simulate.simulate`'s; its ``_arrays``
    carry each team's goals still to come and its playoff berth in every
    simulated season, and each goalie's wins. Players' season totals are drawn
    the way the trophy tables draw them (:func:`draw_season_totals`), with
    their own generator so the published trophy odds do not move. In each
    simulated season every award's model (:func:`season_sim.award_fit.design`)
    rates its field, on the weights fitted to past ballots where that fit
    won its held-out check (``fit``, :func:`season_sim.award_fit.fit_all`'s
    report) and on the old hand-set weights otherwise. A player's games
    played (his season so far plus the games he is expected to be fit for)
    is one of the numbers rated, so an injured star loses ground the way he
    does with voters. A skater's lead over his club's next-best scorer and
    his club's record are read in each simulated season too, and
    ``prior_votes`` ({award: {name key: share}}) is last season's vote, which
    voters remember; ``vote_record`` ({award: {name key: record}}, from
    :func:`season_sim.award_fit.vote_history`) is the longer record, which
    replaces it where given. Since 2026-11-29 the Hart field takes every
    club's starting goalie too, rated on his simulated wins, goals saved above
    expected and save percentage. Empty when the arrays are missing.
    """
    from .award_fit import HART_GOALIE_SHARE, HISTORY, design, params, shares
    from .simulate import draw_season_totals  # local: keeps this module light for the page tests

    arrays = result.get("_arrays") or {}
    gf_rest, playoff = arrays.get("gf_rest"), arrays.get("playoff")
    team_pts = arrays.get("pts")
    prior_votes = prior_votes or {}
    vote_record = vote_record or {}

    def record(award: str, name: str) -> dict:
        k = name_key(name)
        got = dict((vote_record.get(award) or {}).get(k) or {})
        got.setdefault("prior_vote", prior_votes.get(award, {}).get(k, 0.0))
        return got

    def history_cols(award: str, names: list[str]) -> dict:
        recs = [record(award, n) for n in names]
        return {f: np.array([float(r.get(f, 0.0)) for r in recs]) for f in ("prior_vote", *HISTORY)}

    if gf_rest is None or playoff is None:
        return {}
    beta = params(fit)
    teams = list(arrays["teams"])
    idx = {t: i for i, t in enumerate(teams)}
    sims = int(gf_rest.shape[0])
    season_games = float(model.get("games_per_team") or 82)
    rng = np.random.default_rng(seed)
    stats_by_id = stats_by_id or {}
    pool = [(t, q) for t in teams for q in model["players"].get(t, []) if not q.get("filler")]

    def stat(q: dict) -> dict:
        return stats_by_id.get(q.get("id")) or {}

    def num(v) -> float:
        return float(v) if v is not None else float("nan")

    def keyed(award: str, chosen: list[tuple[str, dict]], share: np.ndarray) -> dict:
        out: dict = {"share": {}, "who": {}, "note": _fit_note(award, fit)}
        for (t, q), p in zip(chosen, share):
            k = name_key(q["name"])
            if p > out["share"].get(k, -1.0):
                out["share"][k] = float(p)
                out["who"][k] = (q["name"], t)
        return out

    def pct_of(team_idx: list[int]) -> np.ndarray:
        if team_pts is None:
            return np.full(len(team_idx), np.nan)
        return np.asarray(team_pts, dtype=float)[:, team_idx] / (2.0 * season_games)

    def skater_cols(award: str, chosen: list[tuple[str, dict]]) -> dict:
        goals, pts = draw_season_totals(rng, chosen, idx, gf_rest, sims)
        gp = np.array([max(float(q.get("proj_gp") or 0.0), 1.0) for _, q in chosen])
        cols = dict(points=pts, points_pg=pts / gp, goals_pg=goals / gp, assists_pg=(pts - goals) / gp,
                    games=np.minimum(gp / season_games, 1.0),
                    d=np.array([float(q.get("pos") == "D") for _, q in chosen]),
                    berth=playoff[:, [idx[t] for t, _ in chosen]].astype(float),
                    team_pct=pct_of([idx[t] for t, _ in chosen]),
                    **history_cols(award, [q["name"] for _, q in chosen]))
        for k in ("toi", "defence", "faceoffs", "pk", "puck", "pim", "fo_taken", "pk_share", "toi_no_pp", "dzone", "ca_rel"):
            cols[k] = np.array([num(stat(q).get(k)) for _, q in chosen])
        cols["plus_minus"] = np.array([num(stat(q).get("pm")) for _, q in chosen])
        # His lead over his club's next-best scorer in each simulated season:
        # a teammate also drawn here counts at his drawn total, any other at
        # his projection.
        lead = np.zeros_like(pts, dtype=float)
        for i, (t, q) in enumerate(chosen):
            drawn = [j for j, (u, r) in enumerate(chosen) if u == t and j != i]
            others = [float(r["proj_p"]) for r in model["players"].get(t, [])
                      if not r.get("filler") and r is not q and not any(r is chosen[j][1] for j in drawn)]
            best = np.full(pts.shape[0], max(others) if others else 0.0)
            for j in drawn:
                best = np.maximum(best, pts[:, j])
            lead[:, i] = np.clip(np.log(np.maximum(pts[:, i], 0.5) / np.maximum(best, 0.5)), -1.0, 1.0)
        cols["team_lead"] = lead
        return cols

    def goalie_sv(g: dict) -> float | None:
        now, prior = (g.get("now") or {}).get("sv"), g.get("sv_3yr")
        gs = float((g.get("now") or {}).get("gs") or 0)
        if now is None:
            return prior
        if prior is None:
            return now
        w = gs / (gs + SV_PRIOR_STARTS)
        return w * float(now) + (1 - w) * float(prior)

    def run(award: str, chosen: list[tuple[str, dict]]) -> None:
        X = design(award, skater_cols(award, chosen))
        out[award] = keyed(award, chosen, shares(X, beta[award]).mean(axis=0))

    out: dict = {}
    goalies, wins_by = result.get("goalies") or [], arrays.get("goalie_wins") or []
    by_p = sorted(pool, key=lambda tq: -tq[1]["proj_p"])
    hart = by_p[:SIM_POOL["hart"]]
    if hart:
        hart_g = [(g, w) for g, w in zip(goalies, wins_by)
                  if g.get("share", 0) >= HART_GOALIE_SHARE and g.get("team") in idx]
        cols = skater_cols("hart", hart)
        if hart_g:
            # The goalies join the field: skaters' numbers are blank for them
            # and theirs blank for the skaters (scored among their own).
            G, S_ = len(hart_g), cols["points"].shape[0]
            gw = np.stack([np.asarray(w, dtype=float) for _, w in hart_g], axis=1)

            def ext(a, gv):
                a = np.asarray(a, dtype=float)
                gv = np.asarray(gv, dtype=float)
                if a.ndim == 2 or gv.ndim == 2:
                    a2 = np.broadcast_to(a, (S_, a.shape[-1])) if a.ndim == 1 else a
                    g2 = np.broadcast_to(gv, (S_, G)) if gv.ndim == 1 else gv
                    return np.concatenate([a2, g2], axis=1)
                return np.concatenate([a, gv])

            nan = np.full(G, np.nan)
            g_hist = history_cols("hart", [g["name"] for g, _ in hart_g])
            g_idx = [idx[g["team"]] for g, _ in hart_g]
            gcols = dict(points=nan, points_pg=nan, goals_pg=nan, assists_pg=nan,
                         games=np.array([min(float(g.get("starts") or 0) / season_games, 1.0) for g, _ in hart_g]),
                         d=np.zeros(G), berth=playoff[:, g_idx].astype(float), team_pct=pct_of(g_idx),
                         team_lead=np.zeros(G), **g_hist)
            for k in ("toi", "defence", "faceoffs", "pk", "puck", "pim", "fo_taken", "pk_share", "plus_minus",
                      "toi_no_pp", "dzone", "ca_rel"):
                gcols[k] = nan
            cols = {k: ext(cols[k], gcols[k]) for k in cols}
            cols["g"] = np.concatenate([np.zeros(len(hart)), np.ones(G)])
            cols["wins"] = ext(np.full(len(hart), np.nan), gw)
            cols["gsax"] = np.concatenate([np.full(len(hart), np.nan), [num(g.get("gsax60")) for g, _ in hart_g]])
            cols["sv"] = np.concatenate([np.full(len(hart), np.nan), [num(goalie_sv(g)) for g, _ in hart_g]])
            share = shares(design("hart", cols), beta["hart"]).mean(axis=0)
            res = keyed("hart", hart, share[:len(hart)])
            for (g, _), p in zip(hart_g, share[len(hart):]):
                k = name_key(g["name"])
                if p > res["share"].get(k, -1.0):
                    res["share"][k] = float(p)
                    res["who"][k] = (g["name"], g["team"])
            out["hart"] = res
        else:
            out["hart"] = keyed("hart", hart, shares(design("hart", cols), beta["hart"]).mean(axis=0))
    rated = [tq for tq in by_p if stat(tq[1]).get("gp", 0) >= MIN_GAMES]
    d_pool = [tq for tq in rated if tq[1]["pos"] == "D" and stat(tq[1]).get("toi", 0) >= 17.0][:SIM_POOL["norris"]]
    if len(d_pool) >= 2:
        run("norris", d_pool)
    f_pool = [tq for tq in rated if tq[1]["pos"] in ("C", "L", "R") and stat(tq[1]).get("toi", 0) >= 14.0][:SIM_POOL["selke"]]
    if len(f_pool) >= 2 and any(stat(q).get("defence") is not None for _, q in f_pool):
        run("selke", f_pool)
    rookies = [tq for tq in by_p if tq[1].get("rookie")][:SIM_POOL["calder"]]
    if len(rookies) >= 2:
        run("calder", rookies)
    byng = rated[:SIM_POOL["lady_byng"]]
    if len(byng) >= 2 and any(stat(q).get("pim") is not None for _, q in byng):
        run("lady_byng", byng)
    starters = [(g, w) for g, w in zip(goalies, wins_by) if g.get("share", 0) >= VEZINA_MIN_SHARE]
    if len(starters) >= 2:
        wins = np.stack([np.asarray(w, dtype=float) for _, w in starters], axis=1)
        sv = goalie_sv
        cols = dict(wins=wins, gsax=np.array([num(g.get("gsax60")) for g, _ in starters]),
                    sv=np.array([num(sv(g)) for g, _ in starters]),
                    team_pct=pct_of([idx[g["team"]] for g, _ in starters]) if all(g.get("team") in idx for g, _ in starters)
                    else np.full(len(starters), np.nan),
                    **history_cols("vezina", [g["name"] for g, _ in starters]),
                    games=np.array([min(float(g.get("starts") or 0) / season_games, 1.0) for g, _ in starters]))
        share = shares(design("vezina", cols), beta["vezina"]).mean(axis=0)
        out["vezina"] = {"share": {}, "who": {}, "note": _fit_note("vezina", fit)}
        for (g, _), p in zip(starters, share):
            k = name_key(g["name"])
            out["vezina"]["share"][k] = float(p)
            out["vezina"]["who"][k] = (g["name"], g["team"])
    return out
