"""Exercise the native publication selector for nicotinic acid, MIM #1863, 2026-12-09.

Inputs are the frozen native MIM selector checkout, actual scoped Claw generation
and MIM historical canonical table. Output is one diagnostic selection report.
"""

import argparse
import hashlib
import json
import subprocess
import types
from pathlib import Path

REV = "5c598ad8a6fe6b1ef53f05459aa9876fd28ea9c4"
SUBJECT = "MIM:0001893"
OBJECT = "CHEBI:15940"
OWNER = "data/ingredients/mapped/Nicotinic_Acid.yaml"
ALIAS = "pyridine-3-carboxylic acid"
LOADER = "src/mediaingredientmech/curate/stable_publication_producer.py"
OLD = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
GENERATION = "a48fffcc1e71d02ecafd3a29112ee45cb6643fc467837f50161ff1b0e0e72dc1"
CURRENT = "c67e2215182841083ab16d42ca2ebd0fa71955da37e4537d29833fdc44ec7911"
SUPPRESSION = "853c9366c56d606a216e9760ff755560afd84bdca8a5f61e14944d00dcd39f59"
OWNER_SHA = "29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, text):
    if not condition:
        raise ValueError(text)


def blob(root, rel):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(root), "cat-file", "blob", REV + ":" + rel]
    )


def checked(path, pin):
    raw = path.read_bytes()
    require(sha(raw) == pin, "Changed original " + path.name)
    return raw


def subject_view(raw):
    lines = raw.splitlines(keepends=True)
    chosen = [
        line
        for line in lines
        if line.startswith((b"#", b"subject_id\t", (SUBJECT + "\t").encode()))
    ]
    return b"".join(chosen)


