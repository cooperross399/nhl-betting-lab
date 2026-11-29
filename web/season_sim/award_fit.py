"""Each voted award's model, fitted to how the voters actually voted.

The award models in :mod:`season_sim.awards` rate a field on a handful of
numbers (final points against the leader's, a playoff berth, ice time, the
5v5 chances a defender allows, wins, goals saved above expected...). Their
weights started as judgement. Here they are fitted to the real ballots:
``data/season_sim/award_voting.csv`` holds every vote-getter's points for the
Hart (2008-09 on), Norris (2017-18 on), Selke (six seasons with full
ballots), Vezina (2012-13 on) and Calder (2014-15 on), as published by
Hockey-Reference and the NHL's award releases. Each season's field is rebuilt
from that season's NHL and MoneyPuck stats (:func:`season_sim.fetch.fetch_history`),
the same features the live model reads are computed on it, and the weights
are the ones that make each candidate's softmax share closest to his share of
the vote points:

    maximise  sum over seasons, candidates  v_i log softmax(X b)_i
              - RIDGE x |b - b0|^2

``b0`` is the old hand-set model, so a season or two of ballots can only nudge
it. The fit is checked one season held out at a time; the fitted weights are
used only when they predict the held-out seasons' ballots better than the old
ones did, and otherwise the old ones stay. Both the result and the check are
published, so the page can say which model it ran.

The Lady Byng (2010-11 on) was added on 2026-11-08 with the back-filled
Norris, Selke, Vezina and Calder ballots, all from Hockey-Reference's
awards-voting pages.

Goalies' Hart votes and Calder votes are left out of those two fits (the
Hart and Calder models rate skaters; goalies reach those rankings through
the odds and polls).
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

#: The features each award model reads, in order. Since 2026-11-08 the races
#: read what the voters are known to look at beside the box score: whether a
#: player leads his own club in points and by how much (every skater who won
#: the Hart since 2010-11 did), his club's record, and his share of this
#: award's vote last season (voters remember who they voted for). The Selke
#: reads a forward's scoring in full only up to first-line level
#: (:data:`OFFENCE_KNEE`), because no scoring leader has won it. No z-score
#: counts past :data:`Z_CAP` standard deviations.
FEATURES = {
    "hart": ("points_vs_leader", "playoffs", "games", "defenseman", "team_lead", "team_pct", "prior_vote",
             "goalie", "goals_pg", "g_wins", "g_gsax", "g_sv",
             "prior_vote_2_5", "vote_years3", "won_last", "times_won"),
    "norris": ("points_pg", "toi", "defence", "games", "team_pct", "prior_vote",
               "assists_pg", "plus_minus", "prior_vote_2_5", "vote_years3", "won_last", "times_won"),
    "selke": ("defence", "faceoffs", "pk", "puck", "offence", "games", "prior_vote",
              "plus_minus", "fo_taken", "pk_share", "prior_vote_2_5", "vote_years3", "won_last", "times_won",
              "ca_rel", "toi_no_pp", "dzone"),
    "vezina": ("wins", "gsax", "sv", "games", "team_pct", "prior_vote",
               "prior_vote_2_5", "vote_years3", "won_last", "times_won"),
    "calder": ("points_vs_leader", "defenseman", "games"),
    "lady_byng": ("points_pg", "pim", "games", "defenseman", "prior_vote",
                  "prior_vote_2_5", "vote_years3", "won_last", "times_won"),
}
#: The model each award ran on before 2026-11-29. Cooper asked for the award
#: races to be as good as the reference site's (2026-11-29), whose award
#: models read goalies in the Hart, each candidate's longer voting record
#: (votes two to five seasons back, seasons with votes in the last three, a
#: win last season, wins on file), plus-minus and assists for defensemen, and
#: faceoff volume and penalty-kill share for the Selke. The extended models
#: above add those; each award is fitted both ways and the extended one is
#: used only when it predicts held-out seasons' ballots better than this
#: one (:func:`fit_award`). The Hart's base keeps the goalie flag, so both
#: are scored on the same field (goalies included) and a goalie's chance in
#: the base is his position's average.
BASE_FEATURES = {
    "hart": ("points_vs_leader", "playoffs", "games", "defenseman", "team_lead", "team_pct", "prior_vote", "goalie"),
    "norris": ("points_pg", "toi", "defence", "games", "team_pct", "prior_vote"),
    "selke": ("defence", "faceoffs", "pk", "puck", "offence", "games", "prior_vote"),
    "vezina": ("wins", "gsax", "sv", "games", "team_pct", "prior_vote"),
    "calder": ("points_vs_leader", "defenseman", "games"),
    "lady_byng": ("points_pg", "pim", "games", "defenseman", "prior_vote"),
}
#: A third model for the Selke (Cooper, 2026-11-29: "selke is the most
#: important one to me"): the extended one plus what the reference site's
#: Selke reads beside it and free tables carry for every season since
#: 2010-11: 5v5 shot attempts against with him on the ice against his
#: teammates, ice time away from the power play, and the share of his shifts
#: started in his own end. Quality of competition has no free table that far
#: back, so it is not read. Fitted and gated like the others
#: (:func:`fit_award`): it is used only if it beats the extended model held
#: out.
FULL_EXTRA = {"selke": ("ca_rel", "toi_no_pp", "dzone")}
#: The longer voting record, read off the ballots on file.
HISTORY = ("prior_vote_2_5", "vote_years3", "won_last", "times_won")
#: Wins on file count up to this many.
TIMES_WON_CAP = 3
#: The Hart field's goalies: those with this share of their club's starts.
HART_GOALIE_SHARE = 0.4
#: No feature counts past this many standard deviations from the field's mean.
Z_CAP = 3.0
#: The Selke's offence counts in full up to this z-score (about first-line
#: scoring among the field) and at :data:`OFFENCE_SLOPE` of the rate beyond.
OFFENCE_KNEE = 1.0
OFFENCE_SLOPE = 0.25
#: A player's lead over his club's next-best scorer, as a log ratio, clipped.
TEAM_LEAD_CLIP = 1.0
#: Plain-English names for the page.
FEATURE_LABELS = {
    "points_vs_leader": "points against the leader's", "playoffs": "club makes the playoffs",
    "games": "share of games played", "defenseman": "plays defence", "points_pg": "points a game",
    "toi": "ice time", "defence": "5v5 chances allowed against his teammates", "faceoffs": "faceoffs",
    "pk": "penalty-kill time", "puck": "takeaways less giveaways", "wins": "wins",
    "gsax": "goals saved above expected", "sv": "save percentage",
    "team_lead": "his lead over his club's next-best scorer", "team_pct": "his club's record",
    "prior_vote": "his share of last season's vote", "offence": "scoring, counted in full up to first-line level",
    "pim": "penalty minutes a game", "goalie": "plays goal", "goals_pg": "goals a game",
    "g_wins": "a goalie's wins", "g_gsax": "a goalie's goals saved above expected", "g_sv": "a goalie's save percentage",
    "assists_pg": "assists a game", "plus_minus": "plus-minus", "fo_taken": "faceoffs taken",
    "pk_share": "share of his ice time on the penalty kill",
    "ca_rel": "5v5 shot attempts against when he is on the ice, against his teammates",
    "toi_no_pp": "ice time away from the power play", "dzone": "shifts started in his own end",
    "prior_vote_2_5": "his votes two to five seasons back", "vote_years3": "seasons with votes in the last three",
    "won_last": "won it last season", "times_won": "times he has won it",
}
#: The hand-set models these fits start from (and fall back to): softmax
#: weights, i.e. the old composite weights times their temperature (2.2), the
#: old Hart and Calder power of six on points against the leader, and the old
#: Hart playoff factor 0.25 + 0.75 x berth, which is log 4 on a berth.
TEMP = 2.2
_OLD = {
    "hart": (6.0, math.log(4.0), 0.0, 0.0, 0.0, 0.0, 0.0),
    "norris": (TEMP * 0.5, TEMP * 0.2, TEMP * 0.3, 0.0, 0.0, 0.0),
    "selke": (TEMP * 0.3, TEMP * 0.2, TEMP * 0.15, TEMP * 0.1, TEMP * 0.25, 0.0, 0.0),
    "vezina": (TEMP * 0.35, TEMP * 0.45, TEMP * 0.2, 0.0, 0.0, 0.0),
    "calder": (6.0, 0.0, 0.0),
    # The Lady Byng goes to a scorer who is rarely penalised.
    "lady_byng": (TEMP * 0.5, -TEMP * 0.5, 0.0, -1.0, 0.0),
}
#: A goalie's starting place in the old Hart model: e^-6 of the leader's
#: weight each, about 3% of the vote to the position, which is roughly what
#: goalies took in Hart ballots before Hellebuyck's win.
GOALIE_DEFAULT = -6.0
DEFAULTS = {a: tuple(_OLD[a]) + tuple(GOALIE_DEFAULT if f == "goalie" else 0.0 for f in FEATURES[a][len(_OLD[a]):])
            for a in FEATURES}
#: How hard the fit is pulled toward the old weights.
RIDGE = 0.05
#: The share of games played is floored here before its log is taken, so a
#: player who barely played is penalised but not sent to minus infinity.
GAMES_FLOOR = 0.1
#: The fields each history season is rebuilt with (the live model's pools).
POOL = {"hart": 60, "norris": 40, "selke": 80, "calder": 25, "lady_byng": 150}
VEZINA_MIN_SHARE = 0.4
MIN_GP = 20
VOTING = Path(__file__).resolve().parents[2] / "data" / "season_sim" / "award_voting.csv"


def name_key(name: str) -> str:
    from .awards import name_key as nk
    return nk(name)


def load_voting(path: Path = VOTING) -> dict[str, dict[str, list[dict]]]:
    """{award: {season: [{player, team, pos, votes}]}} from the ballots file."""
    out: dict[str, dict[str, list[dict]]] = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            out.setdefault(r["award"], {}).setdefault(r["season"], []).append(
                dict(player=r["player"], team=r["team"], pos=r["pos"], votes=int(r["votes"])))
    return out


# ----------------------------------------------------------------------
# features, shared by the fit and the simulated awards
# ----------------------------------------------------------------------
def _z(x: np.ndarray) -> np.ndarray:
    """z-scores across the field (the last axis); NaN, a stat not known, counts as average."""
    x = np.asarray(x, dtype=float)
    have = ~np.isnan(x)
    n = np.maximum(have.sum(axis=-1, keepdims=True), 1)
    mean = np.where(have, x, 0.0).sum(axis=-1, keepdims=True) / n
    var = np.where(have, (x - mean) ** 2, 0.0).sum(axis=-1, keepdims=True) / n
    sd = np.sqrt(var)
    z = np.where(sd > 0, (x - mean) / np.where(sd > 0, sd, 1.0), 0.0)
    return np.clip(np.where(have, z, 0.0), -Z_CAP, Z_CAP)


def design(award: str, cols: dict) -> np.ndarray:
    """The feature array (seasons x candidates x features) for one award.

    ``cols`` holds arrays over candidates, either one value each (a stat that
    does not change season to season) or seasons x candidates (simulated
    final points, wins or berths). Keys: ``points`` (season total),
    ``games`` (share of games played), ``berth``, ``d`` (1 for a
    defenseman), and the stats ``toi``, ``defence``, ``faceoffs``, ``pk``,
    ``puck``, ``wins``, ``gsax``, ``sv``, ``points_pg``, ``team_lead`` (log
    of his points over his club's next-best scorer's), ``team_pct`` (his
    club's points percentage), ``prior_vote`` (his share of this award's vote
    last season, 0 when he got none) and ``pim`` (penalty minutes a game);
    since 2026-11-29 also ``goals_pg``, ``assists_pg``, ``plus_minus`` (a
    game), ``fo_taken`` (faceoffs taken a game), ``pk_share`` (share of his
    ice time shorthanded), the voting record of :data:`HISTORY`, and ``g``
    (1 for a goalie in the Hart field, whose ``wins``, ``gsax`` and ``sv``
    are scored among the goalies while the skaters' numbers are scored among
    the skaters).
    A column the caller does not have counts as average (0 for the raw ones).
    """
    def arr(k: str) -> np.ndarray:
        a = np.asarray(cols[k], dtype=float)
        return a[None, :] if a.ndim == 1 else a

    shapes = [arr(k).shape for k in cols]
    S = max(s[0] for s in shapes)
    P = shapes[0][1]
    # Only the Hart mixes goalies and skaters; the Vezina's field is all goalies.
    goalie = np.nan_to_num(arr("g")) if award == "hart" and "g" in cols else np.zeros((1, P))
    is_g = np.broadcast_to(goalie > 0, (S, P))
    feats = []
    for f in FEATURES[award]:
        if f == "points_vs_leader":
            raw = np.broadcast_to(arr("points"), (S, P)).astype(float)
            pts = np.maximum(np.where(is_g | np.isnan(raw), 0.5, raw), 0.5)
            lead = np.where(is_g, 0.5, pts).max(axis=-1, keepdims=True)
            # A goalie's points say nothing: he is rated on his own block.
            v = np.where(is_g, 0.0, np.log(pts / lead))
        elif f == "playoffs":
            v = arr("berth")
        elif f == "games":
            v = np.log(np.clip(arr("games"), GAMES_FLOOR, 1.0))
        elif f == "defenseman":
            v = np.nan_to_num(arr("d"))
        elif f == "goalie":
            v = goalie.astype(float)
        elif f == "team_lead":
            v = np.clip(np.nan_to_num(arr("team_lead")), -TEAM_LEAD_CLIP, TEAM_LEAD_CLIP) if "team_lead" in cols else 0.0
        elif f == "prior_vote" or f in HISTORY:
            v = np.nan_to_num(arr(f)) if f in cols else 0.0
        elif f == "offence":
            z = _z(arr("points_pg"))
            v = np.where(z > OFFENCE_KNEE, OFFENCE_KNEE + OFFENCE_SLOPE * (z - OFFENCE_KNEE), z)
        elif f == "team_pct":
            v = _z(arr(f)) if f in cols else 0.0
        elif f.startswith("g_"):
            # A goalie's numbers, scored among the goalies only.
            k = f[2:]
            v = _z(np.where(is_g, np.broadcast_to(arr(k), (S, P)), np.nan)) if k in cols else 0.0
        elif f not in cols:
            v = 0.0
        else:
            # A skater's numbers, scored among the skaters only.
            v = _z(np.where(is_g, np.nan, np.broadcast_to(arr(f), (S, P))))
        feats.append(np.broadcast_to(v, (S, P)))
    return np.stack(feats, axis=-1)


def shares(X: np.ndarray, beta) -> np.ndarray:
    """Each candidate's softmax share in every season (seasons x candidates).

    A beta shorter than the features (weights recorded before features were
    added) counts the missing ones at zero."""
    beta = np.asarray(beta, dtype=float)
    if beta.shape[0] < X.shape[-1]:
        beta = np.concatenate([beta, np.zeros(X.shape[-1] - beta.shape[0])])
    s = X @ beta
    s = s - s.max(axis=-1, keepdims=True)
    e = np.exp(s)
    return e / e.sum(axis=-1, keepdims=True)


# ----------------------------------------------------------------------
# the fit
# ----------------------------------------------------------------------
def _loss(beta: np.ndarray, data: list[tuple[np.ndarray, np.ndarray]], b0: np.ndarray, ridge: float):
    total, grad = 0.0, np.zeros_like(beta)
    for X, v in data:
        X2 = X[0]
        s = X2 @ beta
        s = s - s.max()
        p = np.exp(s); p /= p.sum()
        total -= float(v @ np.log(np.maximum(p, 1e-300)))
        grad -= X2.T @ (v - p)
    total += ridge * float(((beta - b0) ** 2).sum())
    grad += 2 * ridge * (beta - b0)
    return total, grad


def fit_beta(data: list[tuple[np.ndarray, np.ndarray]], b0, ridge: float = RIDGE) -> np.ndarray:
    from scipy.optimize import minimize

    b0 = np.asarray(b0, dtype=float)
    res = minimize(_loss, b0.copy(), args=(data, b0, ridge), jac=True, method="L-BFGS-B")
    return np.asarray(res.x, dtype=float)


def _score(beta, X: np.ndarray, v: np.ndarray) -> tuple[float, bool]:
    p = shares(X, beta)[0]
    return float(-(v @ np.log(np.maximum(p, 1e-300)))), bool(int(np.argmax(p)) == int(np.argmax(v)))


def _held_out(data: dict, seasons: list[str], b0: np.ndarray, cols: list[int]) -> dict:
    """One season held out at a time: the loss and winners of a fit on ``cols`` only."""
    ll, hits = 0.0, 0
    for s in seasons:
        rest = [(data[t][0][..., cols], data[t][1]) for t in seasons if t != s]
        beta = fit_beta(rest, b0[cols])
        got, hit = _score(beta, data[s][0][..., cols], data[s][1])
        ll += got; hits += hit
    return dict(loss=ll, hits=hits)


def fit_award(award: str, data: dict[str, tuple[np.ndarray, np.ndarray]]) -> dict:
    """Fit one award on ``{season: (X, vote shares)}`` and check it one season held out at a time.

    Two models are fitted: the base (:data:`BASE_FEATURES`) and the extended
    one (every feature). The one with the lower held-out loss is the fit, and
    it is used only when it also beats the old hand-set weights held out."""
    feats = list(FEATURES[award])
    b0 = np.asarray(DEFAULTS[award], dtype=float)
    seasons = sorted(data)
    out = dict(features=feats, default=[round(float(b), 4) for b in b0], seasons=len(seasons),
               firstSeason=seasons[0] if seasons else None, lastSeason=seasons[-1] if seasons else None)
    if len(seasons) < 2:
        out.update(used="default", reason=f"{len(seasons)} season(s) of ballots")
        return out
    base_cols = [feats.index(f) for f in BASE_FEATURES[award]]
    all_cols = list(range(len(feats)))
    extra = FULL_EXTRA.get(award, ())
    ext_cols = [i for i in all_cols if feats[i] not in extra]
    dll, dhits = 0.0, 0
    for s in seasons:
        got, hit = _score(b0, *data[s])
        dll += got; dhits += hit
    base = _held_out(data, seasons, b0, base_cols)
    ext = _held_out(data, seasons, b0, ext_cols) if len(ext_cols) > len(base_cols) else base
    # Each larger model must predict the held-out ballots better than the
    # one it extends and name at least as many of their winners.
    variant, cols, best = "base", base_cols, base
    if ext["loss"] < best["loss"] and ext["hits"] >= best["hits"]:
        variant, cols, best = "extended", ext_cols, ext
    full = None
    if extra:
        full = _held_out(data, seasons, b0, all_cols)
        if full["loss"] < best["loss"] and full["hits"] >= best["hits"]:
            variant, cols, best = "full", all_cols, full
    beta = np.array(b0, dtype=float)
    beta[[i for i in all_cols if i not in cols]] = 0.0
    beta[cols] = fit_beta([(data[t][0][..., cols], data[t][1]) for t in seasons], b0[cols])
    better = best["loss"] < dll
    n = len(seasons)
    out.update(
        beta=[round(float(b), 4) for b in beta],
        used="fitted" if better else "default",
        variant=variant,
        featuresUsed=[feats[i] for i in cols],
        heldOut=dict(fittedLoss=round(best["loss"] / n, 4), defaultLoss=round(dll / n, 4),
                     fittedWinners=best["hits"], defaultWinners=dhits,
                     baseLoss=round(base["loss"] / n, 4), baseWinners=base["hits"],
                     extendedLoss=round(ext["loss"] / n, 4), extendedWinners=ext["hits"],
                     **(dict(fullLoss=round(full["loss"] / n, 4), fullWinners=full["hits"]) if full else {})),
    )
    if not better:
        out["reason"] = "the fitted weights did not predict held-out ballots better"
    return out


def params(report: dict | None) -> dict[str, tuple[float, ...]]:
    """The weights each award model runs on: fitted where the fit won, else the old ones.

    A fit names its features, so weights recorded before features were added
    still land on the right ones (the rest stay at their defaults)."""
    out = {a: tuple(DEFAULTS[a]) for a in FEATURES}
    for a, r in (report or {}).items():
        if a in out and r.get("used") == "fitted" and r.get("beta"):
            names = r.get("features") or list(FEATURES[a])[:len(r["beta"])]
            beta = list(DEFAULTS[a])
            for f, b in zip(names, r["beta"]):
                if f in FEATURES[a]:
                    beta[FEATURES[a].index(f)] = float(b)
            out[a] = tuple(beta)
    return out


# ----------------------------------------------------------------------
# rebuilding each season's field from its stats
# ----------------------------------------------------------------------
def _f(x, default=float("nan")) -> float:
    try:
        v = float(x)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def _match(rows: list[dict], name: str, team: str | None, pos: str | None) -> dict | None:
    """The stats row for a ballot name: name first, then team, then position."""
    k = name_key(name)
    hits = [r for r in rows if r["key"] == k]
    if len(hits) > 1 and team and team != "TOT":
        by_team = [r for r in hits if team in r["teams"]]
        hits = by_team or hits
    if len(hits) > 1 and pos:
        want_d = pos.startswith("D")
        hits = [r for r in hits if (r["pos"] == "D") == want_d] or hits
    return hits[0] if len(hits) == 1 else None


def _rookie(is_rookie_fn, prior_gp: list[int], born: str | None, season: str) -> bool:
    """Calder eligibility; with no birth date, the games rule alone."""
    got = is_rookie_fn(prior_gp, born, season)
    if got is not None:
        return bool(got)
    from .model import CALDER_MAX_SEASON_GP, CALDER_TWO_SEASON_GP
    return all(gp <= CALDER_MAX_SEASON_GP for gp in prior_gp) and sum(gp >= CALDER_TWO_SEASON_GP for gp in prior_gp) < 2


def season_fields(hist: dict, award_stats_fn, is_rookie_fn) -> dict:
    """Each award's candidate rows for one history season.

    ``hist`` is one season of :func:`season_sim.fetch.fetch_history`.
    Returns ``{award: [row]}`` where a row carries the ``cols`` values of
    :func:`design` for one candidate plus his ``key`` and ``teams``.
    """
    season = hist["season"]
    games = float(hist.get("games") or 82)
    berth = hist.get("berths") or {}
    skaters = [q for q in hist["skaters"] if q.get("gamesPlayed")]
    stats = award_stats_fn(dict(season=season, skaters={season: hist["skaters"]},
                                moneypuck={season: hist.get("moneypuck") or {}})) if hist.get("moneypuck") else {}
    born = hist.get("born") or {}
    prior_gp = hist.get("prior_gp") or {}
    rows = []
    for q in skaters:
        teams = [t.strip() for t in str(q.get("teamAbbrevs") or "").split(",") if t.strip()]
        st = stats.get(q["playerId"]) or {}
        gp = _f(q.get("gamesPlayed"), 0.0)
        rows.append(dict(
            key=name_key(q.get("skaterFullName") or ""), teams=teams, pos="D" if q.get("positionCode") == "D" else "F",
            id=q["playerId"], points=_f(q.get("points"), 0.0), games=min(gp / games, 1.0),
            berth=float(any(berth.get(t) for t in teams[-1:])), d=float(q.get("positionCode") == "D"),
            toi=_f(q.get("timeOnIcePerGame")) / 60.0, points_pg=_f(q.get("points"), 0.0) / max(gp, 1.0),
            defence=_f(st.get("defence")), faceoffs=_f(st.get("faceoffs")), pk=_f(st.get("pk")), puck=_f(st.get("puck")),
            gp=gp, pim=_f(q.get("penaltyMinutes"), 0.0) / max(gp, 1.0),
            goals_pg=_f(q.get("goals"), 0.0) / max(gp, 1.0), assists_pg=_f(q.get("assists"), 0.0) / max(gp, 1.0),
            plus_minus=_f(q.get("plusMinus")) / max(gp, 1.0), fo_taken=_f(st.get("fo_taken")), pk_share=_f(st.get("pk_share")),
            toi_no_pp=_f(st.get("toi_no_pp")), dzone=_f(st.get("dzone")), ca_rel=_f(st.get("ca_rel")),
            rookie=_rookie(is_rookie_fn, prior_gp.get(q["playerId"], []), born.get(q["playerId"]), season),
        ))
    # Each skater's lead over his club's next-best scorer (his last club).
    team_pct = hist.get("team_pct") or {}
    by_team: dict[str, list[dict]] = {}
    for r in rows:
        if r["teams"]:
            by_team.setdefault(r["teams"][-1], []).append(r)
    for r in rows:
        mates = [m["points"] for m in by_team.get(r["teams"][-1] if r["teams"] else "", []) if m is not r]
        r["team_lead"] = team_lead(r["points"], max(mates) if mates else 0.0)
        r["team_pct"] = _f(team_pct.get(r["teams"][-1])) if r["teams"] else float("nan")
    by_pts = sorted(rows, key=lambda r: -r["points"])
    out = {
        "hart": by_pts[:POOL["hart"]],
        "norris": [r for r in by_pts if r["pos"] == "D" and r["gp"] >= MIN_GP and (r["toi"] or 0) >= 17.0][:POOL["norris"]],
        "selke": [r for r in by_pts if r["pos"] == "F" and r["gp"] >= MIN_GP and (r["toi"] or 0) >= 14.0][:POOL["selke"]],
        "calder": [r for r in by_pts if r["rookie"] and r["gp"] >= 1][:POOL["calder"]],
        "lady_byng": [r for r in by_pts if r["gp"] >= MIN_GP][:POOL["lady_byng"]],
        "_all": rows,
    }
    if not stats:
        out.pop("norris"); out.pop("selke")
    goalies = []
    mp_g = hist.get("goalie_mp") or {}
    for g in hist.get("goalies") or []:
        gs = _f(g.get("gamesStarted"), 0.0)
        teams = [t.strip() for t in str(g.get("teamAbbrevs") or "").split(",") if t.strip()]
        m = mp_g.get(g["playerId"])
        gsax = ((m["xGoals"] - m["goals"]) / m["icetime"] * 3600.0) if m and m["icetime"] > 0 else float("nan")
        goalies.append(dict(key=name_key(g.get("goalieFullName") or ""), teams=teams, pos="G", id=g["playerId"],
                            wins=_f(g.get("wins"), 0.0), sv=_f(g.get("savePct")), gsax=gsax,
                            team_pct=_f(team_pct.get(teams[-1])) if teams else float("nan"),
                            games=min(gs / games, 1.0), gs=gs, g=1.0, d=0.0, team_lead=0.0,
                            berth=float(any(berth.get(t) for t in teams[-1:]))))
    out["_goalies"] = goalies
    # The Hart is open to goalies: every club's starter (or both halves of a tandem).
    out["hart"] = out["hart"] + [g for g in goalies if g["games"] >= HART_GOALIE_SHARE]
    if mp_g:
        out["vezina"] = [g for g in goalies if g["games"] >= VEZINA_MIN_SHARE]
    return out


def team_lead(points: float, best_mate: float) -> float:
    """log(his points / his club's next-best scorer's), clipped: + when he leads."""
    v = math.log(max(float(points), 0.5) / max(float(best_mate), 0.5))
    return max(-TEAM_LEAD_CLIP, min(TEAM_LEAD_CLIP, v))


def vote_shares(ballots: list[dict] | None) -> dict[str, float]:
    """{name key: share of the season's vote points} for one award's ballots."""
    tot = sum(b["votes"] for b in ballots or [])
    out: dict[str, float] = {}
    for b in ballots or []:
        k = name_key(b["player"])
        out[k] = out.get(k, 0.0) + b["votes"] / tot
    return out if tot > 0 else {}


def previous_season(season: str) -> str:
    y = int(season[:4]) - 1
    return f"{y}{y + 1}"


def vote_history(by_season: dict[str, list[dict]] | None, season: str) -> dict[str, dict[str, float]]:
    """{name key: his voting record for this award before ``season``}.

    ``prior_vote`` is last season's share of the vote, ``prior_vote_2_5`` his
    mean share two to five seasons back, ``vote_years3`` the seasons of the
    last three he got a vote, ``won_last`` 1 if he won it last season, and
    ``times_won`` his wins on file (at most :data:`TIMES_WON_CAP`). A season
    whose ballots are not on file counts as no votes, which only weakens it."""
    by_season = by_season or {}
    y = int(season[:4])
    back = {k: vote_shares(by_season.get(f"{y - k}{y - k + 1}")) for k in range(1, 6)}
    wins: dict[str, int] = {}
    for s_, ballots in by_season.items():
        if s_ < season and ballots:
            top = max(ballots, key=lambda b: b["votes"])
            k = name_key(top["player"])
            wins[k] = wins.get(k, 0) + 1
    last = by_season.get(f"{y - 1}{y}")
    winner = name_key(max(last, key=lambda b: b["votes"])["player"]) if last else None
    keys = set(wins) | {k for d in back.values() for k in d}
    return {k: dict(prior_vote=back[1].get(k, 0.0),
                    prior_vote_2_5=sum(back[i].get(k, 0.0) for i in range(2, 6)) / 4.0,
                    vote_years3=float(sum(back[i].get(k, 0.0) > 0 for i in range(1, 4))),
                    won_last=float(k == winner), times_won=float(min(wins.get(k, 0), TIMES_WON_CAP)))
            for k in keys}


def fit_data(award: str, ballots: list[dict], fields: dict, prior: dict | None = None
             ) -> tuple[tuple[np.ndarray, np.ndarray] | None, int]:
    """(X, vote shares) for one award in one season, and how many ballot names did not match.

    ``prior`` is the voting record of :func:`vote_history` by name key (or,
    as before 2026-11-29, last season's share alone); an empty dict when no
    earlier ballots are on file reads 0 for everyone, which only weakens it."""
    pool = list(fields.get(award) or [])
    if len(pool) < 2:
        return None, 0
    if award == "vezina":
        everyone = fields["_goalies"]
    elif award == "hart":
        everyone = fields["_all"] + list(fields.get("_goalies") or [])
    else:
        everyone = fields["_all"]
    seen = {id(r) for r in pool}
    votes: dict[int, float] = {}
    missed = 0
    for b in ballots:
        if award == "calder" and b["pos"] == "G":
            continue
        cands = [r for r in everyone if (r["pos"] == "G") == (b["pos"] == "G")] if award == "hart" else everyone
        r = _match(cands, b["player"], b["team"], b["pos"])
        if r is None:
            missed += 1
            continue
        if id(r) not in seen:
            pool.append(r); seen.add(id(r))
        votes[id(r)] = votes.get(id(r), 0.0) + b["votes"]
    tot = sum(votes.values())
    if tot <= 0:
        return None, missed
    cols = {k: [r.get(k, float("nan")) for r in pool] for k in
            ("points", "games", "berth", "d", "g", "toi", "defence", "faceoffs", "pk", "puck", "wins", "gsax", "sv",
             "points_pg", "team_lead", "team_pct", "pim", "goals_pg", "assists_pg", "plus_minus", "fo_taken", "pk_share",
             "toi_no_pp", "dzone", "ca_rel")
            if any(k in r for r in pool)}
    record = {k: (v if isinstance(v, dict) else dict(prior_vote=float(v))) for k, v in (prior or {}).items()}
    for f in ("prior_vote", *HISTORY):
        cols[f] = [record.get(r["key"], {}).get(f, 0.0) for r in pool]
    v = np.array([votes.get(id(r), 0.0) / tot for r in pool])
    return (design(award, cols), v), missed


def fit_all(voting: dict, history: dict[str, dict], award_stats_fn, is_rookie_fn) -> dict:
    """Every award's fit report from the ballots and the rebuilt seasons."""
    fields = {s: season_fields(h, award_stats_fn, is_rookie_fn) for s, h in history.items()}
    report = {}
    for award in FEATURES:
        data, missed, ballots = {}, 0, 0
        for season, rows in (voting.get(award) or {}).items():
            if season not in fields:
                continue
            got, miss = fit_data(award, rows, fields[season], vote_history(voting.get(award), season))
            ballots += len(rows); missed += miss
            if got is not None:
                data[season] = got
        r = fit_award(award, data)
        r["ballotNamesUnmatched"] = missed
        r["ballotNames"] = ballots
        report[award] = r
    return report


# ----------------------------------------------------------------------
# how often the leader at this point goes on to win
# ----------------------------------------------------------------------
def _first(q: dict, *keys: str) -> float:
    for k in keys:
        v = _f(q.get(k))
        if not math.isnan(v):
            return v
    return float("nan")


def selke_rows_to_date(skaters: dict[int, dict], games: float) -> list[dict]:
    """A season's Selke field as it stood ``games`` games in, from the NHL's
    season-to-date reports (:func:`season_sim.fetch.fetch_to_date`).

    Every stat the model reads that the NHL keeps by date is filled; the
    5v5 on-ice numbers and zone starts (MoneyPuck's, whole seasons only) are
    left unknown, which counts as average."""
    rows = []
    games = max(float(games), 1.0)
    for pid, q in skaters.items():
        if q.get("positionCode") == "D":
            continue
        gp = _first(q, "gamesPlayed")
        if not gp or math.isnan(gp) or gp <= 0:
            continue
        toi = _first(q, "timeOnIcePerGame") / 60.0
        pk = _first(q, "shTimeOnIcePerGame") / 60.0
        pp = _first(q, "ppTimeOnIcePerGame") / 60.0
        won = _first(q, "totalFaceoffWins", "faceoffsWon", "faceoffWins")
        lost = _first(q, "totalFaceoffLosses", "faceoffsLost", "faceoffLosses")
        teams = [t.strip() for t in str(q.get("teamAbbrevs") or "").split(",") if t.strip()]
        rows.append(dict(
            key=name_key(q.get("skaterFullName") or ""), teams=teams, pos="F", id=pid,
            points=_f(q.get("points"), 0.0), points_pg=_f(q.get("points"), 0.0) / gp, gp=gp,
            games=min(gp / games, 1.0), toi=toi,
            faceoffs=(won - lost) / gp if not (math.isnan(won) or math.isnan(lost)) else float("nan"),
            fo_taken=(won + lost) / gp if not (math.isnan(won) or math.isnan(lost)) else float("nan"),
            pk=pk, pk_share=pk / toi if toi > 0 and not math.isnan(pk) else float("nan"),
            toi_no_pp=toi - pp if not math.isnan(pp) else float("nan"),
            puck=(_first(q, "takeaways") - _first(q, "giveaways")) / gp,
            plus_minus=_f(q.get("plusMinus")) / gp,
            defence=float("nan"), ca_rel=float("nan"), dzone=float("nan"),
        ))
    min_gp = MIN_GP * games / 82.0
    field = [r for r in sorted(rows, key=lambda r: -r["points"]) if r["gp"] >= min_gp and (r["toi"] or 0) >= 14.0]
    return field[:POOL["selke"]]


def leader_record(award: str, voting: dict, to_date: dict[str, dict], beta) -> dict | None:
    """How often this award model's leader, rated on each past season's stats
    as they stood at the same point, went on to win, and how often the winner
    was in its top three. ``None`` when no season can be rebuilt."""
    if award != "selke":
        return None
    by = voting.get(award) or {}
    won = top3 = n = 0
    games, detail = [], []
    for season, rec in sorted(to_date.items()):
        ballots = by.get(season)
        if not ballots:
            continue
        pool = selke_rows_to_date(rec["skaters"], rec["games"])
        if len(pool) < 2:
            continue
        record = vote_history(by, season)
        cols = {k: [r[k] for r in pool] for k in ("points", "points_pg", "games", "toi", "faceoffs", "fo_taken", "pk",
                                                   "pk_share", "toi_no_pp", "puck", "plus_minus", "defence",
                                                   "ca_rel", "dzone")}
        for f in ("prior_vote", *HISTORY):
            cols[f] = [record.get(r["key"], {}).get(f, 0.0) for r in pool]
        p = shares(design(award, cols), beta)[0]
        order = [pool[i]["key"] for i in np.argsort(-p)]
        winner = name_key(max(ballots, key=lambda b: b["votes"])["player"])
        n += 1
        won += order[0] == winner
        top3 += winner in order[:3]
        games.append(rec["games"])
        detail.append(dict(season=season, date=rec.get("date"), field=len(pool), top3=order[:3], winner=winner))
    if not n:
        return None
    return dict(seasons=n, leaderWon=won, winnerTop3=top3, games=round(sum(games) / len(games), 1), bySeason=detail,
                first=min(s for s in to_date if by.get(s)), last=max(s for s in to_date if by.get(s)))
