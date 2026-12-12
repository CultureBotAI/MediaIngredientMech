"""2026-12-08 Rhea source-local polymer dispositions: verify each reviewed class and seal the complete source census."""

import argparse
import json
import sqlite3
from collections import Counter
from pathlib import Path

import yaml
from check_rhea_named_class_cases import CHEBI, CLASS_DONOR, DONOR, DSMZ, pin, sha, verify
from rhea_chemical_authority import (
    PENDING,
    PUBLIC,
    REGISTERED_73,
    git,
    historical_tokens,
    native_index,
    norm,
    ref,
)
from shortlist_defined_kgm_materials import compact

SCREEN = "948e43e6e8bcca60f5083a6196f4f60e58cfc1683a92388c58a4332c037b89b0"
NAMES = "5724a602d2c3dbc54916b76d33f5b11068134369fa853a96a7dc25dc41773bd1"
LINEAR = "9d1a9887f194741fc9301f118db70e8f5914fccb"
DEFINITIONS = {
    "rheav:Compound_9828": (
        "CHEBI:18296",
        "CHEBI:62065",
        "site of sulfation is carbon 6",
        "chondroitin 6'-sulfate",
        "Variable 6-sulfated chondroitin polymer. Sulfation at carbon 6 distinguishes it from the differently substituted 4-sulfate sodium product. No counterion, charge or chain length assigned.",
    ),
    "rheav:Compound_11986": (
        "CHEBI:4439",
        "CHEBI:60059",
        "iduronyl",
        "dermatan",
        "Variable dermatan polymer, retaining the provider's unsulfated-class name. Its charged underlying form supports the polymer family only. No counterion, charge or chain length assigned.",
    ),
    "rheav:Compound_20578": (
        "CHEBI:234246",
        "CHEBI:234246",
        "at the reducing end",
        "[(1->4)-N-acetyl-beta-D-glucosaminyl](n)-N-acetyl-alpha-D-glucosamine",
        "Chitooligosaccharide class with the provider's explicit reducing-end configuration. This distinguishes the original named material from unrestricted chitin polymer. No fixed chain length or single structure assigned.",
    ),
}
RELATED = {
    "rheav:Compound_9597": (
        "EXISTING_OWNER_REVIEW",
        "whole_provider_class_has_an_existing_chitosan_owner_and_separate_charged_underlying_form",
    ),
    "rheav:Compound_11264": (
        "EXISTING_OWNER_REVIEW",
        "generic_alginate_owner_exists_but_source_index_cannot_ground_a_distinct_polymer_owner",
    ),
    "rheav:Compound_9827": (
        "HOLD",
        "source_beta_glucuronate_terminus_needs_a_whole_material_definition",
    ),
    "rheav:Compound_9829": (
        "HOLD",
        "prior_sulfated_salt_or_archive_needs_counterion_and_generic_owner_reconciliation",
    ),
    "rheav:Compound_14499": (
        "HOLD",
        "whole_glucuronoxylan_definition_and_related_archived_owner_must_be_reconciled",
    ),
    "rheav:Compound_14500": (
        "HOLD",
        "whole_methylated_glucuronoxylan_definition_and_related_existing_owner_must_be_reconciled",
    ),
    "rheav:Compound_14570": (
        "HOLD",
        "polygalacturonate_or_pectate_owner_overlap_and_no_separate_whole_authority_definition",
    ),
    "rheav:Compound_14573": (
        "HOLD",
        "methyl_esterified_pectin_owner_granularity_requires_review_and_whole_authority_lacks_definition",
    ),
}


