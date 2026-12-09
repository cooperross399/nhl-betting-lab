"""How last night's best bets did, at the top of the card (Cooper, 2026-12-08).

Cooper reads the card every morning and had to open the site to see how the
night before went. This puts it on the card: each best bet the previous
league day's cards listed (the first card to list it, as the weekly review
and the pick-timing report count them), its result, and the units at the
card's own stake, then the season line.

Results come from the forward ledger, and for a pick the ledger does not
hold yet (last night settles after the card is built), from the box-score
logs by the ledger's own rules (`pick_timing.score`). A pick whose game is
not final reads "not settled yet", never a guess.

The points parlay is recapped too (Cooper, 2026-12-09, "keep going"): the
last recorded night before today, its legs graded the same way (the ledger's
points row, else the box-score logs), the full parlay's result at its
combined price and the tracked 1u-ladder stake, and the 2-leg and 3-leg
versions the card suggests beside it.

It is a report: nothing here moves a price, selection, stake, snapshot or
ledger row.

The Due List and the Hot List are recapped too (Cooper, 2026-12-09, "all
4"): the last list recorded before today (`data/processed/drought_list/` and
`data/processed/hot_list/<day>.csv`), each row graded by the Due List
ledger's own rules (`drought_forward.grade_row`), the hits named, and the
units at the tracked sizes. A row whose game is not final reads "not settled
yet". The Due List counts only rows today's bars would list, as its record
does.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import pandas as pd

from nhl_betting_lab import pick_timing

SECTION_TITLE = "Last night"

_RESULT = {"won": "won", "lost": "lost", "push": "push", "void": "void"}


def _fmt_units(value: float) -> str:
    return f"{value:+.2f}u"


def _fmt_price(price: float) -> str:
    return f"{price:+.0f}"


_PROP_NAMES = {
    "shots_on_goal": "shots on goal", "points": "points", "goals": "goals", "assists": "assists",
    "goalie_saves": "saves", "blocked_shots": "blocked shots", "hits": "hits",
}


def _line(item: Mapping[str, Any]) -> float | None:
    line = item.get("line")
    if line is None or pd.isna(line):
        return None
    return float(line)


def _label(item: Mapping[str, Any]) -> str:
    """The pick in plain words: "Ducks to win", "Over 6.5 goals"."""
    market = str(item.get("market", ""))
    selection = str(item.get("selection", "")).lower()
    line = _line(item)
    team_of = {"home": str(item.get("home", "")), "away": str(item.get("away", ""))}
    if market in _PROP_NAMES:
        words = [str(item.get("player") or "").strip(), selection.title()]
        if line is not None:
            words.append(f"{line:g}")
        words.append(_PROP_NAMES[market])
        return " ".join(w for w in words if w)
    if market == "moneyline":
        return f"{team_of.get(selection, selection)} to win"
    if market == "regulation_3_way":
        return "Regulation draw" if selection == "draw" else f"{team_of.get(selection, selection)} in regulation"
    if market == "puck_line":
        return f"{team_of.get(selection, selection)} {line:+g}" if line is not None else f"{team_of.get(selection, selection)} puck line"
    if market == "total_goals":
        return f"{selection.title()} {line:g} goals" if line is not None else f"{selection.title()} goals"
    if market == "team_total" and "_" in selection:
        side, direction = selection.split("_", 1)
        return f"{team_of.get(side, side)} {direction} {line:g} goals" if line is not None else f"{team_of.get(side, side)} {direction}"
    return " ".join(p for p in (str(item.get("player") or ""), selection, "" if line is None else f"{line:g}") if p)


def card_days(cards: Sequence[str]) -> list[str]:
    """The league days the cards were built for, from their "Generated" line."""
    days = set()
    for text in cards:
        stamp = pick_timing._GENERATED.search(text)
        if not stamp:
            continue
        try:
            moment = pd.Timestamp(stamp[1])
        except ValueError:
            continue
        if moment.tzinfo is None:
            continue
        days.add(moment.tz_convert(pick_timing.ET).date().isoformat())
    return sorted(days)


def build(
    cards: Sequence[str],
    *,
    today: str,
    ledger: pd.DataFrame | None,
    logs: pd.DataFrame | None = None,
    games: pd.DataFrame | None = None,
    team_names: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """The recap's payload: the last league day before `today` that listed a
    best bet, its picks with results, and the season's settled record."""
    earlier = [day for day in card_days(cards) if day < today]
    if not earlier:
        return {"day": None, "picks": [], "season": None}
    last_day = earlier[-1]
    listings = [item for item in pick_timing.first_listings_from_cards(cards) if str(item["day"]) < today]
    scored = (
        pick_timing.score(listings, ledger=ledger, logs=logs, games=games, team_names=team_names)
        if listings else []
    )
    picks: list[dict[str, Any]] = []
    season = {"won": 0, "lost": 0, "push": 0, "units": 0.0, "bets": 0}
    for item, result in zip(listings, scored):
        outcome = str(result.get("outcome") or "pending")
        profit = result.get("profit")
        stake = float(item.get("units") or 0.0)
        units = None if profit is None else float(profit) * stake
        if outcome in ("won", "lost", "push"):
            season[outcome] += 1
            season["bets"] += 1
            season["units"] += units or 0.0
        if str(item["day"]) == last_day:
            picks.append({
                "game": f"{item['away']} @ {item['home']}",
                "market": item["market"],
                "pick": _label(item),
                "price": float(item["price"]),
                "stake": stake,
                "result": _RESULT.get(outcome, "not settled yet"),
                "units": units,
            })
    season["units"] = round(season["units"], 2)
    return {"day": last_day, "picks": picks, "season": season}


