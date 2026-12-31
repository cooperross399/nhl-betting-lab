"""Points parlay: one player from every game, points over 0.5.

Cooper, 2026-11-27: "Make me a point parlay with a player from every game on
the slate today", then "pick a player from each game based on how we think the
game will go and who may score", then "I want this done everyday for however
many games are on the slate".

For each game on tonight's slate the leg is, first, a player on tonight's Due
List or Hot List (any category) whose points over 0.5 the model gives at least
`FEATURED_MIN_CHANCE` (45%), the likeliest of them; otherwise the player whose
points over 0.5 the model gives the highest chance. Cooper, 2026-11-28: "i
dont want to always take the favorite on each team ... im just saying like if
someone is due or you just have a feeling". The highest-chance rule alone took
the star in every game (McDavid -556). That chance is the card's own probability
map, which already carries the team ratings, tonight's opponent, home ice,
form, the posted lines and the scoring environment, so "how the game will go"
is in it. The leg's price is the best staged points over 0.5 price for him.
The section prints each leg, the model's projected winner for that game, the
combined price (the legs multiplied, at each one's best book) and the model's
combined chance (the legs multiplied, as if independent, which they are not
quite), and the stake from the tracked ladder.

It is a LIST, like the Due List: nothing here is a best bet, lean or pass, a
stake on the card, or in the selection fingerprint, the frozen snapshot, the
forward ledger or its report. A game with no points price posted, or none the
model has an opinion on, has no leg and is named; the parlay then covers fewer
games, and says so. A game that has started, or whose start cannot be
confirmed, is left out (the puck-drop guard). No measurement shows this makes
money: a long parlay of short prices pays the book's margin on every leg.

It learns from results (Cooper, 2026-12-01: "make sure the points parlay is
learning from past results and adjusting"), two ways, refitted every card:

1. Each leg's chance is the model's chance recalibrated on every settled
   points over 0.5 opinion in the forward ledger: logit(hit) = a + b *
   logit(model) + c * logit(price's implied chance), ridge-pulled toward the
   model alone (a 0, b 1, c 0) with `CALIBRATION_PRIOR` (`fit_leg_calibration`).
   Walk-forward over the ledger (2026-10-06 to 11-30, refit before each day,
   top chance per game), ranking on the learned chance hit 76.7% of 232 legs
   to 2026-11-07 and 69.8% of 159 after, against 70.7% and 65.4% on the model
   alone. Fitted through 2026-11-30 (9,982 opinions) it reads b 0.26, c 0.90:
   where the model and the price disagree on a point, the price has been right.
2. Every leg the card listed is recorded (`data/processed/points_parlay/`,
   first card of the day stands; the days before this landed are in
   `data/points_parlay/seed.csv`, read off card-feed's card history), settled
   on the forward ledger, and each reason (Due List, Hot List, likeliest
   scorer) carries a factor, its legs' hits over the chances they were given,
   pulled toward 1 by `REASON_PRIOR_HITS` and held to `REASON_BOUNDS`
   (`fit_reason_factors`). A reason that has under-delivered needs more to be
   preferred, and the leg's chance is scaled by it.

The record (parlays and legs, by reason) prints under the parlay.
"""

from __future__ import annotations

import math
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from nhl_betting_lab.drought_forward import tracked_stake
from nhl_betting_lab.data.line_combinations import EV_GROUPS
from nhl_betting_lab.models.player_props import player_key, player_name_aliases
from nhl_betting_lab.models.value import OddsError, american_to_decimal, american_to_implied
from nhl_betting_lab.puck_drop import apply_puck_drop_guard
from nhl_betting_lab.reports.card_pricing import _line, selection_key

SECTION_TITLE = "Points parlay"
MARKET = "points"
SELECTION = "over"
LINE = 0.5
#: The least model chance of a point a Due or Hot List leg may carry.
FEATURED_MIN_CHANCE = 0.45
#: Ridge strength pulling the leg calibration toward the model alone.
CALIBRATION_PRIOR = 10.0
#: Fewer settled points over 0.5 opinions than this, and the model stands.
CALIBRATION_MIN_ROWS = 200
#: Pseudo-hits pulling each reason's factor toward 1.
REASON_PRIOR_HITS = 15.0
REASON_BOUNDS = (0.85, 1.15)
#: Settled nights the card's learning block lists, newest first.
NIGHTS_SHOWN = 10
#: The short version tracked beside the full parlay (Cooper, 2026-12-08:
#: "all 6", item 1): each night's legs with the highest learned chance.
SHORT_LEGS = 3
#: The suggested play (Cooper, 2026-12-08, "all"): each night's two legs with
#: the highest learned chance. Replayed walk-forward on the forward ledger,
#: 2026-10-14 to 12-06, 52 nights at 1u: 2 legs -7.4u (17 won; -5.8u / -1.5u
#: by half) against 3 legs -12.9u and the full parlay -42.7u. Still losing,
#: as every leg pays the book's margin: no demonstrated edge.
TWO_LEGS = 2
#: Where the legs are recorded, one file a day (first card of the day stands).
RECORD_DIRNAME = "points_parlay"
SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "points_parlay" / "seed.csv"
LEG_COLUMNS = ["date", "commence_time", "home_team", "away_team", "player", "why",
               "model_probability", "chance", "american_odds", "book", "line"]
