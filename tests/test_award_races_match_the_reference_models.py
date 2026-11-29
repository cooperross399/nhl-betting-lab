"""The award races read what the reference site's award models read.

Cooper (2026-11-29): "how can we improve the award projections to be as good
as PostHockey's?" Its award models put goalies in the Hart race, remember a
candidate's longer voting record, and read plus-minus, assists, faceoff
volume and penalty-kill share. Each award is now fitted with and without
those, and the extended model is used only when it predicts held-out
ballots better.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "web"))

from season_sim import award_fit as af  # noqa: E402
from season_sim.awards import award_stats, name_key, simulated_shares, why_line  # noqa: E402
from season_sim.model import is_rookie  # noqa: E402


def _b(player: str, votes: int) -> dict:
    return dict(player=player, team="TOT", pos="C", votes=votes)


def test_the_voting_record_reads_five_seasons_back_and_counts_wins() -> None:
    by = {
        "20202021": [_b("A", 100), _b("B", 50)],
        "20212022": [_b("B", 100), _b("A", 20)],
        "20222023": [_b("A", 90), _b("C", 10)],
        "20232024": [_b("A", 60), _b("B", 40)],
        "20242025": [_b("C", 70), _b("A", 30)],
    }
    rec = af.vote_history(by, "20252026")
    a, b, c = rec[name_key("A")], rec[name_key("B")], rec[name_key("C")]
    assert a["prior_vote"] == pytest.approx(0.3) and c["won_last"] == 1.0 and a["won_last"] == 0.0
    # Two to five seasons back: 0.6, 0.9, 20/120, 100/150, over four.
    assert a["prior_vote_2_5"] == pytest.approx((0.6 + 0.9 + 20 / 120 + 100 / 150) / 4)
    assert a["vote_years3"] == 3.0 and b["vote_years3"] == 1.0
    assert a["times_won"] == 3.0 and b["times_won"] == 1.0 and c["times_won"] == 1.0
    # Nothing after the season is read.
    assert af.vote_history(by, "20212022")[name_key("A")]["times_won"] == 1.0


def test_every_award_but_the_calder_reads_the_longer_record_and_the_base_is_kept() -> None:
    for award, feats in af.FEATURES.items():
        assert len(af.DEFAULTS[award]) == len(feats)
        assert set(af.BASE_FEATURES[award]) <= set(feats)
        if award != "calder":
            assert set(af.HISTORY) <= set(feats), award
    assert {"goalie", "g_wins", "g_gsax", "g_sv"} <= set(af.FEATURES["hart"])
    assert {"assists_pg", "plus_minus"} <= set(af.FEATURES["norris"])
    assert {"plus_minus", "fo_taken", "pk_share"} <= set(af.FEATURES["selke"])
    # The old weights are what they were; a new feature starts at zero.
    assert af.DEFAULTS["hart"][:7] == (6.0, np.log(4.0), 0.0, 0.0, 0.0, 0.0, 0.0)
    assert af.DEFAULTS["hart"][af.FEATURES["hart"].index("goalie")] == af.GOALIE_DEFAULT
    assert af.DEFAULTS["selke"][af.FEATURES["selke"].index("pk_share")] == 0.0


def test_weights_recorded_before_the_new_features_land_on_the_right_ones() -> None:
    old = dict(used="fitted", beta=[5.0, 1.0, 0.5, 0.2, 2.0, 0.1, 0.3],
               features=["points_vs_leader", "playoffs", "games", "defenseman", "team_lead", "team_pct", "prior_vote"])
    got = af.params({"hart": old})["hart"]
    assert got[:7] == tuple(old["beta"])
    assert got[af.FEATURES["hart"].index("goalie")] == af.GOALIE_DEFAULT


def test_a_goalie_is_rated_on_his_own_numbers_in_the_hart() -> None:
    cols = dict(points=[100.0, 80.0, np.nan, np.nan], games=[1.0, 1.0, 0.8, 0.8], berth=[1.0, 1.0, 1.0, 1.0],
                d=[0.0, 0.0, 0.0, 0.0], g=[0.0, 0.0, 1.0, 1.0], wins=[np.nan, np.nan, 45.0, 30.0],
                gsax=[np.nan, np.nan, 0.5, -0.1], sv=[np.nan, np.nan, 0.925, 0.900])
    X = af.design("hart", cols)[0]
    f = af.FEATURES["hart"]
    # A goalie's (missing) points never make him the leader; the skaters' leader is the leader.
    assert X[2, f.index("points_vs_leader")] == 0.0 and X[0, f.index("points_vs_leader")] == 0.0
    assert X[1, f.index("points_vs_leader")] == pytest.approx(np.log(0.8))
    assert X[2, f.index("g_wins")] > 0 > X[3, f.index("g_wins")] and X[0, f.index("g_wins")] == 0.0
    beta = np.array(af.DEFAULTS["hart"])
    beta[f.index("g_wins")] = 2.0
    s = af.shares(X[None], beta)[0]
    assert s[2] > s[3] and s[0] > s[2]


def _season(rng, y: int, *, goalie_wins_matter: bool) -> tuple[dict, list[dict]]:
    s = f"{y}{y + 1}"
    sk = [dict(playerId=y * 1000 + i, skaterFullName=f"Skater {y} {i}", teamAbbrevs=f"T{i % 32}",
               positionCode="C", gamesPlayed=80, points=int(rng.gamma(2, 15)), goals=10, assists=10,
               plusMinus=0, timeOnIcePerGame=1000) for i in range(120)]
    gl = [dict(playerId=y * 1000 + 500 + i, goalieFullName=f"Goalie {y} {i}", teamAbbrevs=f"T{i}",
               gamesStarted=60, wins=int(rng.integers(20, 50)), savePct=0.91) for i in range(32)]
    hist = dict(season=s, skaters=sk, goalies=gl, born={}, prior_gp={}, berths={f"T{t}": t < 16 for t in range(32)},
                games=82, moneypuck=None, goalie_mp=None)
    best_sk = max(sk, key=lambda q: q["points"])
    best_g = max(gl, key=lambda g: g["wins"])
    ballots = [dict(player=best_sk["skaterFullName"], team="TOT", pos="C", votes=1000),
               dict(player=best_g["goalieFullName"], team="TOT", pos="G", votes=900 if goalie_wins_matter else 50)]
    return hist, ballots


def test_hart_ballots_for_goalies_are_matched_and_the_fit_learns_wins() -> None:
    rng = np.random.default_rng(7)
    hist, voting = {}, {"hart": {}}
    for y in range(2010, 2020):
        h, b = _season(rng, y, goalie_wins_matter=True)
        hist[h["season"]] = h
        voting["hart"][h["season"]] = b
    fields = af.season_fields(next(iter(hist.values())), award_stats, is_rookie)
    assert sum(r.get("g", 0) for r in fields["hart"]) == 32
    report = af.fit_all(voting, hist, award_stats, is_rookie)["hart"]
    assert report["ballotNamesUnmatched"] == 0
    assert report["variant"] in ("base", "extended") and report["featuresUsed"]
    held = report["heldOut"]
    assert {"baseLoss", "extendedLoss", "baseWinners", "extendedWinners"} <= set(held)
    if report["variant"] == "extended":
        assert held["extendedLoss"] < held["baseLoss"] and held["extendedWinners"] >= held["baseWinners"]
    else:
        assert held["fittedLoss"] == held["baseLoss"]
    if report["variant"] == "extended":
        assert report["beta"][af.FEATURES["hart"].index("g_wins")] > 0


def test_the_simulated_hart_rates_starting_goalies() -> None:
    from season_sim.simulate import simulate  # noqa: PLC0415
    from test_the_season_page_is_a_projection import _synthetic_model  # noqa: PLC0415

    model = _synthetic_model(played_rounds=2)
    result = simulate(model, sims=200, seed=5)
    hart = simulated_shares(model, result)["hart"]
    goalies = [g for g in result.get("goalies") or [] if g.get("share", 0) >= af.HART_GOALIE_SHARE]
    if not goalies:
        pytest.fail("the synthetic season has no starting goalie to rate")
    keys = {name_key(g["name"]) for g in goalies}
    assert keys & set(hart["share"])
    assert sum(hart["share"].values()) == pytest.approx(1.0, abs=1e-6)
    line = why_line("hart", None, dict(now=dict(gs=20, w=14, sv=0.921)), mates=[], playoff=0.8, games=82)
    assert line.startswith("goalie: 14 wins in 20 starts") and "80% to make the playoffs" in line


def test_the_vezina_field_is_rated_on_goalie_numbers_even_though_its_rows_are_goalies() -> None:
    cols = dict(wins=[45.0, 30.0, 20.0], gsax=[0.5, 0.0, -0.3], sv=[0.925, 0.910, 0.900], games=[0.8, 0.7, 0.6],
                g=[1.0, 1.0, 1.0])
    X = af.design("vezina", cols)[0]
    assert X[0, af.FEATURES["vezina"].index("wins")] > 0 > X[2, af.FEATURES["vezina"].index("wins")]
