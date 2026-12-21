"""Season Sim reads api-web's club stats when the stats API refuses a season.

From 2026-12-17 the NHL stats API answered every season-filtered summary with
400 "Unsupported request (SEASON)", closed seasons included, and every Season
Sim run failed on the 2025-26 skater summary (run 50807499991).
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))

from season_sim import fetch  # noqa: E402
from season_sim.model import role_prior  # noqa: E402


def _skater(pid, first, last, pos, gp, g, a, toi, pm=0, pim=2, fo=None):
    row = {"playerId": pid, "firstName": {"default": first}, "lastName": {"default": last},
           "positionCode": pos, "gamesPlayed": gp, "goals": g, "assists": a, "points": g + a,
           "plusMinus": pm, "penaltyMinutes": pim, "shots": 3 * gp, "avgTimeOnIcePerGame": toi}
    if fo is not None:
        row["faceoffWinPctg"] = fo
    return row


def _goalie(pid, first, last, gp, gs, w, sa, ga):
    return {"playerId": pid, "firstName": {"default": first}, "lastName": {"default": last},
            "gamesPlayed": gp, "gamesStarted": gs, "wins": w, "losses": gs - w, "overtimeLosses": 1,
            "shotsAgainst": sa, "goalsAgainst": ga, "saves": sa - ga, "shutouts": 0, "timeOnIce": gp * 3600}


def _club(team):
    """Two clubs; Mover (3) was traded from AAA to BBB."""
    if team == "AAA":
        return {"skaters": [_skater(1, "Ann", "Alpha", "C", 30, 10, 20, 1200, pm=5, fo=0.55),
                            _skater(3, "Mo", "Mover", "D", 20, 2, 8, 1500, pm=-3)],
                "goalies": [_goalie(9, "Gus", "Goalie", 20, 18, 10, 500, 40)]}
    return {"skaters": [_skater(2, "Bob", "Beta", "L", 30, 5, 5, 900),
                        _skater(3, "Mo", "Mover", "D", 10, 1, 1, 1200, pm=2)],
            "goalies": [_goalie(9, "Gus", "Goalie", 10, 10, 6, 300, 20)]}


def _getter(answers, asked=None):
    def get(url, dest, *, required, ttl_hours):
        if asked is not None:
            asked.append(url)
        team = url.split("/club-stats/")[1].split("/")[0]
        if team not in answers:
            return False
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(answers[team]))
        return True
    return get


def test_a_traded_player_is_one_row_as_the_summary_has_him():
    out = fetch.merge_club_stats({"AAA": _club("AAA"), "BBB": _club("BBB")})
    sk = {q["playerId"]: q for q in out["skaters"]}
    mo = sk[3]
    assert mo["skaterFullName"] == "Mo Mover" and mo["positionCode"] == "D"
    assert mo["teamAbbrevs"] == "AAA,BBB"
    assert (mo["gamesPlayed"], mo["goals"], mo["assists"], mo["points"], mo["plusMinus"]) == (30, 3, 9, 12, -1)
    # ice time weighted by games: (20*1500 + 10*1200) / 30 seconds
    assert mo["timeOnIcePerGame"] == pytest.approx(1400.0)
    assert sk[1]["faceoffWinPct"] == pytest.approx(0.55)
    assert sk[2]["faceoffWinPct"] is None
    g = out["goalies"][0]
    assert g["goalieFullName"] == "Gus Goalie" and g["teamAbbrevs"] == "AAA,BBB"
    assert (g["gamesPlayed"], g["gamesStarted"], g["wins"], g["otLosses"]) == (30, 28, 16, 2)
    assert (g["shotsAgainst"], g["saves"]) == (800, 740)
    assert g["savePct"] == pytest.approx(740 / 800)


def test_rows_carry_every_field_the_sim_reads():
    out = fetch.merge_club_stats({"AAA": _club("AAA"), "BBB": _club("BBB")})
    for q in out["skaters"]:
        for key in ("playerId", "skaterFullName", "positionCode", "gamesPlayed", "goals", "assists", "points",
                    "timeOnIcePerGame", "penaltyMinutes", "plusMinus", "faceoffWinPct", "teamAbbrevs"):
            assert key in q
    for g in out["goalies"]:
        for key in ("playerId", "goalieFullName", "gamesPlayed", "gamesStarted", "wins", "losses", "otLosses",
                    "savePct", "saves", "shotsAgainst", "teamAbbrevs"):
            assert key in g


def test_saves_are_shots_less_goals_when_the_answer_omits_them():
    club = _club("AAA")
    del club["goalies"][0]["saves"]
    g = fetch.merge_club_stats({"AAA": club})["goalies"][0]
    assert g["saves"] == 460


def test_a_role_prior_fits_on_api_web_rows():
    skaters = []
    for i in range(40):
        skaters.append(_skater(100 + i, "F", str(i), "C", 60, 10, 15, 1000 + 30 * (i % 5)))
        skaters.append(_skater(200 + i, "D", str(i), "D", 60, 3, 15, 1300 + 30 * (i % 5)))
    rows = fetch.merge_club_stats({"AAA": {"skaters": skaters}})["skaters"]
    prior = role_prior(rows)
    assert prior["F"] and prior["D"]


def test_a_refused_season_falls_back_and_later_seasons_skip_the_stats_api(tmp_path, capsys):
    stats_asked = []

    def refused_stats(url, dest, *, closed, ttl_hours):
        stats_asked.append(url)
        if closed:
            raise fetch.FetchError(f"{url}: 400 Client Error: Bad Request")
        return False

    refused = {}
    clubs = lambda: ["AAA", "BBB"]  # noqa: E731
    club = lambda cache, season, teams, **kw: fetch.club_stats_summaries(  # noqa: E731
        cache, season, teams, get=_getter({"AAA": _club("AAA"), "BBB": _club("BBB")}), **kw)
    now = fetch.season_summaries(tmp_path, "20262027", closed=False, ttl_hours=6, teams=clubs, refused=refused,
                                 get_stats=refused_stats, club_stats=club)
    assert len(now["skaters"]) == 3 and len(now["goalies"]) == 1
    assert len(stats_asked) == 1  # the goalie summary skipped the refused API
    before = fetch.season_summaries(tmp_path, "20252026", closed=True, ttl_hours=None, teams=clubs,
                                    refused=refused, get_stats=refused_stats, club_stats=club)
    assert len(before["skaters"]) == 3
    assert len(stats_asked) == 1
    written = json.loads((tmp_path / "skaters_20252026.json").read_text())
    assert written["source"] == "api-web club-stats" and written["total"] == 3
    assert fetch.stats_file_complete(tmp_path / "skaters_20252026.json")
    out = capsys.readouterr().out
    assert "::warning::" in out and "api-web club-stats" in out


def test_the_stats_api_stays_the_first_source(tmp_path):
    def stats(url, dest, *, closed, ttl_hours):
        dest.write_text(json.dumps({"data": [{"playerId": 1, "skaterFullName": "A B"}], "total": 1}))
        return True

    def club(*a, **k):
        raise AssertionError("api-web asked while the stats API answered")

    got = fetch.season_summaries(tmp_path, "20252026", closed=True, ttl_hours=None, teams=lambda: ["AAA"],
                                 refused={}, get_stats=stats, club_stats=club)
    assert got["skaters"] == [{"playerId": 1, "skaterFullName": "A B"}]


def test_a_closed_season_reads_the_cached_award_history_first(tmp_path):
    hist = tmp_path / "history"
    hist.mkdir()
    for kind in ("skaters", "goalies"):
        (hist / f"{kind}_20252026.json").write_text(json.dumps({"data": [{"playerId": 7}], "total": 1}))

    def stats(url, dest, *, closed, ttl_hours):
        raise fetch.FetchError("400")

    def club(*a, **k):
        raise AssertionError("api-web asked while the history held the season")

    got = fetch.season_summaries(tmp_path, "20252026", closed=True, ttl_hours=None, teams=lambda: ["AAA"],
                                 refused={}, get_stats=stats, club_stats=club)
    assert got == {"skaters": [{"playerId": 7}], "goalies": [{"playerId": 7}]}


def test_a_closed_season_missing_a_club_fails_by_name(tmp_path):
    with pytest.raises(fetch.FetchError, match="BBB"):
        fetch.club_stats_summaries(tmp_path, "20252026", ["AAA", "BBB"], closed=True, ttl_hours=None,
                                   get=_getter({"AAA": _club("AAA")}))


def test_the_season_being_played_keeps_the_clubs_it_got(tmp_path, capsys):
    out = fetch.club_stats_summaries(tmp_path, "20262027", ["AAA", "BBB"], closed=False, ttl_hours=6,
                                     get=_getter({"AAA": _club("AAA")}))
    assert {q["playerId"] for q in out["skaters"]} == {1, 3}
    assert "::warning::" in capsys.readouterr().out


def test_the_club_stats_url_is_api_webs(tmp_path):
    asked = []
    fetch.club_stats_summaries(tmp_path, "20252026", ["TOR"], closed=True, ttl_hours=None,
                               get=_getter({"TOR": _club("AAA")}, asked))
    assert asked == ["https://api-web.nhle.com/v1/club-stats/TOR/20252026/2"]
