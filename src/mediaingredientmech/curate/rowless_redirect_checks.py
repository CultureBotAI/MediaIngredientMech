"""Read-only v7 evidence checks for historical redirects (#1587 and #2171).

Use the original preparation, inspection, review and record snapshots. This
module cannot select a replacement, authorize a change or certify an application.
"""

import argparse
import copy
from pathlib import Path
from typing import Any

from mediaingredientmech.curate import stable_id_adoption as api

V7_OPERATOR = "a07bfd0a47a35c90afb14eb96284a04018fc0f22"
V7_SOURCE = "662c170b3d560f6bfae392c2a008769fe66e5ea7"
V7_PIN = "455131834ead65d57432a3f1ca2cbcc7385654aba43e202eac091d69d0aab801"
V7_MANIFEST = "035f1e50d30d333e153eb95f477aa6d94423164592859994a0fa69d5c419a59e"
V7_RECEIPT = "4723d4b952253717a6a8a2e4146026f3f2a40145d18871bd7368509cb6004383"
V7_REVIEWS = "71fdfe77a7bfe5b959292ebe87dce7a88c2683f22209c411f8788b60bfe58470"
V7_RESTRICTIONS = "ca3fa3f9d30902671289b73d7f3ddeac4b2ea1401aedd1960bc0fbbc0c99d787"
FOUR = {"MIM:0001521", "MIM:0003275", "MIM:0003279", "MIM:0003288"}
ROUTES = {
    "Na2s2o4": ("MIM:0001818", "Sodium_Dithionite", "MIM:0002307", "CHEBI:66870"),
    "Niso4_X_6_H2o": ("MIM:0001897", "Nickel_II_sulfate_hexahydrate", "MIM:0001884", "CHEBI:53437"),
}
V7_DIRECTORY = ".temp/rowless-four-v7/" + V7_SOURCE


def check(condition, message):
    if not condition:
        raise ValueError("V7 evidence: " + message)


def rowless_packet(manifest, receipt, reviews, rows):
    """Bind prepared evidence only. This check alone cannot admit an endpoint."""
    for value, pin, name in (
        (manifest, V7_MANIFEST, "prepared manifest"),
        (receipt, V7_RECEIPT, "inspection"),
        (reviews, V7_REVIEWS, "review index"),
        (rows[:1], receipt["outputs"]["classification.json"]["sha256"], "classification"),
        (rows[1:], receipt["outputs"]["identity.json"]["sha256"], "identities"),
    ):
        check(api.sha(api.encoded(value)) == pin, "different v7 " + name)
    first, identity = rows[:2]
    check(
        manifest["identity"] == receipt["identity"]
        and manifest["identity"]["head"] == V7_SOURCE
        and manifest["capability"] == "reviewed-four-owner-correction-after-qualified-intake-v7"
        and receipt["inspection_kind"] == "registered-inspection"
        and receipt["transferred_votes"] == 0
        and reviews["inspection_sha256"] == V7_RECEIPT
        and [r["mim_id"] for r in rows] == ["MIM:0001521", *sorted(FOUR)]
        and [(r["kind"], r["mim_id"]) for r in rows]
        == [(r["kind"], r["mim_id"]) for r in reviews["reviews"]]
        and first["replacement_sha256"] == identity["before_sha256"]
        and first["after"] == identity["before"]
        and first["after_path"] == identity["before_path"]
        and manifest["moves"] == {identity["before_path"]: identity["after_path"]}
        and identity["before_path"] not in manifest["after_inventory"],
        "inconsistent v7 evidence or relocation",
    )


def rowless_scopes(manifest, receipt, reviews, rows, operations, records):
    """Check the proposed policy projection without inferring application status."""
    rowless_packet(manifest, receipt, reviews, rows)
    check(set(operations) == FOUR, "wrong operation roster")
    inventory = manifest["after_inventory"]
    fields = ("inherited_holds", "residual_holds", "rejected_identifiers", "rejected_labels")
    owners: dict[str, dict[str, Any]] = {}
    for row in rows:
        mid = row["mim_id"]
        operation = operations[mid]
        path = operation["after_path"]
        # Classification is an intermediate record. Its path is retired by the identity step.
        check(
            operation["mim_id"] == mid
            and row["combined_sha256"] == operation["proposal"]["sha256"] == inventory[path]
            and row["review_evidence_sha256"] == receipt["private_input_sha256"]
            and row["review_scope"]["intermediate_export_allowed"] is False
            and all(api.digest(row[k]) == api.digest(operation[k]) for k in fields)
            and (
                row["kind"] == "classification"
                or (
                    row["after_path"] == path
                    and row["replacement_sha256"] == inventory[path]
                    and api.digest(row["after"]) == api.digest(records[path])
                )
            ),
            "v7 postimage or restrictions differ for " + mid,
        )
        owner = owners.setdefault(mid, {name: operation[name] for name in fields})
        owner[row["kind"]] = {
            "review_target_sha256": api.digest(row),
            "review_scope": row["review_scope"],
            "prior_references": row["prior_references"],
            "current_canonical_obligations": row["current_canonical_obligations"],
        }
    result = {
        "operator_revision": V7_OPERATOR,
        "operator_inventory_sha256": V7_PIN,
        "prepared_manifest_sha256": V7_MANIFEST,
        "inspection_sha256": V7_RECEIPT,
        "review_index_sha256": V7_REVIEWS,
        "review_evidence_sha256": receipt["private_input_sha256"],
        "prior_owner_restrictions": copy.deepcopy(owners),
    }
    check(api.digest(result) == V7_RESTRICTIONS, "v7 policy projection changed")
    return result


