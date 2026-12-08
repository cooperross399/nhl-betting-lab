"""Cooper, 2026-12-08: "when tracking the points parlay in the website, make
sure that in the record page we can see which players and treating us the
best in these parlays and vice versa".

Each parlay tracker row carries `legRows`, one per settled leg (player,
result, what the leg alone returned at its price on the 1u ladder), and the
Record page sums them by player: "Carrying our parlays" and "Sinking our
parlays", and a searchable "Points parlay legs by player" table.
"""

from __future__ import annotations

import importlib.util

from nhl_betting_lab.config import PROJECT_ROOT


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bsj = _load("bsj_parlay_players", "web/build_site_json.py")

NIGHT = {"players": [
    {"player": "Nathan MacKinnon", "outcome": "won", "american_odds": -180.0, "line": 0.5},
    {"player": "Mitch Marner", "outcome": "lost", "american_odds": -140.0, "line": 0.5},
    {"player": "Sam Reinhart", "outcome": "void", "american_odds": -150.0, "line": 0.5},
    {"player": "Kirill Kaprizov", "outcome": "pending", "american_odds": -160.0, "line": 0.5},
    {"player": "Leon Draisaitl", "outcome": "won", "american_odds": 150.0, "line": 1.5},
]}


def test_each_settled_leg_is_a_row_at_its_own_price() -> None:
    legs = {r["player"]: r for r in bsj.parlay_leg_rows(NIGHT)}
    assert set(legs) == {"Nathan MacKinnon", "Mitch Marner", "Leon Draisaitl"}
    assert legs["Nathan MacKinnon"]["result"] == "win" and legs["Nathan MacKinnon"]["units"] > 0
    assert legs["Mitch Marner"]["result"] == "loss" and legs["Mitch Marner"]["units"] < 0
    assert legs["Leon Draisaitl"]["line"] == 1.5
    assert "line" not in legs["Nathan MacKinnon"]


def test_the_record_page_ranks_parlay_players_both_ways() -> None:
    page = (PROJECT_ROOT / "web" / "Record.dc.html").read_text(encoding="utf-8")
    assert "legRows" in page
    assert "Carrying our parlays" in page and "Sinking our parlays" in page
    assert "Points parlay legs by player" in page
