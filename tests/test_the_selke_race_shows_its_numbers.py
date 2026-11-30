"""The Selke race shows each player's numbers this season (Cooper, 2026-11-30).

Cooper asked for the stats behind the Selke race on the site "so people can
see why a certain player is leading". These tests hold, with no network:

* a Selke row carries that player's numbers this season alone (not blended
  with last season), his voting record, and each number's rank among the
  players listed; no other award carries them;
* the Season page turns them into one plain line under the name, starring a
  top-3 number, and says hits and blocks are not counted by the model.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from test_season_award_trackers import PLAYOFF, _awards, _inputs
from test_season_playoffs_and_trophies import _render
from test_the_season_page_is_a_projection import _load_builder, _synthetic_model


def _stats(pm: int, ca: float, pk: float) -> dict:
    season = dict(defence=0.02, ca_rel=ca, pk=pk, pk_share=pk / 19, toi_no_pp=16.0, dzone=0.3, puck=-0.4,
                  hits=1.1, blocks=0.5)
    # The blended rates differ, so the row must read this season's own.
    return dict(gp=25, season_rates=season, defence=-1.0, ca_rel=-50.0, pk=9.0,
                now=dict(gp=25, pm=pm, toi=19.0, p=10))


PLAYERS = [
    dict(name="Ann Alpha", pos="C", team="AAA", p=60.0, stats=_stats(20, 8.0, 1.0)),
    dict(name="Bo Beta", pos="C", team="BBB", p=50.0, stats=_stats(5, -2.0, 2.0)),
    dict(name="Cy Gamma", pos="C", team="CCC", p=40.0, stats=_stats(-3, 1.0, 0.2)),
]


def test_selke_rows_carry_this_seasons_numbers_and_ranks() -> None:
    awards = _awards()
    record = {"selke": {awards.name_key("Bo Beta"): dict(prior_vote=0.335, won_last=1.0, times_won=1.0,
                                                          vote_years3=3.0)}}
    out = awards.trackers(_inputs(), PLAYERS, PLAYOFF, today=date(2026, 10, 26), vote_record=record)
    rows = {r["name"]: r for r in out["selke"]["rows"]}
    ann, bo = rows["Ann Alpha"]["selkeStats"], rows["Bo Beta"]["selkeStats"]
    assert ann["plusMinus"] == 20 and ann["shotsAgainst"] == 8.0 and ann["pkMin"] == 1.0
    assert ann["goalsPrevented"] == round(0.02 * 82, 1) and ann["hits"] == 1.1 and ann["blocks"] == 0.5
    assert ann["ranks"]["plusMinus"] == 1 and ann["ranks"]["shotsAgainst"] == 1 and bo["ranks"]["pkMin"] == 1
    assert bo["wonLast"] and bo["timesWon"] == 1 and bo["lastVote"] == 0.335 and ann["timesWon"] == 0
    assert all("selkeStats" not in r for a in ("hart", "norris") for r in out[a]["rows"])


def test_the_page_prints_the_numbers_under_each_name(tmp_path: Path) -> None:
    builder = _load_builder()
    from season_sim.simulate import simulate  # noqa: PLC0415

    awards = _awards()
    model = _synthetic_model(played_rounds=2)
    site = builder.compose(model, simulate(model, sims=200, seed=4), {"asOf": "2026-11-01"}, {},
                           generated_at="2026-11-01T14:00:00+00:00", award_inputs=_inputs(day="2026-10-30"))
    rows = site["trophies"]["voted"]["selke"]["rows"]
    for i, r in enumerate(rows):
        r["selkeStats"] = awards.selke_numbers(PLAYERS[i % 3], {"prior_vote": 0.02} if i == 0 else None)
    awards._rank_shown(rows)
    vals = _render(site, tmp_path)
    selke = next(v for v in vals["voted"] if v["key"] == "selke")
    first = selke["rows"][0]
    assert first["hasStats"] and first["stats"].startswith("This season (25 games): ")
    assert "plus-minus" in first["stats"] and "killing penalties" in first["stats"] and "★" in first["stats"]
    assert "2% of last season's vote" in first["stats"]
    assert "Hits and blocks are shown for interest" in selke["how"]
    hart = next(v for v in vals["voted"] if v["key"] == "hart")
    assert not any(r["hasStats"] for r in hart["rows"]) and "Hits and blocks" not in hart["how"]