def row_digest(row):
    return sha(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


class SelectedBytes(dict):
    def read(self, path, pin=None):
        raw = self[path]
        require(pin is None or sha(raw) == pin, "Selected reference digest differs")
        return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "products", "canonical", "output"):
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    root = args.source.resolve()
    require(
        subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"]).decode().strip()
        == REV,
        "Incorrect selector Git revision",
    )
    raw = blob(root, LOADER)
    require((root / LOADER).read_bytes() == raw, "Selector loader differs from Git")
    module = types.ModuleType("_checked_nicotinic_selection_loader")
    module.__file__ = str(root / LOADER)
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    capture, op = module.load(root, raw)
    require(
        capture.git["state"] == "git_commit", "Native source is not the selected committed closure"
    )
    api = op.native()
    source_manifest = checked(args.products / "candidate.sssom.tsv.manifest.json", GENERATION)
    manifest = json.loads(source_manifest)
    candidate = checked(args.products / "candidate.sssom.tsv", CURRENT)
    sidecar = checked(args.products / "suppressed_aliases.tsv", SUPPRESSION)
    pins = {Path(item["path"]): item["sha256"] for item in manifest["source_inputs"]}
    owner_paths = {Path(p): subject for p, subject in manifest["owner_subjects"].items()}
    selected_path = next(p for p, subject in owner_paths.items() if subject == SUBJECT)
    mim = selected_path.parents[3]
    require(selected_path == mim / OWNER and pins[selected_path] == OWNER_SHA, "MIM owner differs")
    records, owners = {}, {}
    for path, subject in owner_paths.items():
        rel = path.relative_to(mim).as_posix()
        body = checked(path, pins[path])
        records[rel] = api.load_yaml(body)
        require(records[rel]["mim_id"] == subject, "Owner subject differs")
        owners[rel] = types.SimpleNamespace(content=body)
    inputs = SelectedBytes()
    for rel in (str(op.REGISTRY_PATH), str(op.LIFECYCLE_PATH), op.CONTRACT):
        inputs[rel] = checked(mim / rel, pins[mim / rel])
    original = checked(args.canonical, OLD)
    require(
        original == blob(root, op.CANONICAL), "Release canonical differs from selected Git blob"
    )
    prior_suppression = blob(root, op.SUPPRESSIONS)
    before = {
        op.CANONICAL: types.SimpleNamespace(content=subject_view(original)),
        op.SUPPRESSIONS: types.SimpleNamespace(content=subject_view(prior_suppression)),
    }
    # Only the selector is being exercised. Receipts and votes outside this
    # scientific diagnostic are intentionally empty and cannot grant installation.
    loaded = types.SimpleNamespace(
        inputs=inputs,
        records=records,
        owners=owners,
        before=before,
        candidate=candidate,
        sidecar=sidecar,
        manifest=manifest,
        generation={"adoption": None},
        request={"generation": {"sha256": GENERATION}, "historical_reviews": []},
        history=[],
        successor=None,
    )

    def select(result):
        return next(
            item
            for item in result["rows"]
            if item["candidate_row"]
            and item["candidate_row"]["subject_id"] == SUBJECT
            and item["candidate_row"]["object_id"] == OBJECT
        )

    ordinary = op._selection(loaded)
    original_selection = select(ordinary)
    actual = original_selection["proposed_row"]
    old = original_selection["before_rows"]
    require(
        len(old) == 1 and old[0]["row"]["object_id"] == OBJECT, "Expected one historical primary"
    )
    generated = original_selection["candidate_row"]
    require(
        actual["source"]
        == "|".join(
            dict.fromkeys((old[0]["row"]["source"] + "|" + generated["source"]).split("|"))
        ),
        "Native source retention changed",
    )
    require(
        actual["other"] == generated["other"]
        and actual["mapping_date"] == generated["mapping_date"]
        and not actual["validation_method"],
        "Native alias/date/stamp retention changed",
    )
    previous = old[0]["row"]
    require(
        "Nicotinate" in previous["other"].split("|")
        and "Nicotinate" not in actual["other"].split("|"),
        "Historical-only rejected alias reintroduced",
    )
    require(
        {"Niacor", "Niaspan", "Niacin (B3)"} <= set(actual["other"].split("|")),
        "Generated aliases differ",
    )
    limited = dict(actual, other=ALIAS)
    require(ALIAS in actual["other"].split("|"), "Systematic alias missing")
    for entry in ordinary["rows"]:
        entry["reason"] = "Diagnostic control to exercise the refusal of arbitrary output edits"
        entry["disposition"] = (
            "INSTALL_WITHHOLD" if entry["candidate_position"] else "REMOVE_WITH_HISTORY"
        )
    original_selection["proposed_row"] = limited
    raw_selection = api.encoded(ordinary)
    inputs["selection.json"] = raw_selection
    loaded.request["selection"] = {"path": "selection.json", "sha256": sha(raw_selection)}
    try:
        op._outputs(loaded)
    except ValueError as exc:
        refusal = str(exc)
        require(
            "complete derived selection differs; no arbitrary candidate edits" in refusal, refusal
        )
    else:
        raise ValueError("Native publication accepted a post-generation alias edit")

    _, fields, all_rows = op.read_sssom(Path("candidate"), content=candidate)
    selected = next(
        row for row in all_rows if row["subject_id"] == SUBJECT and row["object_id"] == OBJECT
    )
    require(selected == generated, "Physical generation row differs")
    selected["other"] = ALIAS
    # A one-field hypothetical illustrates the selector behavior if a future
    # reviewed, source-backed generator supplies it. This is never an accepted artifact.
    loaded.candidate = op._render_candidate(candidate, fields, all_rows)
    after = select(op._selection(loaded))["proposed_row"]
    require(after == limited, "Historical aliases changed the hypothetical corrected producer row")
    capture.verify()
    require(
        sha(args.canonical.read_bytes()) == OLD
        and sha((args.products / "candidate.sssom.tsv").read_bytes()) == CURRENT,
        "Scientific sources changed during diagnostic",
    )
    output = {
        "scope": "diagnostic projection of the committed native MIM selector, with one subject's authentic canonical history",
        "selector_revision": REV,
        "selector_sha256": sha(
            blob(root, "src/mediaingredientmech/curate/stable_sssom_publication.py")
        ),
        "claw_revision": manifest["source_revisions"]["claw"],
        "generation_manifest_sha256": GENERATION,
        "candidate_sha256": CURRENT,
        "generated_suppressions_sha256": SUPPRESSION,
        "canonical_sha256": OLD,
        "canonical_suppressions_sha256": sha(prior_suppression),
        "owner_sha256": OWNER_SHA,
        "owners": len(owners),
        "candidate_rows": len(all_rows),
        "historical_rows_for_primary": len(old),
        "candidate_position": original_selection["candidate_position"],
        "alias_counts": {
            "historical": len(previous["other"].split("|")),
            "generated": len(generated["other"].split("|")),
            "ordinary_selection": len(actual["other"].split("|")),
            "hypothetical": 1,
        },
        "date": {"historical": previous["mapping_date"], "native": actual["mapping_date"]},
        "added_source_tokens": [
            t for t in actual["source"].split("|") if t not in previous["source"].split("|")
        ],
        "ordinary_selected_row": actual,
        "ordinary_selected_row_sha256": row_digest(actual),
        "upstream_hypothesis_for_fresh_review": limited,
        "hypothetical_row_sha256": row_digest(limited),
        "arbitrary_post_generation_edit_refused": refusal,
        "release_decisions_added": 0,
        "source_coordinate_bindings_added": 0,
    }
    with args.output.open("x") as handle:
        handle.write(json.dumps(output, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    require(json.loads(args.output.read_bytes()) == output, "Persisted diagnostic differs")
    print(
        json.dumps(
            {
                key: output[key]
                for key in (
                    "candidate_rows",
                    "owners",
                    "alias_counts",
                    "date",
                    "hypothetical_row_sha256",
                    "arbitrary_post_generation_edit_refused",
                )
            }
        )
    )


if __name__ == "__main__":
    main()
