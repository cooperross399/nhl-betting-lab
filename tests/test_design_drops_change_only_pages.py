"""Pages from Claude Design publish themselves, and change nothing but pages.

A design/** branch may change only the paths in `design_drop.ALLOWED`; Design
Drop Guard fails any other, and Design Drop merges only a head the guard
passed and Tests passed. The pin step moves a changed shared page into
betting-lab-shared under a new tag and re-pins this lab's lock; fan-out moves
the other labs and the hub to that tag through pull requests merged on green.
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def _drop():
    spec = importlib.util.spec_from_file_location("design_drop", ROOT / "scripts" / "design_drop.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load(name: str) -> dict:
    return yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", [
    "web/Board.dc.html", "web/Game.dc.html", "web/lib/live.js", "web/lib/format.js",
    "web/lib/sports.js", "web/SCHEMA.md", "web/DROP_NOTE.md",
    "web/data/sample/board.json", "web/data/sample/history/2026-10-25.json",
    "web/logos/TOR.png", "web/shared.lock.json",
])
def test_page_files_pass(path: str) -> None:
    assert _drop().allowed(path), path


@pytest.mark.parametrize("path", [
    "web/build_site_json.py", "web/sync_shared.py", "web/support.js", "web/lib/other.js",
    "web/sub/Board.dc.html", "web/data/season.json", "builders/build.py",
    "tests/test_x.py", ".github/workflows/design-drop.yml", "src/nhl_betting_lab/cli.py",
    "scripts/design_drop.py", "CLAUDE.md", "data/manual/staging_provider_policy.json",
    "Board.dc.html",
])
def test_everything_else_is_refused(path: str) -> None:
    assert not _drop().allowed(path), path


def test_the_guard_reads_the_branch_against_its_base(tmp_path: Path) -> None:
    """Planted on a real repository: a page passes, a builder beside it does not."""
    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.com")
    git("config", "user.name", "t")
    (tmp_path / "web").mkdir()
    (tmp_path / "web" / "Board.dc.html").write_text("a")
    git("add", "-A")
    git("commit", "-qm", "base")
    git("checkout", "-qb", "design/test")
    (tmp_path / "web" / "Board.dc.html").write_text("b")
    (tmp_path / "web" / "DROP_NOTE.md").write_text("note")
    git("add", "-A")
    git("commit", "-qm", "page")
    drop = _drop()
    paths = drop.changed("main", "HEAD", cwd=tmp_path)
    assert sorted(paths) == ["web/Board.dc.html", "web/DROP_NOTE.md"]
    assert drop.refused(paths) == []
    (tmp_path / "builders").mkdir()
    (tmp_path / "builders" / "x.py").write_text("x")
    git("add", "-A")
    git("commit", "-qm", "builder")
    assert drop.refused(drop.changed("main", "HEAD", cwd=tmp_path)) == ["builders/x.py"]


def test_the_next_tag_counts_past_the_highest() -> None:
    drop = _drop()
    assert drop.next_tag(["v1"]) == "v2"
    assert drop.next_tag(["v1", "v10", "v9", "release"]) == "v11"
    assert drop.next_tag([]) == "v1"


def _lab(tmp_path: Path) -> tuple[Path, Path]:
    """A lab's web/ and a shared checkout, both holding the locked bytes."""
    drop = _drop()
    sync = drop._sync()
    web, shared = tmp_path / "web", tmp_path / "shared"
    lock = sync.load_lock()
    for name in drop.shared_names():
        for dst in (web / name, sync.source(shared, name, lock["sport"])):
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes((ROOT / "web" / name).read_bytes())
    (web / "shared.lock.json").write_text(json.dumps(lock), encoding="utf-8")
    return web, shared


