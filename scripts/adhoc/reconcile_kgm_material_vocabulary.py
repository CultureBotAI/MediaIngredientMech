"""Compare organism-independent KGM vocabularies with the MIM registry.

December 2026 follow-up to MIM issue 1638. Takes five-column vocabulary TSVs,
the native registry/indexes, released mapping decisions and the earlier
source-specific decisions. Writes a reproducible coverage ledger, never an
assertion file. Only an admitted upstream source decision can populate the
verified-source-link column.
"""

import argparse
import csv
import hashlib
import json
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

VOCAB = ["producer", "role", "source_id", "label", "target_id"]
DECEMBER_LEDGER_PINS = {
    "decisions": "f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c",
    "verified": "67bf2837282d86b5738097215d2a4d5cb423ab6252ee42cdb4b0df97df83a68f",
    "open_queue": "60bb9e0d69f5aea3112847c8b83904a8e32b5f71a9853ea69dd013d383f07ecf",
}
OUT = [
    "producer",
    "source_id",
    "roles",
    "source_scope",
    "source_labels",
    "source_target_ids",
    "source_decision",
    "verified_mim_id",
    "owner_evidence",
    "candidate_mim_ids",
    "withheld_mim_ids",
    "prior_priority",
    "prior_reconciliation_required",
]


def records(path, separator="\t", required=(), exact=False):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter=separator)
        headers = reader.fieldnames or []
        if (exact and headers != required) or set(required) - set(headers):
            raise ValueError(f"Unexpected header: {path.name}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Malformed {path.name} row near line {reader.line_num}")
            yield row


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def series(values):
    return json.dumps(sorted(values), ensure_ascii=False, separators=(",", ":"))


def label_key(label):
    # Preserve punctuation, stereochemical notation and case. Label matches
    # remain candidates even when the label index reports only one owner.
    return unicodedata.normalize("NFC", label.strip())


def source_scope(roles):
    actual = {
        r for r in roles if not r.startswith("candidate_only_") and r != "legacy_chemical_candidate"
    }
    if not actual:
        return "candidate_role_only"
    if all(r.startswith("original_") for r in actual):
        return "original_source_spelling"
    if "medium_ingredient" in actual:
        return "medium_ingredient"
    if "medium_material_reference" in actual:
        return "medium_material_reference"
    if "reaction_input" in actual:
        return "reaction_input"
    return "source_typed_substrate"


