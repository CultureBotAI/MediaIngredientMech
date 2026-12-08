"""Read back the first 42 original material decisions and their native substance evidence, 2026-12-07."""

import argparse
import hashlib
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(args):
    pins = {
        "review": (args.review, "1e4616d94924d0a77df53c4f5c7a5b23118f2a4321269959078c2acc22c96e99"),
        "canary": (args.canary, "392af769bb5d37c550e1bc967e8cf9574f95aabeda1289abfaa86c000e3b34ee"),
        "material_catalog": (
            args.material_catalog,
            "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205",
        ),
        "chebi_db": (
            args.chebi_db,
            "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7",
        ),
    }
    for field, (path, expected) in pins.items():
        require(digest(path) == expected, "Unexpected hash for " + field)
    rows = json.loads(args.review.read_bytes())
    catalog = json.loads(args.material_catalog.read_bytes())["metabolites"]
    require(
        [r["ordinal"] for r in rows] == list(range(1, 43))
        and len({r["chebi_id"] for r in rows}) == 42,
        "Wrong ordinal scope",
    )
    require([rows[0]] == json.loads(args.canary.read_bytes()), "Canary differs")
    admitted = [r for r in rows if r["decision"] == "ADMIT"]
    cas = {"cas:" + n for r in admitted for n in r["chemistry"]["cas"]}
    with sqlite3.connect(args.chebi_db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        index = defaultdict(set)
        for cid, val in db.execute(
            "SELECT subject,value FROM statements WHERE predicate='oio:hasDbXref' AND value LIKE 'cas:%'"
        ):
            if val in cas:
                index[val].add(cid)
        for r in admitted:
            source, chemistry, cid = r["source"], r["chemistry"], r["chebi_id"]
            row = catalog[source["position"]]
            require(
                row["name"] == source["label"]
                and row["chebi_id"] in ([cid], [cid[6:]])
                and source["role"] in row["utilization_test_types"],
                "Source identity or role differs for " + cid,
            )
            facts = set(
                db.execute(
                    "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=?",
                    (cid,),
                )
            )
            expected = {
                ("chemrof:inchi_key_string", chemistry["inchikey"]),
                ("rdfs:label", chemistry["label"]),
                ("chemrof:charge", chemistry["charge"]),
                ("chemrof:generalized_empirical_formula", chemistry["formula"]),
            }
            require(
                expected <= facts
                and not any(
                    k == "owl:deprecated" and str(v).lower() in {"true", "1"} for k, v in facts
                ),
                "Authority differs for " + cid,
            )
            require(
                all(index["cas:" + number] == {cid} for number in chemistry["cas"]),
                "Alternate CAS owner for " + cid,
            )
    return {
        "decisions": dict(Counter(r["decision"] for r in rows)),
        "exact_source_and_chemical_rows": len(admitted),
        "chemical_secondary_conflicts": [],
        "unique_cas": len(cas),
        "input_sha256": {field: pin for field, (_, pin) in pins.items()},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("review", "canary", "material-catalog", "chebi-db", "output"):
        parser.add_argument("--" + flag, required=True, type=Path)
    args = parser.parse_args()
    receipt = verify(args)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, sort_keys=True, indent=2)
        stream.write("\n")
    require(json.loads(args.output.read_bytes()) == receipt, "Failed to read back receipt")
    print(json.dumps(receipt, sort_keys=True))
