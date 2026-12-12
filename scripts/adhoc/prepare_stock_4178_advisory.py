"""Prepare an identity-only review request from frozen readbacks (MIM #1975, 2026-12-09).

Inputs: complete original-coordinate receipt and the M5 single-stock inventory.
Output: the exact prompt for a single read-only M5 Rosalind review, on stdout.
"""

import argparse
import hashlib
from pathlib import Path


def pinned_text(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected source bytes in {path.name}")
    return data.decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coordinate_receipt", type=Path)
    parser.add_argument("candidate_inventory", type=Path)
    args = parser.parse_args()
    receipt = pinned_text(
        args.coordinate_receipt, "1855a99c00bbc394510617943bb6ad8e8633f356b9e838c58a20cbd322cd233b"
    )
    inventory = pinned_text(
        args.candidate_inventory, "bd64c0700b6a05795956a47c66c645af882c464bb92e9251a50c7e2719ea065d"
    )
    print(
        "Assess a single identifier crosswalk for MediaIngredientMech and KG-Microbe. "
        "Use only the supplied evidence. Consider the complete stock, the scope of a typed "
        "provider reference, possible aliases and the separate scope of the two SSSOM rows. "
        "Choose supported, hold, or reject and give the evidence for your choice. "
        "Which numeric provider IDs and which occurrences meet it? Does either external "
        "assertion need to change? State any build or release effect supported by this evidence. "
        "Keep the answer to identifiers, counts, provenance and limitations in under 220 words. "
        "Omit formulations and preparation details. Do not call tools.\n\n"
        "The inventory below came from checking all 9,980 registered owners. The coordinate "
        "receipt records comparisons with the original and embedded provider sources and two "
        "KG audits. The historical and frozen MIM owner both declare the specific PDF in "
        "component_assertion.evidence as RECIPE_SOURCE for a COMPLETE assertion. "
        "The companion registers the owner as an active stock. Repeated digests in the "
        "second column can occur when different positions contain identical source rows.\n"
    )
    print(inventory, receipt, sep="\n")


if __name__ == "__main__":
    main()
