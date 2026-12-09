"""Capture product and method evidence for Marine 2216, MIM #1960 (2026-12-09).

Inputs: the selected public manufacturer manual, retained SEMAPV captures, and
the local literature catalog. Outputs: private originals and an identity-only
receipt. No literature publication or other outbound write is performed.
"""

import argparse
import json
import re
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from inspect_marine2216_registry_identity import PRIVATE, ROOT, git, require, sha, write

URL = "https://cdn.media.interlabdist.com.br/uploads/2021/01/Marine-2216-Agar-e-Broth.pdf"
EXPECTED = "de2504598b1133074ba2239c045958e9a6564dc1b2a2d8f13ab4bac99233199f"
KG_IMPORT = "808da4aa2e70413bfafb1bbf1ba2e0e88e35d7ec"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authority-root", type=Path, required=True)
    parser.add_argument("--kg", type=Path, required=True)
    args = parser.parse_args()
    catalog = json.loads(subprocess.check_output(["/Users/marcin/.local/bin/literature", "list"]))
    matches = {key: item for key, item in catalog.items()
               if item.get("source_url") == URL or item.get("object_sha256") == EXPECTED}
    write(PRIVATE / "selected-library-records.json", (json.dumps(matches, indent=2) + "\n").encode())
    pdf = PRIVATE / "manufacturer-manual.pdf"
    if pdf.exists():
        body = pdf.read_bytes()
    else:
        require(not matches, "Use literature get with the verified identifier from matching record")
        request = urllib.request.Request(URL, headers={"User-Agent": "MaterialIdentityReview/1.0"})
        with urllib.request.urlopen(request, timeout=60) as response:
            require(response.headers.get_content_type() == "application/pdf", "Expected PDF")
            body = response.read()
        require(body.startswith(b"%PDF-"), "Not a PDF")
        require(sha(body) == EXPECTED, "Selected capture differs from prior original")
        write(pdf, body)
    require(sha(body) == EXPECTED, "Retained PDF differs")
    extracted = subprocess.check_output(["pdftotext", "-f", "2", "-l", "2", str(pdf), "-"]).decode()
    availability = extracted.split("Availability", 1)[1].split("Martin-Lewis", 1)[0]
    require(re.search(r"Difco.*?Marine Broth 2216.*?279110", availability, re.DOTALL), "Product identity absent")
    authorities = {}
    for name, expected in {
        "semapv.html": "7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d",
        "sssom-guidance.html": "c8ee06f3aca6e3f204b8831715c46f7ff7b22668aa569c56ae3f8df34051daf4",
    }.items():
        raw = (args.authority_root / name).read_bytes()
        require(sha(raw) == expected, "Authority capture changed")
        write(PRIVATE / name, raw)
        authorities[name] = expected
    imported = git(args.kg, "show", f"{KG_IMPORT}:mappings/culturebotai_reviewed_ingredients.tsv")
    require(sha(imported) == "832dcda804efb66c0a4224b3c359091760e1c0df3f00a0582c33f0b3f538372f", "Import changed")
    write(PRIVATE / "original-kg-import.tsv", imported)
    msg = git(args.kg, "show", "--no-patch", "--format=%B", KG_IMPORT)
    require(b"synced from" in msg and b"UNIFIED_INGREDIENT_MAPPING.tsv" in msg, "Import origin unconfirmed")
    write(PRIVATE / "original-kg-import-message.txt", msg)
    receipt = {
        "accessed_at": datetime.now(timezone.utc).isoformat(),
        "manual": {"source_url": URL, "sha256": sha(body), "bytes": len(body),
                   "matches_original_issue_1208_capture": True, "locator": "page 2, Availability",
                   "product_label": "Difco Marine Broth 2216", "catalogue_number": "279110"},
        "library_lookup": {"matching_records": len(matches), "publication_performed": False,
                           "reason": "Explicit task scope permits only own-repository external writes."},
        "authority_captures": authorities,
        "original_kg_import": {"revision": KG_IMPORT, "table_sha256": sha(imported),
                               "message_sha256": sha(msg), "upstream_source": "MIM ab6cc8c3"},
        "release_decisions_added": 0,
    }
    destination = ROOT / "reports/marine2216_registry_identity_1960/source-receipt.json"
    if destination.exists():
        previous = json.loads(destination.read_bytes())
        receipt["accessed_at"] = previous["accessed_at"]
    write(destination, (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
