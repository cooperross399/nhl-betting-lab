#!/usr/bin/env python3
"""Should the Due List take breakout players? Replayed on this season's nights.

Cooper, 2026-12-09: "is it possible for the due list to include guys who are
having breakout seasons and becoming these high point producers?" The Due List
qualifies a player on LAST season's total, so a player scoring well above his
past for the first time is never on it. This asks whether he should be, and
whether the jump is real (backed by usage) or luck.

The rule was fixed here BEFORE any result was read, and is the only one that
can be switched on (`PRIMARY`):

- a skater with 10+ games this season and 40+ over the two seasons before;
- this season's rate in the category, times 82, at or above the Due List's
  base qualifier (points 60, goals 25, assists 60), while last season's total
  was under it (he is new to the list, not already on it);
- this season's rate at least 1.3 times his rate over the two seasons before;
- backed by usage: this season's ice time a game at least 60 seconds above
  his baseline AND shots on goal a game at least 1.1 times it;
- due as the list is: his drought in the category at or past the tier bar his
  pace would put him in (`drought_rule.tier_bar` on pace x 82);
- listed as the list lists: no price shorter than -130, and the 1+ point and
  1+ assist price windows.

Power-play unit and linemates have no saved history before tonight (the Daily
Faceoff captures are not kept), so they cannot be replayed; ice time and shots
are what the box scores carry for every past game.

**Decision rule, fixed before the run:** switched on only if the rule's
listed wagers on this season's forward ledger (the frozen morning best price
of every over 0.5 the card priced) number 20+ in each half of the season so
far (split at the median night) and make money at 1u flat in BOTH halves.
Anything else leaves the list as it is.

Everything else printed is information, never a reason to switch: the same
players on any night (no drought), the breakouts without the usage backing
("luck"), a small grid of the ratio and usage bars, and, from the box scores
of every cached season, how much of a breakout's jump each kind kept over the
rest of that season. Aggregates only: no price, line or book.

    PYTHONPATH=src python scripts/run_due_breakout_research.py --ledger-dir <card-feed>/forward_evidence
"""
from __future__ import annotations

import argparse
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from nhl_betting_lab.drought_rule import (  # noqa: E402
    LIST_MAX_JUICE,
    PRICE_WINDOWS,
    THRESHOLDS,
    drought_before,
    tier_bar,
)
from nhl_betting_lab.models.player_props import player_name_aliases  # noqa: E402
from run_due_hot_research import decimal, live_rows, summary  # noqa: E402

MARKETS = ("points", "goals", "assists")
MIN_GP_CUR = 10
MIN_GP_BASE = 40
PRIMARY = {"ratio": 1.3, "toi_up": 60.0, "sog_up": 1.1}
GRID = [{"ratio": r, "toi_up": t, "sog_up": g} for r in (1.2, 1.3, 1.5) for t in (0.0, 60.0, 120.0)
        for g in (1.0, 1.1, 1.2)]
MIN_HALF = 20


def features(logs: pd.DataFrame) -> pd.DataFrame:
    """Every regular-season skater game with what was known entering it."""
    s = logs[(logs.role == "skater") & (logs.game_type == 2)].copy()
    s["date"] = s["date"].astype(str).str.slice(0, 10)
    s = s.sort_values(["player_id", "date", "game_id"]).drop_duplicates(["player_id", "game_id"])
    s["season_start"] = pd.to_numeric(s.season, errors="coerce") // 10000
    for c in (*MARKETS, "toi_seconds", "shots_on_goal"):
        s[c] = pd.to_numeric(s[c], errors="coerce").fillna(0)
    for m in MARKETS:
        s["drought_" + m] = s.groupby("player_id")[m].transform(
            lambda v: pd.Series(drought_before(v.values), index=v.index))
    g = s.groupby(["player_id", "season_start"])
    s["gp_cur"] = g.cumcount()
    for c in (*MARKETS, "toi_seconds", "shots_on_goal"):
        s["cur_" + c] = g[c].cumsum() - s[c]
    per = s.groupby(["player_id", "season_start"])[[*MARKETS, "toi_seconds", "shots_on_goal"]].sum()
    per["gp"] = s.groupby(["player_id", "season_start"]).size()
    per = per.reset_index()
    one = per.copy()
    one["season_start"] += 1
    two = per.copy()
    two["season_start"] += 2
    base = pd.concat([one, two]).groupby(["player_id", "season_start"]).sum().reset_index()
    base = base.rename(columns={c: "base_" + c for c in (*MARKETS, "toi_seconds", "shots_on_goal", "gp")})
    last = one.rename(columns={m: "last_" + m for m in MARKETS})[["player_id", "season_start",
                                                                   *("last_" + m for m in MARKETS)]]
    s = s.merge(base, on=["player_id", "season_start"], how="left").merge(
        last, on=["player_id", "season_start"], how="left")
    for m in MARKETS:
        s["last_" + m] = s["last_" + m].fillna(0)
    return s


