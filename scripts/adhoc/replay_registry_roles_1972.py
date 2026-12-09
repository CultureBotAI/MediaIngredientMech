"""Reopen one authenticated registry assertion through the explicit-role publisher.

Purpose/issue: #1972, 2026-12-09. Inputs: original MIM/KG Git objects, frozen
native TSVs and each actual scientific review's captured originals. Outputs:
material-only scoped canary receipt and ignored, hash-verified input packet.
Run Ardacin first; Ristocetin requires its persisted receipt. No enrollment,
full-source qualification, publication or new scientific vote is produced.
"""

import argparse
import csv
import io
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import yaml

from mediaingredientmech import primary_mapping_methods as primary
from mediaingredientmech.curate import registry_roles as roles
from mediaingredientmech.curate import registry_roles_publication
from mediaingredientmech.curate import stable_sssom_publication as historical
from scripts import record_review
from scripts.adhoc import replay_ardacin_registry_publication_1955 as previous

ROOT = Path(__file__).resolve().parents[2]
BASE = "077c592b76e9466ecacbb7c73d390f1da0d4179f"
RISTO_OWNER = "data/ingredients/mapped/Ristocetin_B.yaml"
RISTO_PROPOSAL = "reports/ristocetin_registry_identity_20261209/proposal.json"
RISTO_ROW = "ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0"
ARDACIN_ROW = "9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75"
REVIEWS = {
    "primary": (
        "17a5c40a94e913b9d4ddb65a2c872cf84a50543b",
        "20261209T231145Z-ristocetin-b-registry-primary",
        "mim-ristocetin-primary-1963",
    ),
    "skeptic": (
        "daf4fe9a4b504160a955af78aa3ed562342c5383",
        "20261209T230428Z-ristocetin-b-registry-skeptic",
        None,
    ),
}
sha, encoded, blob, require = previous.sha, previous.encoded, previous.blob, previous.require
Originals = previous.Originals


def acquire_ristocetin():
    inputs = {primary.SCHEMA: blob(BASE, primary.SCHEMA)}
    origins, refs = {}, {}
    for role, (revision, folder, worktree) in REVIEWS.items():
        path = f"reviews/structured/{folder}/review.yaml"
        md = path.removesuffix(".yaml") + ".md"
        raw, markdown = blob(revision, path), blob(revision, md)
        report = record_review.parse_review_bundle(path, raw, markdown)
        require(
            record_review.source_provenance(ROOT, report)["status"]
            not in {"invalid", "unverified"},
            "Original native review provenance failed",
        )
        refs[role] = {"path": path, "sha256": sha(raw), "markdown_sha256": sha(markdown)}
        for name, content in ((path, raw), (md, markdown)):
            inputs[name] = content
            origins[name] = {"commit": revision, "path": name, "sha256": sha(content)}
        for ref in report["source"]["inputs"]:
            name = ref["path"]
            content = (
                (ROOT.parent / worktree / name).read_bytes()
                if name.startswith(".temp/")
                else blob(revision, name)
            )
            require(sha(content) == ref["sha256"], "Changed original scientific input: " + name)
            require(
                name not in inputs or inputs[name] == content,
                "Conflicting scientific inputs: " + name,
            )
            inputs[name] = content
            origins[name] = {
                "commit": None if name.startswith(".temp/") else revision,
                "path": name,
                "sha256": sha(content),
            }
    proposal = json.loads(inputs[RISTO_PROPOSAL])
    require(
        primary._row_digest(proposal["proposed_row"])
        == proposal["proposed_row_sha256"]
        == RISTO_ROW,
        "Wrong complete Ristocetin proposal",
    )
    item = {
        "subject_id": proposal["proposed_row"]["subject_id"],
        "generated_row_sha256": proposal["historical_replacement_sha256"],
        "owner": {"path": RISTO_OWNER, "sha256": sha(inputs[RISTO_OWNER])},
        "proposal": {"path": RISTO_PROPOSAL, "sha256": sha(inputs[RISTO_PROPOSAL])},
        **refs,
    }
    return inputs, origins, item


def no_scoped_suppressions(products, subject, owner):
    before = blob(previous.OWNER_REV, historical.SUPPRESSIONS)
    generated = (products / "native-three-original/suppressed_aliases.tsv").read_bytes()
    identities = {subject, "MIM:" + Path(owner).stem}
    for raw in (before, generated):
        rows = list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))
        require(
            not any(
                any(identity in str(value) for identity in identities)
                for row in rows
                for value in row.values()
            ),
            "Selected material has a suppression; empty scoped sidecar is not valid",
        )
    return {"before_sha256": sha(before), "generated_sha256": sha(generated), "scoped_count": 0}