class Owners:
    def __init__(self, repo, decisions):
        self.primary = defaultdict(set)
        self.legacy = defaultdict(set)
        self.labels = defaultdict(set)
        self.supported = defaultdict(set)
        self.negative = defaultdict(set)
        self.rejected_forms = defaultdict(set)
        self.active = set()
        id_root = repo / "data/ids"
        self.inputs = {
            "registry": id_root / "mim_id_registry.tsv",
            "lifecycle": id_root / "mim_id_lifecycle.tsv",
            "record_index": repo / "data/curated/all_ingredients_index.csv",
            "label_index": repo / "docs/data/label_index.csv",
            "browser_records": repo / "docs/data/ingredients.json",
            "identifier_rejections": repo / "mappings/unified_mapping_rejections.tsv",
            "sssom_decisions": decisions,
        }
        registered = [r["mim_id"] for r in records(self.inputs["registry"])]
        if len(set(registered)) != len(registered):
            raise ValueError("Duplicate permanent ID in native registry")
        terminal = {r["mim_id"] for r in records(self.inputs["lifecycle"])}
        self.active = set(registered) - terminal
        indexed = set()
        for row in records(self.inputs["record_index"], ","):
            owner = row["mim_id"]
            if owner in indexed or owner not in self.active:
                raise ValueError(f"Native owner index inconsistency for {owner}")
            indexed.add(owner)
            if row["identifier"]:
                self.primary[row["identifier"]].add(owner)
                if row["mapping_status"] in {"AMBIGUOUS", "REJECTED"}:
                    self.negative[row["identifier"]].add(owner)
            self.labels[label_key(row["preferred_term"])].add(owner)
        if indexed != self.active:
            raise ValueError("Current record index does not cover every active MIM owner")
        browser_ids = set()
        native_paths = {}
        for row in json.loads(self.inputs["browser_records"].read_bytes())["ingredients"]:
            owner = row["record_id"]
            if owner in browser_ids or owner not in self.primary[row["id"]]:
                raise ValueError("Browser record disagrees with the native record index")
            browser_ids.add(owner)
            relpath = Path("data/ingredients") / row["source_file"]
            if relpath.is_absolute() or ".." in relpath.parts:
                raise ValueError("Invalid native ingredient path")
            native_paths[owner] = relpath
            for identifier in row["legacy_identifiers"]:
                self.legacy[identifier].add(owner)
        if browser_ids != indexed:
            raise ValueError("Legacy identifier index is incomplete")
        for row in records(self.inputs["identifier_rejections"]):
            owner_key = row["mim_id"]
            resolved = self.primary[owner_key] | self.legacy[owner_key] | ({owner_key} & indexed)
            self.rejected_forms[label_key(row["ingredient_name"]), row["rejected_id"]].update(
                resolved
            )
        for row in records(self.inputs["label_index"], ","):
            if row["mim_id"] not in indexed:
                raise ValueError("Unknown label-index owner")
            if row["label"]:
                self.labels[label_key(row["label"])].add(row["mim_id"])
        checked_hashes = {}
        for row in records(decisions):
            owner = row["subject_id"]
            path = native_paths.get(owner)
            if path is None or row["owner_record"] != path.as_posix():
                raise ValueError("Released decision does not match the native owner")
            if owner not in checked_hashes:
                checked_hashes[owner] = sha(repo / path)
            if checked_hashes[owner] != row["owner_record_sha256"]:
                raise ValueError("Released decision has different owner bytes")
            if row["disposition"] not in {"SUPPORTED", "WITHHOLD"}:
                raise ValueError("Unrecognized mapping disposition")
            if row["predicate_id"] != "skos:exactMatch":
                continue
            index = self.supported if row["disposition"] == "SUPPORTED" else self.negative
            index[row["object_id"]].add(row["subject_id"])

    def assess(self, sid, labels, targets, prior, approved, preferred_lead=""):
        if approved:
            if approved not in self.active:
                raise ValueError(f"Verified case references an inactive owner: {approved}")
            return "verified_source_link", {approved}, set()
        if prior.get("priority") == "HOLD":
            # The historical owner proposal for this case is explicitly suppressed.
            return "source_withheld", set(), set()
        if sid.startswith("MIM.ingredient:"):
            registered_id = "MIM:" + sid.split(":", 1)[1]
        else:
            registered_id = sid
        direct = {registered_id} if registered_id in self.active else set()
        direct.update(self.primary[sid])
        direct.update(self.supported[sid])
        target_owners = set().union(*(self.primary[t] | self.supported[t] for t in targets))
        legacy = set().union(*(self.legacy[t] for t in {sid} | targets))
        negative = set().union(*(self.negative[t] for t in {sid} | targets))
        for label in labels:
            for target in {sid} | targets:
                negative.update(self.rejected_forms[label_key(label), target])
        names = set().union(*(self.labels[label_key(label)] for label in labels))
        if preferred_lead:
            names.add(preferred_lead)
        earlier = set()
        for column in (
            "candidate_mim_ids",
            "descriptor_supported_mim_ids",
            "registry_exact_supported_mim_ids",
        ):
            earlier.update(filter(None, prior.get(column, "").split("|")))
        for column in ("descriptor_withheld_mim_ids", "registry_exact_withheld_mim_ids"):
            negative.update(filter(None, prior.get(column, "").split("|")))
        if (earlier | negative) - self.active:
            raise ValueError("Historical case references unrecognized owner IDs")
        candidates = direct | target_owners | names | earlier | legacy
        if negative or len(candidates) > 1 or len(targets) > 1:
            evidence = "conflicting_or_multiple_leads"
        elif direct:
            evidence = "source_identifier_in_mim"
        elif target_owners:
            evidence = "target_identifier_in_mim"
        elif earlier:
            evidence = "prior_owner_proposal"
        elif legacy:
            evidence = "legacy_identifier_lead"
        elif names:
            evidence = "label_only"
        else:
            evidence = "no_indexed_candidate"
        return evidence, candidates, negative


def keyed(path):
    result = {}
    for row in records(path):
        key = row["lane"], row["source_id"]
        if key in result:
            raise ValueError(f"Duplicate previous source decision in {path.name}")
        result[key] = row
    return result


def producer_receipts(root, vocab):
    """Bind the full December run to actual collector outputs, not one-record probes."""
    files = {path.name: path for path in vocab}
    if len(vocab) != 3 or set(files) != {"baseline.tsv", "bacdive.tsv", "other.tsv"}:
        raise ValueError("Full December inventory requires all three distinct source projections")
    if (
        sha(files["baseline.tsv"])
        != "613ae48c658dd7df11e17a9898812b315aafc32a36c7f7cf6b2d9c4a4a039a6a"
    ):
        raise ValueError("Incomplete December baseline")
    inputs = {name: root / f"{name}-sources.json" for name in ("bacdive", "other")}
    bac, other = [json.loads(inputs[name].read_bytes()) for name in ("bacdive", "other")]
    if bac["selection"] != "all" or other["scope"] != "frozen producer audit":
        raise ValueError(
            "Single-case or single-producer evidence cannot certify the full inventory"
        )
    for name, expected, count in (
        ("bacdive", bac["tsv_sha256"], bac["distinct_rows"]),
        ("other", other["sha256"], other["vocabulary_rows"]),
    ):
        path = files[name + ".tsv"]
        frozen = {
            "bacdive": "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969",
            "other": "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e",
        }
        if (
            expected != frozen[name]
            or sha(path) != expected
            or sum(1 for _ in records(path, required=VOCAB, exact=True)) != count
        ):
            raise ValueError(f"Source projection differs from its receipt: {name}")
    leads = root / "baseline.canonical-owner-leads.tsv"
    if sha(leads) != "2c778ce4eb9646e4ee5c45f46357835b7365e36ed3d770e7eae5f7f520757dbc":
        raise ValueError(
            "Baseline canonical-name evidence differs from the pinned source projection"
        )
    inputs["baseline_name_leads"] = leads
    return inputs


