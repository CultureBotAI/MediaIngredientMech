"""Compare DSMZ's independent ingredient-only catalogue with the December KGM endpoint IDs.

Issue 1638, December 2026. This companion table retains only provider chemical
identifiers. A catalogue record establishes no use in a particular medium.
"""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

from reconcile_kgm_material_vocabulary import records, sha

CATALOG = "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb"
ENDPOINTS = "904fec173117196625edfbf1531f5b84a0dc89cac9f6284b227d17e99825518b"
SOURCE = "https://mediadive.dsmz.de/rest/ingredients"


def confer(args):
    if sha(args.catalog) != CATALOG or sha(args.endpoints) != ENDPOINTS:
        raise ValueError("Input does not match the compared source snapshots")
    kgm = {r["source_id"]: r["ordinary_candidate_endpoints"] for r in records(args.endpoints)}
    payload = json.loads(args.catalog.read_bytes())
    rows = payload["data"]
    if (
        payload["status"] != 200
        or len(rows) != payload["count"]
        or len({r["id"] for r in rows}) != len(rows)
    ):
        raise ValueError("Invalid or incomplete provider ingredient catalogue")
    accepted_fields = {"id", "name", "ChEBI", "CAS-RN", "PubChem", "mass", "formula", "density"}
    ids, emitted = set(), []
    bad = Counter()
    for row in rows:
        if set(row) != accepted_fields or type(row["id"]) is not int or row["id"] < 1:
            raise ValueError("Unexpected provider ingredient shape")
        sid = f"mediadive.ingredient:{row['id']}"
        ids.add(sid)
        if args.only_id and sid != args.only_id:
            continue
        authority = []
        for key, prefix, pattern in (
            ("ChEBI", "CHEBI", r"[1-9][0-9]*"),
            ("CAS-RN", "cas", r"[0-9]{2,7}-[0-9]{2}-[0-9]"),
            ("PubChem", "pubchem.compound", r"[1-9][0-9]*"),
        ):
            value = row[key]
            if value is None or value == "":
                authority.append("")
            elif re.fullmatch(pattern, str(value)):
                digits = str(value).replace("-", "")
                if key == "CAS-RN" and sum(
                    i * int(n) for i, n in enumerate(reversed(digits[:-1]), 1)
                ) % 10 != int(digits[-1]):
                    bad[key] += 1
                    authority.append("")
                else:
                    authority.append(f"{prefix}:{value}")
            else:
                bad[key] += 1
                authority.append("")
        emitted.append(
            [
                sid,
                "in_frozen_build" if sid in kgm else "provider_catalog_only",
                kgm.get(sid, ""),
                *authority,
            ]
        )
    if not args.only_id:
        emitted.extend([sid, "frozen_build_only", kgm[sid], "", "", ""] for sid in kgm.keys() - ids)
    if not emitted:
        raise ValueError("No source identity matched")
    args.out.mkdir(parents=True, exist_ok=False)
    path = args.out / "provider-catalog.tsv"
    with path.open("x", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "source_id",
                "scope",
                "kgm_endpoint",
                "provider_chebi",
                "provider_cas",
                "provider_pubchem",
            )
        )
        writer.writerows(sorted(emitted))
    summary = {
        "source": SOURCE,
        "source_sha256": CATALOG,
        "endpoint_sha256": ENDPOINTS,
        "source_rows": len(rows),
        "distinct_kgm_endpoint_ids": len(kgm),
        "written_rows": len(emitted),
        "scope_counts": Counter(r[1] for r in emitted),
        "nonstandard_values_omitted": bad,
        "tsv_sha256": sha(path),
    }
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for option in ("catalog", "endpoints", "out"):
        ap.add_argument("--" + option, type=Path, required=True)
    ap.add_argument("--only-id")
    confer(ap.parse_args())