def ristocetin_selection(inputs, products):
    op = historical
    candidate = (products / "native-three-original/candidate.sssom.tsv").read_bytes()
    old = blob(previous.OWNER_REV, op.CANONICAL)
    held = (products / "mim-reviewed-successor-783620bbf/withheld_mappings.sssom.tsv").read_bytes()
    require(
        (sha(candidate), sha(old), sha(held))
        == (previous.NATIVE_SHA, previous.OLD_SHA, previous.HELD_SHA),
        "Original TSV differs",
    )
    _, fields, old_rows = op.read_sssom(Path("old"), content=old)
    _, new_fields, new_rows = op.read_sssom(Path("native"), content=candidate)
    _, held_fields, held_rows = op.read_sssom(Path("held"), content=held)
    require(fields == new_fields == held_fields and len(fields) == 13, "Original fields differ")
    subject = "MIM:0002208"
    old_view = [(i, row) for i, row in enumerate(old_rows, 1) if row["subject_id"] == subject]
    new_view = [(i, row) for i, row in enumerate(new_rows, 1) if row["subject_id"] == subject]
    require([i for i, _ in old_view] == [2465, 2466], "Original held positions differ")
    require([i for i, _ in new_view] == [2775], "Original generated positions differ")
    require(
        [r for _, r in old_view] == [r for r in held_rows if r["subject_id"] == subject],
        "Original held full rows differ",
    )
    owner = inputs[RISTO_OWNER]
    require(owner == blob(previous.OWNER_REV, RISTO_OWNER), "Frozen owner differs")
    context = Originals(
        {
            name: blob(previous.OWNER_REV, name)
            for name in (str(op.REGISTRY_PATH), str(op.LIFECYCLE_PATH), op.CONTRACT)
        }
    )
    empty = op._tsv(op.SIDECAR_FIELDS, [])
    loaded = SimpleNamespace(
        inputs=context,
        records={RISTO_OWNER: yaml.safe_load(owner)},
        owners={RISTO_OWNER: SimpleNamespace(content=owner)},
        before={
            op.CANONICAL: SimpleNamespace(
                content=op._render_candidate(old, fields, [r for _, r in old_view])
            ),
            op.SUPPRESSIONS: SimpleNamespace(content=empty),
        },
        candidate=op._render_candidate(candidate, fields, [r for _, r in new_view]),
        sidecar=empty,
        manifest={},
        generation={"adoption": None},
        request={"generation": {"sha256": previous.NATIVE_SHA}, "historical_reviews": []},
        history=[],
        successor=None,
    )
    selection = op._selection(loaded)
    return selection, {
        "canonical": {"sha256": previous.OLD_SHA, "positions": [2465, 2466]},
        "native": {"sha256": previous.NATIVE_SHA, "positions": [2775]},
        "withheld": {"sha256": previous.HELD_SHA, "dispositions": ["WITHHOLD", "WITHHOLD"]},
        "scoped_positions": "Generated position 1 corresponds to original 2775; before positions 1/2 correspond to original 2465/2466. The parent stays separate.",
    }


