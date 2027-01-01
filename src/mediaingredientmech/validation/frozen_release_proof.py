"""Replay #1265 from regular Git blobs at its fixed accepted postimage.

The persistent private capture is checked against Git objects on every use.
It is historical evidence, never a current companion or scientific approval.
No fetch, checkout, source-ref update, cache repair or cleanup is performed.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from mediaingredientmech import identity_projection as ip

REVISION = "f1040cf7ab66d14326e592a50596058fa6ec6f45"
TREE = "00f23dc4a2139d80acf7c400d65bb01bf16d8674"
COMPANION = ip.REPORT_ROOT + "/companion-review.json"


def git(root: Path, *args: str, input_data: bytes | None = None) -> bytes:
    return subprocess.check_output(
        ["git", "--no-replace-objects", "--no-optional-locks", *args],
        cwd=root,
        input=input_data,
        timeout=120,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"},
    )


def snapshot_files(root: Path) -> dict[str, bytes]:
    ip.require(
        git(root, "rev-parse", REVISION + "^{tree}").decode().strip() == TREE,
        "frozen release tree differs",
    )
    # identity_projection is itself pinned by the retained companion proof.
    # Resolve and verify our selected bytes against this physical tree instead.
    names = {}
    for entry in git(root, "ls-tree", "-rz", REVISION).split(b"\0"):
        if entry:
            metadata, path = entry.split(b"\t", 1)
            names[path.decode()] = metadata.split()

    def read_blobs(paths: set[str]) -> dict[str, bytes]:
        objects = {}
        for name in sorted(paths):
            ip.safe_path(root, name)
            ip.require(
                name in names and "\n" not in name and "\r" not in name, "invalid historical path"
            )
            mode, kind, oid = names[name]
            ip.require(
                mode in {b"100644", b"100755"} and kind == b"blob", "nonregular historical input"
            )
            objects[name] = oid
        request = b"".join(oid + b"\n" for oid in objects.values())
        stream = io.BytesIO(git(root, "cat-file", "--batch", input_data=request))
        contents = {}
        for name, oid in objects.items():
            actual, kind, size = stream.readline().split()
            ip.require(actual == oid and kind == b"blob", "historical object differs")
            count = int(size)
            ip.require(0 <= count <= ip.MAX_BLOB_BYTES, "historical blob exceeds bound")
            raw = stream.read(count)
            ip.require(len(raw) == count and stream.read(1) == b"\n", "incomplete historical blob")
            blob = hashlib.sha1(b"blob " + str(count).encode() + b"\0" + raw)
            ip.require(blob.hexdigest().encode() == oid, "historical blob content differs: " + name)
            contents[name] = raw
        ip.require(not stream.read(1), "extra historical data")
        return contents

    selected = {n for n in names if n.startswith(("data/", "src/", ip.REPORT_ROOT + "/"))}
    selected.update(
        {ip.SOURCE, "MAPPING_SEMANTICS.md", "uv.lock", "pyproject.toml", ".python-version"}
    )
    # Include exact report dependencies; no working-tree file supplies authority.
    pending = {
        ip.MAPPING_REVIEW,
        COMPANION,
        ip.OLD_MAPPING_REVIEW,
        "reports/owned_name_deferred_669_20261103/companion-review.json",
        ip.REPORT_ROOT + "/semantic-review.json",
    }
    seen: set[str] = set()
    while pending:
        batch = pending - seen
        if not batch:
            break
        docs = read_blobs(batch)
        seen.update(batch)
        selected.update(batch)
        pending = set()
        for raw in docs.values():
            document = ip.document(raw)
            refs = set(document.get("inputs", {})) | set(document.get("record_inputs", {}))
            refs.update(
                document[k]
                for k in ("base_review", "claims_file", "original_report")
                if k in document
            )
            header = document.get("identity_projection", {})
            if "original_report" in header:
                refs.add(header["original_report"])
            refs = {n for n in refs if n in names}
            selected.update(refs)
            pending.update(n for n in refs if n.endswith("review.json") and n not in seen)
    return read_blobs(selected)


def frozen_root(root: Path) -> Path:
    """Materialize once, then verify every captured byte; refuse a damaged capture."""
    root = root.resolve()
    files = snapshot_files(root)
    # Versioned layout preserves earlier captures; partial builds never occupy
    # the published name. Both staging and final paths are durable private state.
    expected = {
        "revision": REVISION,
        "tree": TREE,
        "files": {name: ip.sha(raw) for name, raw in files.items()},
    }
    target = root / ".temp/sssom-frozen-proof/v2" / (REVISION + "-" + ip.sha(ip.encode(expected)))
    ip.safe_path(root, str(target.relative_to(root)))
    marker = target / "CAPTURE.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    lock = ip.safe_path(root, str(target.with_name(target.name + ".lock").relative_to(root)))
    # Prevent parallel pytest workers from each materializing a large loser stage.
    # Kernel locks release on interruption; earlier partial stages remain evidence.
    descriptor = os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "a+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        if not target.exists():
            stage = Path(tempfile.mkdtemp(prefix=REVISION + ".building-", dir=target.parent))
            try:
                _populate(root, stage, files, expected)
                stage.rename(target)
            except OSError as exc:
                raise ValueError(
                    f"frozen capture build failed; partial retained at {stage}; retry to build a new capture"
                ) from exc
    recovery = f"preserve evidence: rename {target} to an unused inspection path, then retry"
    ip.require(
        marker.is_file()
        and not marker.is_symlink()
        and ip.document(marker.read_bytes()) == expected,
        "incomplete or changed frozen capture; " + recovery,
    )
    ip.require(
        ip.record_paths(target)
        == sorted(n for n in files if n.startswith("data/ingredients/") and n.endswith(".yaml")),
        "frozen capture inventory changed; " + recovery,
    )
    _verify_source_inventory(target, files)
    for name, raw in files.items():
        path = ip.safe_path(target, name)
        ip.require(
            path.is_file() and path.read_bytes() == raw,
            "frozen capture bytes changed: " + name + "; " + recovery,
        )
    return target


def _verify_source_inventory(captured: Path, files: dict[str, bytes]) -> None:
    expected = {name for name in files if name.startswith("src/")}
    paths = list((captured / "src").rglob("*"))
    actual = {p.relative_to(captured).as_posix() for p in paths if p.is_file() or p.is_symlink()}
    ip.require(
        actual == expected and not any(p.is_symlink() for p in paths),
        "frozen source inventory changed; preserve capture for inspection before retry",
    )


def _populate(root: Path, stage: Path, files: dict[str, bytes], expected: dict) -> None:
    """Write a fresh private stage; failure preserves it without publishing it."""
    git(stage, "init", "--quiet")
    objects = (
        Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir").decode().strip())
        / "objects"
    )
    (stage / ".git/objects/info/alternates").write_text(str(objects) + "\n")
    (stage / ".git/HEAD").write_text(REVISION + "\n")
    for name, raw in files.items():
        path = ip.safe_path(stage, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
    (stage / "CAPTURE.json").write_bytes(ip.encode(expected))


# Execute only the saved package. -I excludes working PYTHONPATH; the explicit
# child environment also selects the saved src for native nested subprocesses.
_PROGRAM = r"""
import hashlib, json, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / 'src'))
from mediaingredientmech import identity_projection as ip
from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.validation.reviewed_export_route import check_route
action = sys.argv[2]
if action == 'load':
    loaded = native.load_review(root, root / ip.MAPPING_REVIEW)
    result = {k: loaded[k] for k in ('review', 'metadata', 'fields', 'rows', 'decisions', 'review_sha256')}
    result['review_path'] = str(loaded['review_path'])
    result['input_snapshot'] = {str(p): h for p, h in loaded['input_snapshot'].items()}
