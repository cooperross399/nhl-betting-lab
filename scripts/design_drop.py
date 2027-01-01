#!/usr/bin/env python3
"""Pages from Claude Design: what a design branch may change, and the shared tag.

Claude Design pushes page files to a branch named `design/<date>-<slug>` and
opens a pull request against main. Design Drop Guard holds that branch to page
files (`ALLOWED`); Design Drop pins any changed shared page to a new tag of
cooperross399/betting-lab-shared, merges the pull request once Tests is green,
and then moves EPL, CBB and the hub to the same tag.

    python scripts/design_drop.py guard --base origin/main --head HEAD
    python scripts/design_drop.py pin --shared DIR       # make the shared checkout hold this branch's shared files, name the next tag
    python scripts/design_drop.py hub --shared DIR --tag vN --hub DIR
    python scripts/design_drop.py intake --zip FILE   # unpack a drop (zip or tarball)
    python scripts/design_drop.py intake --zip FILE --root DIR --skip-locked   # into another lab's checkout
    python scripts/design_drop.py stale PATH...        # refuse files built on an old copy
    python scripts/design_drop.py slug --zip FILE      # the branch slug a drop's MANIFEST.json names

Standard library only. Nothing here fetches odds, spends a credit, edits a
policy or places a bet.
"""

from __future__ import annotations

import argparse
import difflib
import fnmatch
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"

#: The only paths a design/** branch may change. `web/shared.lock.json` is
#: written by Design Drop's pin step, never by Claude Design: it is the lock
#: that the suite checks the committed copies against, so it cannot let a
#: page through that the tag does not hold.
ALLOWED = (
    "web/*.dc.html",
    "web/lib/live.js",
    "web/lib/format.js",
    "web/lib/sports.js",
    "web/SCHEMA.md",
    "web/DROP_NOTE.md",
    "web/data/sample/**",
    "web/logos/**",
    "web/shared.lock.json",
    ".design-drops/seen.txt",
)

#: The sha256 of every drop zip Design Drop Intake has opened, one a line. The
#: intake appends to it in the drop's own pull request, never from the zip.
SEEN = ".design-drops/seen.txt"

#: A change here means the drop needs a feed change a human (or a Claude Code
#: run) makes: the pull request is labelled `needs-builder`.
BUILDER_NOTE = "web/DROP_NOTE.md"

TAG = re.compile(r"^v(\d+)$")

#: A drop (zip or tarball) is refused past these sizes rather than half unpacked.
MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_TOTAL_BYTES = 50 * 1024 * 1024


def allowed(path: str) -> bool:
    """`*` stays inside one folder; `**` takes any depth below it."""
    for pattern in ALLOWED:
        if pattern.endswith("/**"):
            if path.startswith(pattern[:-2]):
                return True
        else:
            folder, name = pattern.rsplit("/", 1)
            if path.rsplit("/", 1)[0] == folder and fnmatch.fnmatchcase(path.rsplit("/", 1)[-1], name):
                return True
    return False


def refused(paths: list[str]) -> list[str]:
    return [p for p in paths if not allowed(p)]


def changed(base: str, head: str, cwd: Path = ROOT) -> list[str]:
    """Every path the branch changes against its merge base, a rename as both names."""
    out = subprocess.run(["git", "diff", "--name-only", "--no-renames", f"{base}...{head}"],
                         cwd=cwd, capture_output=True, text=True, check=True).stdout
    return [line for line in out.splitlines() if line.strip()]


