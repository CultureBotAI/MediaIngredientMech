"""Replay MIM's publication selector on complete subject histories for 17 holds.

2026-12-09, #1698 / #1723. Inputs are original canonical data, the verified
historical generation and its owners, and the paired release's SSSOM archive.
Writes one diagnostic JSON file. No review, canonical write or install occurs.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import tarfile
import tempfile
import types
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "cd567a48e760d0755ce4680f75dcf8e02a97e9e6"
OWNER_REV = "783620bbf7b891aca8e849891b40f255c98f6e98"
LOADER = "src/mediaingredientmech/curate/stable_publication_producer.py"
COMPARISON = "reports/successor_sssom_20261208/newly-held-native-comparison.json"
COMPARE_SHA = "9b57cebd59d41d56ceee2585947256535edcd484bd02cb838bf296c032cf67aa"
CANONICAL = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
PRIOR_SUPPRESSION = "ca9baa50726acbd0a338dcd77ed3ef3625da59254ca22e887e3bf2bf90b0560b"
NATIVE = "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670"
SIDECAR = "60c3040b7eb1dba370cc67318c98962e96b42e2c497e64ce7bc55b4554e2fbbd"
MANIFEST = "86754be99eaf3b0d6f2f74c4e1720c842a8a2d6bbad631fb7b5c0bde057ce0e6"
RELEASE = "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9"
PUBLISHED_COMPARISON = (
    "reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json"
)
PUBLISHED_REV = "a61317dce40759b9964153eaca58290c3f9e73f9"
PUBLISHED_SHA = "4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d"
COMMENT_REASONS = {
    429: "The current Ardacin B owner replaces the obsolete broad parent. Retain the original assertion and comment in historical provenance.",
    1570: "The hydrated owner has its own exact NCI identity. Preserve the previous CAS object as diagnostic history under the active withdrawal.",
    1571: "The hydrated owner has its own exact NCI identity. Preserve the historical local object without describing the NCI identity as its broad parent.",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked(raw, expected, label):
    require(sha(raw) == expected, f"Different bytes: {label}")
    return raw


def blob(revision, name):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(ROOT), "cat-file", "blob", f"{revision}:{name}"]
    )


def from_base(name, expected=None, *, revision=BASE):
    raw = blob(revision, name)
    require((ROOT / name).read_bytes() == raw, f"Changed checkout: {name}")
    return checked(raw, expected, name) if expected else raw


def digest(row):
    return sha(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


class Originals(dict):
    def read(self, name):
        return self[name]


@contextmanager
def private_operator(revision, parent):
    """Give the native loaders a private worktree for all pre-capture reads."""
    with tempfile.TemporaryDirectory(prefix="mim-comment-operator-", dir=parent) as temporary:
        root = Path(temporary).resolve() / "source"
        git = ["git", "--no-replace-objects", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(
            [
                *git,
                "clone",
                "--quiet",
                "--local",
                "--shared",
                "--no-checkout",
                str(ROOT),
                str(root),
            ],
            check=True,
        )
        run = [*git, "-C", str(root)]
        subprocess.run(
            [
                *run,
                "sparse-checkout",
                "set",
                "--no-cone",
                "/src/",
                "/scripts/",
                "/schema/",
                "/docs/*.md",
                "/*.md",
                "/.python-version",
                "/pyproject.toml",
                "/uv.lock",
            ],
            check=True,
        )
        subprocess.run([*run, "checkout", "--quiet", "--detach", revision], check=True)
        require(
            subprocess.check_output([*run, "rev-parse", "HEAD"]).decode().strip() == revision,
            "Private operator revision differs",
        )
        yield root


def selector(revision, root):
    # The loader and both dependencies it reopens belong to this private checkout.
    # The shared checkout remains an input check and is never used for nested compilation.
    for path in (
        LOADER,
        "src/mediaingredientmech/curate/adoption_producer.py",
        "src/mediaingredientmech/export/source_producer.py",
    ):
        require(
            (root / path).read_bytes() == from_base(path, revision=revision),
            f"Private operator bootstrap differs: {path}",
        )
    raw = blob(revision, LOADER)
    module = types.ModuleType("_checked_newly_held_selector")
    module.__file__ = str(root / LOADER)
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    capture, op = module.load(root, raw)
    require(capture.git["state"] == "git_commit", "Uncommitted native selector")
    for path, (raw, _) in capture.files.items():
        require(
            raw == from_base(path, revision=revision),
            f"Operator differs from selected revision: {path}",
        )
    return capture, op


def generation(directory, op):
    man = json.loads(
        checked(
            (directory / "candidate.sssom.tsv.manifest.json").read_bytes(), MANIFEST, "generation"
        )
    )
    candidate = checked((directory / "candidate.sssom.tsv").read_bytes(), NATIVE, "candidate")
    sidecar = checked((directory / "suppressed_aliases.tsv").read_bytes(), SIDECAR, "suppressions")
    require(
        {r["role"]: r["sha256"] for r in man["artifacts"]}
        == {"sssom": NATIVE, "suppressed_aliases": SIDECAR},
        "Manifest's selected artifacts differ",
    )
    pins = {Path(r["path"]): r["sha256"] for r in man["source_inputs"]}
    owners, records = {}, {}
    native = op.native()
    paths = {Path(k): v for k, v in man["owner_subjects"].items()}
    require(len(paths) == len(set(paths.values())) == 3368, "Incomplete historical owner roster")
    mim_roots = {p.parents[3] for p in paths}
    require(len(mim_roots) == 1, "Historical owners span more than one selected checkout")
    mim = mim_roots.pop()
    for path, identifier in paths.items():
        relative = path.relative_to(mim).as_posix()
        require(
            Path(relative).parent.as_posix()
            in {"data/ingredients/mapped", "data/ingredients/unmapped"}
            and Path(relative).suffix == ".yaml",
            "Unexpected historical owner path",
        )
        raw = checked(path.read_bytes(), pins[path], relative)
        record = native.load_yaml(raw)
        require(record["mim_id"] == identifier, "Original owner identity differs")
        owners[relative] = types.SimpleNamespace(content=raw)
        records[relative] = record
    originals = Originals()
    for name in (str(op.REGISTRY_PATH), str(op.LIFECYCLE_PATH), op.CONTRACT):
        originals[name] = checked((mim / name).read_bytes(), pins[mim / name], name)
    registry = op.parse_registry(
        originals[str(op.REGISTRY_PATH)], originals[str(op.LIFECYCLE_PATH)]
    )
    require(
        all(registry.states[s][0] == "active" for s in paths.values()),
        "Historical owner missing or inactive",
    )
    return man, candidate, sidecar, originals, owners, records


def release_decisions(path, old):
    raw = checked(path.read_bytes(), RELEASE, "reviewed SSSOM release")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        ledger = archive.extractfile("mapping-dispositions.tsv").read()
    decisions = list(csv.DictReader(io.StringIO(ledger.decode()), delimiter="\t", strict=True))
    require(len(old) == len(decisions) == 9620, "Incomplete canonical history")
    for pos, (row, decision) in enumerate(zip(old, decisions, strict=True), 1):
        require(
            int(decision["source_position"]) == pos
            and digest(row) == decision["row_sha256"]
            and all(
                row[key] == decision[key] for key in ("subject_id", "predicate_id", "object_id")
            ),
            "Canonical decision row differs",
        )
    return decisions


def choose_scope(requested, prior, generated, records, index):
    # Include every suppression in either direction, including its co-owners,
    # until the scientific subject view is closed over both physical sidecars.
    related = set(requested)
    groups = []
    for row in [*prior, *generated]:
        endpoints = {row["subject_id"], *json.loads(row["owner_subject_ids"])}
        ids = {records[index.lookup(value)]["mim_id"] for value in endpoints}
        groups.append(ids)
    while True:
        expanded = related.union(*(ids for ids in groups if ids & related))
        if expanded == related:
            break
        related = expanded
    for subject in related:
        require(
            records[index.lookup(subject)]["mim_id"] == subject,
            "Suppression dependency is absent from authenticated mapped owners",
        )
    return related


def check_comments(op, loaded, selected, entries, only):
    prior = json.loads(
        checked(
            blob(PUBLISHED_REV, PUBLISHED_COMPARISON), PUBLISHED_SHA, "original selector comparison"
        )
    )
    prior_by_pos = {
        pre["original_position"]: entry
        for entry in prior["all_subject_rows"]
        for pre in entry["canonical_preimages"]
    }
    positions = {only} if only is not None else set(COMMENT_REASONS)
    require(positions <= COMMENT_REASONS.keys(), "No comment correction specified for position")
    choices, targets = {}, {}
    for entry, item in zip(entries, selected["rows"], strict=True):
        for pre in entry["canonical_preimages"]:
            pos = pre["original_position"]
            if pos in positions:
                require(
                    prior_by_pos[pos] == entry and pre["release_disposition"] == "WITHHOLD",
                    "Historical physical selection or current hold differs",
                )
                require(len(entry["canonical_preimages"]) == 1, "Ambiguous original position")
                choices[item["entry_id"]] = {
                    "input_sha256": op.comment_input_sha256(item),
                    "reason": COMMENT_REASONS[pos],
                }
                targets[item["entry_id"]] = (pos, entry)
    require({pos for pos, _ in targets.values()} == positions, "Incomplete comment cohort")
    loaded.request["generated_comments"] = choices
    corrected = op._selection(loaded)
    require(
        {k: v for k, v in corrected.items() if k != "rows"}
        == {k: v for k, v in selected.items() if k != "rows"},
        "Unrelated selection history or suppressions changed",
    )
    results = []
    for before, after in zip(selected["rows"], corrected["rows"], strict=True):
        key = before["entry_id"]
        if key not in targets:
            require(before == after, "Unselected native row changed")
            continue
        pos, entry = targets[key]
        raw = before["proposed_row"]
        expected = dict(raw, comment=before["candidate_row"]["comment"])
        require(
            raw != expected
            and after
            == dict(
                before,
                proposed_row=expected,
                generated_comment_selection={
                    **choices[key],
                    "prior_proposed_row_sha256": digest(raw),
                },
            ),
            "Selected row changed outside the generated comment",
        )
        results.append(
            {
                "canonical_position": pos,
                "subject_id": entry["subject_id"],
                "owner_path": entry["owner_path"],
                "owner_sha256": entry["owner_sha256"],
                "generated_position": entry["original_generation_position"],
                "historical_row": entry["canonical_preimages"][0],
                "generated_row": before["candidate_row"],
                "generated_sha256": digest(before["candidate_row"]),
                "unamended_row": raw,
                "corrected_row": expected,
                "corrected_sha256": digest(expected),
                "scoped_entry_id": key,
                "scoped_selection": after["generated_comment_selection"],
                "selector_disposition": after["disposition"],
                "release_disposition": "WITHHOLD",
            }
        )
    return sorted(results, key=lambda item: item["canonical_position"])


def inspect(products, release, only, operator_revision=None, *, scratch_parent=None):
    revision = operator_revision or BASE
    require(re.fullmatch("[a-f0-9]{40}", revision), "Provide an immutable operator commit")
    if scratch_parent is None:
        scratch_parent = ROOT / ".temp"
        scratch_parent.mkdir(exist_ok=True)
    with private_operator(revision, scratch_parent) as root:
        capture, op = selector(revision, root)
        result = inspect_rows(products, release, only, operator_revision, revision, capture, op)
        for path, (raw, _) in capture.files.items():
            require(
                (ROOT / path).read_bytes() == raw, f"Shared operator changed during read: {path}"
            )
        return result


def inspect_rows(products, release, only, operator_revision, revision, capture, op):
    man, cand, new_side, inputs, owners, records = generation(products, op)
    old_raw = from_base(op.CANONICAL, CANONICAL)
    prior_raw = from_base(op.SUPPRESSIONS, PRIOR_SUPPRESSION)
    _, fields, old = op.read_sssom(Path(op.CANONICAL), content=old_raw)
    _, generated_fields, generated = op.read_sssom(Path("candidate"), content=cand)
    require(
        generated_fields == fields and len(fields) == 13 and len(generated) == 3543,
        "Unexpected SSSOM source",
    )
    decisions = release_decisions(release, old)
    comparison = json.loads(from_base(COMPARISON, COMPARE_SHA))["rows"]
    require(
        len(comparison) == len({r["source_position"] for r in comparison}) == 17,
        "Comparison does not contain 17 distinct held positions",
    )
    # The formally withdrawn CAS row 1570 shares its hydrated owner with new hold 1571.
    scope_position = 1571 if operator_revision and only == 1570 else only
    cases = [
        r for r in comparison if scope_position is None or r["source_position"] == scope_position
    ]
    require(cases, "Position outside the selected cohort")
    requested = {r["held_row"]["subject_id"] for r in cases}
    index = op.build_record_index(records)
    prior, new = op._sidecar(prior_raw), op._sidecar(new_side)
    scope = choose_scope(requested, prior, new, records, index)
    # Require stable subjects across the entire original before filtering; an
    # unexamined legacy alias outside the substring view could otherwise overlap.
    require(
        all(re.fullmatch(r"MIM:[0-9]{7}", row["subject_id"]) for row in old + generated),
        "An original SSSOM alias needs native resolution before selection",
    )

    def view(rows):
        return [(p, r) for p, r in enumerate(rows, 1) if r["subject_id"] in scope]

    old_view, new_view = view(old), view(generated)

    def suppression_view(rows):
        return [
            (p, row)
            for p, row in enumerate(rows, 1)
            if records[index.lookup(row["subject_id"])]["mim_id"] in scope
        ]

    prior_view, gen_view = suppression_view(prior), suppression_view(new)
    records_view = {index.lookup(s): records[index.lookup(s)] for s in sorted(scope)}
    cas = man["cas_dispositions"]
    cas_subjects = {item["owner"]["mim_id"] for item in cas["content"]["entries"]}
    require(
        scope.isdisjoint(cas_subjects),
        "Scoped CAS obligations require their original global positions",
    )
    require(
        all(item["candidate_position"] > len(new_view) for item in cas["held_rows"]),
        "A scoped position collides with an unrelated global mandatory CAS hold",
    )

    def rendered(raw, rows):
        return op._render_candidate(raw, fields, [row for _, row in rows])

    before = {
        op.CANONICAL: types.SimpleNamespace(content=rendered(old_raw, old_view)),
        op.SUPPRESSIONS: types.SimpleNamespace(
            content=op._tsv(op.SIDECAR_FIELDS, [r for _, r in prior_view])
        ),
    }
    loaded = types.SimpleNamespace(
        inputs=inputs,
        records=records_view,
        owners={p: owners[p] for p in records_view},
        before=before,
        candidate=rendered(cand, new_view),
        sidecar=op._tsv(op.SIDECAR_FIELDS, [r for _, r in gen_view]),
        manifest=man,
        generation={"adoption": None},
        request={"generation": {"sha256": MANIFEST}, "historical_reviews": []},
        history=[],
        successor=None,
    )
    selected = op._selection(loaded)
    entries = []
    for item in selected["rows"]:
        proposed = item["proposed_row"]
        before_rows = []
        for hist in item["before_rows"]:
            pos, raw = old_view[hist["position"] - 1]
            require(raw == hist["row"], "Scoped historical position lost its original row")
            before_rows.append(
                {
                    "original_position": pos,
                    "release_disposition": decisions[pos - 1]["disposition"],
                    "row_sha256": digest(raw),
                    "row": raw,
                }
            )
        candidate_pos = None
        if item["candidate_position"] is not None:
            candidate_pos, actual = new_view[item["candidate_position"] - 1]
            require(
                actual == item["candidate_row"] and len(proposed) == 13,
                "Incomplete selector postimage",
            )
            history = [entry["row"] for entry in before_rows] + [actual]
            source_tokens = dict.fromkeys(
                token for row in history for token in row["source"].split("|") if token
            )
            comments = dict.fromkeys(row["comment"] for row in history if row["comment"])
            require(
                proposed
                == dict(actual, source="|".join(source_tokens), comment=" ".join(comments)),
                "Proposed payload differs from the authenticated current row and native provenance",
            )
        else:
            require(proposed is None and before_rows, "Incomplete retired-row history")
        entries.append(
            {
                "subject_id": records[item["owner"]]["mim_id"],
                "owner_path": item["owner"],
                "owner_sha256": item["owner_sha256"],
                "canonical_preimages": before_rows,
                "original_generation_position": candidate_pos,
                "generated_row": item["candidate_row"],
                "proposed_row": proposed,
                "proposed_sha256": digest(proposed) if proposed else None,
                "selector_disposition": item["disposition"],
                "mandatory_disposition": item.get("mandatory_disposition"),
                "additional_mapping_review": item.get("additional_mapping_review"),
            }
        )
    require(
        len([e for e in entries if e["proposed_row"]]) == len(new_view)
        and sorted(b["original_position"] for e in entries for b in e["canonical_preimages"])
        == [p for p, _ in old_view],
        "Native selector dropped a sibling or prior row",
    )
    cases_out = []
    for case in cases:
        pos, owner = case["source_position"], case["owner_record"]
        row = old[pos - 1]
        require(
            row == case["held_row"]
            and decisions[pos - 1]["disposition"] == "WITHHOLD"
            and case["same_owner_bytes"],
            "Original hold differs",
        )
        cur = checked(blob(OWNER_REV, owner), case["current_owner_sha256"], owner)
        require(cur == owners[owner].content, "Current and generation owner differ")
        related = [
            e
            for e in entries
            if any(b["original_position"] == pos for b in e["canonical_preimages"])
        ]
        require(
            len(related) == 1 and related[0]["proposed_row"],
            "No unique native proposal for held assertion",
        )
        entry = related[0]
        same = [r for r in case["historical_rows_for_subject"] if r["same_predicate_and_target"]]
        require(
            len(same) == 1
            and same[0]["historical_position"] == entry["original_generation_position"]
            and same[0]["row"] == entry["generated_row"],
            "Historical reference does not match actual selector input",
        )
        selected_row = entry["proposed_row"]
        cases_out.append(
            {
                "canonical_position": pos,
                "subject_id": row["subject_id"],
                "current_release_disposition": "WITHHOLD",
                "current_hold_reason": case["current_hold_reason"],
                "generated_position": entry["original_generation_position"],
                "proposed_row_sha256": entry["proposed_sha256"],
                "fields_changed_from_held": [k for k in fields if row[k] != selected_row[k]],
                "fields_changed_from_generated": [
                    k for k in fields if entry["generated_row"][k] != selected_row[k]
                ],
                "prior_comment_carried_forward": bool(row["comment"])
                and row["comment"] in selected_row["comment"],
                "prior_comment_absent_from_generated": bool(row["comment"])
                and row["comment"] not in entry["generated_row"]["comment"],
            }
        )
    capture.verify()
    if operator_revision is not None:
        corrected = check_comments(op, loaded, selected, entries, only)
        capture.verify()
        return {
            "scope": "Subject-scoped native selection against the historical physical generation. Recompute the full publication entry IDs and input hashes and obtain both full-row assessments on the release candidate.",
            "operator_revision": revision,
            "operator_sha256": sha(
                blob(revision, "src/mediaingredientmech/curate/stable_sssom_publication.py")
            ),
            "original_selection_sha256": PUBLISHED_SHA,
            "canonical_sha256": CANONICAL,
            "release_sha256": RELEASE,
            "generation_manifest_sha256": MANIFEST,
            "generated_sssom_sha256": NATIVE,
            "canonical_suppression_sha256": PRIOR_SUPPRESSION,
            "generated_suppression_sha256": SIDECAR,
            "authenticated_generation_owners": len(owners),
            "original_canonical_rows": len(old),
            "original_generated_rows": len(generated),
            "native_rows_compared": len(entries),
            "corrections": corrected,
            "release_decisions_added": 0,
            "source_bindings_added": 0,
        }
    return {
        "scope": "Historical native generation, subject-scoped publication selection; no historical scientific reviews submitted and no installation requested.",
        "selector_source_base": BASE,
        "selector_sha256": sha(
            blob(BASE, "src/mediaingredientmech/curate/stable_sssom_publication.py")
        ),
        "current_owner_source_revision": OWNER_REV,
        "comparison_sha256": COMPARE_SHA,
        "release_sha256": RELEASE,
        "canonical_sha256": CANONICAL,
        "canonical_suppression_sha256": PRIOR_SUPPRESSION,
        "generation_manifest_sha256": MANIFEST,
        "generated_sssom_sha256": NATIVE,
        "generated_suppression_sha256": SIDECAR,
        "original_counts": {
            "canonical_rows": len(old),
            "generated_rows": len(generated),
            "generation_owners_authenticated": len(owners),
            "mapped_directory_owners": sum(Path(p).parent.name == "mapped" for p in owners),
            "unmapped_directory_owners": sum(Path(p).parent.name == "unmapped" for p in owners),
            "prior_suppression": len(prior),
            "generated_suppression": len(new),
        },
        "selected_subjects": sorted(requested),
        "sidecar_dependency_subjects": sorted(scope - requested),
        "cas_actions_outside_selected_subjects": sorted(cas_subjects),
        "cases": cases_out,
        "all_subject_rows": entries,
        "scoped_suppressions": selected["suppression"],
        "release_decisions_added": 0,
        "source_bindings_added": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("products", type=Path)
    parser.add_argument("release", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only-position", type=int)
    parser.add_argument(
        "--comment-operator",
        help="Test the selected generated comments with this exact operator commit",
    )
    args = parser.parse_args()
    report = inspect(
        args.products,
        args.release,
        args.only_position,
        args.comment_operator,
        scratch_parent=args.output.parent,
    )
    encoded = (json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(encoded)
    require(args.output.read_bytes() == encoded, "Persisted diagnostic differs")
    print(
        json.dumps(
            {
                "cases": len(report.get("corrections", report.get("cases", []))),
                "native_rows": report["native_rows_compared"]
                if "corrections" in report
                else len(report["all_subject_rows"]),
                "sha256": sha(encoded),
            }
        )
    )