def flags(x: pd.DataFrame, market: str, ratio: float, toi_up: float, sog_up: float) -> pd.DataFrame:
    """Whether each row is a breakout in `market` and whether usage backs it."""
    gp = x.gp_cur.where(x.gp_cur > 0)
    bgp = x.base_gp.where(x.base_gp > 0)
    rate = x["cur_" + market] / gp
    brate = x["base_" + market] / bgp
    toi, btoi = x.cur_toi_seconds / gp, x.base_toi_seconds / bgp
    sog, bsog = x.cur_shots_on_goal / gp, x.base_shots_on_goal / bgp
    pace = rate * 82
    out = pd.DataFrame(index=x.index)
    out["pace"] = pace
    out["jump"] = ((x.gp_cur >= MIN_GP_CUR) & (x.base_gp >= MIN_GP_BASE) & (pace >= THRESHOLDS[market])
                   & (x["last_" + market] < THRESHOLDS[market]) & (rate >= ratio * brate))
    out["backed"] = (toi >= btoi + toi_up) & (sog >= sog_up * bsog)
    bars = pd.to_numeric(pd.Series([tier_bar(market, p) if p == p else None for p in pace], index=x.index),
                         errors="coerce")
    out["due"] = x["drought_" + market] >= bars
    out["rate"], out["brate"] = rate, brate
    return out


def listable(market: str, odds: pd.Series) -> pd.Series:
    ok = odds >= LIST_MAX_JUICE
    if market in PRICE_WINDOWS:
        lo, hi = PRICE_WINDOWS[market]
        ok &= odds >= lo
        if hi is not None:
            ok &= odds <= hi
    return ok


