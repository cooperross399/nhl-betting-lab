"""Publish Site refreshes the public site at 7:00 AM New York every day.

Cooper asked on 2026-11-01. Cron reads UTC, so two crons are scheduled, one
for each New York offset, and the `when` job keeps exactly one of them: the
one that lands at 7 AM given whether New York is on daylight time at the
slot. GitHub starts this repository's scheduled runs hours late (the first
crons written at 10:55 and 11:55 UTC had not started by 12:34 UTC on
2026-11-02), so each cron fires eight hours before its slot and the `wait`
jobs hold the run until it, as Gameday Refresh does. These tests replay the
gate under both offsets and check the wait lands on the slot.
"""

from __future__ import annotations

import importlib.util
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "publish-site.yml"
EDT_CRON = "55 2 * * *"
EST_CRON = "55 3 * * *"
EDT_PRIMARY = "55 23 * * *"
EST_PRIMARY = "55 0 * * *"
# The 3 AM New York slot (2026-11-27), primaries and backups.
EDT_THREE = ("0 20 * * *", "0 23 * * *")
EST_THREE = ("0 21 * * *", "0 0 * * *")


def _workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _gate_script() -> str:
    steps = _workflow()["jobs"]["when"]["steps"]
    (step,) = [s for s in steps if s.get("id") == "clock"]
    return step["run"]


def _decide(tmp_path: Path, schedule: str, offset: str) -> dict[str, str]:
    # `date` is stubbed so the test does not depend on today's offset.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / "date"
    stub.write_text(f"#!/bin/sh\necho '{offset}'\n", encoding="utf-8")
    stub.chmod(0o755)
    out = tmp_path / "out"
    out.write_text("", encoding="utf-8")
    subprocess.run(
        ["bash", "-e", "-c", _gate_script()],
        env={"PATH": f"{bin_dir}:/usr/bin:/bin", "SCHEDULE": schedule, "GITHUB_OUTPUT": str(out)},
        check=True,
    )
    return dict(line.split("=", 1) for line in out.read_text(encoding="utf-8").split())


def test_both_seven_am_crons_are_scheduled_beside_the_existing_one() -> None:
    on = _workflow().get("on", _workflow().get(True))
    crons = [c["cron"] for c in on["schedule"]]
    assert crons == ["45 14 * * *", EDT_CRON, EST_CRON, EDT_PRIMARY, EST_PRIMARY,
                     EDT_THREE[0], EST_THREE[0], EDT_THREE[1], EST_THREE[1]]
    assert "workflow_run" in on and "workflow_dispatch" in on


@pytest.mark.parametrize(
    "offset, publishes",
    [("-0400", (EDT_CRON, EDT_PRIMARY, *EDT_THREE)), ("-0500", (EST_CRON, EST_PRIMARY, *EST_THREE))],
)
def test_exactly_one_morning_slot_publishes_on_each_offset(tmp_path: Path, offset: str, publishes: tuple) -> None:
    # Each slot has an eleven-hour primary and an eight-hour backup.
    for cron in (EDT_CRON, EST_CRON, EDT_PRIMARY, EST_PRIMARY, *EDT_THREE, *EST_THREE):
        decided = _decide(tmp_path, cron, offset)
        if cron in publishes:
            assert decided == {"go": "true", "hold": "true"}, (cron, offset)
        else:
            assert decided == {"go": "false", "hold": "false"}, (cron, offset)


@pytest.mark.parametrize("schedule", ["45 14 * * *", ""])
def test_every_other_trigger_publishes_without_waiting(tmp_path: Path, schedule: str) -> None:
    # The 14:45 cron, and the empty schedule of a workflow_run or a dispatch.
    for offset in ("-0400", "-0500"):
        assert _decide(tmp_path, schedule, offset) == {"go": "true", "hold": "false"}


def test_the_gate_reads_new_yorks_offset_at_the_slot_not_at_the_fire() -> None:
    # A cron that fires before a daylight saving change publishes after it.
    script = _gate_script()
    assert 'date -d "$slot UTC" +%z' in script
    assert '"55 2 * * *") want="-0400"; slot="10:55"' in script
    assert '"55 3 * * *") want="-0500"; slot="11:55"' in script
    assert '"55 23 * * *") want="-0400"; slot="10:55"' in script
    assert '"55 0 * * *") want="-0500"; slot="11:55"' in script
    assert '"0 20 * * *") want="-0400"; slot="07:00"' in script
    assert '"0 21 * * *") want="-0500"; slot="08:00"' in script


