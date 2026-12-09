#!/usr/bin/env python3
"""Assemble this agent's native MIM #1910 review, 2026-12-09.

Inputs: native inspection JSON and independently verified trace JSON. Output:
staged YAML for record_review.py validate/save; no corpus or release mutations.
The scientific prose below is an authored assessment, not a generated verdict.
"""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--target-json", action="store_true", help="Append a JSON-targeted native observation without rewriting the TSV review")
args = parser.parse_args()
STAGE = ROOT / ".temp/rifamycin-skeptic"
TRACE = ROOT / "reports/rifamycin_skeptic_20261209/trace.json"
STAGE.mkdir(parents=True, exist_ok=True)
inspection = json.loads((ROOT / "reports/rifamycin_skeptic_20261209/input-inspection.json").read_text())
trace = json.loads(TRACE.read_text())
now = datetime.now(timezone.utc).replace(microsecond=0)
stamp = now.isoformat().replace("+00:00", "Z")
review_id = now.strftime("%Y%m%dT%H%M%SZ") + "-skeptical-rifamycin-no-confidence"
targets = ["rifamycin-full-row", "rifamycin-owner"]

review = yaml.safe_load("""
schema_version: 1.0.0
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Independent skeptical chemical review of the complete historical Rifamycin row
started_at: '2026-12-09T18:55:19Z'
reviewer:
  identity: Codex Rosalind independent skeptical reviewer, task /root/rifamycin_skeptic
  kind: agent
  model: GPT-Rosalind (runtime-declared identity); xhigh reasoning requested by the user; deployment SKU not exposed
  independence: independent
  independence_basis: >-
    A distinct delegated reviewer assessed this row from the immutable candidate,
    its actual owner and original source artifacts. No prospective primary review
    was read. Candidate JSON references to older review hashes were treated only
    as provenance pointers, not verdicts. The coordinating agent supplied the
    location of the original historical CI artifact after an evidence-location
    request; this reviewer independently verified its hashes and selected row.
skill: lbnl-mech-record-review with the native audit-only curate-yaml-record and record-review contract
completion: completed
verdict: pass_with_limitations
native_verdict: SUPPORT
scientific_review: true
summary: >-
  SUPPORT the exact 13-field historical row cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb
  and the chemical identity/provenance of owner data/ingredients/mapped/Rifamycin.yaml
  at 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b. The owner explicitly denotes the
  rifamycins family, matching CHEBI:26580 at the same scope. The comment preserves
  the distinction from rifamycin SV. Every source credit is traceable historical
  provenance, including a dependent MIM-to-KG-to-MIM credit. Manual method and
  the latest curation date are supported. Empty optional confidence asserts no
  numerical certainty. This observation authorizes no release, promotion, source
  identity binding, biological claim, or automatic review enrollment.
scope:
  description: One exact historical chemical mapping and its maintained owner, limited to identity and metadata provenance.
  selection: >-
    User-selected candidate at commit 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b,
    subject MIM:0002202, predicate skos:exactMatch, object CHEBI:26580, and
    full canonical JSON row digest cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb.
    Both the generated candidate and its owner are assessed as two surfaces of one assertion.
  coverage: full
  population_size: 2
  reviewed_target_ids: [rifamycin-full-row, rifamycin-owner]
  exclusions:
  - target: Biological claims, organism guidance, source-to-MIM identities and source occurrence semantics beyond the literal chemical token
    reason: The requested review is chemical identity and identifier metadata only.
  - target: Whole successor release, validation stamps, publication and automatic ledger enrollment
    reason: An individual historical scientific observation does not decide these independent gates.
  - target: Other MIM records and earlier numerical-confidence candidates
    reason: The explicit SV sibling is chemical-boundary context only. This verdict covers only the named no-confidence row.
checks: []
evidence: []
assessments:
- assessment_id: exact-owner-and-family
  area: identity
  topic: Same-scope family identity and distinct SV member
  outcome: supported
  summary: >-
    The permanent registry binds MIM:0002202 to Rifamycin, and the individual owner
    equals its aggregate entry. Its explicit recorded scope is the rifamycins
    family, not an identified member. CHEBI:26580 has canonical label rifamycins
    and an incoming subclass edge from CHEBI:29673 rifamycin SV. The source token
    rifamycin is lexically ambiguous because it is also used for SV in chemical
    naming. Exact identity is justified here by the owner's explicit family
    definition and contextual curation, not by that string alone. No member CAS,
    molecular formula, charge or stereochemical identity is asserted for the family.
  target_ids: [rifamycin-full-row, rifamycin-owner]
  evidence_ids: [owner, source-tokens, ontology, live-chebi, semantics]
  dimensions:
  - name: predicate_semantics
    value: skos
    definition: Reviewed matching scope between the explicitly family-level MIM concept and the ChEBI family; no owl:sameAs or member identity inference.
    evidence_ids: [owner, ontology, semantics]
  - name: chemical_triage_status
    value: EXPLICIT_FAMILY_SCOPE_WITH_DISTINCT_MEMBER
    definition: Ontology class identity, so a monomer InChIKey exact-match rubric does not apply.
    evidence_ids: [owner, ontology, live-chebi]
  - name: license_guard
    value: PUBLIC_CHEBI_METADATA_ONLY
    definition: No CAS Common Chemistry content or licensed publisher text was acquired or copied.
    evidence_ids: [ontology, live-chebi]
- assessment_id: six-source-credits
  area: provenance
  topic: Complete source field traced without treating inherited credits as independent science
  outcome: supported
  summary: >-
    All six tokens reproduce the inspected historical producer and inputs.
    MIM:microbedecoder identifies the retained input source whose three selected
    chemical tokens are unqualified rifamycin. The chemical-scope-review path
    identifies the contextual family assignment. MIM:curator=codex_postadoption_source_proposal
    credits the latest recorded method-proposal actor. The independent metabolite
    dictionary token resolves to CHEBI:26580 rifamycin and separately CHEBI:29673
    rifamycin sv at KG revision f10fb390. The manifest b02a9244 credit is the earlier
    MIM package imported into KG, verified from the original CI artifact. The
    native_ontology:chebi credit identifies ontology enrichment. The source-index
    code unions tokens by object ID, including its closeMatch name row. These
    tokens are accurate provenance credits, not six independent confirmations.
  target_ids: [rifamycin-full-row, rifamycin-owner]
  evidence_ids: [owner, source-tokens, producer, kg-input, historical-package, ontology]
- assessment_id: all-thirteen-fields
  area: representation
  topic: Full row, manual method, date and intentionally absent numerical confidence
  outcome: supported
  summary: >-
    The JSON and TSV contain the same 13 string fields and reproduce the requested
    digest. Subject and object IDs, labels, exact predicate and ChEBI source match
    the actual owner and ontology. The manual justification reflects recorded
    contextual curation, not superseded lexical evidence. The date 2026-11-12 is
    the latest valid owner curation-history date, including the method proposal,
    and does not assert that the family mapping was first decided then. The two
    changes from the original generated row are the explicit chemical-scope comment
    and removal of its deterministic 0.9. The SSSOM confidence slot is optional.
    Its empty value is scientifically honest and introduces no substitute score.
    The empty other field assigns no CAS or extra alias; empty validation_method
    carries no inherited approval stamp. The literal source field remains intact.
  target_ids: [rifamycin-full-row, rifamycin-owner]
  evidence_ids: [candidate, owner, producer, confidence-schema, source-tokens]
- assessment_id: historical-observation-boundary
  area: scope
  topic: Historical scientific support without new release or source-identity authority
  outcome: supported
  summary: >-
    The older b02a9244 package contains the family row under MIM:Rifamycin. Its
    payload agrees with the original numeric-subject SSSOM except for subject_id.
    The later supplied archive 1e535716 has a different manifest, 9948440d, and keeps
    the current owner row in its withheld file. Both facts are retained. This
    SUPPORT is a new independent scientific observation on the exact selected row,
    not adoption of either historical release status and not permission to promote.
  target_ids: [rifamycin-full-row, rifamycin-owner]
  evidence_ids: [historical-package, paired-archive, candidate, original-sssom]
findings: []
actions: []
limitations:
- The assessment is restricted to chemical concept identity and metadata provenance. It does not reassess biological claims in historical comments or infer any property for every family member.
- The ontology graph files were independently inspected and hashed on M1. They are corroborating ontology evidence, not claimed to be hashed inputs of the original historical generator. Live ChEBI pages are current corroboration only.
- The label rifamycin alone is insufficient to distinguish family and SV. This support requires the unchanged explicit family scope of the hashed owner.
- The numeric 0.9 and earlier 0.99 values were not calibrated or endorsed. This decision applies only to the candidate whose confidence is empty.
- No human approval, source binding, scientific status promotion, review-ledger admission or release permission is implied. No corpus, original bundle, mapping table or release ledger was changed.
- Whole-corpus validation was outside this two-target audit. Native strict validation and direct ontology ID/label/graph inspection covered the selected owner.
notes:
- Formal native inspection and review assembly began at the recorded started_at after preliminary source discovery. This reviewer did not use prospective primary-review content.
- Existing raw evidence and original CI members were reused. No paid research, publisher text acquisition, external messaging or email disclosure occurred.
tags: [chemical-identity, historical-row, independent-skeptic, rifamycin, no-confidence, no-release-approval]
""")

