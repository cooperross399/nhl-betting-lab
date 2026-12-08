"""Cooper, 2026-12-08: "see i meant like team lines like for playing like Line 1
thru Line 4, the D pairs, and powerplay pairings".

`build_site_json.read_lineups` reads tonight's newest Daily Faceoff capture
(`data/processed/line_combinations/<day>.csv`) into each club's forward lines,
D pairs, power-play units and who is out; a player Cooper reports out is off
the lines. The board carries it as `games[].lineup`, the game page shows it
under "Lines tonight", and Publish Site captures the lines on every build.
"""

from __future__ import annotations

import csv
import importlib.util
from datetime import date
from pathlib import Path

import yaml

from nhl_betting_lab.config import PROJECT_ROOT


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bsj = _load("bsj_team_lines", "web/build_site_json.py")
DAY = date(2026, 12, 8)
FIELDS = ("team_abbreviation", "team_name", "player", "group_identifier", "position_identifier",
          "injury_status", "game_time_decision", "retrieved_at")


def _write(tmp: Path, rows: list[tuple]) -> Path:
    path = tmp / "line_combinations" / f"{DAY.isoformat()}.csv"
    path.parent.mkdir(parents=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows(rows)
    return tmp


OLD, NEW = "2026-12-08T15:00:00+00:00", "2026-12-08T19:30:00+00:00"
TBL = "Tampa Bay Lightning"
ROWS = [
    # An older read of the page, superseded by the newer one below.
    ("TBL", TBL, "Old Name", "f1", "c", "", "False", OLD),
    ("TBL", TBL, "Jake Guentzel", "f1", "rw", "", "False", NEW),
    ("TBL", TBL, "Brayden Point", "f1", "c", "", "False", NEW),
    ("TBL", TBL, "Brandon Hagel", "f1", "lw", "", "False", NEW),
    ("TBL", TBL, "Yanni Gourde", "f2", "c", "", "True", NEW),
    ("TBL", TBL, "Darren Raddysh", "d1", "rd", "", "False", NEW),
    ("TBL", TBL, "J.J. Moser", "d1", "ld", "", "False", NEW),
    ("TBL", TBL, "Jake Guentzel", "pp1", "sk1", "", "False", NEW),
    ("TBL", TBL, "Brayden Point", "pp1", "sk2", "", "False", NEW),
    ("TBL", TBL, "Nikita Kucherov", "ir", "rw", "ir", "False", NEW),
]


def test_each_club_reads_left_to_right_from_the_newest_capture(tmp_path) -> None:
    lineups = bsj.read_lineups(_write(tmp_path, ROWS), DAY)
    tbl = lineups["TBL"]
    assert tbl["updatedAt"] == NEW
    assert tbl["forwards"][0] == ["Brandon Hagel", "Brayden Point", "Jake Guentzel"]
    assert tbl["forwards"][1] == ["Yanni Gourde"]
    assert tbl["defence"] == [["J.J. Moser", "Darren Raddysh"]]
    assert tbl["powerPlay"] == [["Jake Guentzel", "Brayden Point"]]
    assert {"name": "Nikita Kucherov", "status": "IR"} in tbl["out"]
    assert {"name": "Yanni Gourde", "status": "Game-time decision"} in tbl["out"]
    assert "Old Name" not in str(tbl)


def test_a_player_cooper_reports_out_is_off_the_lines(tmp_path) -> None:
    lineups = bsj.read_lineups(_write(tmp_path, ROWS), DAY, {bsj._name_key("Brandon Hagel")})
    tbl = lineups["TBL"]
    assert "Brandon Hagel" not in tbl["forwards"][0]
    assert {"name": "Brandon Hagel", "status": "Out"} in tbl["out"]


def test_reported_out_reads_the_days_names(tmp_path) -> None:
    path = tmp_path / "data" / "points_parlay" / "out.csv"
    path.parent.mkdir(parents=True)
    path.write_text("date,player,reason\n2026-12-08,Brandon Hagel,x\n2026-12-07,Victor Hedman,x\n", encoding="utf-8")
    assert bsj.reported_out_names(tmp_path, DAY) == {"brandonhagel"}


def test_no_capture_is_no_lineup(tmp_path) -> None:
    assert bsj.read_lineups(tmp_path, DAY) == {}


def test_the_game_page_shows_lines_tonight() -> None:
    page = (PROJECT_ROOT / "web" / "Game.dc.html").read_text(encoding="utf-8")
    assert "Lines tonight" in page and "{{ lineupNote }}" in page
    assert "g.lineup" in page and "lineupSides" in page


def test_publish_site_captures_the_lines_before_the_board() -> None:
    flow = yaml.safe_load((PROJECT_ROOT / ".github" / "workflows" / "publish-site.yml").read_text(encoding="utf-8"))
    steps = [s for job in flow["jobs"].values() for s in job.get("steps", [])]
    names = [s.get("name", "") for s in steps]
    capture = names.index("Capture tonight's team lines for the game pages")
    assert "capture_line_combinations.py" in steps[capture]["run"]
    assert steps[capture].get("continue-on-error") is True
    assert capture < names.index("Build today's board and yesterday's results")
