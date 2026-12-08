"""MIM #1638, 2026-12-07: project reviewed chemical-candidate and DSMZ intake decisions.

Read the three separately pinned private review files. Write stable identifiers,
dispositions and a digest of each original review row. This projection contains
no source labels or observations and confers no owner or mapping authority.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from collect_other_kgm_material_vocabulary import digest

ROOTS = {
    "first": (
        "second-cohort/first-42.json",
        "1e4616d94924d0a77df53c4f5c7a5b23118f2a4321269959078c2acc22c96e99",
    ),
    "last": (
        "second-cohort/last-42.json",
        "3a2ba806cdf5bd51d44430ffd64eef35f84541598a1686eeceb2e183f0a76283",
    ),
    "dsmz": (
        "mediadive-32/final-dispositions.json",
        "e6c21bee56e6fc221db776d073f8fc08b09afa85f7978c243f32ecfb0ff35369",
    ),
}


def project(run, out, only):
    sources = {}
    for key, (rel, sha) in ROOTS.items():
        path = run / rel
        digest(path, sha)
        sources[key] = json.loads(path.read_bytes())
    first_and_last = sources["first"] + sources["last"]
    dsmz = sources["dsmz"]["cases"]
    if [r["ordinal"] for r in first_and_last] != list(range(1, 85)) or len(
        {r["chebi_id"] for r in first_and_last}
    ) != 84:
        raise ValueError("Original chemical review cohort differs")
    if len(dsmz) != len({r["source_id"] for r in dsmz}) or len(dsmz) != 32:
        raise ValueError("Original provider review cohort differs")
    selected = [
        ("non_rhea_84", r["chebi_id"], r["decision"], [], None, r) for r in first_and_last
    ] + [
        (
            "dsmz_32",
            r["source_id"],
            r["decision"],
            r["reviewed_owner_leads"],
            r["external_id_suggestion"],
            r,
        )
        for r in dsmz
    ]
    if only:
        selected = [r for r in selected if r[1] == only]
        if len(selected) != 1:
            raise ValueError("Canary identifier is not unique")
    header = [
        "review_cohort",
        "original_id",
        "review_disposition",
        "possible_mim_ids",
        "proposed_external_id",
        "review_row_sha256",
    ]
    records = []
    for cohort, key, state, possible, candidate, source in selected:
        data = json.dumps(
            source, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
        records.append(
            [
                cohort,
                key,
                state,
                "|".join(possible),
                candidate or "",
                hashlib.sha256(data).hexdigest(),
            ]
        )
    with out.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(records)
    with out.open(encoding="utf-8", newline="") as stream:
        if list(csv.reader(stream, delimiter="\t")) != [header, *records]:
            raise ValueError("Saved projected rows differ from the authorities")
    print(
        json.dumps({"rows": len(records), "sha256": hashlib.sha256(out.read_bytes()).hexdigest()})
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--only")
    a = p.parse_args()
    project(a.run, a.out, a.only)
