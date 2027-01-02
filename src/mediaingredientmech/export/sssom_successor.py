"""Validate an explicitly selected current review for the successor to December."""

from pathlib import Path

from mediaingredientmech import identity_projection as ip
from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.export.sssom_withdrawals import require
from mediaingredientmech.identity_projection_bundle import declared_sources
from mediaingredientmech.ingredient_bundle_contract import reviewed_products
from mediaingredientmech.validation.frozen_release_proof import COMPANION
from mediaingredientmech.validation.reviewed_export_route import (
    _merge_snapshots,
    _ordinary_evidence,
)

DIRECTORY = "reports/successor_sssom_20261208"
MAPPING = DIRECTORY + "/mapping-review.json"
PAIRED = DIRECTORY + "/companion-review.json"
SELECTION = DIRECTORY + "/release-selection.json"
POLICY_REVIEW = DIRECTORY + "/policy-review.json"
POLICY = "MAPPING_SEMANTICS.md"
KIND = "mim-reviewed-successor/v1"


def _companion_inputs(root, review):
    return {name: ip.safe_path(root, name).read_bytes() for name in declared_sources(review)}


def _claim_keys(claims):
    """Natural claim identities of an ordinary companion (including registry IDs)."""
    return {
        "mappings": {
            (row["subject_id"], row["predicate_id"], row["object_id"]) for row in claims["mappings"]
        },
        **{
            group: {row[key] for row in claims[group]}
            for group, key in (
                ("identifiers", "annotation_id"),
                ("products", "product_id"),
                ("occurrences", "occurrence_id"),
            )
        },
    }


def _check_companion(root, frozen, loaded, selection, snapshots):
    path = ip.safe_path(root, PAIRED)
    raw = path.read_bytes()
    require(ip.sha(raw) == selection["companion_review_sha256"], "paired review bytes differ")
    review = ip.document(raw)
    require(
        review["base_review"] == MAPPING
        and review["base_review_sha256"] == loaded["review_sha256"],
        "companion is bound to another mapping review",
    )
    sources = _companion_inputs(root, review)
    _ordinary_evidence(review, sources)
    _, claims = reviewed_products(review, sources)
    if "retained_obligations" not in claims:
        # A plain ordinary review can cover the full still-active original
        # cohort. A held, replaced, or removed claim requires native lineage.
        old = ip.document(ip.safe_path(frozen, COMPANION).read_bytes())
        _, previous = reviewed_products(old, _companion_inputs(frozen, old))
        old_keys, current_keys = _claim_keys(previous), _claim_keys(claims)
        require(
            all(keys <= current_keys[group] for group, keys in old_keys.items()),
            "original companion obligations omitted; native retained lineage required",
        )
    _merge_snapshots(snapshots, {path: ip.sha(raw)})
    _merge_snapshots(
        snapshots, {ip.safe_path(root, name): ip.sha(data) for name, data in sources.items()}
    )


def _triple(row):
    return row["subject_id"], row["predicate_id"], row["object_id"]


def load_successor(root: Path, historical: dict) -> dict:
    """Replay December holds, current policy, ordinary row proofs and companion."""
    root = root.resolve()
    frozen = historical["review_path"].parents[2]
    path = ip.safe_path(root, SELECTION)
    raw = path.read_bytes()
    selection = ip.document(raw)
    require(
        set(selection)
        == {
            "kind",
            "source_sha256",
            "mapping_review_sha256",
            "companion_review_sha256",
            "policy_review_sha256",
        }
        and selection["kind"] == KIND,
        "invalid successor selector",
    )
    snapshots = {path: ip.sha(raw)}
    review_path = ip.safe_path(root, MAPPING)
    loaded = native.load_review(root, review_path)
    review = loaded["review"]
    require(
        "identity_projection" not in review
        and review.get("source_sssom") == ip.SOURCE
        and review.get("owner_resolution") == "registered-permanent-withholds/v1",
        "successor requires current canonical review and complete permanent identity evidence",
    )
    require(
        loaded["review_sha256"] == selection["mapping_review_sha256"]
        and loaded["review"]["source_sha256"] == selection["source_sha256"],
        "successor selection differs from mapping review",
    )
    inputs = {name: ip.safe_path(root, name).read_bytes() for name in loaded["review"]["inputs"]}
    _ordinary_evidence(loaded["review"], inputs)
    policy_bytes = inputs[POLICY_REVIEW]
    policy = ip.document(policy_bytes)
    require(
        ip.sha(policy_bytes) == selection["policy_review_sha256"]
        and policy.get("current_policy_sha256") == ip.sha(inputs[POLICY])
        and policy.get("previous_policy_sha256")
        == ip.sha(ip.safe_path(frozen, POLICY).read_bytes())
        and all(
            isinstance(policy.get(k), str) and policy[k].strip() for k in ("assessment", "reviewer")
        ),
        "unbound or missing policy assessment",
    )
    _merge_snapshots(snapshots, loaded["input_snapshot"])
    _merge_snapshots(snapshots, historical["input_snapshot"])
    _check_companion(root, frozen, loaded, selection, snapshots)
    current = {
        _triple(row)
        for row, decision in zip(loaded["rows"], loaded["decisions"], strict=True)
        if decision["disposition"] == "SUPPORTED"
    }
    require(
        len(current) == sum(d["disposition"] == "SUPPORTED" for d in loaded["decisions"]),
        "duplicate supported mapping key",
    )
    withdrawn = {_triple(historical["rows"][i - 1]) for i in historical["withdrawals"]["positions"]}
    require(not current.intersection(withdrawn), "December withdrawal promoted in successor")
    previous = {
        _triple(row)
        for row, decision in zip(historical["rows"], historical["decisions"], strict=True)
        if decision["disposition"] == "SUPPORTED"
    }
    loaded["input_snapshot"] = snapshots
    loaded["withdrawals"] = historical["withdrawals"]
    loaded["frozen_checker"] = historical["frozen_checker"]
    loaded["successor_selection"] = {
        **selection,
        "selection_sha256": ip.sha(raw),
        "mapping_review": MAPPING,
        "companion_review": PAIRED,
        "policy_review": POLICY_REVIEW,
        "previous_policy_sha256": policy["previous_policy_sha256"],
        "current_policy_sha256": policy["current_policy_sha256"],
        "december_supported": len(previous),
        "kept": len(previous & current),
        "new": len(current - previous),
        "withdrawn_from_supported": len(previous - current),
    }
    native._check_snapshot(loaded)
    return loaded
