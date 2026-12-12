"""Check the independent Ristocetin B review using the native reader (#1963, 2026-12-09).

Read the frozen owner, proposal and saved review pair. Print the native skeptical
role's result for this one prospective mapping.
"""

import hashlib
import json
from pathlib import Path

from mediaingredientmech.primary_mapping_methods import _reviewer
from mediaingredientmech.review_claims import payload_sha256
from scripts.record_review import read_review

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL = "reports/ristocetin_registry_identity_20261209/proposal.json"
OWNER = "data/ingredients/mapped/Ristocetin_B.yaml"
REVIEW = "reviews/structured/20261209T230428Z-ristocetin-b-registry-skeptic/review.yaml"
ROW_SHA = "ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0"


def check():
    proposal = (ROOT / PROPOSAL).read_bytes()
    proposal_sha = hashlib.sha256(proposal).hexdigest()
    owner_sha = hashlib.sha256((ROOT / OWNER).read_bytes()).hexdigest()
    if proposal_sha != "ffa5989517b3754ab9227db9af30838c3590978e8cfcb1e92b453e01c83e5fee":
        raise ValueError("Different full-row proposal")
    if owner_sha != "cf71f190e0582733f6d46664a09a2333aea59e48b4f00ab98a72afab4b68334c":
        raise ValueError("Different frozen MIM owner")
    selected = json.loads(proposal)
    row = selected["proposed_row"]
    if payload_sha256(row) != ROW_SHA or selected["proposed_row_sha256"] != ROW_SHA:
        raise ValueError("Different registry mapping")
    item = {
        "proposal": {"path": PROPOSAL, "sha256": proposal_sha},
        "owner": {"path": OWNER, "sha256": owner_sha},
    }
    report = read_review(ROOT, REVIEW)
    identity = _reviewer(report, "skeptic", item, ROW_SHA)
    return {"reviewer": identity, "row_sha256": ROW_SHA, "role": "skeptic"}


if __name__ == "__main__":
    print(json.dumps(check(), sort_keys=True))