def test_pin_copies_only_what_differs_from_the_lock(tmp_path: Path) -> None:
    drop = _drop()
    web, shared = _lab(tmp_path)
    assert drop.pin(shared, web) == []
    (web / "Board.dc.html").write_bytes(b"<!doctype html>new")
    (web / "logos" / "TOR.png").write_bytes(b"png")
    assert drop.pin(shared, web) == ["Board.dc.html", "logos/TOR.png"]
    assert (shared / "web" / "Board.dc.html").read_bytes() == b"<!doctype html>new"
    assert (shared / "web" / "logos" / "nhl" / "TOR.png").read_bytes() == b"png"


def test_pin_compares_with_the_shared_main_not_the_lock(tmp_path: Path) -> None:
    # A drop pinned and then closed unmerged leaves the shared main past the
    # lock's tag. The next drop must put back every file it holds differently.
    drop = _drop()
    web, shared = _lab(tmp_path)
    (web / "Board.dc.html").write_bytes(b"<!doctype html>trimmed")
    (shared / "web" / "Board.dc.html").write_bytes(b"<!doctype html>trimmed")
    (shared / "web" / "lib" / "sports.js").write_bytes(b"stale")
    assert drop.lock_is_stale(web)
    assert drop.pin(shared, web) == ["lib/sports.js"]
    assert (shared / "web" / "lib" / "sports.js").read_bytes() == (web / "lib" / "sports.js").read_bytes()


def test_the_hub_moves_to_the_tag(tmp_path: Path) -> None:
    drop = _drop()
    shared, hub = tmp_path / "shared", tmp_path / "hub"
    (shared / "web" / "lib").mkdir(parents=True)
    (shared / "web" / "lib" / "sports.js").write_text("sports v2")
    (shared / "web" / "lib" / "format.js").write_text("format")
    (hub / "lib").mkdir(parents=True)
    (hub / "lib" / "sports.js").write_text("sports v1")
    (hub / "lib" / "format.js").write_text("format")
    sync = drop._sync()
    (hub / "shared.lock.json").write_text(json.dumps({
        "repo": "cooperross399/betting-lab-shared", "tag": "v1",
        "source": {"lib/sports.js": "web/lib/sports.js", "lib/format.js": "web/lib/format.js"},
        "files": {"lib/sports.js": sync.digest(hub / "lib" / "sports.js"),
                  "lib/format.js": sync.digest(hub / "lib" / "format.js")}}))
    assert drop.hub(shared, "v2", hub) == ["lib/sports.js"]
    lock = json.loads((hub / "shared.lock.json").read_text())
    assert lock["tag"] == "v2"
    assert (hub / "lib" / "sports.js").read_text() == "sports v2"
    assert lock["files"]["lib/sports.js"] == sync.digest(hub / "lib" / "sports.js")


def test_the_guard_runs_on_design_branches_and_names_the_check_the_merge_reads() -> None:
    guard = _load("design-drop-guard.yml")
    (job,) = guard["jobs"].values()
    assert job["name"] == "Design drop guard"
    assert "startsWith(github.head_ref, 'design/')" in job["if"]
    merge = _load("design-drop.yml")["jobs"]["merge"]
    text = "\n".join(str(step.get("run", "")) for step in merge["steps"])
    assert "check_name=Design%20drop%20guard" in text
    assert '"$guard" != "success"' in text


def test_a_drop_merges_only_after_tests_pass_on_its_own_head() -> None:
    workflow = _load("design-drop.yml")
    triggers = workflow[True] if True in workflow else workflow["on"]
    assert triggers["workflow_run"]["workflows"] == ["Tests"]
    condition = workflow["jobs"]["merge"]["if"]
    assert "github.event.workflow_run.conclusion == 'success'" in condition
    assert "startsWith(github.event.workflow_run.head_branch, 'design/')" in condition
    text = "\n".join(str(step.get("run", "")) for step in workflow["jobs"]["merge"]["steps"])
    assert '--match-head-commit "$SHA"' in text
    fanout = "\n".join(str(step.get("run", "")) for step in workflow["jobs"]["fanout"]["steps"])
    assert 'gh pr checks "$PR" --watch' in fanout
    assert fanout.index("--watch") < fanout.index("gh pr merge")


