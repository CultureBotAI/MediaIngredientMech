"""Read the committed Ardacin B native skeptic pair, MIM #1949, 2026-12-09.

Inputs: scientific commit, immutable review pair and all declared inputs.
Output: native reader and committed/local input verification receipt only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from mediaingredientmech.review_claims import payload_sha256
from scripts import record_review
from scripts.adhoc.inspect_ardacin_registry_skeptic import (
    MIM, OUT, OWNER_REV, ROOT, TARGET_SHA, git, require, sha, tsv, write,
)


def main(args):
    revision = git(ROOT, "rev-parse", "--verify", f"{args.revision}^{{commit}}").decode().strip()
    saved = json.loads(git(ROOT, "show", f"{revision}:{OUT}/saved.json"))
    relative = saved["review"]
    md_path = str(Path(relative).with_suffix(".md"))
    raw = git(ROOT, "show", f"{revision}:{relative}")
    markdown = git(ROOT, "show", f"{revision}:{md_path}")
    require(sha(raw) == saved["yaml_sha256"] and sha(markdown) == saved["markdown_sha256"], "Pair changed")
    schema = ROOT / "schema/record_review.yaml"
    review = record_review.parse_review_bundle(relative, raw, markdown, schema)
    require(record_review.read_review(ROOT, relative, schema) == review, "Native readback differs")
    verified = []
    for item in review["source"]["inputs"]:
        require(sha((ROOT / item["path"]).read_bytes()) == item["sha256"], f"Local input changed: {item['path']}")
        require(sha(git(ROOT, "show", f"{revision}:{item['path']}")) == item["sha256"], f"Committed input changed: {item['path']}")
        verified.append(item)
    target = review["targets"][0]
    proposal = json.loads(git(ROOT, "show", f"{revision}:{target['path']}"))
    require(target["selector"] == "proposed_row", "Different selector")
    require(payload_sha256(proposal["proposed_row"]) == target["semantic_digest"]["sha256"] == TARGET_SHA, "Different complete target")
    # Review-base ledgers may append unrelated entries; this exact subject must retain its frozen status.
    for name in ("mim_id_registry.tsv", "mim_id_lifecycle.tsv"):
        path = f"data/ids/{name}"
        frozen = [r for r in tsv(git(ROOT, "show", f"{OWNER_REV}:{path}")) if r["mim_id"] == MIM]
        current = [r for r in tsv(git(ROOT, "show", f"{revision}:{path}")) if r["mim_id"] == MIM]
        require(frozen == current, "Permanent subject ledger status changed")
    result = {"status": "passed", "scientific_commit": revision, "review": relative,
              "yaml_sha256": sha(raw), "markdown_sha256": sha(markdown),
              "native_provenance": record_review.source_provenance(ROOT, review),
              "committed_inputs_verified": verified, "native_verdict": review["native_verdict"],
              "target_sha256": TARGET_SHA, "permanent_subject_ledger_comparison": "unchanged",
              "scope": "Native pair and exact candidate/input verification only; no release admission."}
    write(args.output, result)
    print(json.dumps({"status": "passed", "receipt": str(args.output), "sha256": sha(args.output.read_bytes()),
                      "committed_input_count": len(verified)}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--output", type=Path, required=True)
    main(parser.parse_args())