review.update(review_id=review_id, finished_at=stamp, source=inspection["source"], targets=inspection["targets"])
review["source"]["state"] = "git_commit"
review["source"]["snapshot_id"] = "immutable MIM candidate 661541ce and exact owner"

def evidence(identifier, kind, reference, summary, sha=None, locator=None):
    item = dict(evidence_id=identifier, kind=kind, reference=reference,
                accessed_at=stamp, support="supports", summary=summary)
    if sha:
        item["snapshot_sha256"] = sha
    if locator:
        item["locator"] = locator
    review["evidence"].append(item)

evidence("candidate", "record_content", "reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.tsv", "All 13 fields inspected and matched to JSON. Full canonical row digest " + trace["row_sha256"], trace["candidate_tsv_sha256"], "sole data row")
evidence("owner", "record_content", "data/ingredients/mapped/Rifamycin.yaml", "Full owner read. Explicit family scope, contextual curation, 2026-11-12 method proposal and permanent identity. Aggregate equality and active registry confirmed.", trace["owner_sha256"])
evidence("source-tokens", "primary_source", "microbedecoder_database.zip#database.csv and reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json", "Raw archive scanned for exact semicolon-delimited rifamycin tokens in the two named source columns. All three source IDs and selected fields agree with the stored extraction. Chemical tokens remain unspecified by member or CAS.", trace["microbedecoder_archive_sha256"], "database.csv sha256=" + trace["microbedecoder_csv_sha256"] + "; source IDs 16969, 13220, 166282")
evidence("ontology", "database", "KG-Microbe/data/transformed/ontologies/chebi_nodes.tsv and chebi_edges.tsv", "CHEBI:26580 is rifamycins. CHEBI:29673 is rifamycin SV, with an explicit subclass edge to CHEBI:26580. Only SV carries CAS 6998-60-3 in these selected nodes. Node SHA256 " + trace["nodes_sha256"] + "; edge SHA256 " + trace["edges_sha256"], trace["edges_sha256"], "CHEBI:26580; CHEBI:29673; CHEBI:29673 biolink:subclass_of CHEBI:26580")
evidence("live-chebi", "database", "https://www.ebi.ac.uk/chebi/CHEBI:26580 and https://www.ebi.ac.uk/chebi/CHEBI:29673", "Authoritative pages independently opened. Family/member graph and labels agree. Bare rifamycin occurs as a name at both scopes, reinforcing that explicit owner scope matters.", locator="Names and ontology relations only")
evidence("semantics", "authority", "MAPPING_SEMANTICS.md", "Sections 0 and 1 separate grounding method from exact predicate and require matched chemical scope.", next(x["sha256"] for x in inspection["source"]["inputs"] if x["path"] == "MAPPING_SEMANTICS.md"))
evidence("producer", "record_content", "CultureBotAI/culturebotai-claw scripts/build_mim_ingredient_sssom.py and scripts/kgm_unified_mappings.py", "Original source bytes checked against the generation manifest. Inspected source join, object-ID source union, latest valid date, manual-method choice, own-identifier exact predicate and blank validation-method construction. Main producer SHA256 " + trace["producer_sha256"] + "; source index SHA256 " + trace["source_index_sha256"] + "; physical manifest SHA256 " + trace["manifest_sha256"], trace["producer_sha256"], "_join_sources; _mapping_date; parent_row construction; load_kgm_entity_index")
evidence("kg-input", "record_content", "KG f10fb3909ed32898a54176ca77e509a950d16b84 original unified SSSOM and metabolite_mapping.json", "Read all three original object CHEBI:26580 rows and reconstructed their union of source tokens. Git dictionary distinguishes rifamycin and rifamycin sv. Dictionary SHA256 " + trace["metabolite_dictionary_sha256"], trace["kg_input_sha256"])
evidence("historical-package", "record_content", "https://github.com/CultureBotAI/MediaIngredientMech/actions/runs/41900248437/artifacts/13355994910", "Original CI manifest b02a9244 and all three file hashes independently checked against the immutable KG import pin. The supported legacy row MIM:Rifamycin maps the family and matches the original numeric-subject row in every other field. This is dependent historical feedback provenance.", trace["historical_import_pin"]["manifest_sha256"], "ingredient_mappings.sssom.tsv subject_id=MIM:Rifamycin; full-row SHA256 " + trace["historical_package_row_sha256"])
evidence("paired-archive", "record_content", "mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz", "Later archive has manifest 9948440d and the selected owner's row only in withheld_mappings.sssom.tsv. Its row digest is " + trace["archive_withheld_row_sha256"] + ". This is distinct from the b02a9244 provenance package.", trace["reviewed_archive_sha256"])
evidence("original-sssom", "record_content", "claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-mim/mappings/ingredient_mappings.sssom.tsv", "Physical original SSSOM verified against the generator manifest. The family row carries manual curation dated 2026-09-23, before the later method-proposal date.", trace["original_sssom_sha256"], "subject_id=MIM:0002202")
evidence("confidence-schema", "authority", "sssom_schema/schema/sssom_schema.yaml", "Installed SSSOM schema describes confidence as a 0-to-1 confidence/probability score and does not require the slot. Candidate leaves it empty.", trace["sssom_schema_sha256"], "slots.confidence")
evidence("trace", "validation", "reports/rifamycin_skeptic_20261209/trace.json", "Final independently implemented trace completed successfully and persisted the full row, artifact hashes, source credits and ontology witnesses. No prospective review was an input.", hashlib.sha256(TRACE.read_bytes()).hexdigest())

