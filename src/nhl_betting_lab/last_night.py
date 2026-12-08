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

It is a report: nothing here moves a price, selection, stake, snapshot or
ledger row.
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


def render(payload: Mapping[str, Any] | None) -> list[str]:
    """Markdown lines for the card, or none when there is nothing to show."""
    if not payload or not payload.get("day"):
        return []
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
    lines.append("")
    out: list[str] = []
    for line in lines:
        if line == "" and out and out[-1] == "":
            continue
        out.append(line)
    return out
