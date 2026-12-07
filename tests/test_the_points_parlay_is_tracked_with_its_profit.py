"""Cooper, 2026-12-07: "i want you to start keeping track of the points
parlay profit/record and learn from each night/legs's success/failures".
Each recorded night is graded as one parlay at the combined price of the
legs that stood, tracked on the 1u ladder, and reaches the card and the
site's Record page."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

from nhl_betting_lab.points_parlay import ParlayLearning, parlay_nights, parlay_record, render_learning
from nhl_betting_lab.drought_forward import tracked_stake

ROOT = Path(__file__).resolve().parents[1]


def _graded(rows):
    return pd.DataFrame([
        {"date": d, "player": p, "why": "likeliest scorer", "line": 0.5, "american_odds": o,
         "model_probability": 0.6, "chance": 0.6, "outcome": out}
        for d, p, o, out in rows])


def test_a_won_night_pays_the_combined_price_at_its_ladder_stake():
    g = _graded([("2026-12-01", "A", -150, "won"), ("2026-12-01", "B", -150, "won")])
    # Two -150 legs combine to about +178, under +200: 1u.
    (night,) = parlay_nights(g)
    decimal = (1 + 100 / 150) ** 2
    american = (decimal - 1) * 100
    assert night["result"] == "won"
    assert night["american_odds"] == pytest.approx(round(american, 1))
    assert night["stake"] == tracked_stake(price=american) == 1.0
    assert night["units"] == pytest.approx(decimal - 1, abs=1e-4)


def test_a_lost_leg_loses_the_night_and_a_void_leg_drops_out():
    g = _graded([("2026-12-02", "A", -150, "won"), ("2026-12-02", "B", -150, "lost"),
                 ("2026-12-03", "C", -150, "won"), ("2026-12-03", "D", 300, "void")])
    lost, won = parlay_nights(g)
    assert lost["result"] == "lost" and lost["units"] == -lost["stake"]
    assert won["result"] == "won" and won["legs_void"] == 1
    assert won["american_odds"] == pytest.approx(-150.0)
    # A minus price risks what wins 1u.
    assert won["stake"] == 1.5 and won["units"] == pytest.approx(1.0)


def test_a_pending_leg_leaves_the_night_pending_unless_one_already_lost():
    g = _graded([("2026-12-04", "A", -150, "won"), ("2026-12-04", "B", -150, "pending"),
                 ("2026-12-05", "C", -150, "lost"), ("2026-12-05", "D", -150, "pending")])
    pending, lost = parlay_nights(g)
    assert pending["result"] == "pending" and pending["units"] is None
    assert lost["result"] == "lost"


def test_the_record_sums_units_and_the_card_shows_each_night():
    g = _graded([("2026-12-01", "A", -150, "won"), ("2026-12-01", "B", 200, "lost"),
                 ("2026-12-02", "C", -110, "won")])
    rec = parlay_record(g)
    assert rec["parlays_won"] == 1 and rec["parlays_lost"] == 1
    assert rec["units"] == pytest.approx(sum(n["units"] for n in rec["nights"]))
    assert rec["staked"] == pytest.approx(sum(n["stake"] for n in rec["nights"]))
    text = "\n".join(render_learning(ParlayLearning(record=rec)))
    assert "risked at the 1u ladder" in text
    assert "| 2026-12-01 |" in text and "| 2026-12-02 |" in text


def test_the_site_tracks_each_settled_night_as_a_parlay_row(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "web"))
    import build_site_json as b

    folder = tmp_path / "points_parlay"
    folder.mkdir()
    pd.DataFrame([{"date": "2026-12-01", "home_team": "H", "away_team": "A", "player": "A One",
                   "why": "likeliest scorer", "model_probability": 0.6, "chance": 0.6,
                   "american_odds": -150, "book": "X", "line": 0.5}]).to_csv(folder / "2026-12-01.csv", index=False)
    pd.DataFrame([{"snapshot_date": "2026-12-01", "home_team": "H", "away_team": "A", "market": "points",
                   "player": "A One", "selection": "over", "line": 0.5, "american_odds": -150,
                   "model_probability": 0.6, "outcome": "won"}]).to_csv(tmp_path / "forward_evidence.csv", index=False)
    monkeypatch.setattr("nhl_betting_lab.points_parlay.SEED_PATH", tmp_path / "none.csv")
    import nhl_betting_lab.points_parlay as pp
    monkeypatch.setattr(pp.load_legs, "__defaults__", (tmp_path / "none.csv", tmp_path / "none.csv"))
    (row,) = b.parlay_tracker_rows(tmp_path)
    assert row["group"] == "parlay" and row["result"] == "win"
    assert row["staked"] == 1.5 and row["units"] == pytest.approx(1.0)
    assert b.TRACKER_GROUPS["parlay"] == "Points parlay"
    page = (ROOT / "web" / "Record.dc.html").read_text(encoding="utf-8")
    assert '["parlay", "Points parlay"]' in page
    assert 'r.group !== "parlay"' in page
