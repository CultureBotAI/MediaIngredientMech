"""Review the 51 fixed December companion claims against the current endpoint.

Inputs are the archived claims and sources, the current registry and the
successor ordinary mapping review. Outputs are companion claim, scope and
review files under reports/successor_sssom_20261208 for #1697 (2026-12-08).
"""

import argparse
import copy
import json
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from mediaingredientmech import identity_projection as ip
from mediaingredientmech import identity_projection_inventory as inventory
from mediaingredientmech import ingredient_bundle_contract as native
from mediaingredientmech.export.companion_producer import PATHS
from mediaingredientmech.export.sssom_successor import KIND, POLICY_REVIEW, SELECTION
from mediaingredientmech.identity_projection_bundle import (
    ARCHIVE,
    OLD_REVIEW,
    OLD_REVIEW_SHA,
    declared_sources,
)
from mediaingredientmech.mapping_scope import profile_metadata, validate_scope_row
from mediaingredientmech.retained_companion import CAPABILITY
from mediaingredientmech.review_claims import validate_review_decision

REPORT = "reports/successor_sssom_20261208"
BASE = REPORT + "/mapping-review.json"
REVIEWED_BASE_SHA256 = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
CLAIMS = REPORT + "/companion-claims.json"
PROOF = REPORT + "/companion-evidence.json"
SCOPES = REPORT + "/companion-scope.json"
REVIEW = REPORT + "/companion-review.json"
ORIGINAL_SCOPE = "reports/ingredient_bundle_20260924/scope-rulings.json"
BSA = "data/ingredients/mapped/Bovine_Serum_Albumin.yaml"
CHANGED = {
    "Acriflavine": "The corrected manual-curation method retains the source's two-component dye mixture. A superseded registry number remains source-qualified.",
    "Bovine_Serum_Albumin": "The current generic bovine serum albumin material remains distinct from individual products, fractions and source occurrences.",
    "Lysozyme": "The current local registry row identifies the generic material. Its specific preparation and the invalid source CAS are unresolved.",
    "Rifamycin": "The owner is the rifamycin family. The source-observation assertions and a specific family member have separate evidence requirements.",
    "Sorbitan_Monooleate": "The local subject denotes the named material. The method correction supplies no authority for a particular commercial product or CAS.",
    "Xanthine": "The corrected manual method identifies the curated xanthine form. The earlier CAS lookup method and the distinct contextual form need separate treatment.",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(document):
    return (
        json.dumps(document, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def write(root, name, raw):
    destination = root / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(raw)
    require(destination.read_bytes() == raw, "Output readback differs: " + name)


def ref(name, raw):
    return {"path": name, "sha256": ip.sha(raw)}


def albumin_source_claim(record, kind, payload):
    """Check the generic registry or exact supplier material at its original scope."""
    forms = record["supplied_form"]
    if kind == "product":
        return payload["source_payload"] in forms
    if kind == "identifier":
        if payload["source_id"] == "UNII:27432CM55Q":
            return (
                payload["source_status"] == "GENERIC (FAMILY)"
                and payload["raw_identifier"] == record["chemical_properties"]["cas_rn"]
                and "CAS " + payload["raw_identifier"] + " as GENERIC (FAMILY)" in record["notes"]
            )
        return any(
            payload["source_id"] == f"{form.get('supplier')}:{form.get('catalog_number')}"
            and form.get("cas_rn") == payload["raw_identifier"]
            for form in forms
        )
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--canary-owner", help="Write a single owner review to private staging")
    args = parser.parse_args()
    root = args.root.resolve()
    cache = {}

    def read(name):
        if name not in cache:
            cache[name] = ip.safe_path(root, name).read_bytes()
        return cache[name]

    def document(name):
        return native.read_json(read(name))

    old_path = ARCHIVE + OLD_REVIEW
    require(ip.sha(read(old_path)) == OLD_REVIEW_SHA, "Historical companion review differs")
    old = document(old_path)
    declared = declared_sources(old)
    historical = {name: read(ARCHIVE + name) for name in declared}
    _, old_products = native.reviewed_products(old, historical)
    require(len(old_products["owners"]) == 20, "Historical owner census changed")
    original = native.read_json(historical[old["claims_file"]])["claims"]
    require(len(original) == 51, "Historical claim census changed")
    old_decisions = {d["claim_id"]: d for d in old["decisions"]}
    original_scopes = native.read_json(historical[ORIGINAL_SCOPE])["cases"]
    migration = {r["path"]: r for r in document(ip.MANIFEST)["records"]}
    inputs = {ARCHIVE + name for name in declared} | {
        old_path,
        ip.MANIFEST,
        inventory.INVENTORY,
        *PATHS,
    }
    require(
        ip.sha(read(BASE)) == REVIEWED_BASE_SHA256,
        "Base review changed; assess the companion again",
    )
    base = document(BASE)
    metadata, fields, canonical = native._base_table(read(base["source_sssom"]))
    require(
        ip.sha(read(base["source_sssom"])) == base["source_sha256"]
        and len(canonical) == len(base["decisions"]),
        "Current canonical input does not match the base review",
    )
    indexed = {d["source_position"]: d for d in base["decisions"]}
    require(set(indexed) == set(range(1, len(canonical) + 1)), "Base decisions not complete")
    rows = defaultdict(list)
    for position, row in enumerate(canonical, 1):
        rows[row["subject_id"], row["predicate_id"], row["object_id"]].append(
            (row, indexed[position])
        )
    inputs.update({base["source_sssom"], "scripts/adhoc/review_successor_companion.py"})
    # Include the native full owner and mint inventory; retained replay checks
    # it against the historical assignments before admitting any current claim.
    inputs.update(
        n
        for group in ("inputs", "record_inputs")
        for n in base[group]
        if n.startswith(("data/ingredients/", "data/ids/"))
    )

    owners = {}
    scopes = {}
    changed = set()
    for claim in original:
        if claim["kind"] != "mapping":
            continue
        owner = claim["owner_record"]
        if args.canary_owner and owner != args.canary_owner:
            continue
        record = yaml.safe_load(read(owner))
        post_mint = migration[owner]
        permanent = record["mim_id"]
        require(
            post_mint["mim_id"] == permanent and record["mapping_status"] == "MAPPED",
            "Current companion owner differs: " + owner,
        )
        old_payload = claim["payload"]
        target = old_payload["object_id"]
        candidates = rows[permanent, old_payload["predicate_id"], target]
        require(len(candidates) == 1, "Not one current row for original scoped assertion: " + owner)
        current, decision = candidates[0]
        require(
            decision["owner_record"] == owner
            and decision["row_sha256"] == ip.sha(native.canonical_json(current))
            and base["record_inputs"][owner] == ip.sha(read(owner))
            and current["subject_label"] == record["preferred_term"],
            "Base mapping decision does not bind this current owner and row: " + owner,
        )
        base_proof = decision["review_evidence"]
        require(base["inputs"][base_proof] == ip.sha(read(base_proof)), "Changed base proof")
        validate_review_decision(
            decision, current, owner, ip.sha(read(owner)), {base_proof: read(base_proof)}, {}
        )
        inputs.add(base_proof)
        scope = original_scopes[old_payload["subject_id"]]
        require(
            old_payload["ext_subject_scope"]
            == old_payload["ext_object_scope"]
            == "mimscope:" + scope["scope"]
            and old_payload["ext_subject_composition"]
            == old_payload["ext_object_composition"]
            == "mimscope:" + scope["composition"],
            "Prior scope and composition do not cover both sides: " + owner,
        )
        current_sha = ip.sha(read(owner))
        if post_mint["after_sha256"] != current_sha:
            require(Path(owner).stem in CHANGED, "Newly changed companion owner: " + owner)
            assessment = CHANGED[Path(owner).stem]
            changed.add(owner)
        else:
            assessment = "The post-migration native record is byte-identical. Reviewed the original material scope and exact target against the complete current mapping."
        owners[owner] = (record, current, decision)
        scopes[permanent] = {
            "owner": owner,
            "owner_sha256": current_sha,
            "post_migration_owner_sha256": post_mint["after_sha256"],
            "target": target,
            "scope": scope["scope"],
            "composition": scope["composition"],
            "original_scope_sha256": ip.sha(historical[ORIGINAL_SCOPE]),
            "base_row_sha256": decision["row_sha256"],
            "base_disposition": decision["disposition"],
            "base_reason": decision["review_reason"],
            "assessment": assessment,
        }
    require(bool(owners), "Canary owner outside the original cohort")
    if not args.canary_owner:
        require(
            len(owners) == 20 and {Path(p).stem for p in changed} == set(CHANGED),
            "Unexpected current owner change set",
        )
    scope_raw = encode({"schema_version": 1, "cases": scopes})
    scope_sha = ip.sha(scope_raw)
    metadata = profile_metadata(metadata)
    metadata["curie_map"]["sha256"] = "urn:sha256:"

    claims, decisions, lineage, proofs = [], [], [], {}
    oblig = {
        "WITHHOLD": "The current base withholds this complete assertion. Preserve the prior scope as history and withhold identity authority.",
        "SUPPORTED": "The current base supports this complete target and the separate scope assessment supports the original material at the recorded level.",
    }
    for previous in original:
        owner = previous["owner_record"]
        if owner not in owners:
            continue
        record, current, base_decision = owners[owner]
        permanent = record["mim_id"]
        prior = old_decisions[previous["claim_id"]]
        claim = copy.deepcopy(previous)
        payload = claim["payload"]
        kind = claim["kind"]
        prior_id = previous["claim_id"]
        if kind == "mapping":
            outcome = base_decision["disposition"]
            require(prior["disposition"] == "SUPPORTED", "Coordinate historical negative mapping")
            payload.update(current)
            payload["ext_scope_review_status"] = outcome
            payload["ext_identity_authorized"] = "true" if outcome == "SUPPORTED" else "false"
            payload["ext_scope_evidence"] = "sha256:" + scope_sha
            validate_scope_row(payload, metadata)
            claim["claim_id"] = native.stable_id(
                "mapping", [payload[k] for k in ("subject_id", "predicate_id", "object_id")]
            )
            reason = oblig[outcome] + " " + scopes[permanent]["assessment"]
        else:
            owner_field = "owner_id" if kind == "identifier" else "ingredient_id"
            if payload[owner_field].startswith("MIM:"):
                require(
                    payload[owner_field] in record["legacy_identifiers"],
                    "Missing original owner alias",
                )
                payload[owner_field] = permanent
            # Source-observation and product claims on the changed albumin
            # owner carry supplied-form qualifications beyond generic identity.
            # In particular, the JCM220 original quantity has an explicit hold.
            if prior["disposition"] == "WITHHOLD":
                outcome, reason = (
                    "WITHHOLD",
                    "Retain original negative evidence and disabled eligibility. "
                    + prior["review_reason"],
                )
            elif owner == BSA and not albumin_source_claim(record, kind, payload):
                outcome, reason = (
                    "WITHHOLD",
                    "The current owner revises supplied-form and product attribution. The exact full source claim has not been confirmed by the current material and registry review.",
                )
                if payload.get("source_id") == "CultureMech:012955":
                    reason += " The previously reported JCM220 quantity is explicitly held in the current owner history."
            else:
                evidence = {
                    e["document_id"].removeprefix("urn:sha256:") for e in payload["evidence"]
                }
                live = {
                    n: ip.sha(read(n))
                    for n, expected in declared.items()
                    if expected in evidence and (root / n).is_file()
                }
                inputs.update(live)
                established = set(live.values())
                if owner == BSA and albumin_source_claim(record, kind, payload):
                    # The historical evidence locator names the entire old owner.
                    # This is a new field-level assessment of its cited CAS or
                    # complete supplied-form value against the current owner.
                    established.add(declared[owner])
                if evidence - established:
                    outcome, reason = (
                        "WITHHOLD",
                        "Source evidence bytes are preserved historically. Current source bytes do not independently confirm all fields of this claim.",
                    )
                else:
                    outcome, reason = (
                        "SUPPORTED",
                        "Verified the preserved full source claim and its cited document bytes. The permanent ID resolves to the same material. The original source status and eligibility remain scoped to that source.",
                    )
                    if owner == BSA:
                        reason += " The current native owner independently corroborates this exact catalog specification or source-qualified registry attribution."
            payload["review_status"] = outcome
            if kind == "identifier":
                if outcome == "WITHHOLD":
                    payload["xref_eligible"] = False
                payload["annotation_id"] = native.annotation_id(payload)
                claim["claim_id"] = payload["annotation_id"]
            native.validate_payload(kind, payload)
        claim_hash = ip.sha(native.canonical_json(claim))
        decision = {
            "claim_id": claim["claim_id"],
            "row_sha256": claim_hash,
            "owner_record": owner,
            "disposition": outcome,
            "review_reason": reason,
            "review_evidence": PROOF,
            "evidence_key": claim["claim_id"],
        }
        proofs[claim["claim_id"]] = {
            "row_sha256": claim_hash,
            "owner_record": owner,
            "owner_record_sha256": ip.sha(read(owner)),
            "review_reason": reason,
            "disposition": outcome,
            "base_row_sha256": base_decision["row_sha256"],
            "original_decision": prior["disposition"],
            "original_claim_sha256": prior["row_sha256"],
        }
        decisions.append(decision)
        claims.append(claim)
        lineage.append(
            {
                "previous_claim_id": prior_id,
                "previous_sha256": ip.sha(native.canonical_json(previous)),
                "claim_id": claim["claim_id"],
                "sha256": claim_hash,
            }
        )

    proof_raw = encode({"entries": proofs})
    for claim, decision in zip(claims, decisions, strict=True):
        validate_review_decision(
            decision,
            claim,
            claim["owner_record"],
            ip.sha(read(claim["owner_record"])),
            {PROOF: proof_raw},
            {},
            require_owner_path=True,
        )
    if args.canary_owner:
        name = ".temp/companion-successor-canary/" + Path(args.canary_owner).stem + ".json"
        write(root, name, encode({"scope": scopes, "decisions": decisions, "lineage": lineage}))
        print(name)
        return
    require(
        len(claims) == len(decisions) == len(proofs) == 51, "Full independent review census differs"
    )
    claim_raw = encode({"schema_version": 1, "claims": claims})
    inputs.update({PROOF, SCOPES})
    cache.update({PROOF: proof_raw, SCOPES: scope_raw})
    review = {
        "schema_version": 1,
        "claims_file": CLAIMS,
        "claims_sha256": ip.sha(claim_raw),
        "base_review": BASE,
        "base_review_sha256": ip.sha(read(BASE)),
        "record_inputs": {o: ip.sha(read(o)) for o in sorted(owners)},
        "inputs": {n: ip.sha(read(n)) for n in sorted(inputs)},
        "decisions": decisions,
    }
    held = any(
        d["disposition"] == "WITHHOLD" and c["kind"] == "mapping"
        for c, d in zip(claims, decisions, strict=True)
    )
    if held:
        review["retained_obligations"] = {
            "capability": CAPABILITY,
            "historical_review": ref(old_path, read(old_path)),
            "historical_sources": {n: ref(ARCHIVE + n, raw) for n, raw in historical.items()},
            "lineage": lineage,
        }
    sources = {n: read(n) for n in {*inputs, *owners, BASE}}
    sources[CLAIMS] = claim_raw
    _, validated = native.reviewed_products(review, sources)
    for name, raw in (
        (SCOPES, scope_raw),
        (CLAIMS, claim_raw),
        (PROOF, proof_raw),
        (REVIEW, encode(review)),
    ):
        write(root, name, raw)
    require(base["inputs"][POLICY_REVIEW] == ip.sha(read(POLICY_REVIEW)), "Policy review changed")
    selected = {
        "kind": KIND,
        "source_sha256": base["source_sha256"],
        "mapping_review_sha256": ip.sha(read(BASE)),
        "companion_review_sha256": ip.sha((root / REVIEW).read_bytes()),
        "policy_review_sha256": ip.sha(read(POLICY_REVIEW)),
    }
    write(root, SELECTION, encode(selected))
    print(
        json.dumps(
            {
                "decisions": Counter(d["disposition"] for d in decisions),
                "active": {
                    k: len(validated[k])
                    for k in ("mappings", "identifiers", "products", "occurrences")
                },
                "retained": validated.get("retained_obligations", {}).get(
                    "retained_claim_count", 0
                ),
                "review_sha256": selected["companion_review_sha256"],
                "selection_sha256": ip.sha((root / SELECTION).read_bytes()),
            }
        )
    )


if __name__ == "__main__":
    main()