def reconcile(args):
    if args.receipt_dir:
        for name, expected in DECEMBER_LEDGER_PINS.items():
            if sha(getattr(args, name)) != expected:
                raise ValueError(f"Input differs from the trusted December ledger: {name}")
    owners = Owners(args.repo, args.decisions)
    earlier = keyed(args.open_queue)
    verified = keyed(args.verified)
    if set(earlier) & set(verified):
        raise ValueError("The same source is listed as both pending and accepted")
    groups = {}
    paths = dict(owners.inputs, prior_queue=args.open_queue, prior_verified=args.verified)
    name_leads = {}
    if args.receipt_dir:
        paths.update(producer_receipts(args.receipt_dir, args.vocab))
        for item in records(paths["baseline_name_leads"]):
            key = item["producer"], item["source_id"]
            owner = item["preferred_name_candidate_mim_id"]
            if key in name_leads or owner not in owners.active:
                raise ValueError("Duplicate or unknown source-name lead")
            name_leads[key] = owner
    for i, path in enumerate(args.vocab):
        paths[f"vocabulary_{i + 1}_{path.name}"] = path
        for row in records(path, required=VOCAB, exact=True):
            key = row["producer"], row["source_id"]
            if not all(key) or not row["role"]:
                raise ValueError(f"Missing producer, source identifier or role in {path.name}")
            if args.only_id and row["source_id"] != args.only_id:
                continue
            roles, labels, targets = groups.setdefault(key, (set(), set(), set()))
            roles.add(row["role"])
            if row["label"]:
                labels.add(row["label"])
            if row["target_id"]:
                targets.add(row["target_id"])
    if not groups:
        raise ValueError("Empty vocabulary selection")
    if not args.only_id and (set(earlier) | set(verified)) - set(groups):
        raise ValueError("Previous source cohort was lost")
    totals, by_producer = Counter(), defaultdict(Counter)
    evidence_totals, by_role = Counter(), defaultdict(Counter)
    by_scope, producer_scopes = Counter(), defaultdict(Counter)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.out.exists():
        raise FileExistsError(args.out)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as workspace:
        stage = Path(workspace) / "coverage"
        stage.mkdir()
        ledger = stage / "material-coverage.tsv"
        with ledger.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(OUT)
            for (producer, sid), (roles, labels, targets) in sorted(groups.items()):
                key = producer, sid
                prior = earlier.get(key, {})
                approved = verified.get(key, {}).get("owner", "")
                evidence, candidates, held = owners.assess(
                    sid, labels, targets, prior, approved, name_leads.get(key)
                )
                status = (
                    "verified"
                    if approved
                    else "withheld"
                    if prior.get("priority") == "HOLD"
                    else "open"
                )
                historical_hold = prior.get("historical_cm_disposition") == "WITHHOLD"
                needs_reconciliation = (
                    prior.get("priority") == "P2"
                    or historical_hold
                    or any(role.endswith("_withheld") for role in roles)
                )
                scope = source_scope(roles)
                writer.writerow(
                    (
                        producer,
                        sid,
                        series(roles),
                        scope,
                        series(labels),
                        series(targets),
                        status,
                        approved,
                        evidence,
                        series(candidates),
                        series(held),
                        prior.get("priority", ""),
                        str(needs_reconciliation).lower(),
                    )
                )
                totals[status] += 1
                evidence_totals[evidence] += 1
                by_producer[producer][status] += 1
                by_scope[scope] += 1
                producer_scopes[producer][scope] += 1
                for role in roles:
                    by_role[role][status] += 1
        summary = {
            "producer_source_pairs": len(groups),
            "distinct_source_id_strings": len({k[1] for k in groups}),
            "registered_active_owners": len(owners.active),
            "producer_snapshot": "december-2026" if args.receipt_dir else "supplied-vocabulary",
            "source_decisions": totals,
            "owner_evidence": evidence_totals,
            "by_producer": by_producer,
            "by_source_scope": by_scope,
            "source_scopes_by_producer": producer_scopes,
            "by_role_nonexclusive": by_role,
            "scope": "Material vocabulary supplied as input; pending links and label matches are advisory.",
            "inputs_sha256": {k: sha(v) for k, v in paths.items()},
            "material_coverage_sha256": sha(ledger),
        }
        (stage / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "decisions", "open-queue", "verified", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--vocab", nargs="+", type=Path, required=True)
    parser.add_argument("--only-id")
    parser.add_argument(
        "--receipt-dir", type=Path, help="Require the full pinned December producer handoff."
    )
    reconcile(parser.parse_args())
