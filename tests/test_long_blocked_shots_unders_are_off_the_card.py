"""2026-12-04, the 72-hour upgrade: a blocked-shots under priced longer than
+100 is neither listed as a lean nor staked as a best bet (`LEAN_MAX_PRICE`).
Shorter unders and every blocks over are untouched, and nothing here touches
the snapshot: `write_snapshot` runs before `build_card`.
"""

from __future__ import annotations

from types import SimpleNamespace

import pandas as pd

from nhl_betting_lab.reports.card_pricing import selection_key
from nhl_betting_lab.reports.gameday_card import (
    LEAN_MAX_PRICE,
    PASSES_SECTION,
    build_candidates,
    lean_excluded_reason,
)
from nhl_betting_lab.weekly_review import card_status


def _row(selection: str, price: float, line: float = 1.5) -> dict:
    return {
        "date": "2026-12-04", "commence_time": "2026-12-05T00:00:00Z",
        "provider_event_id": "evt", "home_team": "Toronto Maple Leafs",
        "away_team": "New York Rangers", "market": "blocked_shots", "player": "Jacob Trouba",
        "selection": selection, "line": line, "american_odds": price, "book": "BetMGM",
        "fetched_at": "2026-12-04T13:00:00Z",
    }


def _price(row: dict, probability: float):
    key = selection_key(SimpleNamespace(**row), market=row["market"], selection=row["selection"], line=row["line"])
    return build_candidates(pd.DataFrame([row]), {key: probability})


def test_the_cap_is_plus_100() -> None:
    assert LEAN_MAX_PRICE[("blocked_shots", "under")] == 100.0
    assert card_status("blocked_shots", "under") == "on, off longer than +100"


def test_a_long_blocks_under_is_neither_listed_nor_staked() -> None:
    for probability in (0.52, 0.75):  # a lean, and one clearing every bar
        selections, passes = _price(_row("under", 130), probability)
        assert not selections
        (candidate,) = passes
        assert candidate.section == PASSES_SECTION
        assert candidate.suggested_units == 0.0
        assert "priced longer than +100 are neither listed nor staked" in candidate.demotion_reason


def test_the_reason_reads_the_price() -> None:
    assert lean_excluded_reason("blocked_shots", "under", 101) is not None
    assert lean_excluded_reason("blocked_shots", "under", 100) is None
    assert lean_excluded_reason("blocked_shots", "under", -130) is None
    assert lean_excluded_reason("blocked_shots", "over", 175) is None


def test_a_short_blocks_under_still_leans() -> None:
    selections, _ = _price(_row("under", -120), 0.62)
    assert selections
