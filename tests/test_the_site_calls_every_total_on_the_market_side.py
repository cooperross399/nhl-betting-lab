"""From the 2026-12-19 board the site calls every game's total, over or
under, on the side the books price shorter at the main line (Cooper,
2026-12-18: "i still want us to predict every total just like were
predicting every winner"). Equal prices fall back to the model's
better-return side; earlier boards keep their grading."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _site():
    spec = importlib.util.spec_from_file_location("build_site_json_market_side", ROOT / "web" / "build_site_json.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# The model likes the over; the books price the under shorter.
SHORT_UNDER = {"current": 6.5, "proj": 6.6, "overProb": 0.56, "overPrice": 105, "underPrice": -125}
# The model likes the under; the books price the over shorter.
SHORT_OVER = {"current": 5.5, "proj": 5.4, "overProb": 0.45, "overPrice": -135, "underPrice": 115}
EVEN = {"current": 6.0, "proj": 6.1, "overProb": 0.40, "overPrice": -110, "underPrice": -110}


def test_every_game_is_called_on_the_side_the_books_price_shorter() -> None:
    site = _site()
    assert site.total_side(SHORT_UNDER, day="2026-12-19") == "under"
    assert site.total_side(SHORT_OVER, day="2026-12-19") == "over"
    assert site.graded_total_side(SHORT_UNDER, "2026-12-20") == "under"
    assert site.graded_total_side(SHORT_OVER, "2026-12-20") == "over"


def test_a_thin_game_is_still_called() -> None:
    site = _site()
    thin = {"current": 6.5, "overProb": 0.50, "overPrice": -105, "underPrice": -115}
    assert site.total_side(thin, day="2026-12-19") == "under"
    assert site.total_side(thin, day="2026-12-19") != site.NO_TOTAL_CALL


def test_equal_prices_fall_back_to_the_model() -> None:
    site = _site()
    assert site.market_total_side(EVEN) is None
    assert site.total_side(EVEN, day="2026-12-19") == "under"


def test_earlier_boards_keep_their_grading() -> None:
    site = _site()
    assert site.total_side(SHORT_UNDER, day="2026-12-18") == "over"
    assert site.graded_total_side(SHORT_UNDER, "2026-11-20") == "over"


def test_no_prices_is_no_call() -> None:
    site = _site()
    assert site.total_side({**SHORT_UNDER, "underPrice": None}, day="2026-12-19") is None
    assert site.graded_total_side({**SHORT_UNDER, "underPrice": None}, "2026-12-19") is None
