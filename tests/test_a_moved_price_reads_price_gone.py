"""Cooper, 2026-12-09, "all 4": a best bet whose price has moved past "bet
down to" reads "price gone" on its game page and on the board.

`build_site_json.pick_price_now` reads the best price the staged featured
(bulk) lines offer now on the pick's own market, side and line, and
`price_gone` compares it with the card's `bet_down_to`, as decimal odds so
-110 ranks below +100. The pick carries `priceNow` and `priceGone`.
"""

from __future__ import annotations

import importlib.util

from nhl_betting_lab.config import PROJECT_ROOT


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bsj = _load("bsj_price_gone", "web/build_site_json.py")
H, A = "Tampa Bay Lightning", "Boston Bruins"


def _row(market, selection, price, line=""):
    return {"home_team": H, "away_team": A, "market": market, "selection": selection, "line": line,
            "american_odds": str(price), "book": "Book"}


ROWS = [_row("moneyline", "home", -125), _row("moneyline", "home", -130), _row("moneyline", "away", 110),
        _row("total_goals", "over", -105, "6.5"), _row("total_goals", "over", 120, "7.0"),
        _row("puck_line", "away", -180, "1.5")]


def test_the_price_now_is_the_best_on_the_picks_own_side_and_line():
    assert bsj.pick_price_now(ROWS, H, A, {"market": "moneyline", "selection": "home"}) == -125
    assert bsj.pick_price_now(ROWS, H, A, {"market": "total_goals", "selection": "over", "line": 6.5}) == -105
    assert bsj.pick_price_now(ROWS, H, A, {"market": "puck_line", "selection": "away", "line": 1.5}) == -180
    assert bsj.pick_price_now(ROWS, H, A, {"market": "total_goals", "selection": "under", "line": 6.5}) is None
    assert bsj.pick_price_now(ROWS, H, A, {"market": "goals", "selection": "over", "line": 0.5}) is None
    assert bsj.pick_price_now(ROWS, "Other", A, {"market": "moneyline", "selection": "home"}) is None


def test_price_gone_only_past_bet_down_to():
    assert bsj.price_gone(-125, -120) is True
    assert bsj.price_gone(-120, -120) is False
    assert bsj.price_gone(-110, 100) is True
    assert bsj.price_gone(105, -110) is False
    assert bsj.price_gone(None, -110) is False
    assert bsj.price_gone(-200, None) is False


def test_the_pages_say_price_gone_before_puck_drop_only():
    game = (PROJECT_ROOT / "web" / "Game.dc.html").read_text()
    assert "price gone, now" in game and "!begun" in game
    smooth = (PROJECT_ROOT / "web" / "smooth_pages.py").read_text()
    assert "Price gone" in smooth and "price gone" in smooth
    assert "priceGone" in (PROJECT_ROOT / "web" / "SCHEMA.md").read_text()
