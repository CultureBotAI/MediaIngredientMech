"""Verify the committed native row-1571 primary pair, MIM #1883/#1944, 2026-12-09.

Inputs: saved receipt, pair and exact Git revision. Output: native reader result
plus independently checked committed input hashes; no scientific admission.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scripts import record_review
from scripts.adhoc.inspect_l_asparagine_registry_1883 import ROOT, git, require, sha, write

OUT = "reports/l_asparagine_registry_1883"


def main(args):
    revision = git(ROOT, "rev-parse", "--verify", f"{args.revision}^{{commit}}").decode().strip()
    saved = json.loads(git(ROOT, "show", f"{revision}:{OUT}/saved.json"))
    relative = saved["review"]
    markdown_path = str(Path(relative).with_suffix(".md"))
    raw = git(ROOT, "show", f"{revision}:{relative}")
    markdown = git(ROOT, "show", f"{revision}:{markdown_path}")
    require(sha(raw) == saved["yaml_sha256"] and sha(markdown) == saved["markdown_sha256"], "Saved pair differs")
    schema = ROOT / "schema/record_review.yaml"
    review = record_review.parse_review_bundle(relative, raw, markdown, schema)
    readback = record_review.read_review(ROOT, relative, schema)
    require(readback == review, "Native working-tree reader differs from committed pair")
    verified = []
    for item in review["source"]["inputs"]:
        # Saving and then committing advances HEAD beyond the attested base.
        # Keep that original base intact; check the actual local and Git bytes.
        require(sha((ROOT / item["path"]).read_bytes()) == item["sha256"],
                f"Working input differs: {item['path']}")
        require(sha(git(ROOT, "show", f"{revision}:{item['path']}")) == item["sha256"],
                f"Committed input differs: {item['path']}")
        verified.append(item)
    result = {"status": "passed", "scientific_commit": revision, "review": relative,
              "yaml_sha256": sha(raw), "markdown_sha256": sha(markdown),
              "native_provenance": record_review.source_provenance(ROOT, review),
              "committed_inputs_verified": verified,
              "native_verdict": review["native_verdict"],
              "target_sha256": review["targets"][0]["semantic_digest"]["sha256"],
              "scope": "Native pair and input provenance only; no release or source admission."}
    write(args.output, result)
    print(json.dumps({"receipt": str(args.output), "sha256": sha(args.output.read_bytes()),
                      "status": result["status"], "committed_input_count": len(verified)}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--output", required=True, type=Path)
    main(parser.parse_args())
