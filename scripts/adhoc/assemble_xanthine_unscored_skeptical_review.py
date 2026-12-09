#!/usr/bin/env python3
"""Assemble a fresh unscored Xanthine skeptical observation, 2026-12-09.

Inputs: native inspection, independently rerun source trace, and this reviewer's
own preserved original review at 3295f1939. Output: staged native YAML for the
authorized successor to MIM #1922. No primary review is read. No review, finding,
corpus record, mapping or release ledger is modified by this helper.
"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports/xanthine_unscored_skeptic_20261209"
STAGE = ROOT / ".temp/xanthine-unscored-skeptic"
PRIOR_COMMIT = "3295f1939431f8642576dc046d8b9c769040e9b7"
PRIOR_PATH = "reviews/structured/20261209T193007Z-skeptical-xanthine-full-row/review.yaml"
PROPOSAL = "reports/xanthine_unscored_1921/xanthine-no-confidence.json"
raw = subprocess.check_output(["git", "--no-replace-objects", "-C", str(ROOT), "show", f"{PRIOR_COMMIT}:{PRIOR_PATH}"])
assert hashlib.sha256(raw).hexdigest() == "acdf804000e4d274bfe4d85c33329baa0011b57a2b9d6f1539e0b11eb52e281a"
review = yaml.safe_load(raw)
inspection = json.loads((REPORT / "input-inspection.json").read_text())
trace = json.loads((REPORT / "trace.json").read_text())
assert trace["row_sha256"] == "bda9eea2e93d1fb35f7ee83500a79145a86883bdaa89c912c833837739cf56be"
assert trace["changed_fields_from_prior"] == ["confidence"]
assert trace["full_row"]["confidence"] == "" and trace["owner_unchanged"]
now = datetime.now(timezone.utc).replace(microsecond=0)
stamp = now.isoformat().replace("+00:00", "Z")

review.update(
    review_id=now.strftime("%Y%m%dT%H%M%SZ") + "-skeptical-xanthine-unscored-full-row",
    title="Independent skeptical full-row review of the unscored Xanthine JSON proposal",
    started_at="2026-12-09T19:34:30Z", finished_at=stamp,
    verdict="pass_with_limitations", native_verdict="SUPPORT",
    source=inspection["source"], targets=inspection["targets"], findings=[], actions=[],
    summary=("SUPPORT the exact 13-field unscored row " + trace["row_sha256"] +
             " and the unchanged maintained Xanthine owner at " + trace["candidate_revision"] +
             ". The row retains the explicit 9H representation, scope comment, manual method,"
             " provenance and ontology-attested aliases, while leaving optional confidence"
             " unasserted. It differs from the prior proposal only in confidence. This is a"
             " fresh scientific observation of a changed assertion. The original WITHHOLD,"
             " its unsupported 0.9 finding and issue 1922 remain intact. No release,"
             " promotion, source binding or production enrollment is authorized."),
)
review["source"]["state"] = "git_commit"
review["reviewer"]["identity"] = "Codex Rosalind independent skeptical reviewer, task /root/rifamycin_skeptic, unscored Xanthine assignment"
review["reviewer"]["independence_basis"] = (
    "This reviewer independently reassessed the exact new JSON and TSV, the whole owner,"
    " ontology records and the pinned producer/consumer evidence. The complete original"
    " mechanical trace was rerun against the new immutable candidate. This reviewer's own"
    " original report supplied reusable prose for unchanged, newly verified evidence. No"
    " full-row Xanthine primary report or prospective primary decision was read or requested."
    " The proposal JSON itself exposes metadata about previous reports, including a prior"
    " primary verdict; those metadata were not treated as evidence for the scientific"
    " conclusion. The earlier source-issue 1258 reading established provenance only."
)
review["scope"]["description"] = "One complete unscored SSSOM proposal and unchanged maintained owner, limited to chemical identity, claim semantics, provenance and aliases."
review["scope"]["selection"] = (
    "Exact proposal JSON at " + trace["candidate_revision"] + ", $.proposed_row,"
    " MIM:0002647 skos:exactMatch CHEBI:17712, physical TSV equality and complete row digest."
)
review["scope"]["exclusions"][-1]["reason"] = "This distinct review records a scientific observation without superseding the historical assertion or changing production state."

# Identity and alias assessments are retained only after the fresh trace and
# direct ontology/owner inspection confirmed their unchanged evidence.
provenance = review["assessments"][2]
provenance["summary"] = (
    "JSON and physical TSV agree across all 13 fields and reproduce the selected digest."
    " Only confidence changed from the prior chemical-comment proposal; comment and"
    " confidence differ from the original generated row. The owner is byte-identical."
    " All four MIM credits reproduce the owner history and the latest stable_id_adoption"
    " actor. Both KG credits reconstruct the original object-ID source union, including"
    " the earlier b02a9244 MIM import and native ChEBI enrichment. This imported MIM"
    " feedback is dependent provenance, not independent chemical confirmation. The"
    " original CI package, original SSSOM and later withheld archive were rechecked."
    " ManualMappingCuration describes contextual agent curation and asserts no human"
    " approval. The 2026-11-10 date belongs to stable-ID adoption, not new experimental"
    " evidence. Empty validation_method adds no validation stamp. The explicit new"
    " proposal owns the confidence omission; it is not misrepresented as historical"
    " generator output."
)
provenance["details"] = "Exact full row: " + json.dumps(trace["full_row"], sort_keys=True, ensure_ascii=False)
confidence = review["assessments"][3]
confidence.update(
    topic="Optional SSSOM confidence is unasserted in this distinct row",
    outcome="supported",
    summary=(
        "The physical confidence cell is empty and JSON stores the empty string. The"
        " published SSSOM 1.0 definition describes numerical confidence/probability in"
        " mapping correctness, and the inspected schema does not require a value. This"
        " row makes no numerical correctness-confidence claim. It neither translates"
        " the old 0.9 grade into a new score nor implies zero confidence, certainty or"
        " empirical validation. The earlier generator's method-category default and"
        " the historical 0.8 remain provenance only. Removing the score does not itself"
        " prove identity; positive identity, provenance and alias assessments provide"
        " the separate basis for this scoped SUPPORT. The original scored assertion"
        " remains WITHHOLD and is not silently replaced."
    ),
)

for item in review["evidence"]:
    if item["evidence_id"] != "issue1258":
        item["accessed_at"] = stamp
    if item["evidence_id"] == "candidate":
        item.update(reference=PROPOSAL + "#proposed_row", snapshot_sha256=trace["proposal_sha256"],
                    summary="All 13 fields compared with physical TSV SHA256 " + trace["tsv_sha256"] + "; canonical row SHA256 " + trace["row_sha256"] + "; only confidence differs from the prior proposal.")
    elif item["evidence_id"] == "trace":
        item.update(reference="reports/xanthine_unscored_skeptic_20261209/trace.json",
                    snapshot_sha256=hashlib.sha256((REPORT / "trace.json").read_bytes()).hexdigest(),
                    summary="Fresh physical-input trace verified all fields, source tokens, original and later packages, ontology aliases, consumer policies and the literal confidence omission.")
    elif item["evidence_id"] == "producer":
        item["summary"] += " The new omission is a declared prospective edit, not output of this historical expression."
    elif item["evidence_id"] == "issue1258":
        item["summary"] += " The earlier reading in this same review task is reused; the page was not reopened for this new observation."

review["evidence"].append(dict(
    evidence_id="prior-skeptical-observation", kind="record_content",
    reference=PRIOR_COMMIT + ":" + PRIOR_PATH,
    snapshot_sha256=hashlib.sha256(raw).hexdigest(), accessed_at=stamp, support="context_only",
    summary="This reviewer's preserved original WITHHOLD concerned the scored row. It is linked as history, not superseded or resolved by this changed-assertion review."
))
for check in review["checks"]:
    if check["check_id"] == "native-inspection":
        check["command"] = "python scripts/record_review.py inspect --targets .temp/xanthine-unscored-skeptic/targets.yaml with context inputs recorded in input-inspection.json"
    elif check["check_id"] == "independent-trace":
        check["command"] = "python scripts/adhoc/trace_xanthine_unscored_skeptical_row.py with paths in records/xanthine-unscored-skeptic-2026-12-09.md"
        check["summary"] = "Original physical source trace rerun; exact JSON/TSV identity and sole change from the prior row verified."
    elif check["check_id"] == "strict-owner":
        check["command"] = "python scripts/validate_strict.py data/ingredients/mapped/Xanthine.yaml --out .temp/xanthine-unscored-skeptic/strict.tsv"
review["limitations"] = [
    "This review addresses chemical identity and identifier metadata, not organism behavior, recipes, source-occurrence identity, supplied material characterization or tautomer purity.",
    "The original PubChem response was not reacquired. Its literal credit is verified as historical provenance; shared CAS, name and standard InChI are not unique tautomer selectors.",
    "ChEBI graph files are independently hashed corroboration, not original generator inputs. Current authoritative ChEBI pages were reread for chemical definitions, relations and identifiers.",
    "KG consumer behavior was inspected in source/policy revision 5adb47dc8; no new whole-dataset KG build was run. This SUPPORT retains the explicit generic versus 9H scope limits.",
    "A blank optional confidence cell makes no numerical confidence claim. It does not transfer this SUPPORT to the older scored row or close its issue 1922.",
    "No full-row primary report or prospective primary outcome was consulted. Prior-report metadata embedded in the proposal was not scientific evidence.",
    "No corpus change, source binding, production validation, enrollment, release vote or promotion occurred.",
]
review["notes"] = [
    "Fresh observation of a distinct full row; previous native review bytes remain immutable. No finding disposition or supersession is asserted.",
    "Existing pinned physical sources were reused. No CAS Common Chemistry or paywalled publisher content was acquired or copied; no paid research was invoked.",
]
review["links"] = [
    "https://github.com/CultureBotAI/MediaIngredientMech/issues/1922",
    "https://github.com/CultureBotAI/MediaIngredientMech/pull/1923",
    "https://github.com/CultureBotAI/MediaIngredientMech/blob/" + PRIOR_COMMIT + "/" + PRIOR_PATH,
]
review["tags"] = ["chemical-identity", "xanthine", "tautomer-scope", "independent-skeptic", "unscored", "support"]
review = json.loads(json.dumps(review))  # Native saver prohibits YAML anchors.
STAGE.mkdir(parents=True, exist_ok=True)
(STAGE / "completed-review.yaml").write_text(yaml.safe_dump(review, sort_keys=False, allow_unicode=True))
print(review["review_id"])
