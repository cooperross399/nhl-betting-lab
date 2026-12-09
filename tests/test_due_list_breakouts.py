"""Breakout players on the Due List (Cooper, 2026-12-09).

A skater the list never had (last season under the category's base
qualifier) is listed when he is scoring at a pace the list cares about, well
above his own two seasons before, backed by usage, and due by the
breakout's own drought bar and price window (`drought_rule.BREAKOUT`).
These tests hold the qualifier on synthetic logs, the price window, and that
the tracked records count a breakout entry by its own bars.
"""

from __future__ import annotations

import pandas as pd

from nhl_betting_lab import drought_rule as dr

DAY = "2026-10-25"


def _season(pid, name, season, start, n, *, assists, shots, toi, dry_last=0):
    day = pd.Timestamp(start)
    rows = []
    for i in range(n):
        a = 0 if i >= n - dry_last else (1 if i < assists else 0)
        rows.append({"game_id": pid * 100000 + int(season) % 10000 * 10 + i, "season": season, "game_type": 2,
                     "date": (day + pd.Timedelta(days=i)).strftime("%Y-%m-%d"), "player_id": pid,
                     "player": name, "role": "skater", "goals": 0, "assists": a, "points": a,
                     "shots_on_goal": shots, "toi_seconds": toi})
    return rows


def logs(shots_now=2, toi_now=1080, last_assists=20):
    rows = []
    for pid, name in ((7, "Breakout Kid"),):
        rows += _season(pid, name, 20242025, "2024-10-10", 82, assists=20, shots=1, toi=1000)
        rows += _season(pid, name, 20252026, "2025-10-10", 82, assists=last_assists, shots=1, toi=1000)
        # An assist in each of the first 19 of 20 games this season, the last dry: drought 1 entering.
        rows += _season(pid, name, 20262027, "2026-10-01", 20, assists=19, shots=shots_now, toi=toi_now, dry_last=1)
    return pd.DataFrame(rows)


def test_a_usage_backed_breakout_is_listed_with_his_pace():
    q = dr.breakout_qualifiers_entering(logs(), DAY)
    assists = q[q.market == "assists"].iloc[0]
    assert assists.rule == "breakout" and assists.band == dr.BREAKOUT_BAND
    assert assists.last_season == 20 and assists.drought == 1
    assert assists.tier_bar == dr.BREAKOUT["assists"]["drought"]
    assert assists.pace == round(19 / 20 * 82) and assists.base_pace == round(40 / 164 * 82)
    assert assists.shots_up == 2.0
    # Points read the same games (no goals) and clear their own bar too; goals have none.
    assert set(q.market) == {"assists", "points"}


def test_no_jump_in_shots_means_no_assists_or_points_breakout():
    assert dr.breakout_qualifiers_entering(logs(shots_now=1), DAY).empty


def test_a_player_already_over_the_base_qualifier_is_not_a_breakout():
    q = dr.breakout_qualifiers_entering(logs(last_assists=70), DAY)
    assert "assists" not in set(q.market)


def test_too_few_games_this_season_lists_nobody():
    early = logs()
    early = early[~((early.season == 20262027) & (early.date > "2026-10-08"))]
    assert dr.breakout_qualifiers_entering(early, DAY).empty


def test_a_breakout_is_judged_by_its_own_price_window_and_bar():
    lo, hi = dr.BREAKOUT["assists"]["window"]
    assert dr.meets_current_bars("assists", 20, 1, lo, rule="breakout")
    assert dr.meets_current_bars("assists", 20, 1, hi, rule="breakout")
    assert not dr.meets_current_bars("assists", 20, 1, hi + 1, rule="breakout")
    assert not dr.meets_current_bars("assists", 20, 0, lo, rule="breakout")
    assert dr.meets_current_bars("assists", 20, 1, None, rule="breakout")
    # The same row without the rule is under the regular bar and does not count.
    assert not dr.meets_current_bars("assists", 20, 1, lo)
    assert dr.meets_current_bars("goals", 10, 4, -130, rule="breakout")
    assert not dr.meets_current_bars("goals", 10, 4, -131, rule="breakout")


def test_outside_window_reads_the_breakout_window():
    rows = [{"market": "assists", "rule": "breakout", "american_odds": 130},
            {"market": "assists", "rule": "breakout", "american_odds": 250},
            {"market": "goals", "rule": "breakout", "american_odds": -125}]
    notes: list[str] = []
    kept = dr.outside_price_window(rows, notes)
    assert notes and [r["american_odds"] for r in kept] == [130, -125]


def test_the_site_reads_the_same_breakout_bars():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("site_build", Path(__file__).resolve().parents[1] / "web" / "build_site_json.py")
    site = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(site)
    assert set(site.DUE_BREAKOUT_BARS) == set(dr.BREAKOUT)
    for market, (bar, lo, hi) in site.DUE_BREAKOUT_BARS.items():
        assert (bar, (lo, hi)) == (dr.BREAKOUT[market]["drought"], dr.BREAKOUT[market]["window"])
    assert "breakout" in site.DROUGHT_RULES
    assert site.meets_due_bars("assists", 20, 1, 150, "breakout")
    assert not site.meets_due_bars("assists", 20, 1, 150)
