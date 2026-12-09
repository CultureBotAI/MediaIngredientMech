"""Save the bounded BacDive acetone material review, 2026-12-09 (KG #2002/#2007).

Inputs: independently reopened original-field canary/cohort, current MIM owner,
and unchanged native source declarations. Output: native YAML/Markdown pair.
The material proposal remains distinct from any source or graph admission.
"""

from __future__ import annotations

import argparse
import ast
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

from scripts import record_review
from scripts.adhoc.review_bacdive_acetone_source import (
    BASE,
    KEY,
    KG_REV,
    MIM,
    OWNER,
    ROOT,
    TARGET,
    file_sha,
    git,
    require,
    sha,
    write,
)

OUT = "reports/bacdive_acetone_material_20261209"
SELF = "scripts/adhoc/save_bacdive_acetone_review.py"


def author(kg):
    initial = json.loads((ROOT / OUT / "owner-inspection.json").read_bytes())
    record_review.assert_current_source(ROOT, initial)
    canary = json.loads((ROOT / OUT / "canary.json").read_bytes())
    cohort = json.loads((ROOT / OUT / "cohort.json").read_bytes())
    require(canary["status"] == cohort["status"] == "passed", "Original replay incomplete")
    require(canary["selected_source_fields"] == 1 and canary["serialized_material_endpoints"] == 1,
            "Unverified canary")
    require(cohort["selected_source_fields"] == cohort["original_material_field_classes"]["label_and_id"],
            "Incomplete source selection")
    require(cohort["material"] == canary["material"] and cohort["material"]["candidate_mim_owner"] == MIM,
            "Material proposal drift")
    for path, expected in cohort["material"]["input_sha256"].items():
        require(file_sha(Path(path)) == expected, "Original source changed before authoring")
    require((ROOT / OUT / "owner-strict.tsv").read_text() == "file\tlayer\tcategory\tdetail\tpath\tmessage\n",
            "Owner validation errors")
    require(git(kg, "rev-parse", "HEAD").decode().strip() == KG_REV, "Different KG declaration revision")
    declaration_paths = ["kg_microbe/transform_utils/prefixmap.json",
                         "kg_microbe/transform_utils/custom_curies.yaml",
                         "kg_microbe/transform_utils/bacdive/material_occurrences.py"]
    declaration = {}
    for path in declaration_paths:
        raw = (kg / path).read_bytes()
        require(raw == git(kg, "show", f"{KG_REV}:{path}"), "Changed native source declaration")
        declaration[path] = sha(raw)
    prefixmap = json.loads((kg / declaration_paths[0]).read_bytes())
    registry = yaml.safe_load((kg / declaration_paths[1]).read_bytes())
    require("bacdive.material-label" not in prefixmap and "bacdive.material-label" not in registry,
            "Namespace authority changed; reassess")
    tree = ast.parse((kg / declaration_paths[2]).read_text())
    literal = {node.targets[0].id: ast.literal_eval(node.value) for node in tree.body
               if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
               and node.targets[0].id in {"LABEL", "TARGET", "SOURCE_KEY"}}
    require(literal["LABEL"] == "(-)-quinic acid" and literal["TARGET"] == "CHEBI:17521",
            "Native observer selection changed")
    capability = {"kg_revision": KG_REV, "native_file_sha256": declaration,
                  "checked_registry_prefix": "bacdive.material-label", "declared_in_prefixmap": False,
                  "declared_in_custom_registry": False, "native_coordinate_observer_literals": literal,
                  "acetone_native_coordinate_events": cohort["native_material_coordinate_events"],
                  "accepted_source_bindings": 0,
                  "existing_issues": ["https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2002",
                                      "https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2007"]}
    capability_path = ROOT / OUT / "source-capabilities.json"
    if capability_path.exists():
        require(json.loads(capability_path.read_bytes()) == capability, "Changed capability receipt")
    else:
        write(capability_path, capability)
    extras = [r["path"] for r in initial["source"]["inputs"]]
    extras += [SELF, f"{OUT}/canary.json", f"{OUT}/cohort.json", f"{OUT}/owner-strict.tsv",
               f"{OUT}/source-capabilities.json", "schema/record_review.yaml", "scripts/record_review.py",
               "docs/record-reviews.md", "docs/record-review-profile.md", "conf/record_review.yaml"]
    captured = record_review.inspect_source(ROOT, initial["targets"], extras)
    pins = {r["path"]: r["sha256"] for r in captured["source"]["inputs"]}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    review_id = now.replace("-", "").replace(":", "") + "-bacdive-acetone-material"
    target_ids = ["acetone-material"]
    count = cohort["selected_source_fields"]
    emitted = cohort["serialized_material_endpoints"]

    def evidence(eid, path, kind, support, locator, summary):
        return {"evidence_id": eid, "kind": kind, "reference": path, "locator": locator,
                "accessed_at": now, "support": support, "summary": summary, "snapshot_sha256": pins[path]}

    evidence_rows = [
        evidence("owner", OWNER, "record_content", "supports", MIM,
                 "The complete current owner denotes acetone: CAS 67-64-1, C3H6O, CC(C)=O, and propan-2-one synonym. "
                 "The original owner revision is retained separately; only appended history and inventory category changed."),
        evidence("original-readback", f"{OUT}/cohort.json", "primary_source", "supports",
                 "material.catalogue_material; selected original field and whole-item hashes",
                 f"Reopened the frozen catalogue and all {count} exact acetone fields with native CHEBI:15347. "
                 "All literal-label/native-ID occurrences agree. The receipt pins the actual external original files "
                 "without copying their biological contents into this review."),
        evidence("canary", f"{OUT}/canary.json", "validation", "supports", "selected[0]",
                 "One untouched original field serialized one native CHEBI:15347 endpoint; its persisted receipt "
                 "was reopened before the same-path ten-field replay."),
        evidence("writer", f"{OUT}/cohort.json", "validation", "supports", "serialized_material_endpoints",
                 f"The ordinary dict-capable native writer serialized {emitted} of {count} selected fields to "
                 "CHEBI:15347. Graph rows existed only in memory. This is single-field transport evidence, "
                 "not a finalized graph or native source-identity admission."),
        evidence("capability", f"{OUT}/source-capabilities.json", "record_content", "context_only",
                 "KG #2042 prefix declarations and fixed material observer",
                 "The authoritative selected prefix maps do not declare bacdive.material-label; the observer's "
                 "literal selection is quinic acid. Acetone produced zero native material-coordinate events."),
        evidence("schema", f"{OUT}/owner-strict.tsv", "validation", "supports", "IngredientRecord",
                 "The documented strict validator examined one current owner with zero errors."),
    ]
    checks = [
        {"check_id": "original-canary", "name": "Original-field/native-writer canary", "status": "passed",
         "required": True, "summary": "One endpoint persisted and reopened before the cohort.",
         "command": "scripts/adhoc/review_bacdive_acetone_source.py canary (exact input/runtime pins in receipt)",
         "exit_code": 0, "target_ids": target_ids, "evidence_ids": ["canary"]},
        {"check_id": "original-cohort", "name": "Bounded same-material native replay", "status": "passed",
         "required": True, "summary": f"All {count} original acetone fields reopened; {emitted} chemical endpoints.",
         "command": "scripts/adhoc/review_bacdive_acetone_source.py cohort (same canary runtime/helper/inputs)",
         "exit_code": 0, "target_ids": target_ids, "evidence_ids": ["original-readback", "writer"]},
        {"check_id": "owner-strict", "name": "Current owner strict validation", "status": "passed",
         "required": True, "summary": "One owner, zero errors. Initial --report typo exited 2; corrected documented --out passed.",
         "command": f"scripts/validate_strict.py {OWNER} --out {OUT}/owner-strict.tsv",
         "exit_code": 0, "target_ids": target_ids, "evidence_ids": ["schema"]},
        {"check_id": "source-admission", "name": "Whole-source and finalized-graph admission", "status": "unavailable",
         "required": False, "summary": "Existing KG #2002 namespace and #2007 occurrence obligations remain. "
         "No source exporter, graph build, or production enrollment was attempted.", "target_ids": target_ids,
         "evidence_ids": ["capability"]},
        {"check_id": "external-grounding", "name": "External ontology and corpus release gates", "status": "not_applicable",
         "required": False, "summary": "The frozen supported MIM-to-CHEBI row is preserved as context. "
         "No new ontology assertion, owner edit, or full-corpus curation is proposed.", "target_ids": target_ids},
    ]
    review = {
        "schema_version": "1.0.0", "review_id": review_id, "kind": "record",
        "repository": "CultureBotAI/MediaIngredientMech", "title": "Bounded original BacDive acetone material review",
        "started_at": canary["accessed_at"].replace("+00:00", "Z"), "finished_at": now,
        "reviewer": {"identity": "Codex independent source-material skeptic", "kind": "agent", "model": "GPT-Rosalind",
                     "independence": "independent", "independence_basis": "Separately reopened frozen originals, "
                     "literal source identity, historical/current owners and genuine native writer on an isolated branch. "
                     "Prior proposals were leads whose pins and material fields were independently checked."},
        "skill": ".claude/skills/review-yaml-record/SKILL.md", "completion": "completed",
        "verdict": "pass_with_limitations", "native_verdict": "SUPPORT bounded acetone material identity; WITHHOLD source binding",
        "scientific_review": True,
        "summary": f"The {count} listed original acetone fields and catalogue material identify the same chemical "
        f"as permanent {MIM}. The native writer preserved {TARGET} on {emitted} scoped field replays. "
        "Keep the inventory-key source proposal withheld: namespace authority and native coordinate admission remain unresolved.",
        "source": captured["source"], "targets": captured["targets"],
        "scope": {"description": "One permanent owner and one original BacDive material proposal.",
                  "selection": f"Exact key {KEY} in the frozen 131 proposals; current owner revision {BASE}. "
                  "Population counts this declared one-owner review; other proposal materials were not assessed.",
                  "coverage": "full", "population_size": 1, "reviewed_target_ids": target_ids,
                  "exclusions": [{"target": "Other 130 proposal keys and other source field classes", "reason": "Outside one-material scope."},
                                 {"target": "Biological associations, conditions, preparations and graph admission", "reason": "Not assessed or retained."}]},
        "checks": checks, "evidence": evidence_rows,
        "assessments": [{"assessment_id": "material-identity", "area": "identity",
                         "topic": "Original typed acetone material and the permanent owner", "outcome": "supported",
                         "target_ids": target_ids, "evidence_ids": [r["evidence_id"] for r in evidence_rows],
                         "summary": "Acetone's literal original label and native chemical identifier agree across "
                         "the selected original fields and independent catalogue. The owner is the same single "
                         "unsubstituted ketone; neither a hydrate, salt, stereoisomer, nor mixture identity is asserted. "
                         "This is a chemical-material finding only; it cannot supply the missing source namespace or graph provenance.",
                         "dimensions": [
                             {"name": "material_identity_scope", "value": "listed_original_typed_fields",
                              "definition": "Exact original fields in the hashed source receipt only.", "evidence_ids": ["original-readback"]},
                             {"name": "source_binding_disposition", "value": "WITHHOLD",
                              "definition": "Inventory namespace and ordinary coordinate admission are unresolved.", "evidence_ids": ["capability"]},
                             {"name": "accepted_source_bindings", "value": "0", "definition": "No native source binding was created.",
                              "evidence_ids": ["capability"]}],
                         "metrics": [{"name": "original acetone fields", "value": count, "unit": "fields",
                                      "definition": "Fields matching both literal acetone and original CHEBI:15347."},
                                     {"name": "serialized chemical endpoints", "value": emitted, "unit": "endpoints",
                                      "denominator": count, "definition": "Ordinary single-field replay before graph deduplication."}]}],
        "findings": [], "actions": [], "limitations": [
            "Chemical material support is not an exporter-compatible whole-source vote and creates no accepted binding.",
            "The source key is an inventory spelling key, not a BacDive provider accession; its namespace authority remains unresolved (KG #2002).",
            "Native coordinate observation currently enrolls quinic acid only (KG #2007/#2042). The acetone writer replay produced zero such events.",
            "Source receipt binds complete original parent/item hashes; no original biological payloads or transient graph rows are exported.",
            "The native review captures local receipts whose original external paths/hashes were freshly checked; it does not embed the full provider dataset.",
            "Current external mapping support is the pre-existing frozen release decision, not a new ontology review. No literature or chemical service was acquired.",
        ], "links": ["https://github.com/CultureBotAI/MediaIngredientMech/pull/1757",
                     "https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2002",
                     "https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2007"],
        "tags": ["bacdive", "acetone", "material-only", "source-proposal-withheld"],
    }
    record_review.validate_review(review, ROOT / "schema/record_review.yaml")
    draft = ROOT / ".temp/bacdive-acetone/completed-review.json"
    write(draft, review)
    saved = record_review.save_review(ROOT, review, ROOT / "schema/record_review.yaml")
    result = {"review": str(saved.relative_to(ROOT)), "review_id": review_id,
              "yaml_sha256": file_sha(saved), "markdown_sha256": file_sha(saved.with_suffix(".md"))}
    write(ROOT / OUT / "saved.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kg", required=True, type=Path)
    author(parser.parse_args().kg.resolve())
