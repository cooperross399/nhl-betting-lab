"""From the 2026-12-19 board the site never calls a game-total under
(2026-12-18 review): its under calls lost at every edge floor in every
stretch of the forward ledger. A game whose better side is the under shows
no call and is not graded; earlier boards keep their grading."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _site():
    spec = importlib.util.spec_from_file_location("build_site_json_no_under", ROOT / "web" / "build_site_json.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


UNDER = {"current": 6.5, "proj": 6.0, "overProb": 0.40, "overPrice": -110, "underPrice": -110}
OVER = {"current": 5.5, "proj": 6.4, "overProb": 0.60, "overPrice": -110, "underPrice": -110}


def test_an_under_is_no_call_from_the_cutover() -> None:
    site = _site()
    assert site.total_side(UNDER, day="2026-12-19") == site.NO_TOTAL_CALL
    assert site.graded_total_side(UNDER, "2026-12-19") is None


def test_an_under_before_the_cutover_keeps_its_grading() -> None:
    site = _site()
    assert site.total_side(UNDER, day="2026-12-18") == "under"
    assert site.graded_total_side(UNDER, "2026-12-18") == "under"
    assert site.graded_total_side(UNDER, "2026-11-20") == "under"


def test_an_over_is_still_called() -> None:
    site = _site()
    assert site.total_side(OVER, day="2026-12-19") == "over"
    assert site.graded_total_side(OVER, "2026-12-20") == "over"
