"""Check proposed KGM material intakes against an unpublished MIM allocation lineage.

December 2026, MIM issue 1638. Compare identity-only intake rows with the
native MIM aggregate documents committed at the two input revisions. Capture
unpublished owner leads separately so a registry gap cannot silently trigger
another allocation for the same material.
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from reconcile_kgm_material_vocabulary import label_key, records, series, sha

from mediaingredientmech.stable_ids import check_append_only, parse_registry, validate_records


def committed(repo, revision, path):
    return subprocess.check_output(["git", "-C", repo, "show", f"{revision}:{path}"])


def open_action(row, leads, labels, targets):
    """Choose a curation task only after earlier verified and held cases are handled."""
    if row["source_scope"] == "candidate_role_only":
        return "establish_ingredient_or_substrate_role"
    if (
        row["prior_reconciliation_required"] == "true"
        or row["owner_evidence"] == "conflicting_or_multiple_leads"
    ):
        return "resolve_identity_or_prior_disagreement"
    if leads:
        return "reconcile_with_unpublished_owner"
    if row["owner_evidence"] != "no_indexed_candidate":
        return "verify_existing_owner"
    if not labels and not targets and re.search(r"(?:^|:)[0-9a-f]{64}$", row["source_id"]):
        return "recover_source_material_identity"
    if row["source_scope"] == "original_source_spelling":
        return "reconcile_spelling_with_transformed_endpoint"
    return "assess_material_for_new_owner"


def pending(args):
    source = args.coverage / "material-coverage.tsv"
    coverage = json.loads((args.coverage / "summary.json").read_bytes())
    if sha(source) != coverage["material_coverage_sha256"]:
        raise ValueError("Coverage file differs from its receipt")
    revisions = args.published_revision, args.pending_revision
    if revisions[0] == revisions[1] or not all(
        re.fullmatch(r"[0-9a-f]{40}", revision) for revision in revisions
    ):
        raise ValueError("Distinct immutable published and pending Git revisions are required")
    if coverage.get("producer_snapshot") == "december-2026" and revisions != (
        "865c13d8e6be03144d555babcc4e916ba98eef68",
        "68bba8a68c79049e7602e4b10a12b1baf700d840",
    ):
        raise ValueError("Wrong commits for the authenticated December allocation comparison")
    pins = {}

    def read(ref, path):
        blob = committed(args.repo, ref, path)
        pins[f"{ref}:{path}"] = hashlib.sha256(blob).hexdigest()
        return blob

    exported = {
        "registry": "data/ids/mim_id_registry.tsv",
        "lifecycle": "data/ids/mim_id_lifecycle.tsv",
        "label_index": "docs/data/label_index.csv",
        "browser_records": "docs/data/ingredients.json",
        "record_index": "data/curated/all_ingredients_index.csv",
        "identifier_rejections": "mappings/unified_mapping_rejections.tsv",
    }
    for key, path in exported.items():
        published = read(args.published_revision, path)
        if hashlib.sha256(published).hexdigest() != coverage["inputs_sha256"][key]:
            raise ValueError(f"Published Git revision differs from the inventory's {key}")

    registries = []
    for name in ("mim_id_registry", "mim_id_lifecycle"):
        path = f"data/ids/{name}.tsv"
        base = read(args.published_revision, path)
        extra = read(args.pending_revision, path)
        check_append_only(extra, base, label=name)
        registries.append((base, extra))
    public, staged = [parse_registry(registries[0][i], registries[1][i]) for i in (0, 1)]
    native = {}
    for section in ("mapped", "unmapped"):
        raw = read(args.pending_revision, f"data/curated/{section}_ingredients.yaml")
        coll = yaml.load(raw, Loader=yaml.CSafeLoader)["ingredients"]
        for entry in coll:
            owner = entry["mim_id"]
            if owner in native:
                raise ValueError("Duplicate owner in pending aggregate")
            native[owner] = entry
    validate_records(staged, native)
    additional = set(native) - public.states.keys()
    names, aliases = defaultdict(set), defaultdict(set)
    for owner in additional:
        entry = native[owner]
        for alias in [owner, entry["identifier"], *entry.get("legacy_identifiers", ())]:
            aliases[alias].add(owner)
        for value in [
            entry["preferred_term"],
            *(s["synonym_text"] for s in entry.get("synonyms") or ()),
        ]:
            names[label_key(value)].add(owner)

    if args.out.exists():
        raise FileExistsError(args.out)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    actions_by_scope = defaultdict(Counter)
    considered = 0
    with tempfile.TemporaryDirectory(dir=args.out.parent) as workspace:
        result = Path(workspace) / "intake"
        result.mkdir()
        ledger = result / "owner-intake.tsv"
        with ledger.open("w", newline="", encoding="utf-8") as stream:
            fields = [
                "producer",
                "source_id",
                "roles",
                "source_scope",
                "source_labels",
                "source_target_ids",
                "published_owner_evidence",
                "published_candidates",
                "pending_owner_leads",
                "intake_action",
            ]
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(fields)
            for row in records(source):
                sid = row["source_id"]
                if args.only_id and sid != args.only_id:
                    continue
                considered += 1
                if row["source_decision"] == "verified":
                    action, leads = "retain_reviewed_source_link", set()
                elif row["source_decision"] == "withheld":
                    action, leads = "retain_explicit_hold", set()
                else:
                    targets = json.loads(row["source_target_ids"])
                    ids = [sid, *targets]
                    labels = json.loads(row["source_labels"])
                    leads = set().union(
                        *(aliases[i] for i in ids), *(names[label_key(s)] for s in labels)
                    )
                    action = open_action(row, leads, labels, targets)
                counts[action] += 1
                actions_by_scope[row["source_scope"]][action] += 1
                writer.writerow(
                    [
                        row["producer"],
                        sid,
                        row["roles"],
                        row["source_scope"],
                        row["source_labels"],
                        row["source_target_ids"],
                        row["owner_evidence"],
                        row["candidate_mim_ids"],
                        series(leads),
                        action,
                    ]
                )
        if not considered or (not args.only_id and considered != coverage["producer_source_pairs"]):
            raise ValueError("Intake failed to conserve the selected source universe")
        summary = {
            "published_revision": args.published_revision,
            "pending_revision": args.pending_revision,
            "unpublished_additional_owners": len(additional),
            "source_pairs": considered,
            "actions": counts,
            "actions_by_scope": actions_by_scope,
            "inputs_sha256": pins,
            "coverage_sha256": sha(source),
            "intake_sha256": sha(ledger),
        }
        (result / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        result.rename(args.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "out", "coverage"):
        ap.add_argument("--" + name, required=True, type=Path)
    for name in ("published-revision", "pending-revision"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--only-id")
    pending(ap.parse_args())