#: The two-point rung. No parlay leg is ever priced here any more (Cooper,
#: 2026-12-03: "dont include guys whose typical point line is 1.5"); legs bet
#: at it on 2026-12-01 are still graded at it (`as_bet.csv`).
TWO_POINT_LINE = 1.5
#: Players whose points line books usually post at 1.5, so a 1+ point leg on
#: them cannot be had in a parlay. They never take a leg (Cooper, 2026-12-01:
#: "i was only able to get 1.5 point lines for robo, mcdavid, and eichel";
#: 2026-12-03: "dont include guys whose typical point line is 1.5 ...
#: kaprizov, celebrini, hughes all 1.5 guys ... keller too"). The list is the
#: backstop; `ONE_POINT_SHORTEST` catches the rest from the prices.
ONE_POINT_UNPARLAYABLE = (
    "Connor McDavid", "Jason Robertson", "Jack Eichel", "Kirill Kaprizov",
    "Macklin Celebrini", "Jack Hughes", "Clayton Keller",
)
#: A player whose best points over 0.5 price is this or shorter is treated as
#: a 1.5 player and never takes a leg: books post 1.5 as the main points line
#: for the scorers whose 1+ point is this likely. A rule picked on Cooper's
#: word (2026-12-03), not measured.
ONE_POINT_SHORTEST = -175.0
#: Among a game's plain legs (no Due or Hot List reason, which still comes
#: first, as Cooper asked), one priced at this or shorter is preferred; a
#: game with none keeps its best leg as before, so every game still has a
#: leg. Cooper approved retesting the parlay (2026-12-08, "all
#: 5"): replayed walk-forward on the forward ledger, 2026-10-14 to 12-06,
#: legs no longer than -130 lost less in both halves of the season (full
#: parlay -34.2u against -47.6u at 1u a night; 3 legs -11.9u against
#: -17.9u). Still losing: no demonstrated edge.
ONE_POINT_LONGEST = -130.0
#: The legs as Cooper actually bet them, where they differ from the card's
#: (date, player, line); price and model chance are read off the ledger.
AS_BET_PATH = SEED_PATH.with_name("as_bet.csv")
#: Players Cooper says are not playing on a day (date, player, reason).
#: Daily Faceoff can still have them on the posted lines: his word wins.
OUT_PATH = SEED_PATH.with_name("out.csv")