def _sync():
    spec = importlib.util.spec_from_file_location("sync_shared", WEB / "sync_shared.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def next_tag(tags: list[str]) -> str:
    numbers = [int(m.group(1)) for t in tags if (m := TAG.match(t.strip()))]
    return f"v{max(numbers, default=0) + 1}"


def shared_names(web: Path = WEB) -> list[str]:
    """This lab's shared files: the pages and libraries, and every logo on disk."""
    sync = _sync()
    logos = sorted(f"logos/{p.name}" for p in (web / "logos").iterdir() if p.is_file())
    return list(sync.PAGES) + logos


def pin(shared: Path, web: Path = WEB) -> list[str]:
    """Make the shared checkout hold this branch's bytes for every shared file
    (logos into this lab's sport folder). Returns what was copied.

    Each file is compared with the shared checkout, not with the lock: the
    shared main can have moved past the tag the lock names (a drop pinned and
    then closed unmerged), and copying only what differs from the lock would
    leave that drop's files in the next tag."""
    sync = _sync()
    lock = sync.load_lock(web / "shared.lock.json")
    copied = []
    for name in shared_names(web):
        path = web / name
        dst = sync.source(shared, name, lock["sport"])
        if dst.is_file() and sync.digest(dst) == sync.digest(path):
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dst)
        copied.append(name)
    return copied


def lock_is_stale(web: Path = WEB) -> bool:
    """True when any shared file's bytes differ from what the lock pins."""
    sync = _sync()
    lock = sync.load_lock(web / "shared.lock.json")
    return any(lock["files"].get(name) != sync.digest(web / name) for name in shared_names(web))


def hub(shared: Path, tag: str, hub_dir: Path) -> list[str]:
    """Move the hub's `shared.lock.json` to `tag`, copying each file it pins."""
    sync = _sync()
    lock_path = hub_dir / "shared.lock.json"
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    moved = []
    for name, src in lock["source"].items():
        source = shared / src
        want = sync.digest(source)
        if lock["files"].get(name) != want or not (hub_dir / name).is_file() \
                or sync.digest(hub_dir / name) != want:
            moved.append(name)
        (hub_dir / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, hub_dir / name)
        lock["files"][name] = want
    lock["tag"] = tag
    lock_path.write_text(json.dumps(lock, indent=1) + "\n", encoding="utf-8")
    return moved


def _repo_path(names: list[str]):
    """How a zip member's name becomes a repository path.

    A zip may hold `web/...`, one wrapping folder around `web/...`, or the
    contents of `web/` itself. Files beside `web/` (a README, a note) do not
    change the layout; they are skipped as files outside it."""
    if any(n.startswith("web/") for n in names):
        return lambda n: n
    if any(n.split("/", 1)[-1].startswith("web/") for n in names if "/" in n):
        return lambda n: n.split("/", 1)[-1] if "/" in n else n
    return lambda n: "web/" + n


def _entries(archive_path: Path) -> list[tuple[str, int, object]]:
    """(name, size, read) for each file in a zip or a tarball (plain or
    gzip). A tarball's links and devices are never entries."""
    if zipfile.is_zipfile(archive_path):
        archive = zipfile.ZipFile(archive_path)
        return [(m.filename.replace("\\", "/"), m.file_size, lambda m=m: archive.read(m))
                for m in archive.infolist() if not m.is_dir()]
    if tarfile.is_tarfile(archive_path):
        archive = tarfile.open(archive_path)
        return [(m.name.replace("\\", "/").removeprefix("./"), m.size,
                 lambda m=m: archive.extractfile(m).read())
                for m in archive.getmembers() if m.isfile()]
    raise ValueError(f"{archive_path} is neither a zip nor a tarball")


def locked(root: Path = ROOT) -> set[str]:
    """The shared files a lab's lock pins (Board, Results, Archive, Graphic,
    the libraries, the logos). In the EPL and CBB labs those come from this
    lab by shared-sync, so a drop taken into either never writes them."""
    try:
        files = json.loads((root / "web" / "shared.lock.json").read_text(encoding="utf-8")).get("files", {})
    except (OSError, ValueError):
        return set()
    return {"web/" + str(name) for name in files}


