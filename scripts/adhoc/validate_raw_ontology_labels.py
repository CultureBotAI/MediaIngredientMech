#!/usr/bin/env python3
"""Read-only raw ontology label audit; supplemental to MIM B4, 2026-11-29.

Inputs: retained SSSOM candidate with expected SHA256, raw KGM ontology directory.
Outputs: exclusive private evidence directory with raw index, LinkML result,
row-level strict verdicts and pre/post input hashes. Serves MIM release #1431.
Never edits mappings, ontologies, installed dependencies or shared caches.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlparse

B4_PREFIXES = {"CHEBI", "FOODON", "UBERON", "ENVO", "BTO", "MICRO", "PATO"}
SOURCE_FILES = {
    "CHEBI": ("chebi.db", "sqlite"),
    "FOODON": ("foodon.json", "obographs"),
    "UBERON": ("uberon.json", "obographs"),
    "ENVO": ("envo.json", "obographs"),
    "BTO": ("bto.db", "sqlite"),
    "MICRO": ("micro.owl", "rdfxml"),
    "PATO": ("pato.json", "obographs"),
}
RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDFS = "http://www.w3.org/2000/01/rdf-schema#"
OWL = "http://www.w3.org/2002/07/owl#"
OIO = "http://www.geneontology.org/formats/oboInOwl#"
ACCEPTED = {"CANONICAL", "EXACT_SYNONYM"}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def identity(path: Path) -> dict:
    st = path.stat()
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"Expected a regular non-symlink input: {path}")
    return {
        "path": str(path.resolve()),
        "bytes": st.st_size,
        "sha256": digest(path),
        "device": st.st_dev,
        "inode": st.st_ino,
        "mtime_ns": st.st_mtime_ns,
    }


def write_json(path: Path, value) -> None:
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, ensure_ascii=False)
        handle.write("\n")


def strict_normalize(text: str) -> str:
    """Trim/collapse whitespace only; retain case, charge, stereochemistry, punctuation."""
    return re.sub(r"\s+", " ", text).strip()


def curie(value: str) -> str:
    if value.startswith("http://purl.obolibrary.org/obo/"):
        local = value.rsplit("/", 1)[-1]
        if "_" in local:
            prefix, accession = local.split("_", 1)
            return f"{prefix}:{accession}"
    if value.startswith("http://ncicb.nci.nih.gov/xml/owl/EVS/Thesaurus.owl#"):
        return "NCIT:" + value.rsplit("#", 1)[-1]
    return value


def predicate(value: str) -> str:
    if value.startswith("{"):
        return value.rsplit("}", 1)[-1]
    return re.split(r"[#/:]", value)[-1]


def blank_term() -> dict:
    return {"labels": [], "synonyms": {}, "deprecated_values": [], "sources": []}


def add_property(term: dict, pred: str, value, source: str) -> None:
    p = predicate(pred)
    if p == "label" and isinstance(value, str):
        term["labels"].append(value)
    elif p.startswith("has") and p.endswith("Synonym") and isinstance(value, str):
        term["synonyms"].setdefault(p, []).append(value)
    elif p in {"deprecated", "is_obsolete"}:
        term["deprecated_values"].append(value)
    if source not in term["sources"]:
        term["sources"].append(source)


def load_sqlite(path: Path, wanted: set[str], terms: dict) -> dict:
    """Query Semantic SQL statements without opening a writable connection."""
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        versions = [
            list(r)
            for r in db.execute(
                "SELECT subject,predicate,object,value FROM statements "
                "WHERE predicate IN ('owl:versionIRI','owl:versionInfo')"
            )
        ]
        sorted_ids = sorted(wanted)
        for start in range(0, len(sorted_ids), 400):
            chunk = sorted_ids[start : start + 400]
            marks = ",".join("?" for _ in chunk)
            for subject, pred, obj, value in db.execute(
                f"SELECT subject,predicate,object,value FROM statements WHERE subject IN ({marks})",
                chunk,
            ):
                term = terms.setdefault(subject, blank_term())
                add_property(term, pred, value if value is not None else obj, path.name)
    return {"versions": versions, "coverage": "all statements for selected exact subject CURIEs"}


def load_obographs(path: Path, wanted: set[str], terms: dict) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    versions = []
    seen = 0
    for graph in data["graphs"]:
        versions.append({"id": graph.get("id"), "meta": graph.get("meta", {})})
        for node in graph.get("nodes", []):
            seen += 1
            cid = curie(node["id"])
            if cid not in wanted:
                continue
            term = terms.setdefault(cid, blank_term())
            if "lbl" in node:
                add_property(term, "label", node["lbl"], path.name)
            meta = node.get("meta", {})
            if "deprecated" in meta:
                add_property(term, "deprecated", meta["deprecated"], path.name)
            for prop in meta.get("synonyms", []) + meta.get("basicPropertyValues", []):
                add_property(term, prop["pred"], prop.get("val"), path.name)
    return {"versions": versions, "nodes_scanned": seen, "coverage": "all graph nodes"}


def load_rdfxml(path: Path, wanted: set[str], terms: dict) -> dict:
    """Parse local RDF/XML only; do not dereference owl:imports."""
    tree = ET.parse(path)
    root = tree.getroot()
    metadata = {
        "versions": [],
        "imports": [],
        "subjects_scanned": 0,
        "coverage": "all local RDF/XML descriptions; imports not dereferenced",
    }
    for element in root:
        subject = element.get("{" + RDF + "}about")
        if not subject:
            continue
        metadata["subjects_scanned"] += 1
        cid = curie(subject)
        if element.tag == "{" + OWL + "}Ontology":
            for child in element:
                p = predicate(child.tag)
                val = child.get("{" + RDF + "}resource") or child.text
                if p in {"versionIRI", "versionInfo"}:
                    metadata["versions"].append({"subject": subject, "predicate": p, "value": val})
                elif p == "imports":
                    metadata["imports"].append(val)
        if cid not in wanted:
            continue
        term = terms.setdefault(cid, blank_term())
        for child in element:
            val = child.text if child.text is not None else child.get("{" + RDF + "}resource")
            add_property(term, child.tag, val, path.name)
    return metadata


def verify_import_closure(files: list[dict]) -> dict:
    """Require every declared import recursively to resolve to one pinned local file.

    Local raw filenames supply an explicit basename catalog. This proves coverage
    of that local selection, not acquisition from the remote IRI or newer releases.
    """
    by_name = {Path(f["path"]).name: f for f in files}
    if len(by_name) != len(files):
        raise ValueError("Ambiguous duplicate local import filenames")
    pending = [Path(files[0]["path"]).name]
    visited = set()
    declarations = {}
    bindings = []
    while pending:
        name = pending.pop()
        if name in visited:
            continue
        visited.add(name)
        for iri in by_name[name]["imports"]:
            basename = Path(unquote(urlparse(iri).path)).name
            if not basename or basename not in by_name:
                raise ValueError(f"Unresolved local ontology import: {iri}")
            if basename in declarations and declarations[basename] != iri:
                raise ValueError(f"Ambiguous import IRIs share local filename: {basename}")
            declarations[basename] = iri
            bindings.append(
                {"declared_by": name, "import_iri": iri, "local_file": by_name[basename]["path"]}
            )
            pending.append(basename)
    if visited != set(by_name):
        raise ValueError("Unreferenced modules in local import selection")
    return {
        "complete": True,
        "files": sorted(visited),
        "bindings": bindings,
        "network_access": False,
        "catalog_policy": "exact URL path basename to pinned local file",
    }


def classify(label: str, term: dict | None) -> tuple[str, str]:
    if not label or not label.strip():
        return "EMPTY_LABEL", ""
    if term is None:
        return "ABSENT_FROM_SELECTED_RAW_SNAPSHOT", ""
    dep = term["deprecated_values"]
    if any(value is True or str(value).strip().lower() in {"true", "1"} for value in dep):
        return "OBSOLETE", ""
    if any(
        value is not False and str(value).strip().lower() not in {"false", "0"} for value in dep
    ):
        return "UNKNOWN_DEPRECATION", ""
    labels = sorted(set(term["labels"]))
    if len(labels) != 1:
        return "AMBIGUOUS_CANONICAL_LABEL" if labels else "MISSING_CANONICAL_LABEL", ""
    normalized = strict_normalize(label)
    if normalized == strict_normalize(labels[0]):
        return "CANONICAL", labels[0]
    exact = sorted(set(term["synonyms"].get("hasExactSynonym", [])))
    for value in exact:
        if normalized == strict_normalize(value):
            return "EXACT_SYNONYM", value
    for scope, values in term["synonyms"].items():
        if scope != "hasExactSynonym" and any(normalized == strict_normalize(v) for v in values):
            return "NONEXACT_SYNONYM_ONLY", scope
    return "LABEL_MISMATCH", ""


def linkml_consistent(
    verdict: str, label: str, cid: str, term: dict | None, issues: list[dict]
) -> bool:
    """Only an exact-synonym canonical-label mismatch is expected, never lookup failure."""
    if not issues:
        return True
    if verdict != "EXACT_SYNONYM" or term is None or len(issues) != 1:
        return False
    issue = issues[0]
    return (
        issue.get("message") == f"Label mismatch for {cid}"
        and issue.get("meaning") == cid
        and issue.get("expected_label") == label
        and issue.get("actual_label") in term["labels"]
        and issue.get("severity") == "ERROR"
    )


def obo_name(value: str) -> str:
    return value.replace("\\", "\\\\").replace("!", "\\!").replace("\n", "\\n").replace("\r", "\\r")


def run_linkml(
    rows: list[dict], terms: dict, output: Path, prefixes: set[str]
) -> tuple[dict, dict]:
    """Use installed LTV schema API on a losslessly checked raw-label projection."""
    import yaml
    from linkml_term_validator.models import ValidationConfig
    from linkml_term_validator.validator import EnumValidator
    from oaklib import get_adapter

    projection = output / "raw-label-projection.obo"
    chunks = ["format-version: 1.2\nontology: mim-raw-label-projection\n"]
    projected = {}
    for cid, term in sorted(terms.items()):
        labels = sorted(set(term["labels"]))
        if len(labels) != 1:
            continue
        label = labels[0]
        projected[cid] = label
        chunks.append(f"\n[Term]\nid: {cid}\nname: {obo_name(label)}\n")
    projection.write_text("".join(chunks), encoding="utf-8")
    adapter = get_adapter("simpleobo:" + str(projection))
    for cid, label in projected.items():
        if adapter.label(cid) != label:
            raise ValueError(f"Raw label projection failed exact OAK roundtrip: {cid}")
    config_path = output / "oak-config.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {"ontology_adapters": {p: "simpleobo:" + str(projection) for p in sorted(prefixes)}}
        ),
        encoding="utf-8",
    )
    values = {}
    for row in rows:
        cid = row["object_id"]
        if cid.split(":", 1)[0] not in prefixes:
            continue
        key = f"QC_ROW_{row['row_number']:08d}_NOT_A_LABEL"
        if cid in projected and EnumValidator.normalize_string(
            key
        ) == EnumValidator.normalize_string(projected[cid]):
            raise ValueError("Row key could accidentally authorize a label")
        values[key] = {"meaning": cid, "title": row["object_label"]}
    schema = {
        "id": "https://example.org/mim/raw-label-check",
        "name": "mim_raw_label_check",
        "prefixes": {"linkml": "https://w3id.org/linkml/"},
        "enums": {"CandidateRows": {"permissible_values": values}},
    }
    schema_path = output / "candidate-label-schema.yaml"
    schema_path.write_text(
        yaml.safe_dump(schema, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    validator = EnumValidator(
        ValidationConfig(strict_mode=True, cache_labels=False, oak_config_path=config_path)
    )
    result = validator.validate_schema(schema_path)
    result_dict = result.model_dump(mode="json")
    by_row = {}
    for issue in result_dict["issues"]:
        by_row.setdefault(int(issue["value_name"].split("_")[2]), []).append(issue)
    if result_dict["total_meanings_checked"] != len(values):
        raise ValueError("LinkML did not account for all selected row meanings")
    result_dict["projection_term_count"] = len(projected)
    result_dict["projection_roundtrip_exact"] = True
    result_dict["scope_note"] = (
        "Canonical labels only. Installed LinkML normalization removes punctuation; strict verdicts are separate."
    )
    return result_dict, by_row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate", type=Path, required=True)
    ap.add_argument("--candidate-sha256", required=True)
    ap.add_argument("--raw-root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--row", type=int, help="One-based data-row number for real canary")
    ap.add_argument("--include-ncit", action="store_true")
    ap.add_argument(
        "--expected-inputs",
        type=Path,
        help="Prior inputs.json; require identical candidate and ontology identities",
    )
    args = ap.parse_args()
    candidate_before = identity(args.candidate)
    if candidate_before["sha256"] != args.candidate_sha256:
        raise ValueError("Candidate hash differs from the explicitly selected candidate")
    with args.candidate.open(encoding="utf-8", newline="") as handle:
        lines = [line for line in handle if not line.startswith("#")]
    reader = csv.DictReader(lines, delimiter="\t")
    required = {"subject_id", "subject_label", "predicate_id", "object_id", "object_label"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Candidate lacks required SSSOM columns")
    all_rows = []
    for number, row in enumerate(reader, 1):
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"Malformed TSV row {number}")
        all_rows.append({**row, "row_number": number})
    rows = all_rows if args.row is None else [r for r in all_rows if r["row_number"] == args.row]
    if not rows:
        raise ValueError("Selected candidate has no rows")
    sources = dict(SOURCE_FILES)
    if args.include_ncit:
        sources["NCIT"] = ("ncit.db", "sqlite")
    # All seven mandatory sources are pinned, even in the one-row canary.
    paths = {prefix: [args.raw_root / filename] for prefix, (filename, _) in sources.items()}
    paths["MICRO"] += sorted((args.raw_root / "micro_imports").glob("*.owl"))
    inputs = {
        "candidate": candidate_before,
        "ontologies": {
            prefix: [identity(path) for path in members] for prefix, members in paths.items()
        },
    }
    if args.expected_inputs:
        previous = json.loads(args.expected_inputs.read_text())
        if previous != inputs:
            raise ValueError("Input identities differ from the canary evidence")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "inputs.json", inputs)
    (output / "candidate.sssom.tsv").write_bytes(args.candidate.read_bytes())
    if digest(output / "candidate.sssom.tsv") != args.candidate_sha256:
        raise ValueError("Copied candidate no longer matches selected hash")
    terms = {}
    metadata = {}
    for prefix, (_, kind) in sources.items():
        wanted = {row["object_id"] for row in rows if row["object_id"].split(":", 1)[0] == prefix}
        loaded = []
        for path in paths[prefix]:
            if kind == "sqlite":
                info = load_sqlite(path, wanted, terms)
            elif kind == "obographs":
                info = load_obographs(path, wanted, terms)
            else:
                info = load_rdfxml(path, wanted, terms)
            loaded.append({"path": str(path), **info})
        metadata[prefix] = {
            "files": loaded,
            "requested_ids": len(wanted),
            "acquisition_provenance": "unavailable; existing local raw bytes, not a new download",
        }
        if prefix == "MICRO":
            metadata[prefix]["import_closure"] = verify_import_closure(loaded)
    for term in terms.values():
        term["labels"] = sorted(set(term["labels"]))
        term["synonyms"] = {k: sorted(set(v)) for k, v in sorted(term["synonyms"].items())}
    write_json(output / "raw-index.json", terms)
    write_json(output / "raw-metadata.json", metadata)
    ltv, by_row = run_linkml(rows, terms, output, set(sources))
    write_json(output / "linkml-result.json", ltv)
    findings = []
    for row in rows:
        cid = row["object_id"]
        prefix = cid.split(":", 1)[0]
        term = terms.get(cid)
        if prefix not in sources:
            verdict, matched = "OUTSIDE_SELECTED_ONTOLOGY_SCOPE", ""
            linkml_status = "NOT_CHECKED_OUTSIDE_SCOPE"
        else:
            verdict, matched = classify(row["object_label"], term)
            linkml_status = (
                "FINDINGS" if by_row.get(row["row_number"]) else "NORMALIZED_CANONICAL_MATCH"
            )
            if verdict in ACCEPTED and not linkml_consistent(
                verdict, row["object_label"], cid, term, by_row.get(row["row_number"], [])
            ):
                matched = "raw strict verdict=" + verdict
                verdict = "LINKML_VALIDATION_FAILURE"
        findings.append(
            {
                "row_number": row["row_number"],
                "subject_id": row["subject_id"],
                "predicate_id": row["predicate_id"],
                "object_id": cid,
                "object_label": row["object_label"],
                "namespace": prefix,
                "b4_scope": prefix in B4_PREFIXES,
                "strict_verdict": verdict,
                "matched_value_or_scope": matched,
                "raw_canonical_labels": term["labels"] if term else [],
                "linkml_result": linkml_status,
                "linkml_issues": by_row.get(row["row_number"], []),
            }
        )
    write_json(output / "row-findings.json", findings)
    with (output / "row-findings.tsv").open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(findings[0]), delimiter="\t")
        writer.writeheader()
        for row in findings:
            writer.writerow(
                {
                    k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                    for k, v in row.items()
                }
            )
    inputs_after = {
        "candidate": identity(args.candidate),
        "ontologies": {
            prefix: [identity(path) for path in members] for prefix, members in paths.items()
        },
    }
    if inputs_after != inputs:
        raise ValueError("Raw inputs changed during validation; results are not certified")
    if paths["MICRO"][1:] != sorted((args.raw_root / "micro_imports").glob("*.owl")):
        raise ValueError("MICRO local import membership changed during validation")
    write_json(output / "inputs-after.json", inputs_after)
    counts = dict(sorted(Counter(r["strict_verdict"] for r in findings).items()))
    failures = [
        r for r in findings if r["namespace"] in sources and r["strict_verdict"] not in ACCEPTED
    ]
    summary = {
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "status": (
            "COMPLETE_SUPPLEMENTAL_AUDIT_WITH_FINDINGS"
            if failures
            else "COMPLETE_SUPPLEMENTAL_AUDIT"
        ),
        "release_approval_added": False,
        "b4_native_gate_replaced": False,
        "candidate_sha256": args.candidate_sha256,
        "candidate_total_rows": len(all_rows),
        "audited_rows": len(rows),
        "canary_row": args.row,
        "namespace_rows": dict(sorted(Counter(r["namespace"] for r in findings).items())),
        "strict_verdict_counts": counts,
        "selected_scope_failures": len(failures),
        "b4_rows": sum(r["b4_scope"] for r in findings),
        "b4_failures": sum(r["b4_scope"] for r in failures),
        "linkml_issues": len(ltv["issues"]),
        "input_hashes_unchanged": True,
        "script_sha256": digest(Path(__file__)),
        "python": sys.version,
        "packages": {
            p: importlib.metadata.version(p)
            for p in ("linkml-term-validator", "oaklib", "linkml-runtime")
        },
        "limitations": [
            "Term ID/label correspondence does not establish ingredient identity or predicate correctness.",
            "Nonselected namespaces are explicitly unvalidated, never passed.",
            "Exact synonym scope is retained; related/broad/narrow synonyms do not pass.",
            "MICRO import files are locally inspected without network dereferencing; no global ontology completeness claim.",
            "LinkML 0.3.0 does not check obsolete terms; strict raw comparison does.",
        ],
    }
    write_json(output / "summary.json", summary)
    write_json(
        output / "artifacts.json",
        {
            p.name: {"bytes": p.stat().st_size, "sha256": digest(p)}
            for p in sorted(output.iterdir())
            if p.is_file()
        },
    )
    print(json.dumps(summary, sort_keys=True), flush=True)
    return 2 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