def parlay_recap(
    legs: pd.DataFrame,
    *,
    today: str,
    ledger: pd.DataFrame | None,
    logs: pd.DataFrame | None = None,
    games: pd.DataFrame | None = None,
    team_names: Mapping[str, str] | None = None,
) -> dict[str, Any] | None:
    """The last recorded points parlay before `today`, graded: the night as
    `points_parlay.parlay_nights` reads it, and its short versions."""
    from nhl_betting_lab import points_parlay

    if legs is None or legs.empty or "date" not in legs:
        return None
    days = sorted(d for d in set(legs["date"].astype(str)) if d < today)
    if not days:
        return None
    day = days[-1]
    night = legs[legs["date"].astype(str) == day].copy()
    graded = points_parlay.grade_legs(night, ledger if ledger is not None else pd.DataFrame())
    if logs is not None and games is not None:
        cache: dict[str, Any] = {}
        for index, leg in graded.iterrows():
            if leg["outcome"] != "pending":
                continue
            price = pd.to_numeric(leg.get("american_odds"), errors="coerce")
            item = {"day": day, "home": leg.get("home_team"), "away": leg.get("away_team"),
                    "market": "points", "player": leg.get("player"), "line": float(leg["line"]),
                    "selection": "over", "price": -110.0 if pd.isna(price) else float(price)}
            try:
                outcome = pick_timing._settle_from_logs(item, logs, games, team_names or {}, cache)
            except (KeyError, ValueError, TypeError, AttributeError):
                outcome = ""
            if outcome:
                graded.at[index, "outcome"] = outcome
    nights = points_parlay.parlay_nights(graded)
    if not nights:
        return None
    out = {"day": day, "full": nights[0], "short": {}}
    for n in (points_parlay.TWO_LEGS, points_parlay.SHORT_LEGS):
        short = points_parlay.parlay_nights(points_parlay.short_legs(graded, n))
        if short:
            out["short"][n] = short[0]
    return out


def list_recap(
    directory,
    *,
    name: str,
    today: str,
    logs: pd.DataFrame | None,
    games: pd.DataFrame | None,
    team_names: Mapping[str, str] | None = None,
    current_bars: bool = False,
) -> dict[str, Any] | None:
    """The last list recorded in `directory` before `today`, graded."""
    from pathlib import Path

    from nhl_betting_lab import drought_forward
    from nhl_betting_lab.drought_rule import category_label, meets_current_bars
    from nhl_betting_lab.forward_evidence import _player_index
    from nhl_betting_lab.hot_list import CATEGORY_LABELS as HOT_LABELS

    folder = Path(directory)
    days = sorted(p.stem for p in folder.glob("*.csv") if p.stem < today) if folder.is_dir() else []
    if not days:
        return None
    day = days[-1]
    listed = pd.read_csv(folder / f"{day}.csv")
    if listed.empty:
        return None
    listed["american_odds"] = pd.to_numeric(listed["american_odds"], errors="coerce")
    if current_bars:
        keep = [meets_current_bars(r.market, r.last_season, r.drought, r.american_odds,
                                   rule=getattr(r, "rule", None) if isinstance(getattr(r, "rule", None), str) else None)
                for r in listed.itertuples()]
        listed = listed[keep]
        if listed.empty:
            return None
    finals = {}
    if games is not None and len(games):
        finals = {(str(g.date)[:10], str(g.home_team).strip().upper(), str(g.away_team).strip().upper()): g
                  for g in games.itertuples()}
    logs = logs if logs is not None else pd.DataFrame()
    index = _player_index(logs, day) if len(logs) else {}
    rows = []
    for r in listed.itertuples():
        game = finals.get((day, str(r.home_team).strip().upper(), str(r.away_team).strip().upper()))
        if game is None:
            outcome, profit = "pending", 0.0
        else:
            try:
                outcome, _actual, profit = drought_forward.grade_row(r, game, index, logs, day, team_names or {})
            except (KeyError, ValueError, TypeError, AttributeError):
                outcome, profit = "pending", 0.0
        price = None if pd.isna(r.american_odds) else float(r.american_odds)
        stake = drought_forward.tracked_stake(price=price) if price is not None else None
        units = (float(profit) * stake if outcome in ("won", "lost", "push") and stake else None)
        label = HOT_LABELS.get(str(r.market)) if name == "Hot List" else None
        rows.append({"player": str(r.player), "category": label or category_label(r.market),
                     "price": price, "outcome": outcome, "units": units})
    settled = [x for x in rows if x["outcome"] in ("won", "lost", "push")]
    return {
        "name": name, "day": day, "rows": rows,
        "hits": sum(x["outcome"] == "won" for x in settled), "settled": len(settled),
        "pending": sum(x["outcome"] == "pending" for x in rows),
        "units": sum(x["units"] or 0.0 for x in settled),
        "priced": sum(x["units"] is not None for x in settled),
    }