def run(a):
    s = a.folder
    pin(s / "source-local-screen.json", SCREEN)
    pin(s / "material-name-hashes.json", NAMES)
    pin(a.chebi, CHEBI)
    old = json.loads((s / "source-local-screen.json").read_bytes())
    records = old["sources"]
    evidenced = {
        r["whole_source_id"]: r
        for r in json.loads((s / "material-name-hashes.json").read_bytes())["cases"]
        if r["local_family"] == "Compound"
    }
    verify(len(evidenced) == len(records) == 2247, "Original population changed")
    verify(
        git(a.repo, "merge-base", "--is-ancestor", CLASS_DONOR, a.revision) == b"",
        "Invalid native donor lineage",
    )
    owners, index, _, registry = native_index(a.repo, a.revision, a.owner_count)
    authority = {}
    handles = set()
    names = set()
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for sid, uid, _, _, _ in DEFINITIONS.values():
            for term in (sid, uid):
                if term in authority:
                    continue
                vals = {}
                for p, v in db.execute(
                    "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=? AND predicate IN ('rdfs:label','IAO:0000115','owl:deprecated','IAO:0100001','oio:hasExactSynonym','oio:hasRelatedSynonym','oio:hasAlternativeId','oio:hasDbXref','chemrof:generalized_empirical_formula')",
                    (term,),
                ):
                    vals.setdefault(p, set()).add(v)
                authority[term] = vals
                handles.update(
                    ref(v)
                    for v in {term}
                    | vals.get("oio:hasAlternativeId", set())
                    | vals.get("oio:hasDbXref", set())
                )
                names.update(
                    norm(v)
                    for v in vals.get("rdfs:label", set())
                    | vals.get("oio:hasExactSynonym", set())
                    | vals.get("oio:hasRelatedSynonym", set())
                )
    archives, rejected, old_names, _ = historical_tokens(
        a.repo,
        (PUBLIC, PENDING, REGISTERED_73, DSMZ, DONOR, CLASS_DONOR, a.revision),
        handles,
        names,
    )
    selected = []
    cases = []
    for r in records:
        mat = r["whole_material_id"]
        sc = evidenced[mat]
        r["original_material_relationship_counts"] = sc["links"]
        verify(
            sc["source_key"] == r["source_id"] and sc["name_sha256"] == r["original_name_sha256"],
            "Material role/name key mismatch",
        )
        if mat == "rheav:Compound_14707" and a.revision != CLASS_DONOR:
            verify(
                git(a.repo, "merge-base", "--is-ancestor", LINEAR, a.revision) == b"",
                "Source-local owner lineage changed",
            )
            raw = git(
                a.repo, "show", a.revision + ":data/ingredients/unmapped/Linear_maltodextrin.yaml"
            )
            live = yaml.safe_load(raw)
            ev = [
                e["inventory_category_evidence"]
                for e in live["curation_history"]
                if e.get("action") == "RECORDED_REACTION_INPUT_CATEGORY"
            ]
            verify(
                live["mim_id"] == "MIM:0009437"
                and live["mapping_status"] == "UNMAPPED"
                and len(ev) == 1
                and ev[0]["source_material_id"] == mat
                and ev[0]["original_source_key"] == r["source_id"]
                and ev[0]["source_evidence_sha256"] == r["original_role_sha256"],
                "Existing source-local case has different material identity",
            )
            r.update(
                disposition="EXISTING_NATIVE_SOURCE_LOCAL_OWNER",
                reason="current_native_whole_source_category_confirmed",
                existing_or_historical_owner_candidates=[live["mim_id"]],
                native_record_sha256=sha(raw),
            )
        if mat in RELATED:
            r["disposition"], r["reason"] = RELATED[mat]
            if mat == "rheav:Compound_11264":
                r["existing_or_historical_owner_candidates"] = sorted(index["name", "alginate"])
        if mat in DEFINITIONS:
            neutral, under, fragment, label, interpret = DEFINITIONS[mat]
            v = authority[neutral]
            u = authority[under]
            verify(
                sc["links"] == {"rheav:underlyingChebi": 1}
                and r["underlying_or_part_candidates"] == {"rheav:underlyingChebi": [under]}
                and r["polymer_index"] == "n"
                and r["original_namesake_count"] == 1,
                "Unexpected whole-vs-underlying or chain granularity",
            )
            verify(
                r["independent_whole_name_authority_candidates"] == [neutral]
                and v["rdfs:label"] == {label}
                and sha(norm(label)) == sc["normalized_name_sha256"],
                "Exact whole name changed",
            )
            verify(
                len(v["IAO:0000115"]) == 1
                and fragment in next(iter(v["IAO:0000115"]))
                and len(u["IAO:0000115"]) == 1,
                "No independent polymer-class definition",
            )
            for vv in (v, u):
                verify(
                    not vv.get("IAO:0100001")
                    and not any(
                        x.lower() not in {"false", "0"} for x in vv.get("owl:deprecated", set())
                    ),
                    "Inactive authority",
                )
            terms = {neutral, under}
            handles0 = {
                ref(x)
                for t in terms
                for x in {t}
                | authority[t].get("oio:hasAlternativeId", set())
                | authority[t].get("oio:hasDbXref", set())
            }
            names0 = {
                norm(x)
                for t in terms
                for x in authority[t]["rdfs:label"]
                | authority[t].get("oio:hasExactSynonym", set())
                | authority[t].get("oio:hasRelatedSynonym", set())
            }
            hits = set().union(
                *(index["name", n] | old_names[n] for n in names0),
                *(index["ref", h] for h in handles0),
            )
            historical = set().union(*(archives.get(h, set()) for h in handles0))
            bad = any(rejected[h] for h in handles0)
            checked = {
                "independent_whole_name_term": neutral,
                "typed_underlying_class": under,
                "whole_def_sha256": sha(next(iter(v["IAO:0000115"]))),
                "underlying_def_sha256": sha(next(iter(u["IAO:0000115"]))),
                "current_and_historical_owner_hits": sorted(hits),
                "prior_documentary_matches": len(historical),
                "explicit_prior_withhold": bad,
                "charge": None,
                "fixed_formula": None,
                "fixed_chain_length": None,
                "external_exact_mappings": [],
                "interpretation": interpret,
            }
            r["source_local_class_proof"] = checked
            if hits or historical or bad:
                r.update(
                    disposition="HOLD",
                    reason="additional_whole_or_ionic_alias_or_archive_requires_reconciliation",
                )
            else:
                r.update(
                    disposition="PROPOSE_SOURCE_LOCAL_UNMAPPED",
                    reason="unique_variable_length_whole_polymer_class_supported_by_separate_definition",
                    safe_material_label=label,
                )
        if r["disposition"] == "PROPOSE_SOURCE_LOCAL_UNMAPPED":
            selected.append({"row_sha256": sha(compact(r)), "row": r})
        cases.append(r)
    report = {
        "original_population": len(cases),
        "donor": a.revision,
        "registry_sha256": registry,
        "source_screen_sha256": SCREEN,
        "source_native_names_sha256": NAMES,
        "chebi_sha256": CHEBI,
        "decisions": dict(Counter(r["disposition"] for r in cases)),
        "reasons": dict(Counter(r["reason"] for r in cases)),
        "no_exact_external_rows": all(not r["external_exact_mappings"] for r in cases),
        "positive_materials": selected,
        "rows": cases,
    }
    with a.out.open("x") as f:
        json.dump(report, f, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        f.write("\n")
    verify(json.loads(a.out.read_bytes()) == report, "Material dispositions changed on disk")
    print(
        compact(
            {
                "decisions": report["decisions"],
                "case_hashes": {p["row"]["whole_material_id"]: p["row_sha256"] for p in selected},
                "receipt": sha(a.out.read_bytes()),
            }
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("repo", "folder", "chebi", "out"):
        p.add_argument("--" + k, required=True, type=Path)
    p.add_argument("--revision", default=CLASS_DONOR)
    p.add_argument("--owner-count", default=9436, type=int)
    run(p.parse_args())
