"""Check the 19 historical targets missing from both KGM subsets (MIM #1751, 2026-12-09).

Read the two public selection reports, archived intake and M5 finalized raw
MeSH, MicrO and NCIt snapshots. Write a new JSON evidence file for the selected
owner or for all 19. The output contains source observations only.
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import sqlite3
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

REPORT = (
    Path(__file__).resolve().parents[2]
    / "reports/successor_sssom_20261208/primary-grounding-intake"
)
SELECTORS = {
    "external-target-checks.json": "d76abe56047ea2ef167c3136e7134b3bb37872b63dbfda9f5eb812c8716f060a",
    "m5-finalized-target-checks.json": "408ba055f4c935d3018d0b561eb862759cc97c77006b9da1aee249a4a0e25650",
}
INTAKE = "046db5c7161707033fe62c9ad52ee47c6df0a757f3374c5a526dca6e882a1b78"
FINALIZATION = "61afcb972fe7c822ac41ba416ab7e7722e8bf46c1cfe04e67c03f33e30d702d2"
RAW = {
    "mesh": ("category_authority_mesh2026.nt", "mesh2026.nt.gz"),
    "MICRO": ("category_authority_micro_owl", "micro.owl"),
    "NCIT": ("category_authority_ncit", "ncit.db"),
}
MESH = "http://id.nlm.nih.gov/mesh/2026/"
VOCAB = "http://id.nlm.nih.gov/mesh/vocab#"
RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDFS = "http://www.w3.org/2000/01/rdf-schema#"
OWL = "http://www.w3.org/2002/07/owl#"
OBO = "http://purl.obolibrary.org/obo/"
OIO = "http://www.geneontology.org/formats/oboInOwl#"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify(path, expected):
    with path.open("rb") as stream:
        require(
            hashlib.file_digest(stream, "sha256").hexdigest() == expected,
            f"digest mismatch: {path.name}",
        )


def missing_targets():
    populations = []
    for name, pin in SELECTORS.items():
        verify(REPORT / name, pin)
        report = json.loads((REPORT / name).read_bytes())
        require(report["intake_sha256"] == INTAKE, "selection used another intake")
        rows = [r for r in report["rows"] if r["check"] == "absent_from_frozen_transform"]
        require(len(rows) == len({r["mim_id"] for r in rows}) == 19, "unexpected selection")
        populations.append({r["mim_id"]: r for r in rows})
    require(
        populations[0] == populations[1], "subset checks disagree on the owner/target or decision"
    )
    return populations[0]


def nt_literal(token):
    # These NLM labels and identifiers are N-Triples string literals. Preserve
    # case, punctuation and lexical spelling. Reject unexpected syntax.
    text, end = json.JSONDecoder().raw_decode(token)
    suffix = token[end:]
    require(
        isinstance(text, str) and (suffix in {"", "@en"} or suffix.startswith("^^<")),
        f"unexpected N-Triples literal: {token}",
    )
    return text


def mesh_triples(path, identifiers, incoming=False):
    subjects = {f"<{MESH}{uid}>".encode() for uid in identifiers}
    objects = tuple(token + b" .\n" for token in subjects)
    direct, parents = defaultdict(lambda: defaultdict(list)), defaultdict(list)
    with gzip.open(path, "rb") as source:
        for raw in source:
            subject, _, remainder = raw.partition(b" ")
            if subject not in subjects and not (incoming and remainder.endswith(objects)):
                continue
            predicate, obj = remainder.decode().rstrip().removesuffix(" .").split(" ", 1)
            predicate = predicate[1:-1]
            uri = subject.decode()[1:-1]
            if subject in subjects:
                direct[uri.removeprefix(MESH)][predicate].append(obj)
            if (
                incoming
                and obj.startswith("<")
                and predicate in {VOCAB + "preferredConcept", VOCAB + "concept"}
            ):
                key = obj[1:-1].removeprefix(MESH)
                if key in identifiers:
                    parents[key].append((predicate.removeprefix(VOCAB), uri.removeprefix(MESH)))
    return direct, parents


def mesh_values(node, predicate):
    return sorted(nt_literal(value) for value in node.get(predicate, []))


def mesh_iris(node, predicate, namespace):
    values = node.get(predicate, [])
    require(
        all(v.startswith("<" + namespace) and v.endswith(">") for v in values),
        "unexpected MeSH IRI",
    )
    return sorted(v[1:-1].removeprefix(namespace) for v in values)


def mesh_records(path, accessions):
    direct, parents = mesh_triples(path, accessions, incoming=True)
    related = {ui for pairs in parents.values() for _, ui in pairs}
    related.update(
        ui
        for n in direct.values()
        for p in ("preferredTerm", "preferredConcept")
        for ui in mesh_iris(n, VOCAB + p, MESH)
    )
    linked, _ = mesh_triples(path, related)

    def describe(uid):
        require(uid in linked, f"linked MeSH UI missing: {uid}")
        n = linked[uid]
        types = mesh_iris(n, RDF + "type", VOCAB)
        labels = mesh_values(n, RDFS + "label") or mesh_values(n, VOCAB + "prefLabel")
        require(types and labels, f"incomplete linked MeSH UI: {uid}")
        return {"ui": uid, "type": types, "labels": labels}

    records = {}
    for uid in sorted(accessions):
        n = direct.get(uid, {})
        if not n:
            continue
        require(
            mesh_values(n, VOCAB + "identifier") == [uid],
            f"asserted MeSH identifier differs: {uid}",
        )
        types = mesh_iris(n, RDF + "type", VOCAB)
        labels = mesh_values(n, RDFS + "label")
        require(types and labels, f"missing MeSH subject type/label: {uid}")
        records[uid] = {
            "subject": MESH + uid,
            "types": types,
            "preferred_labels": labels,
            "exact_synonyms": [],
            "status_assertions": {
                p: mesh_values(n, p) for p in (VOCAB + "active", OWL + "deprecated") if p in n
            },
            "preferred_term": [describe(i) for i in mesh_iris(n, VOCAB + "preferredTerm", MESH)],
            "preferred_concept": [
                describe(i) for i in mesh_iris(n, VOCAB + "preferredConcept", MESH)
            ],
            "containing_mesh_records": [
                {"predicate": p, **describe(i)} for p, i in sorted(parents[uid])
            ],
        }
    return records


def xml_terms(node, namespace, tag):
    return sorted(item.text for item in node.findall(f"{{{namespace}}}{tag}") if item.text)


def micro_records(path, accessions):
    tree = ET.parse(path)
    expected = {uid: OBO + "MICRO_" + uid for uid in accessions}
    # The native file also declares a second IRI stem with the same suffix.
    # A local spelling or matching label does not establish IRI equivalence.
    spellings = {uri: uid for uid, uri in expected.items()}
    spellings.update({OBO + "MicrO.owl/MICRO_" + uid: uid for uid in accessions})
    mentions = Counter()
    alternative_owners = defaultdict(list)
    for item in tree.iter():
        for key in (f"{{{RDF}}}resource", f"{{{RDF}}}about"):
            uri = item.get(key)
            if uri in spellings:
                mentions[uri] += 1
    classes = tree.getroot().findall(f"{{{OWL}}}Class")
    for node in classes:
        for alternate in xml_terms(node, OIO, "hasAlternativeId"):
            alternative_owners[alternate].append(node.get(f"{{{RDF}}}about"))
    records = {}
    for node in classes:
        subject = node.get(f"{{{RDF}}}about", "")
        if subject not in spellings:
            continue
        uid = spellings[subject]
        require(uid not in records, "multiple MicrO class declarations for the proposed accession")

        labels = xml_terms(node, RDFS, "label")
        require(labels, f"MicrO class has no direct label: {subject}")
        deprecated = xml_terms(node, OWL, "deprecated")
        records[uid] = {
            "subject": subject,
            "standard_obo_iri": expected[uid],
            "standard_obo_iri_subject_or_object_mentions": mentions[expected[uid]],
            "alternative_id_class_owners": sorted(alternative_owners["MICRO:" + uid]),
            "types": ["owl:Class"],
            "preferred_labels": labels,
            "exact_synonyms": sorted(
                set(
                    xml_terms(node, OIO, "hasExactSynonym")
                    + xml_terms(node, OBO, "has_exact_synonym")
                )
            ),
            "status_assertions": {"owl:deprecated": deprecated} if deprecated else {},
        }
    return records


def ncit_records(path, accessions):
    records = {}
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for uid in sorted(accessions):
            subject = "NCIT:" + uid
            rows = db.execute(
                "SELECT predicate,object,value FROM statements WHERE subject=?", (subject,)
            )
            assertions = defaultdict(list)
            for predicate, obj, value in rows:
                assertions[predicate].append(obj if obj is not None else value)
            if not assertions:
                continue
            require(
                "owl:Class" in assertions["rdf:type"] and assertions["rdfs:label"],
                f"invalid NCIt class: {uid}",
            )
            records[uid] = {
                "subject": subject,
                "types": sorted(set(assertions["rdf:type"])),
                "preferred_labels": sorted(set(assertions["rdfs:label"] + assertions["NCIT:P108"])),
                "exact_synonyms": sorted(set(assertions["oio:hasExactSynonym"])),
                "status_assertions": {
                    p: sorted(set(assertions[p]))
                    for p in ("owl:deprecated", "NCIT:P310")
                    if assertions[p]
                },
            }
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kg-root", type=Path, required=True)
    parser.add_argument("--intake", type=Path, required=True)
    parser.add_argument("--only-owner")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    selected = missing_targets()
    if args.only_owner:
        selected = {args.only_owner: selected[args.only_owner]}
    verify(args.intake, INTAKE)
    assertions = list(csv.DictReader(io.StringIO(args.intake.read_text()), delimiter="\t"))
    assertions = [r for r in assertions if r["subject_id"] in selected]
    require(
        len(assertions) == len(selected) == len({r["subject_id"] for r in assertions}),
        "intake coverage mismatch",
    )
    receipt_path = args.kg_root / "data/transformed/ontologies_stubs/source_finalization.json"
    verify(receipt_path, FINALIZATION)
    receipt = json.loads(receipt_path.read_bytes())
    require(receipt["source"] == "ontologies_stubs", "incorrect finalization source")
    targets = defaultdict(set)
    for r in assertions:
        require(
            r["object_id"] == selected[r["subject_id"]]["historical_target"]
            and r["predicate_id"] == "skos:exactMatch",
            "historic intake target differs",
        )
        prefix, uid = r["object_id"].split(":", 1)
        targets[prefix].add(uid)
    inputs, records = {}, {}
    readers = {"mesh": mesh_records, "MICRO": micro_records, "NCIT": ncit_records}
    for prefix, accessions in sorted(targets.items()):
        role, filename = RAW[prefix]
        pin = receipt["consumed_inputs"][role]
        require(Path(pin["path"]).name == filename, "unexpected native raw-input name")
        path = args.kg_root / "data/raw" / filename
        verify(path, pin["sha256"])
        inputs[filename] = pin["sha256"]
        for uid, record in readers[prefix](path, accessions).items():
            records[prefix + ":" + uid] = record
    rows = []
    for r in assertions:
        target, proposed = r["object_id"], r["object_label"]
        native = records.get(target)
        if native is None:
            status = "no_direct_subject_observed"
        elif proposed in native["preferred_labels"]:
            status = "preferred_label_matches"
        elif proposed in native["exact_synonyms"]:
            status = "declared_exact_synonym_matches"
        else:
            status = "direct_labels_differ"
        rows.append(
            {
                "mim_id": r["subject_id"],
                "historical_subject_label": r["subject_label"],
                "target": target,
                "historical_object_label": proposed,
                "historical_install_decision": selected[r["subject_id"]][
                    "historical_install_decision"
                ],
                "label_check": status,
                "identifier_check": (
                    "no_direct_subject_observed"
                    if native is None
                    else "alternate_micro_iri_only"
                    if native.get("standard_obo_iri", native["subject"]) != native["subject"]
                    else "direct_source_subject"
                ),
                "raw_resource": native,
            }
        )
    evidence = {
        "historic_intake_sha256": INTAKE,
        "selection_input_sha256": SELECTORS,
        "m5_ontology_stub_finalization_sha256": FINALIZATION,
        "raw_input_sha256": inputs,
        "counts": dict(sorted(Counter(r["label_check"] for r in rows).items())),
        "identifier_counts": dict(sorted(Counter(r["identifier_check"] for r in rows).items())),
        "rows": rows,
    }
    with args.output.open("x", encoding="utf-8") as out:
        out.write(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n")
    print(evidence["counts"])


if __name__ == "__main__":
    main()
