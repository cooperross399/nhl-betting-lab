"""The Selke reads what its voters read, and says how often its leader wins.

Cooper (2026-11-29): "selke is the most important one to me". The Selke now
has a third candidate model (5v5 shot attempts against, ice time away from
the power play, own-end starts), the tracker leans on the model rather than
one stale book, and the page says how often the model's leader at this
point of past seasons went on to win.
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "web"))

from season_sim import award_fit as af  # noqa: E402
from season_sim import awards, fetch  # noqa: E402


def _write(path: Path, rows: list[dict]) -> Path:
    with open(path, "w", newline="", encoding="utf-8") as handle:
        w = csv.DictWriter(handle, fieldnames=sorted({k for r in rows for k in r}))
        w.writeheader()
        w.writerows(rows)
    return path


def test_award_stats_reads_attempts_against_ice_time_off_the_power_play_and_zone_starts(tmp_path: Path) -> None:
    sk = [dict(playerId=7, team="AAA", situation="all", games_played=10, icetime=12000, faceoffsWon=1, faceoffsLost=1,
               I_F_dZoneShiftStarts=60, I_F_oZoneShiftStarts=20, I_F_neutralZoneShiftStarts=20),
          dict(playerId=7, team="AAA", situation="5on4", games_played=10, icetime=1200),
          dict(playerId=7, team="AAA", situation="4on5", games_played=10, icetime=1500),
          dict(playerId=7, team="AAA", situation="5on5", games_played=10, icetime=9000,
               OnIce_A_xGoals=4.0, OffIce_A_xGoals=12.0, OnIce_A_shotAttempts=100, OffIce_A_shotAttempts=350)]
    teams = [dict(team="AAA", situation="5on5", games_played=10, iceTime=30000)]
    bundle = dict(season="20262027",
                  skaters={"20262027": [dict(playerId=7, gamesPlayed=10, points=12, timeOnIcePerGame=1200)],
                           "20252026": []},
                  moneypuck={"20262027": dict(skaters=_write(tmp_path / "sk.csv", sk), teams=_write(tmp_path / "t.csv", teams)),
                             "20252026": dict(skaters=None, teams=None)})
    st = awards.award_stats(bundle)[7]
    assert st["toi_no_pp"] == pytest.approx(20.0 - 2.0)
    assert st["dzone"] == pytest.approx(0.6)
    # 100 attempts against in 9000 s on, 350 in 21000 s off: he allows fewer
    assert st["ca_rel"] == pytest.approx(-(100 / 9000 - 350 / 21000) * 3600)
    assert st["ca_rel"] > 0


def test_the_selke_has_a_third_model_and_fit_award_reports_all_three() -> None:
    assert set(af.FULL_EXTRA["selke"]) <= set(af.FEATURES["selke"])
    assert not set(af.FULL_EXTRA["selke"]) & set(af.BASE_FEATURES["selke"])
    feats = af.FEATURES["selke"]
    rng = np.random.default_rng(3)
    data = {}
    for k in range(6):
        X = rng.normal(size=(1, 12, len(feats)))
        # the winner is the one who allows the fewest attempts
        w = int(np.argmax(X[0, :, feats.index("ca_rel")]))
        v = np.full(12, 0.01); v[w] = 1.0; v /= v.sum()
        data[f"20{10 + k}20{11 + k}"] = (X, v)
    r = af.fit_award("selke", data)
    held = r["heldOut"]
    assert {"baseLoss", "extendedLoss", "fullLoss", "fullWinners"} <= set(held)
    assert r["variant"] in ("base", "extended", "full")
    if r["variant"] == "full":
        assert held["fullLoss"] < held["extendedLoss"] or held["fullLoss"] < held["baseLoss"]
    assert len(r["beta"]) == len(feats)


def test_the_selke_tracker_leans_on_the_model_more_than_the_other_awards() -> None:
    w = awards.SIM_WEIGHTS_BY_AWARD["selke"]
    assert sum(w.values()) == pytest.approx(1.0)
    assert w["model"] > awards.SIM_WEIGHTS["model"] and w["market"] < awards.SIM_WEIGHTS["market"]
    inputs = {"selke": {"odds": [dict(book="B", date="2026-11-27", lines=[
        dict(name="Ann Alpha", team="AAA", american=150), dict(name="Bo Beta", team="BBB", american=400)])]}}
    sim = {"selke": {"share": {awards.name_key("Ann Alpha"): 0.1, awards.name_key("Bo Beta"): 0.9}}}
    tr = awards.tracker("selke", inputs, [], {}, today=date(2026, 11, 29), sim=sim)
    assert tr["weights"]["model"] == pytest.approx(w["model"] / (w["model"] + w["market"]), abs=1e-3)
    assert tr["rows"][0]["name"] == "Bo Beta"


def _to_date_row(pid: int, name: str, gp: int, pts: int, wins: int, losses: int, sh: float) -> dict:
    return dict(playerId=pid, skaterFullName=name, positionCode="C", teamAbbrevs="AAA", gamesPlayed=gp, points=pts,
                plusMinus=3, timeOnIcePerGame=1100, shTimeOnIcePerGame=sh, ppTimeOnIcePerGame=60,
                totalFaceoffWins=wins, totalFaceoffLosses=losses, takeaways=10, giveaways=5)


def test_the_leader_record_rates_each_past_season_as_it_stood_and_checks_the_winner() -> None:
    skaters = {1: _to_date_row(1, "Two Way", 25, 20, 400, 200, 150),
               2: _to_date_row(2, "Scorer Only", 25, 35, 100, 250, 0),
               3: _to_date_row(3, "Depth Guy", 25, 8, 150, 150, 40),
               4: dict(_to_date_row(4, "Blue Liner", 25, 15, 0, 0, 120), positionCode="D")}
    rows = af.selke_rows_to_date(skaters, 25)
    assert {r["key"] for r in rows} == {awards.name_key(n) for n in ("Two Way", "Scorer Only", "Depth Guy")}
    two = next(r for r in rows if r["key"] == awards.name_key("Two Way"))
    assert two["faceoffs"] == pytest.approx(8.0) and two["pk"] == pytest.approx(2.5)
    assert two["toi_no_pp"] == pytest.approx(1100 / 60 - 1.0)
    assert np.isnan(two["defence"])  # MoneyPuck's on-ice numbers are whole seasons only
    voting = {"selke": {"20212022": [dict(player="Two Way", team="AAA", pos="C", votes=10),
                                     dict(player="Depth Guy", team="AAA", pos="C", votes=2)],
                        "20222023": [dict(player="Scorer Only", team="AAA", pos="C", votes=10)]}}
    to_date = {s: dict(date="2021-12-01", games=25, skaters=skaters) for s in ("20212022", "20222023")}
    rec = af.leader_record("selke", voting, to_date, af.DEFAULTS["selke"])
    assert rec["seasons"] == 2 and rec["leaderWon"] == 1 and rec["winnerTop3"] == 2
    assert af.leader_record("hart", voting, to_date, af.DEFAULTS["hart"]) is None
    note = awards._fit_note("selke", {"selke": dict(used="fitted", features=list(af.FEATURES["selke"]),
                                                    featuresUsed=list(af.FEATURES["selke"]), seasons=16,
                                                    firstSeason="20102011", lastSeason="20252026",
                                                    heldOut=dict(fittedWinners=9, defaultWinners=8),
                                                    leaderRecord=rec)})
    assert "went on to win 1 of 2 times" in note and "top three 2 of 2" in note
    assert "shifts started in his own end" in note


def test_the_date_at_a_number_of_games_is_found_by_halving(tmp_path: Path, monkeypatch) -> None:
    start = date(2021, 10, 12)

    def fake_get(url: str, dest: Path, *, required: bool, ttl_hours) -> bool:
        d = date.fromisoformat(url.rsplit("/", 1)[1])
        gp = max(0, (d - start).days) * 0.5
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps({"standings": [{"gamesPlayed": gp}, {"gamesPlayed": gp}]}))
        return True

    monkeypatch.setattr(fetch, "_get", fake_get)
    meta = {"20212022": dict(standingsStart="2021-10-12", standingsEnd="2022-04-29")}
    assert fetch.date_at_games(tmp_path, "20212022", 25, meta) == "2021-12-01"
    assert fetch.date_at_games(tmp_path, "20212022", 500, meta) is None