def _smooth_pages():
    spec = importlib.util.spec_from_file_location("smooth_pages", WEB / "smooth_pages.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


#: What publishing adds to a page and a source copy never holds. A drop built
#: from the live site's copies (the 2026-11-14 modern-redesign drop was) carries
#: all of it, and every lab's suite then refuses the pages, though nothing in
#: them is wrong but where they were copied from.
SNIPPET_LINES = (
    '<meta name="color-scheme"',
    '<meta name="theme-color"',
    "<style>html,body{",
    "<style>@media (max-width:719px){header>nav",
    "<script>(function(){var d=document.documentElement;d.classList.add('sp-wait')",
    '<script type="speculationrules">',
    '<link rel="preconnect" href="https://unpkg.com"',
    '<link rel="preconnect" href="https://fonts.googleapis.com">',
    '<link rel="preconnect" href="https://fonts.gstatic.com"',
    '<link rel="preload" as="script" href="https://unpkg.com/',
)
URL_IMPORT = re.compile(r'import\(new URL\("(\./lib/[A-Za-z0-9_-]+\.js)", location\.href\)\.href\)')


def unpublish(path: str, text: str, current: str | None = None) -> tuple[str, list[str]]:
    """Turn a published copy of a page back into its source form: drop the
    block `web/smooth_pages.py` adds after `<meta charset>`, put back the plain
    `import("./lib/x.js")`, undo this lab's publish-time patches, and put back
    the Tracker/Archive tab the publish removes (copied from `current`, the
    checkout's own copy of the file). A source copy comes back unchanged.
    Returns (text, what was undone)."""
    sp = _smooth_pages()
    undone = []
    lines = text.split("\n")
    if sp.MARK in lines:
        start = lines.index(sp.MARK)
        end = start + 1
        while end < len(lines) and lines[end].startswith(SNIPPET_LINES):
            end += 1
        del lines[start:end]
        text = "\n".join(lines)
        undone.append("publish snippet")
    text, n = URL_IMPORT.subn(r'import("\1")', text)
    if n:
        undone.append(f"{n} URL import(s)")
    name = path.removeprefix("web/")
    for old, new in reversed(sp.PATCHES.get(name, [])):
        if text.count(new) == 1 and text.count(old) == new.count(old):
            text = text.replace(new, old)
            undone.append("patch")
    tab = sp.NO_TRACKER_TAB.get(name)
    if tab is not None and current and not tab.search(text):
        found = list(tab.finditer(current))
        if len(found) == 1:
            m = found[0]
            for width in (120, 80, 50, 30):
                before = current[max(0, m.start() - width):m.start()]
                after = current[m.end():m.end() + 1]
                if text.count(before + after) == 1:
                    at = text.index(before + after) + len(before)
                    text = text[:at] + m.group(0) + text[at:]
                    undone.append("tracker tab")
                    break
    return text, undone


def intake(zip_path: Path, root: Path = ROOT, skip_locked: bool = False) -> tuple[list[str], list[str]]:
    """Write a drop's page files, from a zip or a tarball, under `root`.
    Returns (written, skipped): anything outside `ALLOWED`, the lock (Design
    Drop's pin step writes that), the seen list, a path that climbs out, and
    macOS litter are skipped; with `skip_locked`, so is every shared file
    `root`'s lock pins."""
    entries = _entries(zip_path)
    shared = locked(root) if skip_locked else set()
    if sum(size for _, size, _ in entries) > MAX_TOTAL_BYTES:
        raise ValueError(f"the drop unpacks to more than {MAX_TOTAL_BYTES} bytes")
    to_path = _repo_path([n for n, _, _ in entries if not n.startswith("__MACOSX/")])
    written, skipped = [], []
    for name, size, read in entries:
        path = to_path(name)
        parts = path.split("/")
        if (name.startswith("__MACOSX/") or parts[-1] == ".DS_Store" or path.startswith("/")
                or ".." in parts or path == "web/shared.lock.json" or path == SEEN
                or path in shared or not allowed(path) or size > MAX_FILE_BYTES):
            skipped.append(name)
            continue
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        body = read()
        if path.endswith((".dc.html", ".js")):
            current = target.read_text(encoding="utf-8") if target.is_file() else None
            text, undone = unpublish(path, body.decode("utf-8"), current)
            if undone:
                print(f"::notice file={path}::a published copy; undid {', '.join(undone)}")
                body = text.encode("utf-8")
        target.write_bytes(body)
        written.append(path)
    return written, skipped


def manifest_slug(zip_path: Path) -> str:
    """The branch slug a drop names: `slug` (or else `name`) in a
    MANIFEST.json at the archive's top or one folder down. Lower-case letters,
    digits and hyphens, at most 40; empty when the drop names none."""
    for name, size, read in _entries(zip_path):
        if name.rsplit("/", 1)[-1] != "MANIFEST.json" or name.count("/") > 1 or size > 1024 * 1024:
            continue
        try:
            manifest = json.loads(read().decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return ""
        if not isinstance(manifest, dict):
            return ""
        raw = str(manifest.get("slug") or manifest.get("name") or "")
        return re.sub(r"[^a-z0-9]+", "-", raw.lower()).strip("-")[:40].strip("-")
    return ""


#: Keys of a /meta answer that say a drop is stored.
DROP_META_KEYS = ("sha256", "bytes", "size", "uploaded", "uploaded_at", "etag")


def meta_sha(meta: object) -> str | None:
    """The sha256 a drop store's /meta answer names, or None when it says
    nothing is stored: an empty object, or every drop field empty. Any other
    answer without a valid sha256 (a drop with no fingerprint, or an error
    body) is refused with ValueError and never read as "no drop", so the
    integrity check the intake makes against that sha is never skipped."""
    if not isinstance(meta, dict):
        raise ValueError(f"/meta answered a JSON {type(meta).__name__}, not an object")
    sha = meta.get("sha256")
    if isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha.lower()):
        return sha.lower()
    note = next((str(meta[key])[:200] for key in ("error", "message") if meta.get(key)), "")
    if not note and not any(meta.get(key) not in (None, "", 0) for key in DROP_META_KEYS):
        return None
    raise ValueError("/meta names no valid sha256 (keys: "
                     + ", ".join(sorted(map(str, meta))) + (f"; says: {note}" if note else "") + ")")


#: How many earlier versions of a page the stale check compares a drop with.
STALE_LOOKBACK = 40


def _git(*args: str, root: Path = ROOT) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                          check=True).stdout


