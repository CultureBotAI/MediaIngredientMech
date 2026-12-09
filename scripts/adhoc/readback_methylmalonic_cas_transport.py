"""Read the #1772 methylmalonic acid route in the selected M5 runtime, 2026-12-09.

Inputs are the December KG-Microbe checkout, ordinary candidate and transformed
ChEBI node table. Prints observed lookup and node-xref evidence as JSON.
"""

import argparse
import csv
import gzip
import hashlib
import json
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

REVISION = "e31f5fadfa922a8eb7cbf729d4cea9c135e5eef3"
CANDIDATE = "2214dbcfee20ee8f5274c6fcc9165df9cbfc59b74b75d19733acd06aa60f9316"
NODES = "02024ca0a29cafaac16b43a06a786edd0368a8a646b75ab1002b6239c1219f60"
SUBJECT, TARGET, CAS = "MIM:0003369", "CHEBI:30860", "cas:516-05-2"


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kgmicrobe", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("chebi_nodes", type=Path)
    parser.add_argument(
        "--trial", action="store_true", help="verify the one-row local policy trial"
    )
    args = parser.parse_args()
    root = args.kgmicrobe.resolve()
    head = subprocess.check_output(["git", "-C", root, "rev-parse", "HEAD"], text=True).strip()
    if (head, sha(args.candidate), sha(args.chebi_nodes)) != (REVISION, CANDIDATE, NODES):
        raise ValueError("Different December runtime, ordinary candidate or ChEBI transform")
    policy = "mappings/ingredient_name_scopes.tsv"
    original = subprocess.check_output(["git", "-C", root, "show", f"HEAD:{policy}"])
    policy_row = (
        b"cas\tcas:516-05-2\tCHEBI:30860\tMIM:0003369 supplies CAS 516-05-2 for methylmalonic "
        b"acid; the selected ChEBI node carries this xref. MIM issue 1772.\n"
    )
    expected = original + policy_row if args.trial else original
    if (root / policy).read_bytes() != expected:
        raise ValueError("Different native policy or one-row trial")
    sources = ["kg_microbe", "mappings", f":(exclude){policy}"]
    subprocess.run(["git", "-C", root, "diff", "--quiet", "HEAD", "--", *sources], check=True)
    sys.path.insert(0, str(root))
    from kg_microbe.utils import chemical_mapping_utils as runtime

    if Path(runtime.__file__).resolve() != root / "kg_microbe/utils/chemical_mapping_utils.py":
        raise ValueError("Imported a different KG-Microbe runtime")
    with args.chebi_nodes.open(encoding="utf-8", newline="") as stream:
        matches = [r for r in csv.DictReader(stream, delimiter="\t") if r["id"] == TARGET]
    if len(matches) != 1:
        raise ValueError("Expected exactly one transformed target node")
    with gzip.open(args.candidate, "rt", encoding="utf-8", newline="") as stream:
        lines = (line for line in stream if not line.startswith("#"))
        subjects = [
            [row["subject_id"], row["predicate_id"]]
            for row in csv.DictReader(lines, delimiter="\t")
            if row["subject_id"].startswith("MIM:") and row["object_id"] == TARGET
        ]
    if subjects != [[SUBJECT, "skos:exactMatch"]]:
        raise ValueError("Unexpected permanent MIM owners or predicates for the ontology target")
    with redirect_stdout(sys.stderr):
        runtime.load_unified_mappings(args.candidate, expected_sha256=CANDIDATE)
    xrefs = sorted(runtime.get_node_enrichment(TARGET)["xref"].split("|"))
    print(
        json.dumps(
            {
                "kgmicrobe_commit": head,
                "cas_policy_sha256": sha(root / policy),
                "local_policy_trial": args.trial,
                "candidate_sha256": CANDIDATE,
                "chebi_transform_sha256": NODES,
                "subject": SUBJECT,
                "target": TARGET,
                "target_mim_assertions": subjects,
                "cas": CAS,
                "transformed_node_cas_xref": CAS in matches[0]["xref"].split("|"),
                "lookup_by_subject": runtime.find_chebi_by_xref(SUBJECT),
                "lookup_by_name": runtime.find_chebi_by_name("methylmalonic acid"),
                "lookup_by_cas": runtime.find_chebi_by_xref(CAS),
                "enrichment_xrefs": xrefs,
                "cas_in_identity_xrefs": CAS in runtime.get_xrefs(TARGET),
                "existing_acriflavine_cas_lookup": runtime.find_chebi_by_xref("cas:65589-70-0"),
                "withdrawn_asparagine_mapping_is_runtime_xref": "cas:5794-13-8"
                in runtime.get_xrefs("NCIT:C87433"),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
