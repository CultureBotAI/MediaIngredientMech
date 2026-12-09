"""Retain exact prior Ardacin primary reports for the method correction (#1954).

Inputs: original committed review pairs and unchanged full-row JSON targets.
Outputs: private prior reports, correction targets and a material-only receipt.
No review judgment is inferred. 2026-12-09.
"""

import hashlib
import json
import subprocess
from pathlib import Path

import yaml

from mediaingredientmech.review_claims import payload_sha256

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / ".temp/ardacin-method-correction"
PAIRS = (
    ("36a2dbe99c1b279fa4838c35f9d9b1f9d9d7dedd", "20261209T221202Z-ardacin-existing-full-row-primary",
     "65627620fad0159c4fb358364c7fb668fcf2b94234dedb8e742ebd1209dc6577",
     "eaac005eb5eab94ac1b56681fd2eabba5f71b9eeb64c8efcd036b333b35dc7d8"),
    ("c3606b2835f1111f4b2149f9e7cffcdc7c0a1d70", "20261209T222004Z-ardacin-identity-full-row-primary",
     "17dd20ccae2af0fec8a511b7dd966c926202ddc92249b934cf7e1473d15238b3",
     "47afacc2f32337d186c605c25b3df05269165737083b5ea7806ea25ab7713a21"),
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(body)
    if path.read_bytes() != body:
        raise ValueError("Persisted bytes differ")


def main():
    targets, entries = [], []
    for revision, review_id, yaml_sha, markdown_sha in PAIRS:
        report = None
        for extension, expected in (("yaml", yaml_sha), ("md", markdown_sha)):
            original = f"reviews/structured/{review_id}/review.{extension}"
            body = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{revision}:{original}"])
            if sha(body) != expected:
                raise ValueError("Original review bytes differ")
            write(PRIVATE / f"{review_id}.{extension}", body)
            if extension == "yaml":
                report = yaml.safe_load(body)
        target = report["targets"][0]
        body = (ROOT / target["path"]).read_bytes()
        expected_input = next(item for item in report["source"]["inputs"] if item["path"] == target["path"])
        if sha(body) != expected_input["sha256"]:
            raise ValueError("Earlier target bytes differ")
        packet = json.loads(body)
        row = packet["corrections"][0]["corrected_row"] if "corrections" in packet else packet["proposed_row"]
        if payload_sha256(row) != target["semantic_digest"]["sha256"]:
            raise ValueError("Earlier complete row differs")
        if row["mapping_justification"] != "semapv:ManualMappingCuration" or len(row) != 13:
            raise ValueError("Unexpected method or field count")
        targets.append(target)
        entries.append({"review_id": review_id, "commit": revision,
                        "yaml_sha256": yaml_sha, "markdown_sha256": markdown_sha,
                        "target_sha256": sha(body), "row_sha256": payload_sha256(row),
                        "method": row["mapping_justification"]})
    write(PRIVATE / "targets.yaml", yaml.safe_dump({"targets": targets}, sort_keys=False).encode())
    receipt = {"prior_pairs_unchanged": entries, "release_decisions_added": 0}
    output = ROOT / "reports/ardacin_mapping_primary_1954/prior-review-receipt.json"
    write(output, (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({"receipt_sha256": sha(output.read_bytes()), "prior_pairs": len(entries)}))


if __name__ == "__main__":
    main()