def test_the_drop_never_pushes_this_repositorys_main() -> None:
    """Every push names its ref: the design branch it pins, betting-lab-shared
    (a separate clone) and the other repositories' shared-sync branches."""
    text = (WORKFLOWS / "design-drop.yml").read_text(encoding="utf-8")
    pushes = [line.strip() for line in text.splitlines() if re.search(r"\bgit push\b", line)]
    assert pushes == [
        'git push --quiet origin HEAD:refs/heads/main "refs/tags/$TAG"',
        'git push --quiet origin "HEAD:refs/heads/$BRANCH"',
        'git push --quiet origin "HEAD:refs/heads/shared-sync/$tag"',
    ]
    # The first runs inside the shared clone, never this checkout.
    assert 'cd "$RUNNER_TEMP/shared"' in text.split(pushes[0])[0].rsplit("(", 1)[1]
    assert "contents: write" not in text


def _zip(tmp_path: Path, members: dict[str, bytes]) -> Path:
    import zipfile
    path = tmp_path / "drop.zip"
    with zipfile.ZipFile(path, "w") as archive:
        for name, body in members.items():
            archive.writestr(name, body)
    return path


@pytest.mark.parametrize("layout", ["web/", "Drop 3/web/", ""])
def test_intake_unpacks_only_page_files(tmp_path: Path, layout: str) -> None:
    """A zip holding web/, a folder around web/, or web/'s contents unpacks
    the same; everything outside ALLOWED, and the lock, is skipped."""
    root = tmp_path / "repo"
    zipped = _zip(tmp_path, {
        f"{layout}Board.dc.html": b"page",
        f"{layout}lib/sports.js": b"js",
        f"{layout}build_site_json.py": b"builder",
        f"{layout}shared.lock.json": b"{}",
        f"{layout}../../evil.txt": b"x",
        "__MACOSX/._Board.dc.html": b"",
    })
    written, skipped = _drop().intake(zipped, root)
    assert sorted(written) == ["web/Board.dc.html", "web/lib/sports.js"]
    assert (root / "web" / "Board.dc.html").read_bytes() == b"page"
    assert len(skipped) == 4
    assert not (root / "web" / "build_site_json.py").exists()
    assert not (root / "web" / "shared.lock.json").exists()
    assert not (tmp_path / "evil.txt").exists()


@pytest.mark.parametrize("layout", ["", "Drop 3/"])
def test_a_file_beside_web_does_not_move_the_pages(tmp_path: Path, layout: str) -> None:
    """A README next to web/ once sent every page to web/web/, so a real
    drop wrote nothing."""
    zipped = _zip(tmp_path, {
        f"{layout}web/Methods.dc.html": b"page",
        f"{layout}README.txt": b"note",
        "README.txt" if layout else "NOTES.md": b"note",
    })
    written, skipped = _drop().intake(zipped, tmp_path / "repo")
    assert written == ["web/Methods.dc.html"]
    assert len(skipped) == 2


def test_a_tarball_is_taken_like_a_zip(tmp_path: Path) -> None:
    """Claude Design can mint a URL to one project file, so a drop may come
    as a gzipped tarball instead of a zip; the same rules apply."""
    import io
    import tarfile

    bundle = tmp_path / "drop.tar.gz"
    with tarfile.open(bundle, "w:gz") as archive:
        for name, body in {"./drop-staging/web/Game.dc.html": b"page",
                           "./drop-staging/web/../../evil.py": b"x",
                           "./drop-staging/manifest.json": b"{}"}.items():
            info = tarfile.TarInfo(name)
            info.size = len(body)
            archive.addfile(info, io.BytesIO(body))
        link = tarfile.TarInfo("drop-staging/web/link.html")
        link.type = tarfile.SYMTYPE
        link.linkname = "/etc/passwd"
        archive.addfile(link)
    written, skipped = _drop().intake(bundle, tmp_path / "repo")
    assert written == ["web/Game.dc.html"]
    assert (tmp_path / "repo/web/Game.dc.html").read_bytes() == b"page"
    assert len(skipped) == 2
    assert not (tmp_path / "evil.py").exists()


