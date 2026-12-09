"""Inspect the exact MIM:0002830 material evidence (MIM #1759; 2026-12-09).

Inputs: frozen MeSH N-Triples gzip, native historical intake, or shared catalog.
Outputs: bounded, verbatim RDF assertion JSON or complete selected intake row.
This script makes no scientific decisions and does not mutate native records.
"""

import argparse
import csv
import gzip
import hashlib
import json
import re
import sqlite3
from pathlib import Path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mesh", type=Path)
    parser.add_argument("--intake", type=Path)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--mediadive", type=Path)
    parser.add_argument("--chebi", type=Path)
    parser.add_argument("--native-root", type=Path)
    parser.add_argument("--nlm-html", type=Path)
    parser.add_argument("--web-extracts", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = {}
    if args.web_extracts:
        data = json.loads(args.web_extracts.read_text())
        records = []
        expected = {
            "https://commonchemistry.cas.org/detail?cas_rn=10277-43-7",
            "https://www.sigmaaldrich.com/US/en/substance/lanthanumiiinitratehexahydrate4330110277437",
        }
        for response in data.values():
            for record in response["structuredContent"]["results"]:
                if record["url"] in expected:
                    if "10277-43-7" not in record["raw_content"] or "Error 403" in record["title"]:
                        raise ValueError("Invalid selected source extraction")
                    records.append(record)
        if {record["url"] for record in records} != expected or len(records) != 2:
            raise ValueError("Expected one CAS and one supplier source record")
        report["provider_extractions"] = records
        report["provenance"] = "Exact successful Tavily full-page extraction records selected from the original response. Error pages and unrelated responses excluded."
    if args.mesh:
        pin = "6997c24530cfbc698690e3d85ba5436e5ee56708f7f77073cbf8f502f3de7c5e"
        actual = digest(args.mesh)
        if actual != pin:
            raise ValueError("MeSH input differs from the retained M5 2026 source")
        uis = ["M0313204", "T343204", "C016534", "M0066608", "T096611", "T096610"]
        prefix = "http://id.nlm.nih.gov/mesh/2026/"
        tokens = {f"<{prefix}{ui}>" for ui in uis}
        rows = []
        with gzip.open(args.mesh, "rt") as source:
            for line in source:
                subject, predicate, obj = line.rstrip().removesuffix(" .").split(" ", 2)
                if subject in tokens or obj in tokens:
                    rows.append({"subject": subject, "predicate": predicate, "object": obj})
        if not all(any(row["subject"] == f"<{prefix}{ui}>" for row in rows) for ui in uis):
            raise ValueError("Incomplete selected MeSH subject set")
        report["mesh"] = {"filename": args.mesh.name, "sha256": actual,
                          "selected_uis": uis, "selection": "All direct and incoming triples for six named resources",
                          "triples": rows}
    if args.intake:
        with args.intake.open() as source:
            rows = [r for r in csv.DictReader(source, delimiter="\t") if r["subject_id"] == "MIM:0002830"]
        if len(rows) != 1:
            raise ValueError("Expected one complete historical assertion")
        report["historical_intake"] = {"sha256": digest(args.intake), "rows": rows}
    if args.catalog:
        data = json.loads(args.catalog.read_text())
        report["catalog"] = {key: value for key, value in data.items()
                             if any(term in json.dumps(value).lower()
                                    for term in ["lanthan", "mesh", "16211478", "10277-43-7", "mediadive"])}
    if args.mediadive:
        data = json.loads(args.mediadive.read_text())
        rows = [r for r in data["data"] if r["id"] == 1586]
        if len(rows) != 1:
            raise ValueError("Expected exactly MediaDive ingredient 1586")
        report["mediadive"] = {"sha256": digest(args.mediadive), "rows": rows}
    if args.chebi:
        con = sqlite3.connect(f"file:{args.chebi}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        queries = {
            "exact_cas": ("SELECT * FROM statements WHERE value = ?", ("10277-43-7",)),
            "full_inchikey": ("SELECT * FROM statements WHERE value = ?", ("GJKFIJKSBFYMQK-UHFFFAOYSA-N",)),
            "lanthanum_nitrate_labels": ("SELECT * FROM statements WHERE lower(value) LIKE ?", ("%lanthan%nitrate%",)),
        }
        results = {key: [dict(row) for row in con.execute(sql, values)]
                   for key, (sql, values) in queries.items()}
        subjects = sorted({r["subject"] for rows in results.values() for r in rows})
        records = {subject: [dict(row) for row in con.execute("SELECT * FROM statements WHERE subject = ?", (subject,))]
                   for subject in subjects}
        report["chebi"] = {"filename": args.chebi.name, "sha256": digest(args.chebi),
                           "queries": {key: {"sql": sql, "parameters": values} for key, (sql, values) in queries.items()},
                           "matches": results, "records": records}
    if args.nlm_html:
        text = args.nlm_html.read_text()
        edition = re.search(r"MeSH Supplementary Concept Data (\d{4})", text)
        if not edition or edition[1] != "2026":
            raise ValueError("Expected the actual 2026 NLM browser, not a year query on the live host")
        concept = re.search(r"<dt>Concept UI</dt><dd>M0313204</dd>(.*?)<dt>Terms</dt>", text, re.S)
        if not concept or "<dd>10277-43-7</dd>" not in concept[1]:
            raise ValueError("NLM browser does not attach the expected registry number to the exact concept")
        report["nlm_2026_browser"] = {
            "sha256": digest(args.nlm_html), "edition": edition[1],
            "source_url": "https://meshb-prev.nlm.nih.gov/record/ui?ui=C016534",
            "concept_ui": "M0313204", "registry_number": "10277-43-7",
            "exact_html_excerpt": concept[0],
        }
    if args.native_root:
        import yaml

        root = args.native_root
        owner = root / "data/ingredients/mapped/LaNO33_X_6_H2O.yaml"
        aggregate = root / "data/curated/mapped_ingredients.yaml"
        blocks = aggregate.read_text().split("\n- identifier: ")
        selected = ["identifier: " + block for block in blocks[1:] if "\n  mim_id: MIM:0002830\n" in "\n" + block + "\n"]
        if len(selected) != 1:
            raise ValueError("Expected exactly one aggregate owner")
        lines = selected[0].splitlines()
        reconstructed = "\n".join([lines[0]] + [line[2:] for line in lines[1:]]).strip()
        if yaml.safe_load(reconstructed) != yaml.safe_load(owner.read_text()):
            raise ValueError("Native aggregate and individual record differ")
        sssom = root / "mappings/ingredient_mappings.sssom.tsv"
        with sssom.open() as source:
            rows = [r for r in csv.DictReader((line for line in source if not line.startswith("#")), delimiter="\t")
                    if r["subject_id"] == "MIM:0002830"]
        report["native"] = {"owner_path": str(owner.relative_to(root)), "owner_sha256": digest(owner),
                            "aggregate_sha256": digest(aggregate), "aggregate_equal": True,
                            "current_sssom_sha256": digest(sssom), "current_sssom_rows": rows}
    if not report:
        parser.error("At least one input is required")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as out:
        json.dump(report, out, indent=2)
        out.write("\n")
    print(json.dumps({"output": str(args.output), "sha256": digest(args.output)}))


if __name__ == "__main__":
    main()