def _wait_for_round():
    path = ROOT / "scripts" / "wait_for_round.py"
    spec = importlib.util.spec_from_file_location("_wait_for_round_site", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("cron, slot", [(EDT_CRON, (10, 55)), (EST_CRON, (11, 55))])
def test_the_wait_ends_at_the_slot_the_gate_names(cron: str, slot: tuple[int, int]) -> None:
    started = datetime(2026, 11, 2, 7, 13, tzinfo=timezone.utc)  # four hours late
    target = _wait_for_round().round_for(cron, started)
    assert (target.hour, target.minute) == slot
    assert target.date() == started.date()


@pytest.mark.parametrize("cron, started, slot", [
    # The EDT primary fires at 23:55 the evening before; started 8 h late.
    (EDT_PRIMARY, datetime(2026, 11, 3, 7, 55, tzinfo=timezone.utc), datetime(2026, 11, 3, 10, 55, tzinfo=timezone.utc)),
    # The EST primary fires at 00:55; started on time and 8 h late.
    (EST_PRIMARY, datetime(2026, 11, 12, 0, 56, tzinfo=timezone.utc), datetime(2026, 11, 12, 11, 55, tzinfo=timezone.utc)),
    (EST_PRIMARY, datetime(2026, 11, 12, 8, 58, tzinfo=timezone.utc), datetime(2026, 11, 12, 11, 55, tzinfo=timezone.utc)),
    # The 3 AM slot: 07:00 UTC in EDT, 08:00 UTC in EST.
    ("0 20 * * *", datetime(2027, 4, 1, 3, 30, tzinfo=timezone.utc), datetime(2027, 4, 1, 7, 0, tzinfo=timezone.utc)),
    ("0 21 * * *", datetime(2026, 11, 27, 21, 1, tzinfo=timezone.utc), datetime(2026, 11, 28, 8, 0, tzinfo=timezone.utc)),
    ("0 0 * * *", datetime(2026, 11, 28, 2, 0, tzinfo=timezone.utc), datetime(2026, 11, 28, 8, 0, tzinfo=timezone.utc)),
])
def test_the_eleven_hour_primaries_wait_for_the_same_slot(cron: str, started: datetime, slot: datetime) -> None:
    wfr = _wait_for_round()
    assert wfr.round_for(cron, started) == slot
    # Two wait legs of 340 minutes cover the longest lead.
    assert timedelta(minutes=2 * 340) >= wfr.MAX_LEAD


def test_only_the_publishing_morning_run_waits_and_nothing_cancels_the_wait() -> None:
    workflow = _workflow()
    jobs = workflow["jobs"]
    for name in ("wait", "wait-more"):
        (step,) = [s for s in jobs[name]["steps"] if "wait_for_round.py" in str(s.get("run", ""))]
        assert "--budget-minutes 340" in step["run"]
        assert "needs.when.outputs.hold == 'true'" in str(jobs[name]["if"])
        assert jobs[name]["timeout-minutes"] <= 360
    # A workflow-level group with cancel-in-progress would let a Gameday
    # Refresh completion, or the other morning cron, cancel the wait.
    assert "concurrency" not in workflow
    publish = jobs["publish"]
    assert publish["concurrency"] == {"group": "publish-site", "cancel-in-progress": True}
    assert publish["needs"] == ["when", "wait-more"]
    assert "!cancelled()" in publish["if"]
    assert "needs.when.outputs.go == 'true'" in publish["if"]


def test_the_seven_am_board_fetches_todays_team_odds_softly() -> None:
    """Cooper, 2026-11-11: live odds on the site by 7 AM. The 7 AM run's
    restored state holds last night's prices, for yesterday's games, so the
    publish job asks the bulk team markets itself: never per-event props,
    never on a run a Gameday Refresh started that staged today's prices,
    and never able to stop the board being built. It must run before the
    board is built."""
    steps = _workflow()["jobs"]["publish"]["steps"]
    names = [s.get("name", "") for s in steps]
    (step,) = [s for s in steps if s.get("name") == "Fetch this morning's team odds for the board"]
    assert step.get("continue-on-error") is True
    # Only a publish started by Gameday Refresh whose staged prices already
    # hold today's games skips the fetch (2026-12-03: a stood-down Gameday
    # run left yesterday's staging); Season Sim's hourly publishes never do.
    assert "if" not in step
    run = step["run"]
    assert '[ "${TRIGGER:-}" = "Gameday Refresh" ] && python scripts/site_odds_check.py staged' in run
    assert step["env"]["TRIGGER"] == "${{ github.event.workflow_run.name }}"
    assert "run_provider_shadow.py --live" in run
    assert "--props" not in run
    assert "--output-dir \"$RUNNER_TEMP/" in run
    assert names.index(step["name"]) > names.index("Restore the lab's latest state")
    assert names.index(step["name"]) < names.index("Build today's board and yesterday's results")


def test_a_pages_502_is_asked_again_before_the_run_fails():
    """2026-11-13: the 7 AM publish built today's board and lost it to a
    GitHub Pages 502 on the deploy. The deploy is asked three times; the
    first two may fail, the last may not."""
    steps = _workflow()["jobs"]["publish"]["steps"]
    deploys = [s for s in steps if str(s.get("uses", "")).startswith("actions/deploy-pages")]
    assert len(deploys) == 3
    assert deploys[0].get("continue-on-error") is True and "if" not in deploys[0]
    assert deploys[1].get("continue-on-error") is True
    assert "steps.deployment.outcome == 'failure'" in deploys[1]["if"]
    assert not deploys[2].get("continue-on-error")
    assert "steps.deployment_retry.outcome == 'failure'" in deploys[2]["if"]
    env = _workflow()["jobs"]["publish"]["environment"]
    for id_ in ("deployment", "deployment_retry", "deployment_last"):
        assert f"steps.{id_}.outputs.page_url" in env["url"]