def test_a_drop_built_on_an_old_copy_is_stale(tmp_path: Path) -> None:
    """Drop 4 of 2026-10-26 was built on copies older than main and would
    have deleted the EPL props, the playoff section and the favicons while
    adding its own pages."""
    import subprocess

    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q")
    git("config", "user.email", "t@example.com")
    git("config", "user.name", "t")
    page = tmp_path / "web" / "Season.dc.html"
    page.parent.mkdir()
    old = [f"line {i}" for i in range(40)]
    page.write_text("\n".join(old) + "\n")
    git("add", ".")
    git("commit", "-qm", "old")
    newer = old + [f"playoffs {i}" for i in range(20)]
    page.write_text("\n".join(newer) + "\n")
    git("commit", "-qam", "playoffs")

    drop = _drop()
    page.write_text("\n".join(old + ["a design edit"]) + "\n")
    found = drop.stale(["web/Season.dc.html"], root=tmp_path)
    assert [path for path, *_ in found] == ["web/Season.dc.html"]

    page.write_text("\n".join(newer + ["a design edit"]) + "\n")
    assert drop.stale(["web/Season.dc.html"], root=tmp_path) == []
    (tmp_path / "web" / "Game.dc.html").write_text("new page\n")
    assert drop.stale(["web/Game.dc.html"], root=tmp_path) == []


def test_the_intake_refuses_a_stale_drop() -> None:
    text = (WORKFLOWS / "design-drop-intake.yml").read_text(encoding="utf-8")
    assert "fetch-depth: 0" in text
    stale_at = text.index("design_drop.py\" stale")
    assert text.index("git add web") < stale_at < text.index("git push")


def test_each_site_polls_its_own_fixed_url() -> None:
    """One fixed URL per site, overwritten by Claude Design, read hourly."""
    workflow = _load("design-drop-intake.yml")
    (job,) = workflow["jobs"].values()
    assert job["strategy"]["matrix"]["site"] == ["nhl", "epl", "cbb"]
    assert job["env"]["DROP_BASE"] == "https://cold-forest-6e14.cooperross399.workers.dev/drop"
    assert workflow[True]["schedule"] == [{"cron": "17 * * * *"}]
    text = (WORKFLOWS / "design-drop-intake.yml").read_text(encoding="utf-8")
    assert '"$DROP_BASE/$SITE/meta"' in text
    assert 'if [ "$code" = 404 ]' in text
    # The zip taken is the one /meta named, and a seen sha is never reopened.
    assert 'if [ "$got" != "$sha" ]' in text
    assert 'grep -qx "$sha" "$seen"' in text
    assert text.index('grep -qx "$sha" "$seen"') < text.index('"$DROP_BASE/$SITE"')
    assert 'echo "$sha" >> .design-drops/seen.txt' in text
    assert text.index("design_drop.py\" stale") < text.index(">> .design-drops/seen.txt") < text.index("git push")


def test_the_other_labs_never_take_a_shared_file() -> None:
    text = (WORKFLOWS / "design-drop-intake.yml").read_text(encoding="utf-8")
    assert 'skip="--skip-locked"' in text
    assert 'if [ "$SITE" = nhl ]' in text


