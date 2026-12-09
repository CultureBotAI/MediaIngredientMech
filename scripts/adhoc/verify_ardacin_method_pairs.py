"""Verify one immutable Ardacin method-review pair and its inputs, #1954, 2026-12-09.

Inputs: scientific commit and explicit saved-pair receipt. Outputs: native reader,
committed-input and full-row proof. This never creates a mapping disposition.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from mediaingredientmech.export.reviewed_sssom import read_sssom
from mediaingredientmech.review_claims import payload_sha256
from scripts import record_review
from scripts.adhoc.inspect_ardacin_registry_skeptic import OWNER_REV, ROOT, git, require, sha, write


def main(args):
    revision = git(ROOT, "rev-parse", "--verify", f"{args.revision}^{{commit}}").decode().strip()
    saved = json.loads(git(ROOT, "show", f"{revision}:{args.saved}"))
    relative = saved["review"]
    raw = git(ROOT, "show", f"{revision}:{relative}")
    md = git(ROOT, "show", f"{revision}:{Path(relative).with_suffix('.md')}")
    require(sha(raw) == saved["yaml_sha256"] and sha(md) == saved["markdown_sha256"], "Immutable pair changed")
    review = record_review.parse_review_bundle(relative, raw, md, ROOT / "schema/record_review.yaml")
    require(record_review.read_review(ROOT, relative, ROOT / "schema/record_review.yaml") == review, "Native reader differs")
    verified = []
    for entry in review["source"]["inputs"]:
        require(sha(git(ROOT, "show", f"{revision}:{entry['path']}")) == entry["sha256"], f"Committed input differs: {entry['path']}")
        require(sha((ROOT / entry["path"]).read_bytes()) == entry["sha256"], f"Local input differs: {entry['path']}")
        verified.append(entry)
    target = review["targets"][0]
    proposal = json.loads(git(ROOT, "show", f"{revision}:{target['path']}"))
    require(target["selector"] == "proposed_row", "Target is not a complete proposed row")
    digest = payload_sha256(proposal["proposed_row"])
    require(digest == saved["target_sha256"] == target["semantic_digest"]["sha256"], "Target digest differs")
    disposition = next(a for a in review["assessments"] if a["assessment_id"] == "disposition")
    value = next(d["value"] for d in disposition["dimensions"] if d["name"] == "candidate_disposition")
    require(value == saved["decision"], "Native assessment disposition differs")
    canonical = git(ROOT, "show", f"{OWNER_REV}:mappings/ingredient_mappings.sssom.tsv")
    require(sha(canonical) == "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e", "Original canonical source differs")
    _, _, rows = read_sssom(Path("original-canonical"), content=canonical)
    held = {428: "fad8d62dd99d70bdc9ba0f8f40b4056c6b77c1b69bf5036b3c6f002716e3b8cf",
            429: "1133bb7ad1421b4c3e84d39b3ef1956bfd056394835db39dc482817bb585a822"}
    for position, expected in held.items():
        require(payload_sha256(rows[position - 1]) == expected, "Canonical historical row position differs")
    result = {"status": "passed", "scientific_commit": revision, "review": relative, "decision": value,
              "yaml_sha256": sha(raw), "markdown_sha256": sha(md), "target_sha256": digest,
              "native_provenance": record_review.source_provenance(ROOT, review),
              "committed_inputs_verified": verified, "canonical_original_sha256": sha(canonical),
              "historical_canonical_positions": held,
              "scope": "Native pair and committed input verification; no enrollment or publication."}
    write(args.output, result)
    print(json.dumps({"status": "passed", "decision": value, "receipt_sha256": sha(args.output.read_bytes()),
                      "committed_input_count": len(verified), "scientific_commit": revision}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--saved", required=True)
    parser.add_argument("--output", required=True, type=Path)
    main(parser.parse_args())