else:
    result = check_route(root, Path(ip.MAPPING_REVIEW), companion_review=Path(ip.REPORT_ROOT + '/companion-review.json'))
    if len(sys.argv) == 4:
        from mediaingredientmech.export.ingredient_bundle import export_bundle
        result['historical_companion'] = export_bundle(root, Path(ip.REPORT_ROOT + '/companion-review.json'), Path(sys.argv[3]))
modules = {}
for name, module in list(sys.modules.items()):
    if name.startswith('mediaingredientmech.') and getattr(module, '__file__', None):
        path = Path(module.__file__).resolve()
        if not path.is_relative_to(root / 'src/mediaingredientmech'):
            raise ValueError('checker imported outside saved src: ' + str(path))
        modules[path.relative_to(root / 'src/mediaingredientmech').as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
result['frozen_checker'] = {'src': str(root / 'src'), 'modules': modules}
print(json.dumps(result, sort_keys=True))
"""


def run_pinned(captured: Path, action: str, output: Path | None = None) -> dict:
    argv = [sys.executable, "-I", "-B", "-c", _PROGRAM, str(captured), action]
    if output is not None:
        argv.append(str(output.resolve()))
    result = subprocess.run(
        argv,
        cwd=captured,
        env={
            **os.environ,
            "PYTHONPATH": str(captured / "src"),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONNOUSERSITE": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_TERMINAL_PROMPT": "0",
        },
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    ip.require(result.returncode == 0, "saved-src proof failed: " + result.stderr)
    response = ip.document(result.stdout.encode())
    response["frozen_checker"]["revision"] = REVISION
    # Recheck code and input bytes after the real child has finished.
    files = snapshot_files(captured)
    _verify_source_inventory(captured, files)
    for name, raw in files.items():
        ip.require(
            (captured / name).read_bytes() == raw, "capture changed during saved-src proof: " + name
        )
    return response


def load_frozen_review(root: Path) -> dict:
    captured = frozen_root(root)
    loaded = run_pinned(captured, "load")
    loaded["review_path"] = Path(loaded["review_path"])
    loaded["input_snapshot"] = {Path(p): h for p, h in loaded["input_snapshot"].items()}
    return loaded


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--review", type=Path, default=Path(ip.MAPPING_REVIEW))
    parser.add_argument("--companion-review", type=Path, default=Path(COMPANION))
    parser.add_argument("--export-companion", type=Path)
    args = parser.parse_args()
    ip.require(
        args.review == Path(ip.MAPPING_REVIEW) and args.companion_review == Path(COMPANION),
        "unexpected frozen review selection",
    )
    captured = frozen_root(args.root)
    result = run_pinned(captured, "route", args.export_companion)
    result.update(frozen_commit=REVISION, frozen_tree=TREE, current_release_approval=False)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