def attach_ledger(rows: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    """Ledger wagers joined to the player-game they settled on, by name alias and date."""
    keys: dict[tuple[str, str], set] = {}
    for r in s[["player_id", "player", "date"]].drop_duplicates().itertuples():
        for alias in player_name_aliases(r.player):
            keys.setdefault((alias, r.date), set()).add(r.player_id)
    idx = {(r.player_id, r.date): i for i, r in zip(s.index, s[["player_id", "date"]].itertuples())}
    out = []
    for r in rows.itertuples():
        ids = set().union(*(keys.get((a, r.gdate), set()) for a in player_name_aliases(r.player)))
        if len(ids) != 1:
            continue
        i = idx.get((next(iter(ids)), r.gdate))
        if i is None:
            continue
        out.append({"row": i, "date": r.gdate, "market": r.market, "odds": float(r.odds),
                    "won": bool(r.won), "push": bool(r.push)})
    w = pd.DataFrame(out)
    if w.empty:
        return w
    w["dec"] = decimal(w.odds)
    w["profit"] = np.where(w.push, 0.0, np.where(w.won, w.dec - 1, -1.0))
    return w


def population(w: pd.DataFrame, s: pd.DataFrame, cfg: dict, *, due: bool, backed: bool | None,
               listed: bool = True) -> pd.DataFrame:
    parts = []
    for m in MARKETS:
        wm = w[w.market == m]
        if wm.empty:
            continue
        f = flags(s.loc[wm.row], m, **cfg)
        f.index = wm.index
        keep = f.jump
        if backed is not None:
            keep &= f.backed if backed else ~f.backed
        if due:
            keep &= f.due
        if listed:
            keep &= listable(m, wm.odds)
        parts.append(wm[keep.fillna(False).astype(bool)])
    return pd.concat(parts) if parts else w.iloc[0:0]


def pct(v) -> str:
    return "-" if v is None or v != v else f"{v * 100:+.1f}%"


CUT = {"date": ""}


def line(label: str, x: pd.DataFrame, seed: int) -> str:
    r = summary(x, seed) if len(x) else None
    if r is None:
        return f"| {label} | 0 | | | | | | | |"
    a, b = x[x.date < CUT["date"]], x[x.date >= CUT["date"]]
    return (f"| {label} | {r['n']} | {r['hit'] * 100:.1f}% | {r['implied'] * 100:.1f}% | {r['units']:+.1f}u "
            f"| {pct(r['roi'])} | {pct(r['lo'])} to {pct(r['hi'])} "
            f"| {len(a)}, {a.profit.sum():+.1f}u | {len(b)}, {b.profit.sum():+.1f}u |")


HEAD = ["| Population | Wagers | Hit | Implied | Units (1u) | Return | 95% interval | 1st half | 2nd half |",
        "|:--|--:|--:|--:|--:|--:|:--|--:|--:|"]


def live(w: pd.DataFrame, s: pd.DataFrame) -> tuple[list[str], dict]:
    L = ["", "## 1. This season's nights (forward ledger, morning best price, over 0.5)", ""]
    a = population(w, s, PRIMARY, due=True, backed=True)
    nights = sorted(w.date.unique())
    cut = sorted(a.date)[len(a) // 2] if len(a) else (nights[len(nights) // 2] if nights else "")
    CUT["date"] = cut
    first, second = a[a.date < cut], a[a.date >= cut]
    L += [f"Ledger wagers joined to a box score: {len(w)} over {len(nights)} nights "
          f"({nights[0] if nights else '-'} to {nights[-1] if nights else '-'}). Halves split at {cut or '-'}.", ""]
    L += HEAD
    L.append(line("**The rule: breakout, backed by usage, due, listable**", a, 1))
    L.append(line("  first half", first, 2))
    L.append(line("  second half", second, 3))
    for m in MARKETS:
        L.append(line(f"  {m}", a[a.market == m], 4))
    L.append(line("Same, any drought (not due)", population(w, s, PRIMARY, due=False, backed=True), 5))
    L.append(line("Breakout NOT backed by usage, due, listable (luck)", population(w, s, PRIMARY, due=True,
                                                                                 backed=False), 6))
    either = population(w, s, PRIMARY, due=True, backed=None)
    L.append(line("Breakout, either kind, due, listable", either, 7))
    for m in MARKETS:
        L.append(line(f"  {m}", either[either.market == m], 9))
    L.append(line("The rule, any price (no list filters)", population(w, s, PRIMARY, due=True, backed=True,
                                                                     listed=False), 8))
    units1 = float(first.profit.sum()) if len(first) else 0.0
    units2 = float(second.profit.sum()) if len(second) else 0.0
    holds = len(first) >= MIN_HALF and len(second) >= MIN_HALF and units1 > 0 and units2 > 0
    verdict = {"wagers": int(len(a)), "first": int(len(first)), "second": int(len(second)),
               "units_first": units1, "units_second": units2, "holds": bool(holds)}
    L += ["", f"**Decision (fixed before the run): {'SWITCH ON' if holds else 'leave the list as it is'}.** "
          f"First half {len(first)} wagers, {units1:+.1f}u; second half {len(second)} wagers, {units2:+.1f}u; "
          f"the rule needs {MIN_HALF}+ in each and money in both."]
    L += ["", "### The grid (information only: picking from it after seeing it would be fishing)", "",
          "| Ratio | Ice time up | Shots up | Wagers | Units | 1st half | 2nd half |", "|--:|--:|--:|--:|--:|--:|--:|"]
    for cfg in GRID:
        g = population(w, s, cfg, due=True, backed=True)
        u1 = g[g.date < cut].profit.sum() if len(g) else 0.0
        u2 = g[g.date >= cut].profit.sum() if len(g) else 0.0
        L.append(f"| {cfg['ratio']} | {cfg['toi_up']:.0f}s | x{cfg['sog_up']} | {len(g)} | "
                 f"{g.profit.sum() if len(g) else 0:+.1f}u | {u1:+.1f}u | {u2:+.1f}u |")
    return L, verdict


# ---- 3. The search (Cooper, 2026-12-09: "no keep it alive man what. find a way
# to make it profitable"). Every combination below on this season's ledger,
# ranked by its WORSE half, each half needing SEARCH_MIN_HALF wagers. Picked
# after seeing it, so its figures flatter it.
SEARCH_RATIOS = (1.15, 1.3, 1.5)
SEARCH_PACE = (0.8, 1.0)
SEARCH_USAGE = {"none": (None, None), "ice +60s": (60.0, None), "ice +120s": (120.0, None),
                "shots x1.1": (None, 1.1), "ice +60s and shots x1.1": (60.0, 1.1)}
SEARCH_DROUGHT = ("pace bar", 0, 1, 2, 3, 4, 6)
SEARCH_MIN_ODDS = (-130, -110, 100, 120)
SEARCH_MAX_ODDS = (None, 200, 300)
SEARCH_MIN_HALF = 15


def row_features(w: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    x = s.loc[w.row]
    gp = x.gp_cur.where(x.gp_cur > 0).to_numpy(dtype=float)
    bgp = x.base_gp.where(x.base_gp > 0).to_numpy(dtype=float)
    f = w.copy()
    f["gp"], f["bgp"] = x.gp_cur.to_numpy(), x.base_gp.fillna(0).to_numpy()
    f["toi_up"] = x.cur_toi_seconds.to_numpy() / gp - x.base_toi_seconds.to_numpy() / bgp
    f["sog_x"] = (x.cur_shots_on_goal.to_numpy() / gp) / (x.base_shots_on_goal.to_numpy() / bgp)
    for col in ("rate", "brate", "last", "drought", "pace_bar"):
        f[col] = np.nan
    for m in MARKETS:
        k = (f.market == m).to_numpy()
        xm = x[k]
        rate = xm["cur_" + m].to_numpy() / gp[k]
        f.loc[k, "rate"] = rate
        f.loc[k, "brate"] = xm["base_" + m].to_numpy() / bgp[k]
        f.loc[k, "last"] = xm["last_" + m].to_numpy()
        f.loc[k, "drought"] = xm["drought_" + m].to_numpy()
        f.loc[k, "pace_bar"] = [tier_bar(m, max(p, THRESHOLDS[m])) if p == p else np.nan for p in rate * 82]
    f["floor"] = f.market.map(THRESHOLDS)
    return f


def search(w: pd.DataFrame, s: pd.DataFrame, cut: str) -> tuple[list[str], list[dict]]:
    f = row_features(w, s)
    first = (f.date < cut).to_numpy()
    profit = f.profit.to_numpy()
    cells = []
    base = ((f.gp >= MIN_GP_CUR) & (f.bgp >= MIN_GP_BASE) & (f["last"] < f.floor)).to_numpy()
    for m in MARKETS:
        km = base & (f.market == m).to_numpy()
        for pace in SEARCH_PACE:
            kp = km & (f.rate * 82 >= pace * f.floor).to_numpy()
            for ratio in SEARCH_RATIOS:
                kr = kp & (f.rate >= ratio * f.brate).to_numpy()
                for uname, (tu, sx) in SEARCH_USAGE.items():
                    ku = kr.copy()
                    if tu is not None:
                        ku &= (f.toi_up >= tu).to_numpy()
                    if sx is not None:
                        ku &= (f.sog_x >= sx).to_numpy()
                    for d in SEARCH_DROUGHT:
                        kd = ku & ((f.drought >= f.pace_bar) if d == "pace bar" else (f.drought >= d)).to_numpy()
                        for lo in SEARCH_MIN_ODDS:
                            kl = kd & (f.odds >= lo).to_numpy()
                            for hi in SEARCH_MAX_ODDS:
                                k = kl & ((f.odds <= hi).to_numpy() if hi is not None else True)
                                n1, n2 = int((k & first).sum()), int((k & ~first).sum())
                                if n1 < SEARCH_MIN_HALF or n2 < SEARCH_MIN_HALF:
                                    continue
                                u1, u2 = float(profit[k & first].sum()), float(profit[k & ~first].sum())
                                cells.append({"market": m, "pace": pace, "ratio": ratio, "usage": uname,
                                              "drought": d, "min_odds": lo, "max_odds": hi, "n1": n1, "n2": n2,
                                              "u1": u1, "u2": u2, "roi1": u1 / n1, "roi2": u2 / n2,
                                              "worse": min(u1 / n1, u2 / n2)})
    L = ["", f"## 3. The search, ranked by the worse half (each half {SEARCH_MIN_HALF}+ wagers, split at {cut})",
         "", "Chosen after seeing the data, so the top rows flatter themselves.", ""]
    best = []
    for m in MARKETS:
        cm = sorted((c for c in cells if c["market"] == m), key=lambda c: -c["worse"])
        L += [f"### {m} ({len(cm)} settings with enough wagers)", "",
              "| Pace | Ratio | Usage | Drought | Price | 1st half | 2nd half (since cut) |",
              "|--:|--:|:--|:--|:--|--:|--:|"]
        for c in cm[:8]:
            top = "any" if c["max_odds"] is None else f"+{c['max_odds']}"
            price = f"{c['min_odds']:+d} to {top}"
            L.append(f"| {c['pace']} | {c['ratio']} | {c['usage']} | {c['drought']} | {price} "
                     f"| {c['n1']}, {c['u1']:+.1f}u ({c['roi1'] * 100:+.1f}%) "
                     f"| {c['n2']}, {c['u2']:+.1f}u ({c['roi2'] * 100:+.1f}%) |")
        L.append("")
        if cm:
            best.append(cm[0])
    return L, best


def persistence(s: pd.DataFrame) -> list[str]:
    """How much of a breakout's jump he kept over the rest of that season, backed against luck."""
    L = ["", "## 2. Does the jump last? Every completed cached season, box scores only", "",
         "The first game each player-season-category is flagged (10 to 40 games in), then his rate over the "
         "rest of that season against this season's rate so far and his baseline. \"Kept\" is the share of "
         "the jump over baseline he kept: 100% means the breakout was real at full size, 0% means he went "
         "back to his old self.", "",
         "| Category | Kind | Player-seasons | Baseline / game | So far / game | Rest of season / game | Kept |",
         "|:--|:--|--:|--:|--:|--:|--:|"]
    current = int(s.season_start.max())
    done = s[s.season_start < current]
    for m in MARKETS:
        f = flags(done, m, **PRIMARY)
        f = f[f.jump & (done.gp_cur <= 40)]
        for kind, mask in (("backed by usage", f.backed), ("not backed (luck)", ~f.backed)):
            first = done.loc[f[mask].index].drop_duplicates(["player_id", "season_start"])
            if first.empty:
                L.append(f"| {m} | {kind} | 0 | | | | |")
                continue
            rest = []
            for r in first.itertuples():
                after = done[(done.player_id == r.player_id) & (done.season_start == r.season_start)
                             & (done.gp_cur >= r.gp_cur)]
                if len(after) >= 10:
                    rest.append((r.Index, after[m].mean()))
            if not rest:
                L.append(f"| {m} | {kind} | 0 | | | | |")
                continue
            ix = [i for i, _ in rest]
            b, c = f.loc[ix, "brate"].mean(), f.loc[ix, "rate"].mean()
            r_ = float(np.mean([v for _, v in rest]))
            kept = (r_ - b) / (c - b) if c > b else float("nan")
            L.append(f"| {m} | {kind} | {len(rest)} | {b:.2f} | {c:.2f} | {r_:.2f} | "
                     f"{'-' if kept != kept else f'{kept * 100:.0f}%'} |")
    return L


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=ROOT / "data" / "processed")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "outputs")
    ap.add_argument("--ledger-dir", type=Path, default=None)
    a = ap.parse_args(argv)
    s = features(pd.read_csv(a.data / "player_game_logs.csv", low_memory=False))
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    L = ["# Breakout players on the Due List: research", "", f"Generated {now}. Rule: ratio {PRIMARY['ratio']}, "
         f"ice time +{PRIMARY['toi_up']:.0f}s a game, shots x{PRIMARY['sog_up']}, {MIN_GP_CUR}+ games this season. "
         "1u flat at the price; 95% intervals bootstrapped over nights. An interval that includes zero is no "
         "demonstrated edge."]
    verdict: dict = {"holds": False}
    try:
        days = sorted(a.ledger_dir.glob("*.csv")) if a.ledger_dir else []
        if days:
            ledger = pd.concat([pd.read_csv(f, low_memory=False) for f in days], ignore_index=True)
            w = attach_ledger(live_rows(ledger), s)
            part, verdict = live(w, s)
            L += part
            found, best = search(w, s, CUT["date"])
            L += found
            print(f"BEST {best}")
        else:
            L += ["", "No forward ledger on disk."]
    except Exception:
        L += ["", "```", traceback.format_exc(), "```"]
    try:
        L += persistence(s)
    except Exception:
        L += ["", "```", traceback.format_exc(), "```"]
    text = "\n".join(L) + "\n"
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "due_breakout_research.md").write_text(text)
    print(text)
    print(f"VERDICT {verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
