"""Cooper, 2026-12-22: every top-six or PP1 skater with no point in his last 3
games for his club goes in the points parlay, beside each game's own leg."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from nhl_betting_lab.points_parlay import (
    Availability, build_points_parlay, player_key, pointless_streaks, reason_group, record_legs,
    render_section,
)
from nhl_betting_lab.reports.card_pricing import selection_key

NOW = datetime(2026, 12, 22, 20, 0, tzinfo=timezone.utc)
DAY = "2026-12-22"
START = "2026-12-23T00:07:00Z"


def _row(home, away, player, price):
    return {"home_team": home, "away_team": away, "player": player, "american_odds": price,
            "book": "Book", "market": "points", "selection": "over", "line": 0.5,
            "commence_time": START, "date": DAY}


def _frame():
    return pd.DataFrame([
        _row("Edmonton Oilers", "Seattle Kraken", "Leon Draisaitl", -170),
        _row("Edmonton Oilers", "Seattle Kraken", "Zach Hyman", 105),
        _row("Edmonton Oilers", "Seattle Kraken", "Jordan Eberle", 120),
        _row("Boston Bruins", "Toronto Maple Leafs", "David Pastrnak", -150),
    ])


def _probabilities(frame):
    chances = {"Leon Draisaitl": 0.70, "Zach Hyman": 0.45, "Jordan Eberle": 0.42,
               "David Pastrnak": 0.68}
    return {selection_key(r, market="points", selection="over", line=0.5): chances[r.player]
            for r in frame.itertuples()}


def _logs():
    rows = []
    for i, day in enumerate(["2026-12-15", "2026-12-17", "2026-12-19", "2026-12-20"]):
        rows.append({"player_id": 1, "player": "Zach Hyman", "role": "skater", "game_type": 2,
                     "date": day, "team": "EDM", "points": 1 if i == 0 else 0})
        rows.append({"player_id": 2, "player": "Jordan Eberle", "role": "skater", "game_type": 2,
                     "date": day, "team": "SEA", "points": 0 if i else 1})
        rows.append({"player_id": 3, "player": "Leon Draisaitl", "role": "skater", "game_type": 2,
                     "date": day, "team": "EDM", "points": 1})
    # A game tonight is never counted.
    rows.append({"player_id": 1, "player": "Zach Hyman", "role": "skater", "game_type": 2,
                 "date": DAY, "team": "EDM", "points": 2})
    return pd.DataFrame(rows)


def _availability():
    out = Availability()
    for name in ("Zach Hyman", "Leon Draisaitl"):
        out.top_six |= {player_key(name)}
    return out


def test_pointless_streaks_counts_the_last_three_games_before_tonight():
    streaks = pointless_streaks(_logs(), DAY)
    assert player_key("Zach Hyman") in streaks
    assert player_key("Jordan Eberle") in streaks
    assert player_key("Leon Draisaitl") not in streaks


def test_a_slumping_top_six_player_is_a_leg_beside_his_games_own_leg():
    frame = _frame()
    parlay = build_points_parlay(frame, _probabilities(frame), now=NOW, day=DAY,
                                 availability=_availability(), slumping=pointless_streaks(_logs(), DAY))
    players = {leg["player"]: leg for leg in parlay.legs}
    # Hyman is top six and pointless in 3; Eberle is pointless but not top six.
    assert set(players) == {"Leon Draisaitl", "Zach Hyman", "David Pastrnak"}
    assert reason_group(players["Zach Hyman"]["why"]) == "slump"
    assert "no point in 3" in players["Zach Hyman"]["why"]
    text = "\n".join(render_section(parlay, lambda row: "7:07 PM ET"))
    assert "Legs from the same game are not independent" in text


def test_without_the_lines_nobody_is_added():
    frame = _frame()
    parlay = build_points_parlay(frame, _probabilities(frame), now=NOW, day=DAY,
                                 slumping=pointless_streaks(_logs(), DAY))
    assert {leg["player"] for leg in parlay.legs} == {"Leon Draisaitl", "David Pastrnak"}


def test_a_day_already_recorded_takes_the_new_slump_legs(tmp_path):
    frame = _frame()
    plain = build_points_parlay(frame, _probabilities(frame), now=NOW, day=DAY)
    assert record_legs(tmp_path, DAY, plain.legs)
    assert not record_legs(tmp_path, DAY, plain.legs)
    slump = build_points_parlay(frame, _probabilities(frame), now=NOW, day=DAY,
                                availability=_availability(), slumping=pointless_streaks(_logs(), DAY))
    assert record_legs(tmp_path, DAY, slump.legs)
    held = pd.read_csv(tmp_path / "points_parlay" / f"{DAY}.csv")
    assert "Zach Hyman" in set(held["player"])
