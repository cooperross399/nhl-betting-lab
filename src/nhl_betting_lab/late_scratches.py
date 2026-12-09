"""Late scratches: an earlier card's prop best bet whose player is out now.

Cooper, 2026-12-09 ("all 4"). The 20:30 and 22:30 UTC re-prices re-read
Daily Faceoff's posted lines, and a skater missing from a club's posted lines
gets no prop opinion, so his best bet simply drops off the later card. A bet
already placed on the morning card's word needs saying out loud: this module
names every prop best bet an earlier card TODAY listed whose player is now
off both clubs' posted lines (both clubs posted), listed as injured, or
reported out by Cooper (`data/points_parlay/out.csv`).

A report only: it reads the card history and tonight's lineups and changes
no price, selection, stake, snapshot or ledger row.
"""
from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

from nhl_betting_lab.models.player_props import player_name_aliases
from nhl_betting_lab.pick_timing import first_listings_from_cards

#: The card's prop markets, and how the alert names each.
PROP_LABELS = {
    "shots_on_goal": "shots on goal",
    "points": "points",
    "goals": "goals",
    "assists": "assists",
    "goalie_saves": "saves",
    "blocked_shots": "blocked shots",
    "hits": "hits",
}


def _aliases(name: object) -> set[str]:
    return set(player_name_aliases(name))


def _is_out(player: str, clubs: Sequence[str], lineups: Any, reported: set[str]) -> str | None:
    """Why `player` is out tonight, or None when nothing says so."""
    names = _aliases(player)
    if names & reported:
        return "reported out"
    if lineups is None:
        return None
    for club in clubs:
        hurt = {a for n in (getattr(lineups, "injured", {}) or {}).get(club, ()) for a in _aliases(n)}
        if names & hurt:
            return "listed injured"
    posted = [c for c in clubs if lineups.posted(c)]
    if len(posted) < 2:
        return None
    for club in posted:
        if lineups.role(club, player) is not None:
            return None
    return "not on the posted lines"


def find(
    cards: Sequence[str],
    *,
    today: str,
    lineups: Any,
    team_names: Mapping[str, str],
    reported_out: Iterable[str] = (),
    still_listed: Iterable[tuple] = (),
) -> list[dict[str, Any]]:
    """Every prop best bet a card earlier today listed whose player is out now.

    `still_listed` holds `pick_timing.pick_key` keys of tonight's own best
    bets: a pick this card still stakes is never called scratched."""
    reported = {a for name in reported_out for a in _aliases(name)} | set(reported_out)
    keep = set(still_listed)
    found: list[dict[str, Any]] = []
    for row in first_listings_from_cards(cards):
        if row.get("day") != today or row.get("market") not in PROP_LABELS or not row.get("player"):
            continue
        if row.get("key") in keep:
            continue
        clubs = [team_names.get(row["home"]), team_names.get(row["away"])]
        clubs = [str(c).upper() for c in clubs if c]
        why = _is_out(str(row["player"]), clubs, lineups, reported)
        if why:
            found.append({**row, "why": why})
    return found


def _price(value: Any) -> str:
    try:
        number = int(round(float(value)))
    except (TypeError, ValueError):
        return "?"
    return f"+{number}" if number > 0 else str(number)


def render(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """The card's "Late scratches" section, or nothing."""
    if not rows:
        return []
    lines = ["## Late scratches", ""]
    for r in rows:
        line = r.get("line")
        line_text = "" if line is None else f" {float(line):g}"
        lines.append(
            f"- **{r['player']}** ({PROP_LABELS.get(r['market'], r['market'])} "
            f"{r['selection']}{line_text} at {_price(r.get('price'))}, "
            f"{r['away']} @ {r['home']}) was a best bet on an earlier card today "
            f"and is {r['why']} now. Don't bet it; if it's already in, most books "
            "void a prop on a player who doesn't play."
        )
    lines.append("")
    return lines
