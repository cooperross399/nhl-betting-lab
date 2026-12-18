"""When the stats API refuses the season, names come from api-web.

From 2026-12-17 the NHL stats API answered the season being played with
HTTP 400 "Unsupported request (SEASON)" (Gameday Refresh runs 50258553359 and
50306440650, 2026-12-18). Rosters and boxscores still came back from
api-web, but the registry counted as an unreachable source, so every card
was degraded. The registry now falls back to the season's cached rosters and
each unnamed boxscore player's own page; with neither, the refusal stands.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from conftest import FakeResponse
from nhl_betting_lab.data import nhl_api

SEASON = 20262027


def _requester(landing: dict[int, dict]):
    asked: list[str] = []

    def request(url, params=None, timeout=None):
        asked.append(url)
        if "stats/rest" in url:
            return FakeResponse({"message": "Unsupported request (SEASON)"}, status_code=400)
        for player_id, page in landing.items():
            if f"/player/{player_id}/landing" in url:
                return FakeResponse(page)
        return FakeResponse({}, status_code=404)

    return request, asked


def _write(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload))


def _box(game_id: int, ids: list[int], goalie: int) -> dict:
    return {
        "id": game_id,
        "gameState": "OFF",
        "playerByGameStats": {
            "homeTeam": {"forwards": [{"playerId": i} for i in ids], "defense": [],
                         "goalies": [{"playerId": goalie}]},
            "awayTeam": {"forwards": [], "defense": [], "goalies": []},
        },
    }


def test_a_refused_season_is_named_from_rosters_and_player_pages(tmp_path):
    root = tmp_path / "nhl"
    _write(root / "roster" / f"TOR_{SEASON}.json", {
        "forwards": [{"id": 1, "firstName": {"default": "Auston"}, "lastName": {"default": "Matthews"},
                      "positionCode": "C"}],
        "defensemen": [],
        "goalies": [{"id": 3, "firstName": {"default": "Joseph"}, "lastName": {"default": "Woll"},
                     "positionCode": "G"}],
    })
    _write(root / "boxscore" / "2026020001.json", _box(2026020001, [1, 2], 3))
    request, asked = _requester({2: {"firstName": {"default": "Waived"},
                                      "lastName": {"default": "Winger"}, "position": "L"}})

    entry = nhl_api.fetch_player_registry(SEASON, requester=request, raw_dir=tmp_path)

    names = {row["playerId"]: row["fullName"] for row in entry.payload["skaters"] + entry.payload["goalies"]}
    assert names == {1: "Auston Matthews", 2: "Waived Winger", 3: "Joseph Woll"}
    assert entry.payload["source"] == "api-web"
    assert [row["playerId"] for row in entry.payload["goalies"]] == [3]
    # Only the player no roster names is looked up on his own page.
    assert sum("/landing" in url for url in asked) == 1
    assert json.loads(entry.path.read_text())["source"] == "api-web"


def test_a_fallback_never_unnames_a_cached_player(tmp_path):
    root = tmp_path / "nhl"
    _write(root / "registry" / f"{SEASON}.json", {
        "seasonId": SEASON, "fetched_at": "2026-12-10T12:00:00+00:00",
        "skaters": [{"playerId": 9, "fullName": "Earlier Name", "positionCode": "C"}], "goalies": [],
    })
    _write(root / "roster" / f"TOR_{SEASON}.json", {
        "forwards": [{"id": 1, "firstName": {"default": "A"}, "lastName": {"default": "B"}}],
        "defensemen": [], "goalies": [],
    })
    _write(root / "boxscore" / "2026020001.json", _box(2026020001, [1, 9], 3))
    request, asked = _requester({})

    entry = nhl_api.fetch_player_registry(SEASON, requester=request, raw_dir=tmp_path)

    names = {row["playerId"]: row["fullName"] for row in entry.payload["skaters"]}
    assert names == {1: "A B", 9: "Earlier Name"}
    # 9 is already named; 3 (goalie) is looked up and fails quietly.
    assert [url for url in asked if "/landing" in url] == [f"{nhl_api.API_BASE_URL}/v1/player/3/landing"]


def test_with_no_roster_the_refusal_stands(tmp_path):
    request, _ = _requester({})
    with pytest.raises(nhl_api.NhlApiError, match="400"):
        nhl_api.fetch_player_registry(SEASON, requester=request, raw_dir=tmp_path)
    assert not (tmp_path / "nhl" / "registry" / f"{SEASON}.json").exists()
