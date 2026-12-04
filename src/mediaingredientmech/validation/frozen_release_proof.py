"""Replay #1265 from regular Git blobs at its fixed accepted postimage.

The persistent private capture is checked against Git objects on every use.
It is historical evidence, never a current companion or scientific approval.
No fetch, checkout, source-ref update, cache repair or cleanup is performed.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

from mediaingredientmech import identity_projection as ip

REVISION = "f1040cf7ab66d14326e592a50596058fa6ec6f45"
TREE = "00f23dc4a2139d80acf7c400d65bb01bf16d8674"
COMPANION = ip.REPORT_ROOT + "/companion-review.json"


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(
        ["git", "--no-optional-locks", *args],
        cwd=root,
        timeout=120,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"},
    )


def snapshot_files(root: Path) -> dict[str, bytes]:
    ip.require(
        git(root, "rev-parse", REVISION + "^{tree}").decode().strip() == TREE,
        "frozen release tree differs",
    )
    names = [
        n.decode() for n in git(root, "ls-tree", "-rz", "--name-only", REVISION).split(b"\0") if n
    ]
    selected = {n for n in names if n.startswith(("data/", "src/", ip.REPORT_ROOT + "/"))}
    selected.add(ip.SOURCE)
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
        docs = ip.revision_files(root, REVISION, sorted(batch))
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
    return ip.revision_files(root, REVISION, sorted(selected))


def frozen_root(root: Path) -> Path:
    """Materialize once, then verify every captured byte; refuse a damaged capture."""
    root = root.resolve()
    files = snapshot_files(root)
    target = root / ".temp/sssom-frozen-proof" / REVISION
    ip.safe_path(root, str(target.relative_to(root)))
    marker = target / "CAPTURE.json"
    expected = {
        "revision": REVISION,
        "tree": TREE,
        "files": {name: ip.sha(raw) for name, raw in files.items()},
    }
    if not target.exists():
        target.mkdir(parents=True, exist_ok=False)
        git(target, "init", "--quiet")
        objects = (
            Path(
                git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
                .decode()
                .strip()
            )
            / "objects"
        )
        (target / ".git/objects/info/alternates").write_text(str(objects) + "\n")
        (target / ".git/HEAD").write_text(REVISION + "\n")
        for name, raw in files.items():
            path = ip.safe_path(target, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
        marker.write_bytes(ip.encode(expected))
    ip.require(
        marker.is_file()
        and not marker.is_symlink()
        and ip.document(marker.read_bytes()) == expected,
        "incomplete or changed frozen capture; preserve it for inspection",
    )
    ip.require(
        ip.record_paths(target)
        == sorted(n for n in files if n.startswith("data/ingredients/") and n.endswith(".yaml")),
        "frozen capture inventory changed",
    )
    for name, raw in files.items():
        ip.require(
            ip.safe_path(target, name).read_bytes() == raw, "frozen capture bytes changed: " + name
        )
    return target


def load_frozen_review(root: Path) -> dict:
    from mediaingredientmech.export.reviewed_sssom import load_review

    captured = frozen_root(root)
    return load_review(captured, captured / ip.MAPPING_REVIEW)


def main() -> None:
    from mediaingredientmech.export.ingredient_bundle import export_bundle
    from mediaingredientmech.validation.reviewed_export_route import check_route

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
    result = check_route(captured, args.review, companion_review=args.companion_review)
    if args.export_companion:
        result["historical_companion"] = export_bundle(
            captured, args.companion_review, args.export_companion
        )
    result.update(frozen_commit=REVISION, frozen_tree=TREE, current_release_approval=False)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