def _logit(p):
    p = np.clip(np.asarray(p, dtype=float), 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def _implied(american):
    o = np.asarray(american, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(o > 0, 100.0 / (o + 100.0), -o / (-o + 100.0))


@dataclass(frozen=True)
class LegCalibration:
    a: float = 0.0
    b: float = 1.0
    c: float = 0.0
    rows: int = 0

    def chance(self, model: float, american: float) -> float:
        z = self.a + self.b * float(_logit(model)) + self.c * float(_logit(_implied(american)))
        return 1.0 / (1.0 + math.exp(-z))


def _settled_point_overs(ledger: pd.DataFrame, lines: Sequence[float] = (LINE,)) -> pd.DataFrame:
    need = {"market", "selection", "line", "outcome", "model_probability", "american_odds",
            "snapshot_date", "player", "home_team"}
    if ledger is None or ledger.empty or not need <= set(ledger.columns):
        return pd.DataFrame(columns=sorted(need))
    f = ledger[(ledger["market"].astype(str) == MARKET)
               & (ledger["selection"].astype(str).str.lower() == SELECTION)
               & (pd.to_numeric(ledger["line"], errors="coerce").isin(list(lines)))].copy()
    f["american_odds"] = pd.to_numeric(f["american_odds"], errors="coerce")
    f["model_probability"] = pd.to_numeric(f["model_probability"], errors="coerce")
    f = f.dropna(subset=["american_odds", "model_probability"])
    f = f[f["american_odds"].abs() >= 100]
    return (f.sort_values("american_odds", ascending=False)
             .drop_duplicates(["snapshot_date", "player", "home_team", "line"]))


def fit_leg_calibration(ledger: pd.DataFrame, *, prior: float = CALIBRATION_PRIOR) -> LegCalibration:
    """The model's points over 0.5 chance recalibrated on the ledger's settled
    opinions, with the price's implied chance beside it (see the module)."""
    f = _settled_point_overs(ledger)
    f = f[f["outcome"].isin(["won", "lost"])]
    if len(f) < CALIBRATION_MIN_ROWS:
        return LegCalibration(rows=int(len(f)))
    X = np.column_stack([np.ones(len(f)), _logit(f["model_probability"]),
                         _logit(_implied(f["american_odds"]))])
    y = (f["outcome"] == "won").to_numpy(dtype=float)
    b0 = np.array([0.0, 1.0, 0.0])
    b = b0.copy()
    for _ in range(50):
        mu = 1.0 / (1.0 + np.exp(-(X @ b)))
        H = X.T @ (X * (mu * (1 - mu))[:, None]) + prior * np.eye(3)
        step = np.linalg.solve(H, X.T @ (y - mu) - prior * (b - b0))
        b = b + step
        if np.abs(step).max() < 1e-9:
            break
    return LegCalibration(a=float(b[0]), b=float(b[1]), c=float(b[2]), rows=int(len(f)))


def reason_group(why: object) -> str:
    text = str(why or "").strip().lower()
    if text.startswith("due"):
        return "due"
    if text.startswith("hot"):
        return "hot"
    if text.startswith("slump"):
        return "slump"
    return "likeliest"


REASON_LABEL = {"due": "Due List", "hot": "Hot List", "slump": "Slump (top-six or PP1, no point in 3)",
                "likeliest": "Likeliest scorer"}

#: Cooper, 2026-12-22: "if there is anyone who is on the top two lines or is
#: on PP1 and hasnt had a point in 3 games on their respective teams, then
#: they should be included in the point prop parlay of the day".
SLUMP_GROUPS = ("f1", "f2", "pp1")
SLUMP_GAMES = 3


def load_legs(processed_dir: Path | None, *, seed: Path | None = SEED_PATH,
              as_bet: Path | None = AS_BET_PATH) -> pd.DataFrame:
    """Every recorded leg: the seed, then each recorded day (a recorded day
    replaces the seed's copy of it), then `as_bet`: a leg Cooper bet at
    another line takes that line, its price and chance left for the ledger."""
    frames: dict[str, pd.DataFrame] = {}
    sources = []
    if seed is not None and Path(seed).is_file():
        sources.append(Path(seed))
    if processed_dir is not None and (Path(processed_dir) / RECORD_DIRNAME).is_dir():
        sources += sorted((Path(processed_dir) / RECORD_DIRNAME).glob("*.csv"))
    for path in sources:
        try:
            frame = pd.read_csv(path, dtype={"player": str, "date": str})
        except (OSError, ValueError, pd.errors.ParserError):
            continue
        for day, part in frame.groupby("date"):
            frames[str(day)] = part
    if not frames:
        return pd.DataFrame(columns=LEG_COLUMNS)
    out = pd.concat([frames[d] for d in sorted(frames)], ignore_index=True)
    if "line" not in out.columns:
        out["line"] = LINE
    out["line"] = pd.to_numeric(out["line"], errors="coerce").fillna(LINE)
    if as_bet is not None and Path(as_bet).is_file():
        try:
            bets = pd.read_csv(as_bet, dtype={"player": str, "date": str})
        except (OSError, ValueError, pd.errors.ParserError):
            bets = pd.DataFrame()
        for bet in bets.itertuples():
            hit = (out["date"].astype(str) == str(bet.date)) & (
                out["player"].map(lambda p: player_key(str(p))) == player_key(str(bet.player)))
            line = float(bet.line)
            moved = hit & (out["line"] != line)
            out.loc[moved, ["model_probability", "chance", "american_odds", "book"]] = np.nan
            out.loc[hit, "line"] = line
    return out


def record_legs(
    processed_dir: Path, day: str, legs: Sequence[Mapping[str, Any]],
    *, ruled_out: Sequence[str] = (),
) -> bool:
    """Write `day`'s legs once; a day already recorded keeps its first card,
    unless that card holds a player now ruled out (`ruled_out`, names: a 1.5
    line player or one not playing), when the corrected parlay replaces it."""
    if not legs:
        return False
    folder = Path(processed_dir) / RECORD_DIRNAME
    path = folder / f"{day}.csv"
    if path.exists():
        out = {player_key(str(n)) for n in ruled_out} | {
            player_key(n) for n in ONE_POINT_UNPARLAYABLE}
        try:
            held = pd.read_csv(path, dtype=str, keep_default_na=False)
        except (OSError, ValueError, pd.errors.ParserError):
            return False
        held_keys = {player_key(str(n)) for n in held.get("player", [])}
        held_slump = {player_key(str(r.get("player"))) for r in held.to_dict("records")
                      if reason_group(r.get("why")) == "slump"}
        new_slump = {player_key(str(leg.get("player"))) for leg in legs
                     if reason_group(leg.get("why")) == "slump"}
        if new_slump == held_slump and not any(k in out for k in held_keys):
            return False
    folder.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame([{c: leg.get(c) for c in LEG_COLUMNS} for leg in legs], columns=LEG_COLUMNS)
    frame["date"] = day
    frame.to_csv(path, index=False)
    return True


def grade_legs(legs: pd.DataFrame, ledger: pd.DataFrame) -> pd.DataFrame:
    """Each leg with `outcome` (won, lost, push, void) from the forward
    ledger's points over 0.5 row for that player that day, or pending."""
    out = legs.copy()
    if out.empty:
        out["outcome"] = pd.Series(dtype=str)
        return out
    if "line" not in out.columns:
        out["line"] = LINE
    out["line"] = pd.to_numeric(out["line"], errors="coerce").fillna(LINE)
    f = _settled_point_overs(ledger, lines=sorted(set(out["line"]) | {LINE}))
    lookup: dict[tuple, Any] = {}
    for row in f.itertuples():
        outcome = str(getattr(row, "outcome", "") or "")
        if outcome and outcome != "nan":
            lookup[(str(row.snapshot_date), player_key(str(row.player)), float(row.line))] = row
    outcomes, models, prices = [], [], []
    for leg in out.itertuples():
        row = lookup.get((str(leg.date), player_key(str(leg.player)), float(leg.line)))
        outcomes.append(str(row.outcome) if row is not None else "pending")
        models.append(float(row.model_probability) if row is not None else np.nan)
        prices.append(float(row.american_odds) if row is not None else np.nan)
    out["outcome"] = outcomes
    # A leg recorded without a price (one bet at another line) takes the
    # ledger's best frozen price and the model's chance at its line.
    for column, filled in (("model_probability", models), ("american_odds", prices)):
        current = pd.to_numeric(out.get(column), errors="coerce")
        out[column] = current.fillna(pd.Series(filled, index=out.index))
    return out


def fit_reason_factors(
    graded: pd.DataFrame, calibration: LegCalibration | None = None
) -> dict[str, dict[str, float]]:
    """Per reason: legs, hits, the hits expected, and the factor (hits + K) /
    (expected + K), held to `REASON_BOUNDS`. With `calibration`, a leg's
    expected hit is its recalibrated chance, so the factor holds only what
    the calibration has not already learned."""
    out: dict[str, dict[str, float]] = {}
    if graded.empty:
        return out
    done = graded[graded["outcome"].isin(["won", "lost"])].copy()
    if done.empty:
        return out
    model = pd.to_numeric(done["model_probability"], errors="coerce")
    if calibration is not None:
        price = pd.to_numeric(done["american_odds"], errors="coerce")
        done["expected"] = [calibration.chance(m, o) for m, o in zip(model, price)]
    else:
        done["expected"] = pd.to_numeric(done.get("chance"), errors="coerce").fillna(model)
    done["group"] = [reason_group(w) for w in done["why"]]
    for group, part in done.groupby("group"):
        hits = float((part["outcome"] == "won").sum())
        expected = float(part["expected"].sum())
        factor = (hits + REASON_PRIOR_HITS) / (expected + REASON_PRIOR_HITS)
        out[str(group)] = {"legs": float(len(part)), "hits": hits, "expected": expected,
                           "factor": float(min(REASON_BOUNDS[1], max(REASON_BOUNDS[0], factor)))}
    return out


def short_legs(legs: pd.DataFrame, n: int = SHORT_LEGS) -> pd.DataFrame:
    """Each night's `n` legs with the highest learned chance (the model's
    chance where none was recorded), ties by name: the short parlay. A night
    with `n` legs or fewer has no short version."""
    if legs.empty:
        return legs
    legs = legs.reset_index(drop=True)
    counts = legs["date"].astype(str).map(legs["date"].astype(str).value_counts())
    legs = legs[(counts > n).to_numpy()]
    if legs.empty:
        return legs
    chance = pd.to_numeric(legs.get("chance"), errors="coerce").fillna(
        pd.to_numeric(legs.get("model_probability"), errors="coerce")).fillna(0.0)
    names = legs["player"].astype(str) if "player" in legs else pd.Series("", index=legs.index)
    ranked = legs.assign(_chance=chance, _name=names)
    ranked = ranked.sort_values(["date", "_chance", "_name"], ascending=[True, False, True])
    return ranked.groupby("date", sort=True).head(n).drop(columns=["_chance", "_name"])


def short_parlay(legs: Sequence[Mapping[str, Any]], n: int = SHORT_LEGS) -> list[dict[str, Any]]:
    """Tonight's short parlay: the `n` legs with the highest learned chance."""
    if len(legs) <= n:
        return []
    ranked = sorted(legs, key=lambda leg: (-float(leg.get("chance") or leg["model_probability"]),
                                           str(leg.get("player"))))
    return [dict(leg) for leg in ranked[:n]]


def parlay_record(graded: pd.DataFrame) -> dict[str, Any]:
    """Parlays won and lost (a void leg drops out; any pending leg leaves the
    day pending), and legs won and lost with the chance they were given."""
    record: dict[str, Any] = {"parlays_won": 0, "parlays_lost": 0, "parlays_pending": 0,
                              "legs_won": 0, "legs_lost": 0, "expected": 0.0}
    if graded.empty:
        return record
    for _day, part in graded.groupby("date"):
        outcomes = set(part["outcome"])
        if "lost" in outcomes:
            record["parlays_lost"] += 1
        elif "pending" in outcomes:
            record["parlays_pending"] += 1
        elif "won" in outcomes:
            record["parlays_won"] += 1
    done = graded[graded["outcome"].isin(["won", "lost"])]
    record["legs_won"] = int((done["outcome"] == "won").sum())
    record["legs_lost"] = int((done["outcome"] == "lost").sum())
    chance = pd.to_numeric(done.get("chance"), errors="coerce").fillna(
        pd.to_numeric(done["model_probability"], errors="coerce"))
    record["expected"] = float(chance.sum())
    nights = parlay_nights(graded)
    settled = [n for n in nights if n["result"] in ("won", "lost") and n["units"] is not None]
    record["units"] = round(sum(n["units"] for n in settled), 4)
    record["staked"] = round(sum(float(n["stake"]) for n in settled), 4)
    record["nights"] = nights
    short = [n for n in parlay_nights(short_legs(graded)) if n["result"] in ("won", "lost")
             and n["units"] is not None]
    record["short"] = {"legs": SHORT_LEGS,
                       "won": sum(n["result"] == "won" for n in short),
                       "lost": sum(n["result"] == "lost" for n in short),
                       "units": round(sum(n["units"] for n in short), 4),
                       "staked": round(sum(float(n["stake"]) for n in short), 4)}
    two = [n for n in parlay_nights(short_legs(graded, TWO_LEGS)) if n["result"] in ("won", "lost")
           and n["units"] is not None]
    record["two"] = {"legs": TWO_LEGS,
                     "won": sum(n["result"] == "won" for n in two),
                     "lost": sum(n["result"] == "lost" for n in two),
                     "units": round(sum(n["units"] for n in two), 4),
                     "staked": round(sum(float(n["stake"]) for n in two), 4)}
    return record


def parlay_nights(graded: pd.DataFrame) -> list[dict[str, Any]]:
    """One row per recorded night, oldest first: legs won, lost, void and
    pending, the combined price of the legs that stand (a void leg drops
    out, as books settle it), the tracked stake at that price (the 1u
    ladder) and the night's result in units. A night with a lost leg is
    lost whatever is still pending; one with nothing lost and a leg pending
    is pending; one whose every leg is void is void."""
    out: list[dict[str, Any]] = []
    if graded.empty:
        return out
    for day, part in graded.groupby("date", sort=True):
        outcomes = [str(o) for o in part["outcome"]]
        live = part[part["outcome"].isin(["won", "lost", "pending"])]
        prices = pd.to_numeric(live["american_odds"] if "american_odds" in live else pd.Series(np.nan, index=live.index),
                               errors="coerce")
        decimal = 1.0
        priced = bool(len(live)) and bool(prices.notna().all())
        if priced:
            for o in prices:
                decimal *= american_to_decimal(float(o))
        american = ((decimal - 1) * 100 if decimal >= 2 else -100 / (decimal - 1)) if priced and decimal > 1 else None
        stake = tracked_stake(price=american) if american is not None else None
        if stake is not None and american is not None and american < 0:
            # Cooper's rule: a minus price risks what wins the ladder stake.
            stake = round(stake * abs(american) / 100.0, 4)
        if "lost" in outcomes:
            result = "lost"
        elif "pending" in outcomes:
            result = "pending"
        elif "won" in outcomes:
            result = "won"
        else:
            result = "void"
        units = None
        if stake is not None and result == "lost":
            units = -stake
        elif stake is not None and result == "won":
            units = stake * (decimal - 1)
        elif result == "void":
            units = 0.0
        out.append({
            "date": str(day), "legs": int(len(part)),
            "legs_won": outcomes.count("won"), "legs_lost": outcomes.count("lost"),
            "legs_void": outcomes.count("void") + outcomes.count("push"),
            "legs_pending": outcomes.count("pending"),
            "american_odds": None if american is None else round(float(american), 1),
            "stake": stake, "result": result,
            "units": None if units is None else round(float(units), 4),
            "players": [{"player": str(getattr(r, "player", "") or ""), "why": str(getattr(r, "why", "") or ""),
                         "line": float(pd.to_numeric(getattr(r, "line", LINE), errors="coerce") if pd.notna(pd.to_numeric(getattr(r, "line", LINE), errors="coerce")) else LINE),
                         "american_odds": (None if pd.isna(pd.to_numeric(getattr(r, "american_odds", np.nan), errors="coerce"))
                                           else float(r.american_odds)),
                         "outcome": str(r.outcome)} for r in part.itertuples()],
        })
    return out


@dataclass
class ParlayLearning:
    calibration: LegCalibration = field(default_factory=LegCalibration)
    reasons: dict[str, dict[str, float]] = field(default_factory=dict)
    record: dict[str, Any] = field(default_factory=dict)

    def payload(self) -> dict[str, Any]:
        """Plain JSON, for the card's saved state."""
        c = self.calibration
        return {"calibration": {"a": c.a, "b": c.b, "c": c.c, "rows": c.rows},
                "reasons": self.reasons, "record": self.record}

    @classmethod
    def from_payload(cls, payload: Mapping[str, Any] | None) -> "ParlayLearning | None":
        if not payload:
            return None
        return cls(calibration=LegCalibration(**dict(payload.get("calibration") or {})),
                   reasons=dict(payload.get("reasons") or {}), record=dict(payload.get("record") or {}))

    def factor(self, why: object) -> float:
        return float(self.reasons.get(reason_group(why), {}).get("factor", 1.0))


def learn(ledger: pd.DataFrame, processed_dir: Path | None, *, seed: Path | None = SEED_PATH,
          before: str | None = None) -> ParlayLearning:
    """Everything the parlay learns, from results settled before `before`."""
    legs = load_legs(processed_dir, seed=seed)
    if before is not None and not legs.empty:
        legs = legs[legs["date"].astype(str) < str(before)]
    if before is not None and ledger is not None and not ledger.empty and "snapshot_date" in ledger:
        ledger = ledger[ledger["snapshot_date"].astype(str) < str(before)]
    graded = grade_legs(legs, ledger)
    calibration = fit_leg_calibration(ledger)
    return ParlayLearning(calibration=calibration, reasons=fit_reason_factors(graded, calibration),
                          record=parlay_record(graded))


@dataclass
class PointsParlay:
    legs: list[dict[str, Any]] = field(default_factory=list)
    #: Games tonight with no leg: no points price posted, or no opinion.
    missing_games: list[str] = field(default_factory=list)
    removed_by_guard: int = 0
    learning: "ParlayLearning | None" = None
    #: "Player (why)" for each player kept off the parlay: a 1.5 line player,
    #: or not available tonight.
    dropped: list[str] = field(default_factory=list)
    #: The names in `dropped`.
    ruled_out: list[str] = field(default_factory=list)


def _nickname(team: object) -> str:
    """A club's last word, folded ("islanders"): the provider's and Daily
    Faceoff's full names agree on it where the cities may not."""
    words = unicodedata.normalize("NFKD", str(team or "")).encode("ascii", "ignore").decode().split()
    return words[-1].lower() if words else ""


@dataclass
class Availability:
    """Who is out tonight, from Daily Faceoff's capture (`lineups`).

    `hurt` holds every alias of a player listed with an injury status or as a
    game-time decision, or on injured reserve; `posted` maps a club's
    nickname to every alias on its posted lines, for clubs with at least
    `lineups.MINIMUM_LISTED` skaters posted.
    """

    hurt: dict[str, str] = field(default_factory=dict)
    posted: dict[str, set[str]] = field(default_factory=dict)
    #: Every alias of a skater on his club's first or second forward line or
    #: first power-play unit tonight (`SLUMP_GROUPS`).
    top_six: set[str] = field(default_factory=set)

    def reason_out(self, player: str, home: str, away: str) -> str | None:
        aliases = set(player_name_aliases(player)) | {player_key(player)}
        for alias in aliases:
            if alias in self.hurt:
                return self.hurt[alias]
        clubs = [_nickname(home), _nickname(away)]
        posted = [self.posted[c] for c in clubs if c in self.posted]
        if any(aliases & names for names in posted):
            return None
        if posted and len(posted) == len(clubs):
            return "not in tonight's posted lines"
        return None


def _reported_out(out_path: Path | None, day: str) -> dict[str, str]:
    """Aliases of the players `out_path` names as out on `day`."""
    if out_path is None or not Path(out_path).is_file():
        return {}
    table = pd.read_csv(out_path, dtype=str).fillna("")
    hurt: dict[str, str] = {}
    for row in table.itertuples():
        if str(row.date).strip() != day or not str(row.player).strip():
            continue
        reason = str(getattr(row, "reason", "") or "").strip() or "reported not playing"
        for alias in set(player_name_aliases(row.player)) | {player_key(str(row.player))}:
            hurt.setdefault(alias, reason)
    return hurt


def reported_out_aliases(day: str, out_path: Path | None = OUT_PATH) -> dict[str, str]:
    """{alias: reason} for every player `out_path` reports out on `day`.

    The card reads it for the team lineup layer as well as the parlay
    (2026-12-07), so one list covers both.
    """
    return _reported_out(out_path, day)


def tonight_availability(processed_dir: Path | None, day: str, *,
                         out_path: Path | None = OUT_PATH) -> Availability | None:
    """`Availability` from tonight's line capture and `out_path`; None when
    there is neither."""
    reported = _reported_out(out_path, day)
    captures = pd.DataFrame()
    if processed_dir is not None:
        from nhl_betting_lab.lineups import load_captures

        captures = load_captures(Path(processed_dir), day)
    if captures.empty:
        return Availability(hurt=reported) if reported else None
    from nhl_betting_lab.lineups import MINIMUM_LISTED

    out = Availability(hurt=dict(reported))
    for row in captures.itertuples():
        status = str(getattr(row, "injury_status", "") or "").strip()
        gtd = str(getattr(row, "game_time_decision", "") or "").strip().lower()
        group = str(getattr(row, "group_identifier", "") or "").strip().lower()
        reason = None
        if status:
            reason = f"listed {status}"
        elif group == "ir":
            reason = "on injured reserve"
        elif gtd in {"true", "1", "yes"}:
            reason = "a game-time decision"
        if reason:
            for alias in set(player_name_aliases(row.player)) | {player_key(str(row.player))}:
                out.hurt.setdefault(alias, reason)
    if "group_identifier" in captures.columns:
        top = captures[captures["group_identifier"].astype(str).str.lower().isin(SLUMP_GROUPS)]
        for name in top["player"]:
            out.top_six |= set(player_name_aliases(name)) | {player_key(str(name))}
    if "team_name" in captures.columns:
        for team, rows in captures.groupby("team_name"):
            ev = rows[rows["group_identifier"].isin(EV_GROUPS)]
            if ev["player"].nunique() < MINIMUM_LISTED:
                continue
            names: set[str] = set()
            for name in ev["player"]:
                names |= set(player_name_aliases(name)) | {player_key(str(name))}
            out.posted[_nickname(team)] = names
    return out


def pointless_streaks(logs: pd.DataFrame, day: str, games: int = SLUMP_GAMES) -> dict[str, int]:
    """Every alias of a skater with no point in each of his last `games`
    regular-season games for his current club (the club of his latest game)
    before `day`, mapped to `games`. A player with fewer such games is not in it."""
    need = {"player", "role", "game_type", "date", "team", "points"}
    if logs is None or logs.empty or not need <= set(logs.columns):
        return {}
    frame = logs[(logs["role"] == "skater") & (logs["game_type"] == 2)
                 & (logs["date"].astype(str) < str(day))].copy()
    if frame.empty:
        return {}
    key = "player_id" if "player_id" in frame.columns else "player"
    frame = frame.sort_values([key, "date"])
    out: dict[str, int] = {}
    for _, rows in frame.groupby(key):
        club = rows["team"].iloc[-1]
        recent = rows[rows["team"] == club].tail(games)
        if len(recent) < games:
            continue
        points = pd.to_numeric(recent["points"], errors="coerce")
        if points.isna().any() or (points > 0).any():
            continue
        name = str(rows["player"].iloc[-1])
        for alias in set(player_name_aliases(name)) | {player_key(name)}:
            out[alias] = games
    return out


def _game_label(home: str, away: str) -> str:
    return f"{away} @ {home}"


def build_points_parlay(
    prices: pd.DataFrame,
    probabilities: Mapping[tuple, float],
    *,
    now: datetime | None = None,
    day: str | None = None,
    stat_sides: Sequence[Mapping[str, Any]] = (),
    featured: Mapping[str, str] | None = None,
    learning: ParlayLearning | None = None,
    availability: "Availability | None" = None,
    slumping: Mapping[str, int] | None = None,
) -> PointsParlay:
    """One leg per game on `day`; a slumping top-six player takes his game's.

    With `availability` and `slumping` (`pointless_streaks`), a skater on
    his club's first two lines or first power-play unit tonight with no
    point in his last `SLUMP_GAMES` games (Cooper, 2026-12-22) is preferred
    in his game, the highest learned chance among them first (Cooper,
    2026-12-22: "work your favorite of those legs from each game into the
    main parlay"). The 1.5-line and not-playing exclusions still apply, and
    a player with no points price posted cannot be a leg.

    A player on `ONE_POINT_UNPARLAYABLE`, or whose best points over 0.5 is
    `ONE_POINT_SHORTEST` or shorter, never takes a leg. With `availability`
    (tonight's Daily Faceoff capture), neither does a player listed injured,
    out or a game-time decision, nor one missing from his club's posted
    lines.

    `featured` maps `player_key(name)` to why he is on a list tonight ("Due
    List: goals, 8 games"); such a player with a 45%+ chance of a point is
    preferred in his game, the likeliest first. Otherwise the leg is the
    highest points-over-0.5 chance. With `learning`, every chance is the
    learned one (calibrated, then scaled by its reason's record).
    """
    featured = dict(featured or {})
    stars = {player_key(name) for name in ONE_POINT_UNPARLAYABLE}
    moment = now or datetime.now(timezone.utc)
    out = PointsParlay()
    if prices.empty or "market" not in prices.columns:
        return out
    frame = prices[prices["market"].astype(str).str.strip() == MARKET]
    games: dict[tuple, str] = {}
    for row in prices.itertuples():
        key = selection_key(row, market="", selection="", line=None)
        _m, _p, home, away, _s, _l, game_day = key
        if day is not None and str(game_day) != str(day):
            continue
        games.setdefault((home, away, game_day), str(getattr(row, "commence_time", "")))

    best: dict[tuple, Any] = {}
    for row in frame.itertuples():
        if str(getattr(row, "selection", "")).strip().lower() != SELECTION:
            continue
        line = _line(getattr(row, "line", None))
        if line != LINE or player_key(str(getattr(row, "player", ""))) in stars:
            continue
        try:
            price = float(getattr(row, "american_odds"))
            american_to_implied(price)
        except (OddsError, TypeError, ValueError):
            continue
        key = selection_key(row, market=MARKET, selection=SELECTION, line=line)
        if day is not None and str(key[6]) != str(day):
            continue
        current = best.get(key)
        if current is None or price > float(getattr(current, "american_odds")):
            best[key] = row

    for key in list(best):
        row = best[key]
        player = str(getattr(row, "player", "")).strip()
        if float(getattr(row, "american_odds")) <= ONE_POINT_SHORTEST:
            out.dropped.append(f"{player} (1+ point {_price_text(float(row.american_odds))}: a 1.5 line player)")
            out.ruled_out.append(player)
            del best[key]
        elif availability is not None:
            reason = availability.reason_out(player, key[2], key[3])
            if reason:
                out.dropped.append(f"{player} ({reason})")
                out.ruled_out.append(player)
                del best[key]

    winners = {
        (str(s.get("home_team")), str(s.get("away_team"))): s for s in stat_sides
    }
    chosen: dict[tuple, dict[str, Any]] = {}
    for key, row in best.items():
        chance = probabilities.get(key)
        if chance is None:
            continue
        _m, _p, home, away, _s, _l, game_day = key
        game = (home, away, game_day)
        price = float(getattr(row, "american_odds"))
        leg = {
            "date": game_day,
            "commence_time": str(getattr(row, "commence_time", "")),
            "home_team": home,
            "away_team": away,
            "player": str(getattr(row, "player", "")).strip(),
            "american_odds": price,
            "book": str(getattr(row, "book", "")),
            "model_probability": round(float(chance), 4),
            "line": key[5],
        }
        side = winners.get((home, away))
        if side is not None:
            leg["projected_winner"] = side.get("team")
            leg["projected_win"] = side.get("win_probability")
        why = featured.get(player_key(leg["player"]))
        if learning is not None:
            base = learning.calibration.chance(float(chance), price)
            featured_chance = min(0.999, base * learning.factor(why)) if why else None
            plain_chance = min(0.999, base * learning.factor(None))
        else:
            featured_chance = plain_chance = float(chance)
        if why and featured_chance is not None and featured_chance >= FEATURED_MIN_CHANCE:
            leg["why"] = why
            leg["chance"] = round(featured_chance, 4)
        else:
            leg["chance"] = round(plain_chance, 4)
        aliases = set(player_name_aliases(leg["player"])) | {player_key(leg["player"])}
        if (availability is not None and slumping and aliases & availability.top_six
                and any(a in slumping for a in aliases)):
            n = max(slumping[a] for a in aliases if a in slumping)
            leg["why"] = f"Slump: top-six or PP1, no point in {n}"
            if learning is not None:
                leg["chance"] = round(min(0.999, base * learning.factor(leg["why"])), 4)
            else:
                leg["chance"] = round(float(chance), 4)
        current = chosen.get(game)
        if current is None or _leg_rank(leg) > _leg_rank(current):
            chosen[game] = leg

    for game in games:
        if game not in chosen:
            out.missing_games.append(_game_label(game[0], game[1]))

    guarded = apply_puck_drop_guard(list(chosen.values()), now=moment)
    out.learning = learning
    out.removed_by_guard = len(guarded.quarantined)
    out.legs = sorted(
        (dict(leg) for leg in guarded.playable),
        key=lambda r: (r["commence_time"], r["away_team"]),
    )
    return out


def _leg_rank(leg: Mapping[str, Any]) -> tuple:
    """A slump leg first (its highest chance), then a Due or Hot List leg,
    then a leg at `ONE_POINT_LONGEST` or shorter, then the highest chance."""
    price = float(leg["american_odds"])
    if reason_group(leg.get("why")) == "slump":
        return (2, True, leg["chance"], price)
    return (1 if leg.get("why") else 0, price <= ONE_POINT_LONGEST, leg["chance"], price)


def _expected_return(leg: Mapping[str, Any]) -> float:
    return float(leg["chance"]) * american_to_decimal(float(leg["american_odds"]))


_CATEGORY = {"points": "point", "goals": "goal", "assists": "assist", "two_goals": "2+ goals",
             "hat_trick": "hat trick", "two_points": "2+ points"}


def parlay_featured(
    due_rows: Sequence[Mapping[str, Any]] = (), hot_rows: Sequence[Mapping[str, Any]] = ()
) -> dict[str, str]:
    """`player_key` -> why he is on tonight's Due or Hot List (first reason wins)."""
    out: dict[str, str] = {}
    for row in hot_rows:
        name = str(row.get("player") or "").strip()
        if not name:
            continue
        what = _CATEGORY.get(str(row.get("market")), str(row.get("market")))
        if row.get("rule") == "last5" and row.get("last5") is not None:
            text = f"Hot: {row['last5']} {what}s in last 5"
        else:
            text = f"Hot: {what} in {row.get('streak')} straight"
        out.setdefault(player_key(name), text)
    for row in due_rows:
        name = str(row.get("player") or "").strip()
        if not name or row.get("market") == "shutout":
            continue
        what = _CATEGORY.get(str(row.get("market")), str(row.get("market")))
        out.setdefault(player_key(name), f"Due: no {what} in {row.get('drought')}")
    return out


def combined(legs: Sequence[Mapping[str, Any]]) -> tuple[float, float, float] | None:
    """(American price, model chance, tracked stake) of the whole parlay."""
    if not legs:
        return None
    decimal = 1.0
    chance = 1.0
    for leg in legs:
        decimal *= american_to_decimal(float(leg["american_odds"]))
        chance *= float(leg.get("chance") or leg["model_probability"])
    american = (decimal - 1) * 100 if decimal >= 2 else -100 / (decimal - 1)
    return american, chance, tracked_stake(price=american)


def _line_text(leg: Mapping[str, Any]) -> str:
    line = leg.get("line")
    return "" if line is None or float(line) == LINE else f" ({int(float(line) + 0.5)}+ points)"


def _price_text(price: float) -> str:
    return f"{int(round(price)):+,d}"


def render_section(
    parlay: PointsParlay | None, start_text: Callable[[Mapping[str, Any]], str]
) -> list[str]:
    if parlay is None:
        return []
    lines = [
        f"## {SECTION_TITLE}",
        "",
        "One player from every game, points over 0.5 (a goal or an assist): in "
        "each game a player on tonight's Due List or Hot List the model gives "
        "45% or more, else the player it gives the best chance of a point, from "
        "the same ratings, opponent, lines and form the card prices on. Price is "
        "his best staged price; books differ by leg. Chance is the learned "
        "chance: the model recalibrated on every settled points-over-0.5 "
        "opinion, times how that leg's reason (Due, Hot, likeliest) has hit "
        "in past parlays. No player whose points line is usually 1.5 takes a leg ("
        + ", ".join(ONE_POINT_UNPARLAYABLE)
        + f", or anyone whose 1+ point is {_price_text(ONE_POINT_SHORTEST)} or shorter), "
        f"and a game takes a leg priced {_price_text(ONE_POINT_LONGEST)} or shorter when it has one, "
        "nor anyone Daily Faceoff lists as injured, out or a game-time decision, "
        "or missing from his club's posted lines. In a game with a skater on his club's first "
        f"two lines or first power-play unit tonight and no point in his last {SLUMP_GAMES} "
        "games for his club, the likeliest of them takes the game's leg (Why reads Slump).",
        "",
    ]
    if not parlay.legs:
        lines += ["No game tonight has a points price the model has an opinion on.", ""]
    else:
        # The 2-leg play leads (Cooper, 2026-12-13): in every walk-forward
        # version it lost the least; the full parlay follows, then 3 legs.
        two = short_parlay(parlay.legs, TWO_LEGS)
        if two:
            t_price, t_chance, t_stake = combined(two)  # type: ignore[misc]
            lines += [
                f"**Suggested play, {len(two)} legs** (the two highest chances below; "
                "fewer legs pay the book's margin fewer times): "
                + ", ".join(f"{leg['player']}{_line_text(leg)} {_price_text(float(leg['american_odds']))}"
                            for leg in two)
                + f". Combined {_price_text(t_price)}; chance {t_chance * 100:.1f}%. "
                f"Tracked at {t_stake:g}u.",
                "",
                "**Full parlay, one leg a game:**",
                "",
            ]
        lines += [
            "| Game | Puck drop | Model's winner | Player | Why | Model | Chance | Price | Book |",
            "|:--|:--|:--|:--|:--|--:|--:|--:|:--|",
        ]
        for leg in parlay.legs:
            winner = leg.get("projected_winner")
            win = leg.get("projected_win")
            winner_text = f"{winner} {float(win) * 100:.0f}%" if winner and win is not None else "-"
            lines.append(
                f"| {_game_label(leg['home_team'], leg['away_team'])} | {start_text(leg)} "
                f"| {winner_text} | **{leg['player']}**{_line_text(leg)} | {leg.get('why') or 'likeliest scorer'} "
                f"| {float(leg['model_probability']) * 100:.1f}% "
                f"| {float(leg.get('chance') or leg['model_probability']) * 100:.1f}% "
                f"| {_price_text(float(leg['american_odds']))} | {leg['book'] or '-'} |"
            )
        total = combined(parlay.legs)
        assert total is not None
        price, chance, stake = total
        lines += [
            "",
            f"**{len(parlay.legs)} legs. Combined {_price_text(price)}; chance "
            f"{chance * 100:.2f}% (about 1 in {max(1, round(1 / chance)):,}). "
            f"Tracked at {stake:g}u.** The chance multiplies the legs as if "
            "independent; books often cap a parlay's payout below the full price."
            + (" Legs from the same game are not independent, and many books refuse or "
               "reprice same-game legs outside a same-game parlay."
               if len({(l['home_team'], l['away_team']) for l in parlay.legs}) < len(parlay.legs) else ""),
            "",
        ]
        short = short_parlay(parlay.legs)
        if short:
            s_price, s_chance, s_stake = combined(short)  # type: ignore[misc]
            lines += [
                f"**Short version, {len(short)} legs** (the highest chances above, tracked "
                "beside the full parlay): "
                + ", ".join(f"{leg['player']}{_line_text(leg)} {_price_text(float(leg['american_odds']))}"
                            for leg in short)
                + f". Combined {_price_text(s_price)}; chance {s_chance * 100:.1f}%. "
                f"Tracked at {s_stake:g}u.",
                "",
            ]
    if parlay.missing_games:
        lines.append(
            "No leg (no points price posted, or no opinion): "
            + ", ".join(parlay.missing_games) + "."
        )
    if parlay.dropped:
        lines.append("Kept off the parlay: " + "; ".join(parlay.dropped) + ".")
    if parlay.removed_by_guard:
        lines.append(
            f"{parlay.removed_by_guard} game(s) left out: started, or start not confirmed."
        )
    lines += render_learning(parlay.learning)
    lines += [
        "",
        "A list, not a bet on the card: no units on the card, nothing frozen into "
        "the forward ledger. No measurement shows a long parlay of short prices "
        "makes money.",
        "",
    ]
    return lines


def render_learning(learning: ParlayLearning | None) -> list[str]:
    if learning is None:
        return []
    cal, rec = learning.calibration, learning.record
    out = [""]
    if cal.rows >= CALIBRATION_MIN_ROWS:
        out.append(
            f"**Learning.** Chances recalibrated on {cal.rows:,} settled points-over-0.5 "
            f"opinions (model weight {cal.b:.2f}, price weight {cal.c:.2f}): where the "
            "two disagree, the learned chance leans the way results have gone."
        )
    else:
        out.append(f"**Learning.** Only {cal.rows} settled points-over-0.5 opinions; the model's "
                   "own chance stands until there are "
                   f"{CALIBRATION_MIN_ROWS}.")
    legs = rec.get("legs_won", 0) + rec.get("legs_lost", 0)
    if rec and (legs or rec.get("parlays_pending")):
        parlays = f"{rec['parlays_won']}-{rec['parlays_lost']}"
        legs_text = (f"legs {rec['legs_won']}-{rec['legs_lost']} "
                     f"({rec['legs_won'] / legs * 100:.0f}% against {rec['expected'] / legs * 100:.0f}% "
                     "expected)") if legs else "no leg settled yet"
        units = rec.get("units")
        money = (f", {float(units):+.2f}u on {float(rec.get('staked') or 0):.2f}u risked at the "
                 "1u ladder") if units is not None else ""
        two = rec.get("two") or {}
        if two.get("won", 0) + two.get("lost", 0):
            out.append(f"Suggested play ({two['legs']} legs, graded back to the first night): "
                       f"{two['won']}-{two['lost']}, "
                       f"{float(two['units']):+.2f}u on {float(two['staked']):.2f}u risked.")
        out.append(f"Full parlay so far: {parlays}{money}, {legs_text}.")
        short = rec.get("short") or {}
        if short.get("won", 0) + short.get("lost", 0):
            out.append(f"Short version ({short['legs']} legs, the highest chances each night, "
                       f"graded back to the first night): {short['won']}-{short['lost']}, "
                       f"{float(short['units']):+.2f}u on {float(short['staked']):.2f}u risked.")
    nights = [n for n in rec.get("nights") or [] if n.get("result") != "pending"]
    if nights:
        out += ["", "| Night | Legs | Legs hit | Price | Tracked at | Result |",
                "|:--|--:|--:|--:|--:|--:|"]
        for n in reversed(nights[-NIGHTS_SHOWN:]):
            price = _price_text(float(n["american_odds"])) if n.get("american_odds") is not None else "-"
            stake = f"{float(n['stake']):g}u" if n.get("stake") is not None else "-"
            result = (f"{n['result']} {float(n['units']):+.2f}u" if n.get("units") is not None
                      else n["result"])
            settled = n["legs_won"] + n["legs_lost"]
            out.append(f"| {n['date']} | {n['legs']} | {n['legs_won']} of {settled} | {price} "
                       f"| {stake} | {result} |")
        out.append("")
    for group in ("due", "hot", "slump", "likeliest"):
        r = learning.reasons.get(group)
        if not r:
            continue
        out.append(
            f"- {REASON_LABEL[group]}: {int(r['hits'])} of {int(r['legs'])} hit against "
            f"{r['expected']:.1f} the recalibrated chances expected; scaled x{r['factor']:.2f}."
        )
    return out
