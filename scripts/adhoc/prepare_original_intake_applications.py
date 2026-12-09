"""Prepare native application references for the December MIM source selector, #1734 (2026-12-09).

Read the original approved dry runs and actual source-only applications, then compare every
declared output with its Git postimage. Keep raw source/recipe evidence in its acquisition.
"""

import argparse
import json
from pathlib import Path

from audit_successor_owner_intake_continuity import (
    FINAL,
    LIFECYCLE,
    MARKER,
    REGISTRY,
    SCOPE,
    SSSOM,
    changed,
    git,
    reader,
    sha,
)
from mediaingredientmech.curate import stable_id_adoption as native
from mediaingredientmech.curate.publication_guard import FrozenFile

OPERATIONS = (
    (
        "020bf5288",
        "defined-substrate-canary/applied.json",
        "defined-substrate-canary/dry-run-pinned.json",
    ),
    (
        "ebd3fea0f",
        "defined-substrate-batch/applied.json",
        "defined-substrate-batch/full-duplicate-screen-dry-run.json",
    ),
    (
        "6f8e64688",
        "second-cohort/native-canary-applied.json",
        "second-cohort/native-canary-dry.json",
    ),
    (
        "bd66e14e3",
        "second-cohort/native-remaining-applied.json",
        "second-cohort/native-remaining-dry.json",
    ),
    ("f87a1ee65", "mediadive-32/1035-native-applied.json", "mediadive-32/1035-native-dry.json"),
    ("2d542a71e", "mediadive-32/2437-native-applied.json", "mediadive-32/2437-native-dry.json"),
    (
        "69a395b3d",
        "rhea-reaction-only/native-proof-canary-applied.json",
        "rhea-reaction-only/native-proof-canary-dry.json",
    ),
    (
        "7a47f722d",
        "rhea-reaction-only/native-existing-canary-applied.json",
        "rhea-reaction-only/native-existing-canary-dry.json",
    ),
    (
        "d9e6e107d",
        "rhea-reaction-only/native-all-applied.json",
        "rhea-reaction-only/native-all-dry.json",
    ),
    (
        "b8f333712",
        "rhea-reaction-only/native-declared-class-canary-applied.json",
        "rhea-reaction-only/native-declared-class-canary-dry.json",
    ),
    (
        "a8a8d15c3",
        "rhea-reaction-only/native-class-full-applied.json",
        "rhea-reaction-only/native-class-full-dry.json",
    ),
    (
        "9d1a9887f",
        "rhea-reaction-only/source-local-applied.json",
        "rhea-reaction-only/source-local-dry.json",
    ),
    (
        "2f4094bbc",
        "rhea-reaction-only/native-molecular-canary-applied.json",
        "rhea-reaction-only/native-molecular-canary-dry.json",
    ),
    (
        "0e846179c",
        "rhea-reaction-only/native-molecular-full-applied.json",
        "rhea-reaction-only/native-molecular-full-dry.json",
    ),
    (
        "57a05b5c9",
        "rhea-reaction-only/extra-polymer-canary-applied.json",
        "rhea-reaction-only/extra-polymer-canary-dry.json",
    ),
    (
        "957dd4429",
        "rhea-reaction-only/extra-polymer-full-applied.json",
        "rhea-reaction-only/extra-polymer-full-dry.json",
    ),
    (
        "1aadd0e69",
        "typed-substrate-triage/native-polycarbonate-applied.json",
        "typed-substrate-triage/native-polycarbonate-dry.json",
    ),
)


def check_operation(root, archive, blob, spec):
    prefix, app_name, dry_name = spec
    rev = git(root, "rev-parse", "--verify", prefix + "^{commit}").decode().strip()
    parent = git(root, "rev-parse", rev + "^1").decode().strip()
    files = [FrozenFile.capture(archive / name) for name in (app_name, dry_name)]
    original, dry = [native.document(f.content) for f in files]
    native.require(
        original["state"] == "dependent_native_draft" and dry["state"] == "dry_run_only",
        f"{prefix} original dry-run/application states differ: {dry['state']}",
    )
    native.require(
        dict(original, state=dry["state"]) == dry, f"{prefix} original dry-run selection differs"
    )
    native.require(
        original.get("baseline", original.get("dependent_mim_head")) == parent
        and original["source_binding_edges"] == 0
        and original.get("new_public_release_assertions", 0) == 0,
        f"{prefix} source-only application or its acquisition differs",
    )
    diff = changed(root, parent, rev, [*SCOPE, SSSOM])
    declared = original["draft_sha256"]
    native.require(
        set(diff) <= set(declared) and not {LIFECYCLE, MARKER} & set(diff),
        f"{prefix} undeclared source/ledger/aggregate output",
    )
    native.require(
        all(
            name.startswith("data/ingredients/") or name in {*native.AGGREGATES, REGISTRY, SSSOM}
            for name in declared
        ),
        f"{prefix} unknown operation output",
    )
    for name, pin in declared.items():
        native.require(
            sha(blob(rev, name)) == pin, f"{prefix} original native afterimage differs: {name}"
        )
    for f in files:
        f.verify()
    return {
        "revision": rev,
        "first_parent": parent,
        "application": {"path": app_name, "sha256": sha(files[0].content)},
        "authorized_dry_run": {"path": dry_name, "sha256": sha(files[1].content)},
        "original_state": original["state"],
        "source_binding_edges": original["source_binding_edges"],
        "declared_outputs": len(declared),
        "changed_owner_paths": sum(p.startswith("data/ingredients/") for p in diff),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--originals", required=True, type=Path)
    parser.add_argument("--canary", action="store_true")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root, archive = args.root.resolve(), args.originals.resolve()
    with reader(root) as blob:
        steps = [
            check_operation(root, archive, blob, s)
            for s in (OPERATIONS[:1] if args.canary else OPERATIONS)
        ]
    data = {"scope": "original_source_draft_applications", "candidate": FINAL, "steps": steps}
    raw = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if not args.output.exists():
        with args.output.open("xb") as out:
            out.write(raw)
    native.require(
        FrozenFile.capture(args.output).content == raw, "existing selector evidence differs"
    )
    print(len(steps), sha(raw))


if __name__ == "__main__":
    main()
