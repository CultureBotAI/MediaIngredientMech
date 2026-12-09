"""Author the bounded MIM:0002830 review attachment (issue #1759; 2026-12-09).

Inputs: native inspector receipt and inspected, hashed source evidence.
Output: draft review YAML for the repository's validating immutable saver.
Scientific judgments below are authored by the reviewing agent, not inferred
from validator success. No corpus record or operational approval is written.
"""

import hashlib
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / ".temp/lanthanum-1759"
REPORT = ROOT / "reports/lanthanum_scope_1759"
TARGET = "MIM:0002830"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inspection = json.loads((PRIVATE / "final-inspection.json").read_text())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    started = datetime.fromtimestamp((PRIVATE / "inspection.json").stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    owner_paths = inspection["targets"][0]["owner_paths"]

    def evidence(identifier, kind, reference, summary, support="supports", locator=None, path=None, search=None):
        item = dict(evidence_id=identifier, kind=kind, reference=reference,
                    accessed_at=now, support=support, summary=summary)
        if locator:
            item["locator"] = locator
        if path:
            item["snapshot_sha256"] = sha(path)
        if search:
            item["search_scope"] = search
        return item

    def assessment(identifier, area, topic, summary, evidence_ids, **extra):
        return dict(assessment_id=identifier, area=area, topic=topic, outcome="supported",
                    summary=summary, target_ids=[TARGET], evidence_ids=evidence_ids, **extra)

    def check(identifier, command, summary, evidence_ids):
        return dict(check_id=identifier, name=identifier, status="passed", required=True,
                    summary=summary, target_ids=[TARGET], command=command,
                    exit_code=0, expected_exit_code=0, evidence_ids=evidence_ids)

    review = dict(
        schema_version="1.0.0", review_id=now.replace("-", "").replace(":", "") + "-lanthanum-hexahydrate-1759",
        kind="record", repository="CultureBotAI/MediaIngredientMech",
        title="Lanthanum nitrate hexahydrate and the exact MeSH concept registry scope",
        started_at=started, finished_at=now,
        reviewer=dict(identity="Codex lanthanum_scope", kind="agent", model="GPT-Rosalind",
                      independence="independent",
                      independence_basis="Fresh material assessment by an agent that did not author the historical owner or mapping. The review re-read native data, complete historical row, original MeSH RDF, actual 2026 browser record, and independent chemical sources."),
        skill=".claude/skills/curate-yaml-record/SKILL.md; lbnl-mech-record-review; shared-literature",
        completion="completed", verdict="pass_with_limitations", scientific_review=True,
        native_verdict="Exact material mapping scientifically supported with source qualification; operational promotion not performed",
        summary="The owner denotes La(NO3)3·6H2O, CAS 10277-43-7. NLM's edition-verified 2026 browser directly assigns that CAS to M0313204. Together with independent PubChem and supplier identity evidence, this supports the existing exact MeSH concept mapping despite its lanthanide wording. The raw RDF's parent relatedRegistryNumber links alone are insufficient. Preserve the exact concept, canonical label and current owner. This review does not restore a canonical row, approve a source binding or change native scientific/release status.",
        source=inspection["source"], targets=inspection["targets"],
        scope=dict(description="Material-level identity, supplied form, native chemical properties, synonyms, exact external mapping and complete recovered row for one current December owner.",
                   selection="Exactly MIM:0002830 at candidate f06fe05523e04c7473bc5c274531ef243f9207d7, assigned under issue 1759.",
                   coverage="full", population_size=1, reviewed_target_ids=[TARGET],
                   exclusions=[dict(target="Recipe occurrences, organism/growth claims, global source-to-MIM bindings and release promotion",
                                    reason="Outside the assigned material review. No complete source-occurrence or native operational acceptance review was performed.")]),
        checks=[
            check("native-inspect", ".venv/bin/python scripts/record_review.py inspect --targets .temp/lanthanum-1759/targets.yaml --input MAPPING_SEMANTICS.md --input reports/successor_sssom_20261208/primary-grounding-intake/owners.tsv",
                  "The exact owner was resolved and source bytes captured before assessment. Final inspection added all bounded source reports.", ["E-owner"]),
            check("strict-schema", "/Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.venv/bin/python scripts/validate_strict.py data/ingredients/mapped/LaNO33_X_6_H2O.yaml --workers 1 --out .temp/lanthanum-1759/strict.tsv",
                  "One file scanned, zero schema errors.", ["E-owner"]),
            check("term-label", "just validate-terms data/ingredients/mapped/LaNO33_X_6_H2O.yaml",
                  "Validation passed after allowing access to the existing uv cache. The first sandbox attempt failed on cache access. The successful run acquired its own mesh adapter and is not the frozen scientific authority.", ["E-rdf", "E-browser"]),
            check("m5-one-material", "python3 scripts/adhoc/inspect_lanthanum_scope_1759.py --mesh data/raw/mesh2026.nt.gz --intake historical-intake.tsv --output mesh-and-historical-row.json (absolute M5 paths recorded in reports/lanthanum_scope_1759/README.md)",
                  "One-material canary retained every direct/incoming triple for six named MeSH resources and all 13 historical row fields. M5 and returned report hashes matched.", ["E-rdf", "E-historical"]),
            check("native-and-browser", ".venv/bin/python scripts/adhoc/inspect_lanthanum_scope_1759.py --native-root . --nlm-html .temp/lanthanum-1759/nlm-browser-2026-C016534.html --output reports/lanthanum_scope_1759/current-owner-and-nlm-2026.json",
                  "Individual and aggregate owner agree semantically. Current canonical SSSOM has zero rows for the subject. The official HTML identifies edition 2026 and directly associates M0313204 with CAS10277-43-7.", ["E-owner", "E-browser"]),
        ],
        evidence=[
            evidence("E-owner", "record_content", "data/ingredients/mapped/LaNO33_X_6_H2O.yaml", "Read the whole current native record, matching aggregate entry, registry status and canonical row inventory.", path=ROOT / "data/ingredients/mapped/LaNO33_X_6_H2O.yaml"),
            evidence("E-rdf", "authority", "reports/lanthanum_scope_1759/mesh-and-historical-row.json", "Pinned MeSH2026 RDF defines M0313204 as Concept and T343204 as its preferred Term. Parent M0066608 carries related CAS numbers. No direct registry field is present on M0313204 in this raw representation.", locator="mesh.triples; archive SHA256 6997c24530cfbc698690e3d85ba5436e5ee56708f7f77073cbf8f502f3de7c5e", path=REPORT / "mesh-and-historical-row.json"),
            evidence("E-browser", "authority", "https://meshb-prev.nlm.nih.gov/record/ui?ui=C016534", "The actual 2026 browser directly assigns Registry Numbers10277-43-7 to Concept UI M0313204. This is a concept-level registry assertion, separate from parent related numbers and the containing SCR. Edition was verified in the HTML heading and NLM's prior-edition link.", locator="HTML heading and cp_1_1 concept panel; exact bounded excerpt in current-owner-and-nlm-2026.json", path=PRIVATE / "nlm-browser-2026-C016534.html"),
            evidence("E-pubchem", "database", "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/16211478/property/MolecularFormula,MolecularWeight,InChI,InChIKey/JSON", "CID16211478 gives H12LaN3O15, 433.01 and the complete La.3NO3.6H2O InChI, matching the native formula, mass and structure. Charge balance and component counts support the distinct hexahydrate.", path=REPORT / "pubchem-16211478.json"),
            evidence("E-supplier", "database", "https://www.sigmaaldrich.com/US/en/substance/lanthanumiiinitratehexahydrate4330110277437", "Inspected Sigma substance record associates lanthanum(III) nitrate hexahydrate, La(NO3)3·6H2O, CAS10277-43-7 and 433.01. Product331937 appears in its product list. Supplier identity comparison only, not original procurement attribution.", locator="Tavily advanced full-page extraction, successful substance page, 2026-12-09 UTC", path=PRIVATE / "web-extracts.json"),
            evidence("E-cas", "authority", "https://commonchemistry.cas.org/detail?cas_rn=10277-43-7", "CAS Common Chemistry names the registered substance lanthanum nitrate hexahydrate. Its rendered component/property payload conflicts with the ionic hexahydrate representation, so it was used only to check registry identity. No CAS structures or properties were imported.", locator="Full-page extraction, CAS name and registry number; CC BY-NC4.0 oracle-only use", path=PRIVATE / "web-extracts.json"),
            evidence("E-mediadive", "database", "reports/lanthanum_scope_1759/mediadive-1586.json", "The shared, verified ingredient catalogue has name La(NO3)3 x 6 H2O and CAS10277-43-7 for1586. Its separate fractional formula is inconsistent with that name and was not adopted as structure evidence.", locator="Catalogue SHA256 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb; data[id=1586]", path=REPORT / "mediadive-1586.json"),
            evidence("E-chebi", "search", "reports/lanthanum_scope_1759/chebi-target-search.json", "No candidate returned by the stated CAS-value, full-InChIKey-value or lanthanum/lanthanide nitrate text queries in the retained M5 ChEBI database.", support="context_only", path=REPORT / "chebi-target-search.json", search="Read-only SQLite queries across statements in the complete selected chebi.db file, SHA256081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7. Exact SQL and values retained. Independent of gitignore. Other releases and unindexed fields were not searched."),
            evidence("E-historical", "prior_review", "reports/lanthanum_scope_1759/mesh-and-historical-row.json", "Inspected all13 columns of the recovered historical exact row, including original date2026-11-10, confidence0.9, source tokens and La(NO3)3 x 6 H2O|CAS:10277-43-7 payload. Historical support is not a current installation approval.", support="context_only", locator="historical_intake.rows[0]", path=REPORT / "mesh-and-historical-row.json"),
        ],
        assessments=[
            assessment("A-material", "identity", "Exact metal, nitrate stoichiometry and hydration", "Retain the distinct lanthanum(III) nitrate hexahydrate owner and CAS10277-43-7. Its 1:3:6 component counts, native formula, mass and InChI are mutually consistent. Generic nitrate, other lanthanides, ions and other hydrates cannot replace the material.", ["E-owner", "E-pubchem", "E-supplier", "E-cas", "E-mediadive"],
                       dimensions=[dict(name="chemical_triage_status", value="CAS identity resolved; no ChEBI candidate under retained-snapshot queries", definition="Bounded chemical authority result, without global absence or structure transfer from CAS.", evidence_ids=["E-cas", "E-chebi"]),
                                   dict(name="license_guard", value="CURATE_ONLY_CAS_NC; no CAS structure import", definition="CAS name/RN served as a read-only oracle. Native properties were checked against PubChem and supplier identity.", evidence_ids=["E-cas", "E-pubchem"])]),
            assessment("A-mapping", "grounding", "Concept-level exact mapping despite a misleading preferred label", "Recommend retaining skos:exactMatch to mesh:M0313204 with CAS_RN_LOOKUP and explicit NLM2026 browser evidence. The direct CAS assignment plus independent material checks supports lanthanum specificity. Preserve the source label; do not substitute C016534, M0066608 or lexical term T343204.", ["E-rdf", "E-browser", "E-cas", "E-supplier", "E-pubchem"],
                       dimensions=[dict(name="target_iri", value="http://id.nlm.nih.gov/mesh/M0313204", definition="Stable target expansion in current canonical SSSOM curie_map. Frozen evidence subject adds /2026/ before M0313204.", evidence_ids=["E-owner", "E-rdf"])]),
            assessment("A-provenance", "provenance", "Full owner and historical row claims", "Raw and rejected formula labels retain their distinct provenance. The native record preserves the correct material form and does not attribute the supplier to its source. All historical row fields were read; its confidence and validation state are historical metadata, not a new numerical confidence estimate or release authorization.", ["E-owner", "E-historical", "E-mediadive"]),
            assessment("A-operational", "scope", "Scientific support versus operational promotion", "The current canonical row is absent. This source-level conclusion does not authorize row restoration, source binding, endpoint substitution or release. The exact MeSH concept must be emitted and checked in the applicable native successor path, including complete-row review and all current holds.", ["E-owner", "E-rdf", "E-historical"]),
        ],
        findings=[dict(finding_id="F1", issue_key="lanthanum-mesh-resource-terminology-1759", category="nomenclature", severity="minor", status="open", certainty="confirmed",
                       title="Native notes call the broader MeSH resource a descriptor",
                       description="The notes say 'broader descriptor'. The linked C016534 is an SCR_Chemical, with preferred concept M0066608. This wording should be qualified when the evidence is next curated. It does not invalidate the independently supported exact M0313204 material mapping.",
                       target_ids=[TARGET], field_paths=["notes"], evidence_ids=["E-owner", "E-rdf"], owner_paths=owner_paths,
                       disposition_reason="Retain under the existing source-scope review issue. This PR saves the scientific assessment and makes no corpus edit.",
                       external_issues=["https://github.com/CultureBotAI/MediaIngredientMech/issues/1759"])],
        actions=[dict(action_id="retain-qualified-recommendation", description="Carry this scientific recommendation into the current native row-review workflow while preserving all existing operational holds. Keep the exact concept target and direct 2026 registry evidence. During authorized curation, replace broader descriptor wording with the precise SCR/concept distinction. Leave the native record and release surfaces unchanged in this PR.", finding_ids=["F1"], target_ids=[TARGET], owner_paths=owner_paths,
                      acceptance_checks=["Any future row restores the same complete reviewed owner and exact target, retains source qualification and passes current native row-review gates.", "The emitted endpoint expands to http://id.nlm.nih.gov/mesh/M0313204 and resolves to the concept, not its SCR or lexical term.", "Any source-to-MIM binding receives its own complete occurrence/source review."])],
        limitations=[
            "Scientific identity review only. No native status, source binding, canonical assertion, graph endpoint or release was changed.",
            "NLM2026 RDF and browser expose different registry detail. Parent relatedRegistryNumber alone is insufficient. The source-qualified conclusion depends on the preserved edition-verified browser evidence.",
            "The MediaDive fractional formula and CAS rendered component/property data are inconsistent with the distinct ionic hydrate. They were not imported. This does not imply a defect in the checked native PubChem structure.",
            "The retained ChEBI query is bounded to the recorded snapshot and fields. No global claim that a more recent term does not exist is made.",
            "No crystallographic coordination, polymorph, purity, batch composition, organism, recipe or growth claim was reviewed. None is asserted by this recommendation.",
            "The original task's inspection checkpoint supplies started_at. Evidence accessed_at timestamps mark final reinspection while authoring, not provider retrieval times.",
        ],
        links=["https://github.com/CultureBotAI/MediaIngredientMech/issues/1759", "https://github.com/CultureBotAI/MediaIngredientMech/pull/1755", "reports/lanthanum_scope_1759/README.md"],
        tags=["chemical-identity", "lanthanum", "hydrate", "mesh-concept", "no-promotion"],
    )
    output = args.output
    with output.open("x") as stream:
        yaml.safe_dump(json.loads(json.dumps(review)), stream, sort_keys=False, allow_unicode=True)
    print(output)


if __name__ == "__main__":
    main()