def test_the_intake_opens_the_drop_with_the_token_and_never_twice() -> None:
    workflow = _load("design-drop-intake.yml")
    (job,) = workflow["jobs"].values()
    assert job["env"]["GH_TOKEN"] == "${{ secrets.DESIGN_DROP_TOKEN }}"
    text = (WORKFLOWS / "design-drop-intake.yml").read_text(encoding="utf-8")
    pushes = [line.strip() for line in text.splitlines() if re.search(r"\bgit push\b", line)]
    assert pushes == ['git push --quiet origin "HEAD:refs/heads/$branch"']
    assert 'branch="design/' in text
    assert "git diff --cached --quiet" in text
    assert "contents: write" not in text
    merge = next(step for step in job["steps"] if step.get("name") == "Merge the other lab's drop on green")
    assert merge["if"] == "matrix.site != 'nhl' && steps.open.outputs.pr != ''"
    assert "--match-head-commit" in merge["run"]


def test_the_seen_list_passes_the_guard_but_never_comes_from_a_zip(tmp_path: Path) -> None:
    drop = _drop()
    assert drop.allowed(".design-drops/seen.txt")
    assert not drop.allowed(".design-drops/other.txt")
    zipped = _zip(tmp_path, {"web/Game.dc.html": b"page", ".design-drops/seen.txt": b"x" * 64})
    written, skipped = drop.intake(zipped, tmp_path / "repo")
    assert written == ["web/Game.dc.html"]
    assert skipped == [".design-drops/seen.txt"]


def test_a_lab_that_takes_shared_pages_by_sync_skips_them(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    (root / "web").mkdir(parents=True)
    (root / "web" / "shared.lock.json").write_text(json.dumps(
        {"tag": "v7", "files": {"Board.dc.html": "a", "lib/live.js": "b", "logos/ARS.png": "c"}}))
    zipped = _zip(tmp_path, {"web/Board.dc.html": b"x", "web/lib/live.js": b"x", "web/logos/ARS.png": b"x",
                             "web/Season.dc.html": b"own page", "web/data/sample/t.json": b"{}"})
    written, skipped = _drop().intake(zipped, root, skip_locked=True)
    assert sorted(written) == ["web/Season.dc.html", "web/data/sample/t.json"]
    assert len(skipped) == 3
    written, _ = _drop().intake(zipped, tmp_path / "nhl")
    assert "web/Board.dc.html" in written


@pytest.mark.parametrize("members, slug", [
    ({"MANIFEST.json": b'{"slug": "Game Pages v2!"}', "web/Game.dc.html": b"p"}, "game-pages-v2"),
    ({"drop/MANIFEST.json": b'{"name": "tracker"}', "drop/web/Game.dc.html": b"p"}, "tracker"),
    ({"web/Game.dc.html": b"p"}, ""),
    ({"MANIFEST.json": b"not json"}, ""),
    ({"MANIFEST.json": b"[1, 2]"}, ""),
])
def test_the_slug_comes_from_the_manifest(tmp_path: Path, members: dict, slug: str) -> None:
    assert _drop().manifest_slug(_zip(tmp_path, members)) == slug


def test_meta_names_the_sha_or_says_nothing_is_stored() -> None:
    drop = _drop()
    sha = "ab" * 32
    assert drop.meta_sha({"sha256": sha, "bytes": 10}) == sha
    assert drop.meta_sha({"sha256": sha.upper()}) == sha
    # An empty store is nothing to take in, not a failure.
    assert drop.meta_sha({}) is None
    assert drop.meta_sha({"sha256": None, "bytes": 0, "uploaded": ""}) is None
    # A drop with no usable fingerprint, or an error body, is refused, never skipped.
    for meta in ({"bytes": 10}, {"sha256": "not-a-sha", "bytes": 10}, {"error": "boom", "size": 3}, {"error": "boom"}, []):
        with pytest.raises(ValueError):
            drop.meta_sha(meta)


def test_the_intake_reads_meta_through_the_checked_reader() -> None:
    text = (WORKFLOWS / "design-drop-intake.yml").read_text(encoding="utf-8")
    assert 'sha=$(python scripts/design_drop.py meta "$RUNNER_TEMP/meta.json")' in text
    assert '["sha256"]' not in text
    assert text.index('design_drop.py meta') < text.index('grep -qx "$sha" "$seen"')
