"""2026-12-08 Rhea source-local whole-material triage. Preserve all typed identifiers and existing holds."""

import argparse
import csv
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from audit_rhea_material_inputs import CHEM_CONTEXT
from check_rhea_named_class_cases import (
    CHEBI,
    CLASS_DONOR,
    DONOR,
    DSMZ,
    FIRST,
    OPAQUE,
    pin,
    sha,
    verify,
)
from collect_other_kgm_material_vocabulary import CHEBI_ID, safe_name
from project_rhea_source_local_scope import ATTACH, CONTEXT
from rhea_chemical_authority import (
    PENDING,
    PUBLIC,
    REGISTERED_73,
    historical_tokens,
    native_index,
    norm,
    ref,
)
from shortlist_defined_kgm_materials import compact

SCOPE = "f46c11f8c9bdecd97dbbf2385eeb64db3ed033c135cdfd09a40679f08b87ec69"
SINGLE = "2e51cd773049fff942fdded3cd807efefd712390616276d685d8697dfd976a9a"
ACCESSIONED = "fd01ad2a5c71fcbda326a4f0c3757df73424e4dfb5e4788debb92c2d5fc2bff6"


def csv_rows(file):
    with file.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def run(a):
    s = a.folder
    for f, expected in (
        (s / "local-materials-checked-full.json", SCOPE),
        (s / "declared-named-cases-9436.json", SINGLE),
        (s / "opaque-full.json", OPAQUE),
        (s / "final/manifest.tsv", FIRST),
        (s / "declared-final/residual.tsv", ACCESSIONED),
        (a.chebi, CHEBI),
    ):
        pin(f, expected)
    cases = json.loads((s / "local-materials-checked-full.json").read_bytes())["cases"]
    names = {r["normalized_name_sha256"]: r["whole_material_id"] for r in cases}
    verify(len(cases) == len(names) == 2247, "Source-local identifiers or names duplicated")
    prior = {r["source_id"]: r for r in csv_rows(s / "final/manifest.tsv")}
    second = {r["source_id"]: r for r in csv_rows(s / "declared-final/residual.tsv")}
    membership = {
        r["source_key"]: r["relationships"]
        for r in json.loads((s / "opaque-full.json").read_bytes())["cases"]
    }
    localproof = json.loads((s / "declared-named-cases-9436.json").read_bytes())[
        "source_local_candidate"
    ]
    verify(set(membership) == {r["source_id"] for r in cases}, "Source-local coverage disagreement")
    if a.only:
        cases = [r for r in cases if r["whole_material_id"] == a.only]
        verify(len(cases) == 1, "Missing selected material")
    owners, native, _, ledger = native_index(a.repo, CLASS_DONOR, 9436)
    exact = defaultdict(set)
    labels = {}
    chem = defaultdict(lambda: defaultdict(set))
    native_hashes = defaultdict(set)
    for (kind, k), v in native.items():
        if kind == "name" and sha(k) in names:
            native_hashes[sha(k)].update(v)
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for sid, v in db.execute(
            "SELECT subject,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym') AND value IS NOT NULL"
        ):
            if not CHEBI_ID.fullmatch(sid):
                continue
            key = sha(norm(v))
            if key in names:
                exact[key].add(sid)
        wanted = set().union(
            *exact.values(), *(v for rr in membership.values() for v in rr.values())
        )
        for sid in sorted(wanted):
            for p, v in db.execute(
                "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=? AND predicate IN ('rdfs:label','IAO:0000115','oio:hasExactSynonym','oio:hasAlternativeId','oio:hasDbXref','IAO:0100001','owl:deprecated','rdfs:subClassOf')",
                (sid,),
            ):
                chem[sid][p].add(v)
            labels[sid] = (
                next(iter(chem[sid]["rdfs:label"])) if len(chem[sid]["rdfs:label"]) == 1 else ""
            )
    authoritative = set().union(*exact.values())
    all_handles = {
        ref(x)
        for sid in authoritative
        for x in {sid} | chem[sid]["oio:hasAlternativeId"] | chem[sid]["oio:hasDbXref"]
    }
    exact_names = {
        norm(n)
        for sid in authoritative
        for n in chem[sid]["rdfs:label"] | chem[sid]["oio:hasExactSynonym"]
    }
    exact_names.update(norm(r["safe_source_name"]) for r in cases if r["safe_source_name"])
    archives, rejects, old_names, history = historical_tokens(
        a.repo, (PUBLIC, PENDING, REGISTERED_73, DSMZ, DONOR, CLASS_DONOR), all_handles, exact_names
    )
    reviews = []
    for r in cases:
        kid = r["source_id"]
        current = prior[kid]
        scope = r["material_scope"]
        ids = sorted(exact[r["normalized_name_sha256"]])
        whole = r["whole_material_id"]
        verify(
            current["role"] == "reaction_input"
            and current["action"] == "UNRESOLVED"
            and second[kid]["action"] == "HOLD",
            "An earlier scientific disposition changed",
        )
        direct_names = set(native_hashes[r["normalized_name_sha256"]])
        refs = set()
        aliases = set()
        defined = False
        subset_overlap = []
        rejections = []
        old = []
        display = ""
        if len(ids) == 1:
            sid = ids[0]
            m = chem[sid]
            label = labels[sid]
            handles = {ref(v) for v in {sid} | m["oio:hasAlternativeId"] | m["oio:hasDbXref"]}
            nameset = {norm(n) for n in m["rdfs:label"] | m["oio:hasExactSynonym"]}
            refs = set().union(*(native["ref", h] for h in handles))
            aliases = set().union(*(native["name", n] | old_names[n] for n in nameset))
            rejections = sorted(h for h in handles if rejects[h])
            old = set().union(*(archives.get(h, set()) for h in handles))
            defined = (
                len(m["IAO:0000115"]) == 1
                and not m["IAO:0100001"]
                and not any(v.casefold() not in {"false", "0"} for v in m["owl:deprecated"])
            )
            if sid in prior or sid in second:
                subset_overlap.append(sid)
            if (
                label
                and safe_name(label)
                and not any(test.search(label) for test in (CONTEXT, ATTACH, CHEM_CONTEXT))
                and "[" not in label
                and "]" not in label
                and scope
                in {
                    "standalone_chemical_lexicon",
                    "standalone_polymer_lexicon",
                    "whole_material_needs_independent_scope",
                    "other_indexed_material_needs_definition",
                }
            ):
                display = label
        material = r["safe_source_name"] or display
        status = "HOLD"
        reason = scope
        all_owners = direct_names | refs | aliases
        if r["original_namesake_count"] != 1:
            reason = "whole_name_not_unique_in_original_authority"
        elif whole == localproof["whole_material_id"]:
            verify(
                kid == localproof["source_id"]
                and not all_owners
                and not rejections
                and not subset_overlap
                and ids == ["CHEBI:18398"]
                and material == "linear maltodextrin"
                and r["index"] == "n",
                "Verified class no longer distinct",
            )
            status = "PROPOSE_SOURCE_LOCAL_UNMAPPED"
            reason = "independently_reviewed_whole_polymer_class"
        elif scope in {
            "context_specific_material",
            "whole_carrier_or_residue_requires_identity",
            "relative_polymer_length_or_variable_offset",
            "composite_or_bracketed_material_needs_definition",
        }:
            pass
        elif len(ids) > 1:
            reason = "multiple_whole_name_authority_interpretations"
        elif rejections:
            reason = "documented_historical_identifier_or_source_hold"
        elif all_owners:
            reason = "existing_owner_or_competing_source_granularity"
            status = "EXISTING_OWNER_REVIEW"
        elif subset_overlap:
            reason = "original_accessioned_source_or_pending_chemical_overlap"
        elif old:
            reason = "archived_identity_mention_needs_curator_readback"
        elif ids and defined and material:
            reason = "unique_defined_whole_name_requires_substance_scope_review"
        elif material:
            reason = "named_source_material_needs_whole_definition_or_specificity"
        elif ids:
            reason = "whole_authority_name_lacks_verified_standalone_scope"
        item = {
            "source_id": kid,
            "whole_material_id": whole,
            "role": "reaction_input",
            "disposition": status,
            "reason": reason,
            "material_scope": scope,
            "safe_material_label": material,
            "original_role_sha256": current["source_evidence_sha256"],
            "original_name_sha256": r["source_name_sha256"],
            "polymer_index": r["index"],
            "original_namesake_count": r["original_namesake_count"],
            "independent_whole_name_authority_candidates": ids,
            "underlying_or_part_candidates": membership[kid],
            "existing_or_historical_owner_candidates": sorted(all_owners),
            "existing_or_pending_accessioned_source": subset_overlap,
            "active_explicit_definition": defined,
            "prior_reference_count": len(old),
            "explicit_prior_withhold_count": len(rejections),
            "external_exact_mappings": [],
        }
        reviews.append(item)
    result = {
        "donor": CLASS_DONOR,
        "native_registry_sha256": ledger,
        "original_source_projection_sha256": SCOPE,
        "original_rhea_local_predicate_sha256": OPAQUE,
        "accessioned_residual_sha256": ACCESSIONED,
        "named_class_proof_sha256": SINGLE,
        "case_count": len(reviews),
        "status": dict(Counter(r["disposition"] for r in reviews)),
        "reasons": dict(Counter(r["reason"] for r in reviews)),
        "sources": reviews,
    }
    if a.canary:
        old = json.loads(a.canary.read_bytes())["sources"]
        verify(len(old) == 1 and old[0] in reviews, "Canary no longer occurs in completed triage")
    with a.out.open("x") as f:
        json.dump(result, f, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    verify(json.loads(a.out.read_bytes()) == result, "Persisted full scope changed")
    print(compact({k: result[k] for k in ("case_count", "status", "reasons")}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "repo", "chebi", "out"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--only")
    p.add_argument("--canary", type=Path)
    run(p.parse_args())
