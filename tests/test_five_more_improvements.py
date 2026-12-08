"""Cooper, 2026-12-08 ("all 5"): team form retested at lighter settings, a
faster scoring environment, the points parlay's -130 leg rule, self-learning
on the staked bets (checked, unchanged), and tonight at a glance on the
board."""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from nhl_betting_lab import scoring_env
from nhl_betting_lab.points_parlay import ONE_POINT_LONGEST, build_points_parlay
from nhl_betting_lab.reports.card_pricing import selection_key

ROOT = Path(__file__).resolve().parents[1]


def _rows(*players, home="New York Islanders", away="Edmonton Oilers"):
    return pd.DataFrame([
        {"home_team": home, "away_team": away, "player": name, "american_odds": price,
         "book": "Book", "market": "points", "selection": "over", "line": 0.5,
         "commence_time": "2026-12-09T00:10:00Z", "date": "2026-12-08"}
        for name, price in players
    ])


def _build(frame, chances):
    probs = {selection_key(r, market="points", selection="over", line=0.5): chances[r.player]
             for r in frame.itertuples()}
    now = datetime(2026, 12, 8, 15, 0, tzinfo=timezone.utc)
    return build_points_parlay(frame, probs, now=now, day="2026-12-08")


def test_a_leg_priced_minus_130_or_shorter_is_preferred():
    assert ONE_POINT_LONGEST == -130.0
    frame = _rows(("Long Shot", -110), ("Steady", -140))
    parlay = _build(frame, {"Long Shot": 0.72, "Steady": 0.62})
    assert [leg["player"] for leg in parlay.legs] == ["Steady"]


def test_a_game_with_no_short_leg_still_has_a_leg():
    frame = _rows(("A", -110), ("B", 105))
    parlay = _build(frame, {"A": 0.6, "B": 0.5})
    assert [leg["player"] for leg in parlay.legs] == ["A"]
    assert not parlay.missing_games


def test_the_scoring_environment_reacts_over_two_weeks():
    assert scoring_env.ENV_DAYS == 14
    assert scoring_env.ENV_SHRINKAGE_GAMES == 75


def test_layer_scoring_scores_lighter_team_form():
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_layer_scoring as ls

    assert ls.PARTIAL_LAYERS == {"form@0.5": ("form", 0.5), "form@0.25": ("form", 0.25)}


def test_the_board_carries_tonight_at_a_glance():
    sys.path.insert(0, str(ROOT / "web"))
    import smooth_pages

    text = (ROOT / "web" / "Board.dc.html").read_text(encoding="utf-8")
    patched = smooth_pages.patch("Board.dc.html", text)
    assert "Tonight at a glance" in patched
    assert "spots: ((gs) =>" in patched
    assert patched.count("{{ spots.show }}") == 1


def test_last_five_team_form_is_off_the_team_markets(tmp_path):
    import json

    from nhl_betting_lab.models.team_model import TeamModel, TeamRates
    from nhl_betting_lab.models.team_ratings import TEAM_FORM_LAYER_ON, apply_xg_ratings

    assert TEAM_FORM_LAYER_ON is False
    (tmp_path / "shadow_team_ratings.json").write_text(json.dumps({
        "variant": "xg_shooter_gsax", "last_game_date": "2026-12-07",
        "teams": {"AAA": {"attack": 1.1, "defence": 0.9}},
        "form": {"AAA": {"attack": 1.1, "defence": 0.9}}, "home_ice": {}}), encoding="utf-8")
    games = pd.DataFrame({"game_type": [2], "date": ["2026-12-07"]})
    model = TeamModel()
    model.teams = {"AAA": TeamRates(team="AAA", games=10, attack=1.0, defence=1.0)}
    kind, detail = apply_xg_ratings(model, games, tmp_path)
    assert kind == "xg" and "form off" in detail
    assert model.teams["AAA"].attack == 1.0 and model.teams["AAA"].defence == 1.0
