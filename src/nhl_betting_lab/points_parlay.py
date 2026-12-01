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
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from nhl_betting_lab.drought_forward import tracked_stake
from nhl_betting_lab.models.player_props import player_key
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
#: Where the legs are recorded, one file a day (first card of the day stands).
RECORD_DIRNAME = "points_parlay"
SEED_PATH = Path(__file__).resolve().parents[2] / "data" / "points_parlay" / "seed.csv"
LEG_COLUMNS = ["date", "commence_time", "home_team", "away_team", "player", "why",
               "model_probability", "chance", "american_odds", "book", "line"]
#: The two-point rung a star's leg takes when his one-point line cannot be
#: parlayed.
TWO_POINT_LINE = 1.5
#: Players whose points over 0.5 books usually will not take in a parlay, so
#: only the over 1.5 can be had (Cooper, 2026-12-01: "i was only able to get
#: 1.5 point lines for robo, mcdavid, and eichel ... thats how it usually
#: is"). Each game's leg for one of them is his over 1.5, or the best other
#: player's over 0.5, whichever pays more per unit on its learned chance.
ONE_POINT_UNPARLAYABLE = ("Connor McDavid", "Jason Robertson", "Jack Eichel")
#: The legs as Cooper actually bet them, where they differ from the card's
#: (date, player, line); price and model chance are read off the ledger.
AS_BET_PATH = SEED_PATH.with_name("as_bet.csv")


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
    return "likeliest"


REASON_LABEL = {"due": "Due List", "hot": "Hot List", "likeliest": "Likeliest scorer"}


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


def record_legs(processed_dir: Path, day: str, legs: Sequence[Mapping[str, Any]]) -> bool:
    """Write `day`'s legs once; a day already recorded keeps its first card."""
    if not legs:
        return False
    folder = Path(processed_dir) / RECORD_DIRNAME
    path = folder / f"{day}.csv"
    if path.exists():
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
    return record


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
) -> PointsParlay:
    """One leg per game on `day`.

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
        unparlayable = player_key(str(getattr(row, "player", ""))) in stars
        if line != (TWO_POINT_LINE if unparlayable else LINE):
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

    winners = {
        (str(s.get("home_team")), str(s.get("away_team"))): s for s in stat_sides
    }
    chosen: dict[tuple, dict[str, Any]] = {}
    two_point: dict[tuple, list[dict[str, Any]]] = {}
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
        if key[5] != LINE:
            leg["why"] = f"{why}; 2+ points (no 1+ in a parlay)" if why else "2+ points (no 1+ in a parlay)"
            leg["chance"] = round(featured_chance if why else plain_chance, 4)
            two_point.setdefault(game, []).append(leg)
            continue
        if why and featured_chance is not None and featured_chance >= FEATURED_MIN_CHANCE:
            leg["why"] = why
            leg["chance"] = round(featured_chance, 4)
        else:
            leg["chance"] = round(plain_chance, 4)
        current = chosen.get(game)
        rank = (bool(leg.get("why")), leg["chance"], price)
        if current is None or rank > (
            bool(current.get("why")), current["chance"], current["american_odds"]
        ):
            chosen[game] = leg

    # A star whose one-point line cannot be parlayed takes his game at 2+
    # points only when that pays more per unit, on its learned chance, than
    # the leg the game would otherwise have.
    for game, legs in two_point.items():
        star = max(legs, key=_expected_return)
        current = chosen.get(game)
        if current is None or _expected_return(star) > _expected_return(current):
            chosen[game] = star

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
        "in past parlays. Books usually will not parlay a 1+ point leg for "
        + ", ".join(ONE_POINT_UNPARLAYABLE)
        + ", so each of them is priced at 2+ points (over 1.5), and takes his "
        "game only when that pays more per unit on its learned chance than "
        "the game's other leg.",
        "",
    ]
    if not parlay.legs:
        lines += ["No game tonight has a points price the model has an opinion on.", ""]
    else:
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
            "independent; books often cap a parlay's payout below the full price.",
            "",
        ]
    if parlay.missing_games:
        lines.append(
            "No leg (no points price posted, or no opinion): "
            + ", ".join(parlay.missing_games) + "."
        )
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
        out.append(f"Record so far: parlays {parlays}, {legs_text}.")
    for group in ("due", "hot", "likeliest"):
        r = learning.reasons.get(group)
        if not r:
            continue
        out.append(
            f"- {REASON_LABEL[group]}: {int(r['hits'])} of {int(r['legs'])} hit against "
            f"{r['expected']:.1f} the recalibrated chances expected; scaled x{r['factor']:.2f}."
        )
    return out