def persist(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    require(
        not path.exists() or path.read_bytes() == raw,
        "Refuse to overwrite different evidence: " + str(path),
    )
    path.write_bytes(raw)
    require(path.read_bytes() == raw and bool(raw), "Persisted artifact differs: " + str(path))


def verify_receipt(receipt, capture, packet):
    require(
        receipt["publication_producer_files"] == {p: sha(v[0]) for p, v in capture.files.items()},
        "Canary belongs to different producer bytes; re-canary this phase",
    )
    for path, pin in receipt["input_sha256"].items():
        require(sha((packet / path).read_bytes()) == pin, "Persisted original changed: " + path)
    selected = next(
        e for e in receipt["admitted_selection"]["rows"] if e.get("registry_row_admission")
    )
    proposal_ref = receipt["registry_admission"]["proposal"]
    proposal_raw = (packet / proposal_ref["path"]).read_bytes()
    require(sha(proposal_raw) == proposal_ref["sha256"], "Captured proposal changed")
    proposal = json.loads(proposal_raw)
    require(
        selected["proposed_row"] == proposal["proposed_row"]
        and primary._row_digest(selected["proposed_row"])
        == receipt["new_row_sha256"]
        == proposal["proposed_row_sha256"],
        "Actual complete admitted payload differs",
    )
    require(
        receipt["release_decisions_added"] == 0
        and receipt["source_qualification_verified"] is False,
        "Canary cannot qualify a release",
    )
    capture.verify()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("material", choices=("ardacin", "ristocetin"))
    parser.add_argument("--products", type=Path, required=True)
    parser.add_argument("--kg", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--packet", type=Path, default=ROOT / ".temp/registry-roles-1972/inputs")
    parser.add_argument("--prior-canary", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    capture, publisher = registry_roles_publication.implementation()
    if args.verify:
        receipt = json.loads(args.output.read_bytes())
        verify_receipt(receipt, capture, args.packet)
        print(
            json.dumps(
                {
                    "verified": str(args.output),
                    "sha256": sha(args.output.read_bytes()),
                    "actual_row_sha256": receipt["new_row_sha256"],
                }
            )
        )
        return
    prior_sha = None
    if args.material == "ardacin":
        inputs, origins, item = previous.acquire()
        selection, positions = previous.original_selection(inputs, args.products)
        declaration = ".temp/ardacin-mapping-primary/kg-declaration.tsv"
        imported = ".temp/ardacin-mapping-primary/original-mim-owner.yaml"
        role, expected = roles.SIBLING, ARDACIN_ROW
    else:
        require(args.prior_canary is not None, "A persisted sibling canary is required first")
        prior_raw = args.prior_canary.read_bytes()
        prior = json.loads(prior_raw)
        verify_receipt(prior, capture, args.packet)
        require(
            prior["new_row_sha256"] == ARDACIN_ROW
            and prior["registry_admission"]["registry_role"] == roles.SIBLING,
            "Wrong first canary",
        )
        prior_sha = sha(prior_raw)
        inputs, origins, item = acquire_ristocetin()
        selection, positions = ristocetin_selection(inputs, args.products)
        declaration = ".temp/ristocetin-primary/kg-declaration.tsv"
        imported = ".temp/ristocetin-primary/original-mim-owner.yaml"
        role, expected = roles.PRIMARY, RISTO_ROW
    proposal = json.loads(inputs[item["proposal"]["path"]])
    require(primary._row_digest(proposal["proposed_row"]) == expected, "Wrong target")
    positions["suppressions"] = no_scoped_suppressions(
        args.products, item["subject_id"], item["owner"]["path"]
    )
    kg_raw = subprocess.check_output(
        [
            "git",
            "--no-replace-objects",
            "-C",
            str(args.kg),
            "show",
            "78a0234605a5315fb2926ec4fdc61b3cda0345e0:kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv",
        ]
    )
    require(kg_raw == inputs[declaration], "Original KG declaration differs")
    require(
        blob("64765dc94ef1e18cbae8042ea9209c5678b2b1c4", item["owner"]["path"]) == inputs[imported],
        "Original MIM import differs",
    )
    entry = next(
        e
        for e in selection["rows"]
        if e["candidate_row"]
        and primary._row_digest(e["candidate_row"]) == item["generated_row_sha256"]
    )
    urls = proposal["proposed_row"]["source"].split("|")
    admission = {
        **item,
        "registry_role": role,
        "entry_id": entry["entry_id"],
        "input_sha256": primary._row_digest(entry),
        "historical_row_sha256": proposal["historical_held_registry_sha256"],
        "declaration": {
            "path": declaration,
            "sha256": sha(inputs[declaration]),
            "source_url": urls[0],
        },
        "import": {"path": imported, "sha256": sha(inputs[imported]), "source_url": urls[1]},
    }
    index = encoded({"schema_version": 2, "entries": [admission]})
    scoped = SimpleNamespace(
        root=ROOT,
        inputs=Originals({**inputs, roles.INDEX: index}),
        request={"review_inputs": {roles.INDEX: sha(index)}},
    )
    revised = publisher._registry_admission(scoped, selection)
    after = next(e for e in revised["rows"] if e["entry_id"] == entry["entry_id"])
    require(after["proposed_row"] == proposal["proposed_row"], "Admitted full row differs")
    require(
        after["registry_row_admission"]["prior_selection"] == entry,
        "Original selection/history changed",
    )
    require(
        [e for e in revised["rows"] if e["entry_id"] != entry["entry_id"]]
        == [e for e in selection["rows"] if e["entry_id"] != entry["entry_id"]],
        "Separate historical parent changed",
    )
    require(
        all(e.get("disposition") is None for e in revised["rows"]),
        "Canary introduced a release decision",
    )
    try:
        publisher._selection(SimpleNamespace(successor=None))
    except ValueError as exc:
        refusal = str(exc)
        require(
            "completed qualified correction required" in refusal,
            "Unexpected native qualified-source refusal",
        )
    else:
        raise ValueError("Native qualified selection accepted an absent source")
    for name, raw in inputs.items():
        persist(args.packet / name, raw)
    result = {
        "scope": "One real material and authentic scientific pair through captured native role admission; scoped historical selection only. No qualified full source or publication.",
        "registry_admission": admission,
        "native_selection": selection,
        "admitted_selection": revised,
        "originals": positions,
        "input_origins": origins,
        "input_sha256": {p: sha(raw) for p, raw in inputs.items()},
        "admission_input_sha256": scoped.registry_inputs,
        "new_row_sha256": expected,
        "prior_canary_sha256": prior_sha,
        "publication_source_refusal": refusal,
        "publication_producer_files": {p: sha(v[0]) for p, v in capture.files.items()},
        "native_transaction_code_preserved": all(
            getattr(publisher, name).__code__.co_code == getattr(historical, name).__code__.co_code
            for name in ("prepare", "apply", "verify_completed")
        ),
        "release_decisions_added": 0,
        "source_qualification_verified": False,
    }
    verify_receipt(result, capture, args.packet)
    persist(args.output, encoded(result))
    print(
        json.dumps(
            {
                "output": str(args.output),
                "sha256": sha(args.output.read_bytes()),
                "inputs": len(inputs),
                "row_sha256": expected,
                "role": role,
                "release_decisions_added": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
