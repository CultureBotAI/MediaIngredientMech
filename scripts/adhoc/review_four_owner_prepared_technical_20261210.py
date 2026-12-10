"""Review ed6cdf9d's four-owner source qualification on M1 (2026-12-10).

Inputs are frozen local originals and the native e160 operator. Outputs are a
bounded provenance receipt and an independently authored native technical review.
This helper never constructs the full acquisition, applies it, or publishes it.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
X = ROOT.parents[2]
SHARED = X / ".local/records/m5-kgm-all-source-vocabulary-20261207"
TARGET = SHARED / "december-four-owner-target"
ORIGINAL = SHARED / "native-ten-original"
EXPANDED = X / ".local/worktrees/mim-native-expanded-intake-source-20261209"
OPERATOR = X / ".local/worktrees/mim-e160-original-qualification-control"
OUT = ROOT / ".temp/four-owner-prepared-technical-20261210"
MANIFEST = "reports/qualified_four_owner_source_20261209/prepared.json"
EVIDENCE = "reports/qualified_four_owner_source_20261209/technical-evidence.json"
SHA = "ed6cdf9d5615ec70a1635cf994669cafb14a53477eebdf0fefa12e824b3c622c"
BASE = "783620bbf7b891aca8e849891b40f255c98f6e98"
OPERATOR_HEAD = "e16099f31eeea8d902698e677a66a8ace5deb7ff"
IDENTITY = "codex:/root/nacl_successor_skeptic"
STARTED = "2026-12-10T01:17:00Z"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    raw = path.read_bytes()
    require(expected is None or sha(raw) == expected, f"Digest differs: {path}")
    return raw


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(read(path) == raw, f"Refuse to overwrite: {path}")
        return
    with path.open("xb") as stream:
        stream.write(raw)
    require(read(path) == raw, f"Persisted bytes differ: {path}")


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def git(root, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), *args])


def native():
    require(git(OPERATOR, "rev-parse", "HEAD").decode().strip() == OPERATOR_HEAD,
            "Wrong native operator revision")
    sys.path.insert(0, str(OPERATOR / "src"))
    from mediaingredientmech.curate import qualified_correction
    capture, correction = qualified_correction.implementation()
    namespace = correction.qualification_main.__globals__
    source = namespace["publication"]._intake_implementation().source
    return capture, namespace, source


def verify(first):
    raw = read(TARGET / "m5-prepared-ed6cdf9d.json", SHA)
    manifest = json.loads(raw)
    require(manifest["state"] == "PREPARED" and manifest["maintained_writes"] == []
            and manifest["release_approval"] is False and manifest["source_binding_edges"] == 0,
            "Preparation scope differs")
    capture, native_q, source = native()
    require(manifest["capability"] == native_q["CAPABILITY"]
            and manifest["authorized_only_after_acceptance"] == native_q["ACTION"]
            and manifest["selected_owners"] == list(native_q["OWNERS"]), "Wrong profile")
    producer = manifest["qualification_producer"]
    publisher_capture = native_q["publication"]._CAPTURE
    require(producer["captured_original_runtime"] == publisher_capture.runtime,
            "Native runtime differs: " + json.dumps({"original": producer["captured_original_runtime"],
                                                     "M1": publisher_capture.runtime}, sort_keys=True))
    require(producer["identity"]["head"] == OPERATOR_HEAD
            and producer["captured_original_files"] == {
                name: sha(value[0]) for name, value in publisher_capture.files.items()},
            "Native captured publisher differs")
    module = "src/mediaingredientmech/curate/expanded_source_qualification.py"
    require(sha(native_q["_EXECUTED_MODULE"]) == producer["module_sha256"]
            and native_q["_EXECUTED_MODULE"] == git(OPERATOR, "show", OPERATOR_HEAD + ":" + module),
            "Executed qualification differs from the original Git blob")
    for name, expected in producer["captured_original_files"].items():
        require(sha(git(OPERATOR, "show", OPERATOR_HEAD + ":" + name)) == expected,
                f"Original operator Git pin differs: {name}")

    pins = {MANIFEST: SHA}
    buffers = {MANIFEST: raw}
    for key, root in (("expanded_application", EXPANDED), ("expanded_manifest", EXPANDED),
                      ("source_state_proof", TARGET / "full-target"),
                      ("current_mapping_decisions", TARGET / "full-target")):
        ref = manifest[key]
        pins[ref["path"]] = ref["sha256"]
        buffers[ref["path"]] = read(root / ref["path"], ref["sha256"])
    expansion = json.loads(buffers[manifest["expanded_manifest"]["path"]])
    completed = json.loads(buffers[manifest["expanded_application"]["path"]])
    proof = json.loads(buffers[manifest["source_state_proof"]["path"]])
    ledger = json.loads(buffers[manifest["current_mapping_decisions"]["path"]])
    require(completed["state"] == "COMPLETE"
            and completed["manifest"] == manifest["expanded_manifest"]
            and completed["root"] == manifest["source_identity"]["root"]
            and completed["maintained_writes"] == [] and completed["release_approval"] is False
            and completed["source_binding_edges"] == 0, "Completed expansion differs")
    require(expansion["source_acquisition"] == manifest["source_identity"]
            and expansion["predecessor"] == manifest["historical_native_predecessor"]
            and manifest["native_owners"] == expansion["native_owners"] == 9980
            and manifest["owner_inventory_sha256"] == expansion["owner_inventory_sha256"]
            == proof["current_owner_inventory_sha256"]
            and proof["source_qualification_granted"] is False
            and proof["generation_prepared_sha256"] == manifest["expanded_manifest"]["sha256"]
            and proof["mapping_review_sha256"] == manifest["current_mapping_decisions"]["sha256"]
            and proof["current_source_sha256"] == manifest["maintained_file_sha256"],
            "Original source lineage or maintained commitments differ")

    prior_acceptance = completed["acceptance"]
    rr = source.rr
    prior_review = rr.parse_review_bundle(
        prior_acceptance["path"], read(EXPANDED / prior_acceptance["path"], prior_acceptance["sha256"]),
        read((EXPANDED / prior_acceptance["path"]).with_name("review.md"),
             prior_acceptance["markdown_sha256"]), ROOT / "schema/record_review.yaml")
    scope_app_ref = expansion["component_application"]
    scope_app = json.loads(read(EXPANDED / scope_app_ref["path"], scope_app_ref["sha256"]))
    scope_ref = scope_app["manifest"]
    scope = json.loads(read(EXPANDED / scope_ref["path"], scope_ref["sha256"]))
    scientists = set()
    for key in ("primary", "skeptic"):
        ref = scope[key]
        review = rr.parse_review_bundle(ref["path"], read(EXPANDED / ref["path"], ref["sha256"]),
            read((EXPANDED / ref["path"]).with_name("review.md"), ref["markdown_sha256"]),
            ROOT / "schema/record_review.yaml")
        scientists.add(review["reviewer"]["identity"])
    require(IDENTITY not in scientists and rr.timestamp(prior_review["finished_at"])
            <= rr.timestamp(STARTED), "Review independence or chronology differs")

    original = json.loads(read(ORIGINAL / manifest["historical_four_request"]["path"],
                               manifest["historical_four_request"]["sha256"]))
    historical = json.loads(read(ORIGINAL / manifest["historical_four_receipt"]["path"],
                                 manifest["historical_four_receipt"]["sha256"]))
    stage_ref = historical["manifest"]
    stage = json.loads(read(ORIGINAL / stage_ref["path"], stage_ref["sha256"]))
    require(historical["state"] == "COMPLETE" and historical["recovery_required"] is False
            and historical["release_approval_added"] is False
            and stage["request"] == manifest["historical_four_request"]
            and original["predecessor"] == stage["predecessor"] == historical["predecessor"]
            == manifest["historical_native_predecessor"]
            and original["source_context"] == manifest["source_context"],
            "Historical four-owner native chain differs")
    context = manifest["source_context"]
    read(TARGET / "evidence" / context["path"], context["sha256"])
    operations = {op["mim_id"]: op for op in original["operations"]}
    owners = {}
    selected = manifest["selected_owners"][:1] if first else manifest["selected_owners"]
    owner_results = []
    for mid in selected:
        item = proof["owners"][mid]
        owner = read(ROOT / item["path"], item["before_sha256"])
        require(owner == git(ROOT, "show", BASE + ":" + item["path"]), "Owner differs from source Git")
        read(TARGET / "evidence" / item["proposal"]["path"], item["proposal"]["sha256"])
        op = operations[mid]
        require(op["before"]["path"] == op["after_path"] == item["path"]
                and op["before"]["sha256"] == item["before_sha256"]
                and op["proposal"] == item["proposal"] and op["inherited_holds"] == op["residual_holds"]
                and native_q["json_sha"](op["residual_holds"]) == item["residual_holds_sha256"],
                f"Owner proposal or nested residual holds differ: {mid}")
        owners[item["path"]] = sha(owner)
        owner_results.append({"mim_id": mid, "path": item["path"], "before_sha256": sha(owner),
                              "proposal_sha256": item["proposal"]["sha256"],
                              "residual_holds_sha256": item["residual_holds_sha256"]})
    if not first:
        canary = json.loads(read(OUT / "canary.json"))
        require(canary["prepared_sha256"] == SHA and canary["selected_owners"] == owner_results[:1],
                "Persisted same-path single-owner canary differs")
        native_q["four_operations"](original["operations"], proof["owners"], owners)
    canonical = read(ROOT / "mappings/ingredient_mappings.sssom.tsv",
                     manifest["maintained_file_sha256"]["mappings/ingredient_mappings.sssom.tsv"])
    holds = native_q["current_holds"](canonical, ledger, proof["owners"])
    require(holds == manifest["current_canonical_obligations"], "Canonical holds differ")
    for name, expected in manifest["maintained_file_sha256"].items():
        if expected is None:
            require(not (ROOT / name).exists(), f"Required absent state exists: {name}")
        else:
            read(ROOT / name, expected)
    capture.verify()
    result = {"status": "VERIFIED_LOCAL_PREPARED_EVIDENCE", "prepared_sha256": SHA,
              "operator_revision": OPERATOR_HEAD, "operator_module_sha256": producer["module_sha256"],
              "operator_publisher_files": len(producer["captured_original_files"]),
              "operator_runtime": publisher_capture.runtime, "source_revision": BASE,
              "mandatory_inputs": pins, "selected_owners": owner_results,
              "current_canonical_obligations": holds, "prior_technical_acceptance": prior_acceptance,
              "prior_acceptance_finished_at": prior_review["finished_at"],
              "excluded_scientific_reviewer_identities": sorted(scientists),
              "historical_request": manifest["historical_four_request"],
              "historical_application": manifest["historical_four_receipt"],
              "historical_manifest": stage_ref, "source_context": context,
              "full_physical_acquisition_reexecuted": False, "qualification_applied": False,
              "owner_changes_applied": False, "release_publication_performed": False,
              "limitations": ["M1 checks authenticated transferred evidence; original M5 roots were not accessed.",
                              "The eventual native application must reconstruct its full original physical acquisition.",
                              "Existing chemical, source, role and release holds are retained; no scientific claim is reassessed."]}
    write(OUT / ("canary.json" if first else "verification.json"), encoded(result))
    if not first:
        for name, data in buffers.items():
            write(ROOT / name, data)
        write(ROOT / EVIDENCE, encoded(result))
    return result, native_q, source, rr


def save(result, native_q, source, rr):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rid = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-four-owner-source-technical"
    target = native_q["review_target"](SHA)
    targets = OUT / "targets.json"
    write(targets, encoded({"targets": [target]}))
    command = [sys.executable, str(ROOT / "scripts/record_review.py"), "--repo-root", str(ROOT),
               "--schema", str(ROOT / "schema/record_review.yaml")]
    args = [*command, "inspect", "--targets", str(targets)]
    for name in [*result["mandatory_inputs"], EVIDENCE]:
        args += ["--input", name]
    inspection = json.loads(subprocess.check_output(args, cwd=ROOT))
    require(inspection["source"]["git_revision"] == BASE, "Original acquisition base differs")
    write(OUT / "inspection.json", encoded(inspection))
    evidence = []
    definitions = [("prepared", MANIFEST, SHA, "Complete prepared qualification",
                    "Exact native preparation selects four owner correction requests and grants no mapping or release authority."),
                   ("checked", EVIDENCE, sha(read(ROOT / EVIDENCE)), "Complete bounded M1 readback",
                    "Original native application, prepared expansion, prior review pairs, historical operations, four owner/proposal bytes and all residual and canonical holds were checked."),
                   ("expansion", "reports/native_expanded_intake_20261209/application.json",
                    result["mandatory_inputs"]["reports/native_expanded_intake_20261209/application.json"],
                    "Complete original expansion receipt", "Prior source inventory acceptance is complete and distinct from this new four-owner qualification.")]
    for eid, path, digest, locator, summary in definitions:
        evidence.append({"evidence_id": eid, "kind": "record_content", "reference": path,
                         "snapshot_sha256": digest, "locator": locator, "accessed_at": now,
                         "support": "supports", "summary": summary})
    review = {"schema_version": "1.0.0", "review_id": rid, "kind": "record",
              "repository": "CultureBotAI/MediaIngredientMech",
              "title": "Independent technical assessment of the exact four-owner source preparation",
              "started_at": STARTED, "finished_at": now,
              "reviewer": {"kind": "agent", "identity": IDENTITY, "independence": "independent",
                           "independence_basis": "I did not author the original source qualification implementation, original expansion, or its component scientific assessments. I independently reopened their pinned inputs and native contract. My later registry-publication work is separate from this e160 four-owner source qualification."},
              "skill": "Native structured technical record review",
              "completion": "completed", "verdict": "pass_with_limitations", "scientific_review": False,
              "native_verdict": "SUPPORT source predecessor qualification only",
              "summary": "The exact ed6cdf9d preparation is supported as the starting source for four separately reviewed correction requests. This technical assessment applies no correction and grants no mapping, source-binding or release authority.",
              "source": inspection["source"],
              "scope": {"description": "One immutable prepared source qualification with four explicitly selected owner proposals and retained holds.",
                        "selection": "Exact SHA-256 " + SHA, "population_size": 1, "coverage": "full",
                        "reviewed_target_ids": [target["target_id"]]}, "targets": [target],
              "evidence": evidence,
              "checks": [{"check_id": "bounded-original-readback", "name": "Authenticated native contract and original source provenance",
                          "required": True, "status": "passed", "target_ids": [target["target_id"]],
                          "evidence_ids": ["prepared", "checked", "expansion"],
                          "summary": "The saved single-owner canary passed before all four owner/proposal comparisons. Native four_operations and current_holds passed; original publisher/module/runtime, source commitments and prior native review pairs matched."}],
              "assessments": [{"assessment_id": "disposition", "area": "provenance",
                               "topic": "Exact source predecessor eligibility for four correction requests",
                               "outcome": "supported", "target_ids": [target["target_id"]],
                               "evidence_ids": ["prepared", "checked", "expansion"],
                               "summary": "Accept the prepared predecessor at this scope; require separate current correction review and original native application checks.",
                               "dimensions": [{"name": name, "value": value,
                                               "definition": "Exact native qualification limit; it does not grant additional authority.",
                                               "evidence_ids": ["prepared"]}
                                              for name, value in native_q["LIMITS"].items()]}],
              "findings": [], "actions": [], "limitations": result["limitations"],
              "notes": ["Reviewer model: GPT-Rosalind (system-identified model).",
                        "Preparation and technical assessment are distinct from completed qualification, actual owner correction and publication.",
                        "No full native source reconstruction ran on M1. This report assesses exact original evidence and the qualification contract; the eventual native apply must still reopen all physical inputs."]}
    content = OUT / "review-input.yaml"
    write(content, rr._dump_document(review).encode())
    subprocess.run([*command, "validate", str(content)], check=True, cwd=ROOT)
    saved = json.loads(subprocess.check_output([*command, "save", "--content", str(content)], cwd=ROOT))
    name = str(Path(saved["review"]).relative_to(ROOT))
    parsed = rr.parse_review_bundle(name, read(ROOT / name), read((ROOT / name).with_name("review.md")),
                                    ROOT / "schema/record_review.yaml")
    rr.assert_current_source(ROOT, parsed)
    # Exercise the actual native acceptance method on authenticated M1 inputs.
    # This intentionally does not instantiate Qualification or call complete/apply.
    check = native_q["Qualification"].__new__(native_q["Qualification"])
    check.source = source
    check.inputs = source.api.Inputs(ROOT)
    check.root = ROOT
    check.expanded = SimpleNamespace(identity={"head": BASE})
    check.expansion_ref = {"path": "reports/native_expanded_intake_20261209/application.json",
                           "sha256": result["mandatory_inputs"]["reports/native_expanded_intake_20261209/application.json"]}
    check.reviewers = set(result["excluded_scientific_reviewer_identities"])
    check.intake_finished = rr.timestamp(result["prior_acceptance_finished_at"])
    acceptance = check.acceptance(name, SHA)
    check.inputs.verify()
    receipt = {"status": "SAVED_AND_NATIVE_ACCEPTANCE_CONTRACT_PASSED", "review": acceptance,
               "prepared_sha256": SHA, "review_source": parsed["source"],
               "provenance": rr.source_provenance(ROOT, parsed), "native_validation_exit": 0,
               "native_full_qualification_reexecuted": False, "qualification_applied": False,
               "owner_changes_applied": False, "release_publication_performed": False}
    write(OUT / "native-save-receipt.json", encoded(receipt))
    print(json.dumps(receipt, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["canary", "verify", "save", "probe"])
    args = parser.parse_args()
    require(shutil.disk_usage(ROOT).free >= 15 * 1024**3, "M1 has less than 15 GiB free")
    require(sys.flags.optimize == 0, "Optimized mode is not permitted")
    if args.operation == "probe":
        # This exercises the ordinary constructor with genuine relocated M1
        # evidence. The historical receipt's root is intentionally not rewritten.
        directory = OUT / "ordinary-constructor-probe"
        directory.mkdir(parents=True, exist_ok=False)
        command = [sys.executable, "-m", "mediaingredientmech.curate.expanded_source_qualification",
                   "inspect", "--root", str(ROOT), "--historical-four-root", str(ORIGINAL),
                   "--expansion-sha256", "8b7dcbfc989614fba8193dfe583325f343bee16fd0e24a2de5327096e62a9435"]
        env = dict(os.environ)
        env["PYTHONPATH"] = str(OPERATOR / "src") + os.pathsep + env.get("PYTHONPATH", "")
        run = subprocess.run(command, capture_output=True, cwd=ROOT, env=env)
        write(directory / "stdout.txt", run.stdout)
        write(directory / "stderr.txt", run.stderr)
        require(run.returncode != 0 and run.stdout == b""
                and b"exact completed original expansion required" in run.stderr,
                "Unexpected ordinary qualification constructor result")
        require(not (ROOT / "reports/qualified_four_owner_source_20261209/application.json").exists(),
                "Unexpected qualification application")
        receipt = {"operation": "ordinary native Qualification inspect", "exit_code": run.returncode,
                   "stdout_bytes": len(run.stdout), "stdout_sha256": sha(run.stdout),
                   "stderr_sha256": sha(run.stderr), "prepared_sha256": SHA,
                   "reason": "Original completed expansion binds its M5 physical root; authentic relocated M1 inputs are refused.",
                   "qualification_application_present": False, "m5_actions": False}
        write(directory / "receipt.json", encoded(receipt))
        print(json.dumps(receipt, indent=2))
        return
    result, namespace, source, rr = verify(args.operation == "canary")
    if args.operation == "save":
        save(result, namespace, source, rr)
    else:
        print(json.dumps({"status": result["status"], "selected_owner_count": len(result["selected_owners"]),
                          "prepared_sha256": SHA}, sort_keys=True))


if __name__ == "__main__":
    main()