def render_list(recap: Mapping[str, Any] | None) -> list[str]:
    """Plain lines for a list's recap, or none."""
    if not recap:
        return []
    head = f"**{recap['name']} on {recap['day']}**: "
    if not recap["settled"]:
        return [head + f"{len(recap['rows'])} listed, none settled yet."]
    text = f"{recap['hits']} of {recap['settled']} hit"
    if recap["priced"]:
        text += f", {_fmt_units(recap['units'])} at the tracked sizes"
    if recap["pending"]:
        text += f" ({recap['pending']} not settled yet)"
    lines = [head + text + "."]
    hits = [x for x in recap["rows"] if x["outcome"] == "won"]
    if hits:
        lines.append("Hit: " + ", ".join(
            f"{x['player']} ({x['category']}" + ("" if x["price"] is None else f", {_fmt_price(x['price'])}") + ")"
            for x in hits) + ".")
    return lines


def _parlay_line(label: str, night: Mapping[str, Any]) -> str:
    settled = night["legs_won"] + night["legs_lost"]
    hits = f"{night['legs_won']} of {settled} legs hit" if settled else "no leg settled"
    result = night["result"]
    if result == "pending":
        result = "not settled yet"
    units = night.get("units")
    money = "" if units is None or result not in ("won", "lost") else f", {_fmt_units(units)}"
    price = night.get("american_odds")
    at = "" if price is None else f" at {_fmt_price(price)}"
    return f"{label}{at}: {result}{money} ({hits})."


def render_parlay(recap: Mapping[str, Any] | None) -> list[str]:
    """Plain lines for the parlay recap, or none."""
    if not recap:
        return []
    full = recap["full"]
    lines = [_parlay_line(f"**Points parlay on {recap['day']}** ({full['legs']} legs)", full)]
    missed = [p["player"] for p in full.get("players", []) if p.get("outcome") == "lost"]
    if missed:
        lines.append("Missed: " + ", ".join(missed) + ".")
    for n, night in sorted(recap.get("short", {}).items()):
        lines.append(_parlay_line(f"The {n}-leg version", night))
    return lines


def render(payload: Mapping[str, Any] | None) -> list[str]:
    """Markdown lines for the card, or none when there is nothing to show."""
    extras = render_parlay((payload or {}).get("parlay"))
    for recap in (payload or {}).get("lists") or []:
        extras.extend(render_list(recap))
    if not payload or not (payload.get("day") or extras):
        return []
    if not payload.get("day"):
        body = [x for line in extras for x in (line, "")]
        return [f"## {SECTION_TITLE}", "", *body]
    picks = payload["picks"]
    settled = [p for p in picks if p["result"] in ("won", "lost", "push")]
    won = sum(p["result"] == "won" for p in settled)
    lost = sum(p["result"] == "lost" for p in settled)
    push = sum(p["result"] == "push" for p in settled)
    units = sum(p["units"] or 0.0 for p in settled)
    record = f"{won}-{lost}" + (f"-{push}" if push else "")
    lines = [f"## {SECTION_TITLE}", ""]
    if settled:
        lines.append(
            f"**Best bets on {payload['day']}: {record}, {_fmt_units(units)} at the card's stakes.**"
        )
    elif picks:
        lines.append(f"**Best bets on {payload['day']}: none settled yet.**")
    else:
        lines.append(f"**No best bets were listed on {payload['day']}.**")
    lines.append("")
    if picks:
        lines.extend(["| Game | Pick | Price | Stake | Result | Units |", "|---|---|---:|---:|---|---:|"])
        for p in picks:
            lines.append(
                f"| {p['game']} | {p['pick']} | {_fmt_price(p['price'])} | {p['stake']:g}u | {p['result']} | "
                + ("" if p["units"] is None else _fmt_units(p["units"]))
                + " |"
            )
    season = payload.get("season")
    if season and season.get("bets"):
        s_record = f"{season['won']}-{season['lost']}" + (f"-{season['push']}" if season["push"] else "")
        lines.extend(["", f"Season best bets: {s_record}, {_fmt_units(season['units'])} at the card's stakes."])
    for line in extras:
        lines.extend(["", line])
    lines.append("")
    out: list[str] = []
    for line in lines:
        if line == "" and out and out[-1] == "":
            continue
        out.append(line)
    return out