def check_candidate_tree(directory, paths):
    """Check only declared directories. Unexpected subtrees and links fail closed."""
    expected: dict[Path, set[str]] = {}
    for name in paths:
        api.relative(name)
        parent = directory
        for part in Path(name).parts:
            expected.setdefault(parent, set()).add(part)
            parent = parent / part
    check(bool(expected), "empty candidate outputs")
    for parent, children in expected.items():
        api.no_alias(parent)
        check({item.name for item in parent.iterdir()} == children, "unexpected candidate entries")


def verify_snapshot(directory, paths, inputs):
    """Recheck frozen inputs and the complete candidate file list."""
    for files in inputs:
        files.verify()
    check_candidate_tree(directory, paths)


def verify_routes(manifest, owners):
    """Check historical record pairs in both inventories without granting a redirect."""
    for source, (old, target, live, identifier) in ROUTES.items():
        for stem, mid, status in ((source, old, "REJECTED"), (target, live, "MAPPED")):
            name = f"data/ingredients/mapped/{stem}.yaml"
            pin = manifest["before_inventory"][name]
            check(manifest["after_inventory"][name] == pin, "redirect record changed")
            record = api.load_yaml(owners.read(name, pin))
            check(
                (record["mim_id"], record["mapping_status"], record["identifier"])
                == (mid, status, identifier),
                "different redirect record or material form",
            )
            if status == "REJECTED":
                check(not record.get("representative"), "redirect already present")
    return len(ROUTES)


def verify_reports(reviews, reports, request):
    """Check the twenty original files, including their bindings to the request."""
    seen = set()
    for pair in reviews["reviews"]:
        for role in ("primary", "skeptic"):
            report = pair[role]
            path = report["path"]
            check(path.endswith("/review.yaml") and path not in seen, "duplicate or invalid report")
            seen.add(path)
            for name, pin in (
                (path, report["sha256"]),
                (path.removesuffix(".yaml") + ".md", report["markdown_sha256"]),
            ):
                check(request["review_inputs"][name] == pin, "different review input")
                reports.read(name, pin)
    check(len(seen) == 10, "incomplete review set")
    return len(seen)


def verify_preparation(prepared, request, registered, reviews, owners):
    """Read local evidence only. Emit digests and counts without original record content."""
    stage = api.Inputs(api.root_path(prepared, "prepared files"))
    packet = api.Inputs(api.root_path(registered, "registered inspection"))
    reports = api.Inputs(api.root_path(reviews, "verified reviews"))
    records = api.Inputs(api.root_path(owners, "four historical source and target records"))
    request_file = api.FrozenFile.capture(Path(request).absolute())
    manifest = api.document(stage.read("manifest.json", V7_MANIFEST))
    check_candidate_tree(stage.root / "candidate", manifest["outputs"])
    check(api.sha(request_file.content) == manifest["request"]["sha256"], "different request")
    source = api.document(request_file.content)
    receipt = api.document(packet.read(V7_DIRECTORY + "/complete.json", V7_RECEIPT))
    index = api.document(reports.read("linked-reviews.json", V7_REVIEWS))
    rows = [
        row
        for name in ("classification.json", "identity.json")
        for row in packet.ref(receipt["outputs"][name])
    ]
    for path, pin in manifest["outputs"].items():
        stage.read("candidate/" + path, pin)
    operations = {op["mim_id"]: op for op in source["operations"]}
    final = {
        op["after_path"]: api.load_yaml(
            stage.read("candidate/" + op["after_path"], op["proposal"]["sha256"])
        )
        for op in operations.values()
    }
    scopes = rowless_scopes(manifest, receipt, index, rows, operations, final)
    count = verify_reports(index, reports, source)
    pairs = verify_routes(manifest, records)
    verify_snapshot(
        stage.root / "candidate",
        manifest["outputs"],
        (stage, packet, reports, records, request_file),
    )
    return {
        "prepared_manifest_sha256": V7_MANIFEST,
        "inspection_sha256": V7_RECEIPT,
        "review_index_sha256": V7_REVIEWS,
        "restrictions_sha256": api.digest(scopes),
        "candidate_outputs": len(manifest["outputs"]),
        "reports": count,
        "verified_target_pairs": pairs,
        "endpoint_reopened": False,
        "installation_authorized": False,
        "scientific_approval_added": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("prepared", "request", "registered", "reviews", "owners"):
        parser.add_argument("--" + item, required=True, type=Path)
    print(api.encoded(verify_preparation(**vars(parser.parse_args()))).decode(), end="")


if __name__ == "__main__":
    main()