def _distance(a: list[str], b: list[str]) -> int:
    """Lines one side has that the other lacks."""
    matched = sum(block.size for block in
                  difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
    return len(a) + len(b) - 2 * matched


def stale(paths: list[str], root: Path = ROOT) -> list[tuple[str, str, int, int]]:
    """The drop's files that sit closer to an earlier version on this branch
    than to the current one: built on an old copy, so merging them would
    revert whatever changed since. Returns (path, commit, distance to that
    commit's copy, distance to the current copy). A new file is never stale."""
    found = []
    for path in paths:
        target = root / path
        if not target.exists():
            continue
        try:
            current = _git("show", f"HEAD:{path}", root=root).splitlines()
        except subprocess.CalledProcessError:
            continue
        drop = target.read_text(encoding="utf-8", errors="replace").splitlines()
        now = _distance(drop, current)
        if now == 0:
            continue
        commits = _git("log", f"-{STALE_LOOKBACK + 1}", "--format=%H", "HEAD", "--", path,
                       root=root).split()[1:]
        best = None
        for commit in commits:
            try:
                older = _git("show", f"{commit}:{path}", root=root).splitlines()
            except subprocess.CalledProcessError:
                continue
            gap = _distance(drop, older)
            if gap < now and (best is None or gap < best[1]):
                best = (commit, gap)
        if best:
            found.append((path, best[0][:12], best[1], now))
    return found


def _output(**values: str) -> None:
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            for key, value in values.items():
                handle.write(f"{key}={value}\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    g = sub.add_parser("guard", help="refuse a design branch that changes anything but page files")
    g.add_argument("--base", required=True)
    g.add_argument("--head", required=True)
    p = sub.add_parser("pin", help="copy changed shared files into a checkout of the shared repository")
    p.add_argument("--shared", type=Path, required=True)
    h = sub.add_parser("hub", help="move the hub's lock to a tag")
    h.add_argument("--shared", type=Path, required=True)
    h.add_argument("--tag", required=True)
    h.add_argument("--hub", type=Path, required=True)
    z = sub.add_parser("intake", help="unpack a drop's page files (zip or tarball) into this checkout")
    z.add_argument("--zip", type=Path, required=True)
    z.add_argument("--root", type=Path, default=ROOT, help="the checkout to write into (default this lab)")
    z.add_argument("--skip-locked", action="store_true", help="never write a file the checkout's lock pins")
    st = sub.add_parser("stale", help="refuse drop files built on an older copy of a page")
    st.add_argument("--root", type=Path, default=ROOT)
    st.add_argument("paths", nargs="*")
    sl = sub.add_parser("slug", help="print the branch slug a drop's MANIFEST.json names")
    sl.add_argument("--zip", type=Path, required=True)
    me = sub.add_parser("meta", help="print the sha256 a /meta answer names; nothing when no drop is stored")
    me.add_argument("path", type=Path)
    args = ap.parse_args(argv)

    if args.command == "guard":
        paths = changed(args.base, args.head)
        bad = refused(paths)
        for path in bad:
            print(f"::error file={path}::a design branch may change only page files; {path} is not one")
        print(f"{len(paths)} path(s) changed, {len(bad)} refused")
        _output(needs_builder="true" if BUILDER_NOTE in paths else "false")
        return 1 if bad else 0

    if args.command == "pin":
        tags = subprocess.run(["git", "tag", "--list"], cwd=args.shared, capture_output=True,
                              text=True, check=True).stdout.split()
        stale_lock = lock_is_stale()
        copied = pin(args.shared)
        tag = next_tag(tags)
        repin = bool(copied) or stale_lock
        for name in copied:
            print(f"changed: {name}")
        print(f"{len(copied)} shared file(s) changed" + (f"; next tag {tag}" if repin else ""))
        _output(changed="true" if repin else "false", tag=tag)
        return 0

    if args.command == "intake":
        written, skipped = intake(args.zip, args.root, args.skip_locked)
        for path in written:
            print(f"wrote: {path}")
        for name in skipped:
            print(f"::warning::skipped {name}: not a page file a drop may change")
        print(f"{len(written)} page file(s) written, {len(skipped)} skipped")
        _output(written=str(len(written)))
        return 0 if written else 1

    if args.command == "stale":
        found = stale(args.paths, args.root)
        for path, commit, then, now in found:
            print(f"::error file={path}::{path} was built on an old copy: it is {then} line(s) from "
                  f"main's version at {commit} and {now} from main's current one, so merging it "
                  "would undo what changed since. Rebuild it from main's current file.")
        print(f"{len(args.paths)} file(s) checked, {len(found)} stale")
        return 1 if found else 0

    if args.command == "slug":
        print(manifest_slug(args.zip))
        return 0

    if args.command == "meta":
        try:
            meta = json.loads(args.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"::error::/meta is not readable JSON: {exc}")
            return 1
        try:
            sha = meta_sha(meta)
        except ValueError as exc:
            print(f"::error::{exc}")
            return 1
        print(sha or "")
        return 0

    moved = hub(args.shared, args.tag, args.hub)
    print(f"hub pinned to {args.tag}: {', '.join(moved) or 'no file changed'}")
    _output(changed="true" if moved else "false")
    return 0


if __name__ == "__main__":
    sys.exit(main())