review["checks"] = [
    dict(check_id="native-inspect", name="Native exact input inspection", status="passed", required=True, summary="Captured the exact candidate, owner and context hashes at 661541ce before final judgment; historical Git checks will revalidate them on save.", target_ids=targets, command="python scripts/record_review.py inspect --targets .temp/rifamycin-skeptic/targets.yaml with the 11 recorded context inputs", exit_code=0, evidence_ids=["candidate", "owner"]),
    dict(check_id="independent-trace", name="Independent full-row and source trace", status="passed", required=True, summary="13 fields, six source tokens, actual owner, original generator/input, both historical packages, raw chemical tokens and ontology relationship all verified.", target_ids=targets, command="python scripts/adhoc/trace_rifamycin_skeptical_row.py with paths recorded in records/rifamycin-skeptic-2026-12-09.md", exit_code=0, evidence_ids=["trace"]),
    dict(check_id="native-strict", name="Native strict owner validation", status="passed", required=True, summary="One owner validated, zero ERROR rows.", target_ids=["rifamycin-owner"], command="python scripts/validate_strict.py data/ingredients/mapped/Rifamycin.yaml --out .temp/rifamycin-skeptic/strict.tsv", exit_code=0, evidence_ids=["owner"]),
    dict(check_id="ontology-check", name="Direct ontology label and graph check", status="passed", required=True, summary="Inspected local ChEBI nodes/edge and authoritative live pages. Family and SV member remain distinct.", target_ids=targets, evidence_ids=["ontology", "live-chebi"]),
    dict(check_id="whole-release", name="Whole-corpus release validation", status="not_applicable", required=False, summary="No corpus edits or release decision in this two-target historical audit.", target_ids=targets),
]
review = json.loads(json.dumps(review))  # Break shared list identity; native YAML forbids anchors.
review["assessments"][2]["details"] = "The exact reviewed row is: " + json.dumps(trace["full_row"], sort_keys=True, ensure_ascii=False)
if args.target_json:
    json_path = "reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json"
    review["review_id"] = now.strftime("%Y%m%dT%H%M%SZ") + "-skeptical-rifamycin-json-no-confidence"
    review["title"] = "Independent skeptical review of the exact historical Rifamycin JSON proposal"
    review["started_at"] = "2026-12-09T19:10:58Z"
    row_target = next(t for t in review["targets"] if t["target_id"] == "rifamycin-full-row")
    row_target["path"] = json_path
    row_target["selector"] = "$.proposed_row; subject_id=MIM:0002202; predicate_id=skos:exactMatch; object_id=CHEBI:26580; full-row sha256=" + trace["row_sha256"]
    row_target["label"] = "Historical JSON proposal containing the complete 13-field Rifamycin row"
    row_target["semantic_digest"]["algorithm"] = "sha256"
    for item in review["source"]["inputs"]:
        item["role"] = "target" if item["path"] in {json_path, "data/ingredients/mapped/Rifamycin.yaml"} else "context"
    candidate_evidence = next(e for e in review["evidence"] if e["evidence_id"] == "candidate")
    candidate_evidence.update(reference=json_path, snapshot_sha256=trace["candidate_sha256"], locator="$.proposed_row; all 13 fields; SHA256 " + trace["row_sha256"])
    review["related_reviews"] = [dict(repository="CultureBotAI/MediaIngredientMech", review_id="20261209T190545Z-skeptical-rifamycin-no-confidence", relationship="Separate JSON-target observation for the identical full row. Preserves the earlier TSV-target review without amendment, supersession or automatic enrollment.")]
    review["notes"].append("The native reader at MIM 2763d3296e80a0e27c70a0ed6bfe7e1e01740261, src/mediaingredientmech/primary_mapping_methods.py::_reviewer, requires the proposal JSON path and literal algorithm sha256. That contract was independently read. The JSON bytes and all 13 fields were independently reassessed against the existing exact trace and hash-bound owner. The same SUPPORT decision applies, with the same scientific and release limits. No prospective primary-review content was used.")
(STAGE / "completed-review.yaml").write_text(yaml.safe_dump(review, sort_keys=False, allow_unicode=True), encoding="utf-8")
print(review["review_id"])
