"""Review the 452 typed-substrate material keys against native whole-owner identities, 2026-12-08.
Inputs are scalar source/coverage tables, original provider metabolite vocabulary, ChEBI and the frozen MIM
identity corpus. The result consists of source-only IDs, administrative dispositions and review leads.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import sqlite3
import subprocess
import tempfile
import unicodedata
import zipfile
from collections import Counter, defaultdict
from contextlib import closing, contextmanager
from pathlib import Path

import yaml

NATIVE = "9d1a9887f194741fc9301f118db70e8f5914fccb"
REGISTRY = "ab5553b8796f39601d03d62f349f86e070f514fbd357981aa1a41728a4ffb06c"
PROVIDER = "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205"
CHEBI = "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7"
REGISTRY_ZIP = "91925ea2de16236bea1f48068cc593b3c2dfd907dc1f4618ee532815616573b0"
DECISIONS_SHA = "2f2b1252c8b82871dcbdd3359b591d941d2633fed1bd89655d9e005d3f1ce556"
PINS = {
    "intake/owner-intake.tsv": "752d4660bbc51ace1c6997c87b9e26701a0b3c27cd517022c4a0fa97d94f3aeb",
    "coverage/material-coverage.tsv": "2003f01cf322a82dbed1c4f14a7556056812925c02681cdae19984737bc38f78",
    "source-inputs/bacdive.tsv": "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def frozen_bytes(path, expected):
    """Authenticate the same bytes that downstream readers will parse."""
    raw = path.read_bytes()
    require(sha(raw) == expected, "Changed input: " + path.name)
    return raw


def reviewed_decisions(path):
    raw = frozen_bytes(path, REGISTRY_ZIP)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        data = archive.read("mapping-decisions.tsv")
    require(sha(data) == DECISIONS_SHA, "Changed official decision table")
    return data


@contextmanager
def verified_chemistry(path, expected):
    """Open SQLite against a private verified copy throughout the material lookup."""
    with tempfile.TemporaryDirectory() as directory:
        snapshot = Path(directory) / "chebi.db"
        shutil.copyfile(path, snapshot)
        with snapshot.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        require(digest == expected, "Changed chemical authority")
        with closing(
            sqlite3.connect(snapshot.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
        ) as db:
            yield db


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t"))


def key(x):
    return " ".join(unicodedata.normalize("NFC", x).casefold().split())


def names_and_ids(record):
    primary = key(record["preferred_term"])
    aliases = {}
    for syn in record.get("synonyms") or []:
        if isinstance(syn, dict) and syn.get("synonym_text"):
            aliases[key(syn["synonym_text"])] = syn.get("synonym_type") or "untyped"
    ids = {
        str(s)
        for s in [
            record["identifier"],
            (record.get("ontology_mapping") or {}).get("ontology_id"),
            *(record.get("legacy_identifiers") or []),
            *[m.get("ontology_id") for m in record.get("additional_ontology_mappings") or []],
        ]
        if s
    }
    return primary, aliases, ids


def native(repo):
    git = ["git", "-C", str(repo)]

    def at(p):
        return subprocess.check_output([*git, "show", NATIVE + ":" + p])

    raw = at("data/ids/mim_id_registry.tsv")
    require(sha(raw) == REGISTRY, "wrong native registry revision")
    paths = (
        subprocess.check_output(
            [
                *git,
                "ls-tree",
                "-rz",
                "--name-only",
                NATIVE,
                "--",
                "data/ingredients/mapped",
                "data/ingredients/unmapped",
            ]
        )
        .decode()
        .rstrip("\0")
        .split("\0")
    )
    paths = [p for p in paths if re.fullmatch(r"data/ingredients/(mapped|unmapped)/[^/]+\.yaml", p)]
    members = {}
    index = defaultdict(set)
    ids = defaultdict(set)
    for start in range(0, len(paths), 128):
        ps = paths[start : start + 128]
        body = subprocess.check_output(
            [*git, "cat-file", "--batch"],
            input="".join(NATIVE + ":" + p + "\n" for p in ps).encode(),
        )
        stream = io.BytesIO(body)
        for path in ps:
            _, kind, size = stream.readline().split()
            body = stream.read(int(size))
            require(kind == b"blob" and stream.read(1) == b"\n", "native blob error")
            rec = yaml.load(body, Loader=yaml.CSafeLoader)
            mid = rec["mim_id"]
            primary, aliases, identifiers = names_and_ids(rec)
            require(mid not in members, "duplicate native owner")
            members[mid] = {
                "name": rec["preferred_term"],
                "primary": primary,
                "aliases": aliases,
                "identity": rec["identifier"],
                "mapping_quality": (rec.get("ontology_mapping") or {}).get("mapping_quality"),
                "ontology_id": (rec.get("ontology_mapping") or {}).get("ontology_id"),
                "state": rec["mapping_status"],
                "sha": sha(body),
                "path": path,
            }
            for value in {primary, *aliases}:
                index[value].add(mid)
            for value in identifiers:
                ids[value].add(mid)
    require(
        set(members) == {v["mim_id"] for v in rows(raw) if v["status"] == "active"}
        and len(members) == 9437,
        "native owner inventory differs",
    )
    rejections = rows(at("mappings/unified_mapping_rejections.tsv"))
    return members, index, ids, rejections


def run(a):
    inputs = {name: frozen_bytes(a.run / name, digest) for name, digest in PINS.items()}
    catalog = frozen_bytes(a.catalog, PROVIDER)
    d = reviewed_decisions(a.registry_zip)
    released = defaultdict(list)
    for r in rows(d):
        released[r["object_id"]].append(r)
    intake = [
        r
        for r in rows(inputs["intake/owner-intake.tsv"])
        if r["source_scope"] == "source_typed_substrate"
        and r["intake_action"] == "assess_material_for_new_owner"
    ]
    require(len(intake) == 452, "different scope")
    coverage = {
        (r["producer"], r["source_id"]): r for r in rows(inputs["coverage/material-coverage.tsv"])
    }
    selection = [r for r in intake if not a.only or r["source_id"] == a.only]
    require(selection, "no selected source")
    original = defaultdict(list)
    for pos, rec in enumerate(json.loads(catalog)["metabolites"]):
        original[rec["name"]].append(
            (
                pos,
                {k: rec[k] for k in ("name", "chebi_id", "pubchem_cid", "utilization_test_types")},
            )
        )
    source = defaultdict(list)
    for i, r in enumerate(rows(inputs["source-inputs/bacdive.tsv"]), 2):
        source[r["source_id"]].append((i, r))
    owners, name_index, id_index, negative = native(a.repo)
    needed = {key(v) for r in selection for v in json.loads(r["source_labels"])}
    terms = defaultdict(set)
    with verified_chemistry(a.chebi, CHEBI) as db:
        for term, val in db.execute(
            "SELECT subject,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym') AND value IS NOT NULL"
        ):
            if key(val) in needed and re.fullmatch(r"CHEBI:[1-9][0-9]*", term):
                terms[key(val)].add(term)
    results = []
    for r in selection:
        p, sid = r["producer"], r["source_id"]
        labels = json.loads(r["source_labels"])
        targets = set(json.loads(r["source_target_ids"]))
        cov = coverage[p, sid]
        require(
            cov["source_decision"] == "open"
            and json.loads(cov["candidate_mim_ids"]) == []
            and json.loads(cov["withheld_mim_ids"]) == [],
            "preexisting coverage",
        )
        names = {key(v) for v in labels}
        lexical = set().union(*(terms[v] for v in names))
        byname = set().union(*(name_index[v] for v in names))
        byid = set().union(*(id_index[v] for v in targets))
        linked = set().union(*(id_index[v] for v in lexical))
        blocked = {
            v["rejected_id"]
            for v in negative
            if key(v["ingredient_name"]) in names or v["rejected_id"] in targets | lexical
        }
        priorhold = {
            v["subject_id"]
            for t in targets | lexical | {sid}
            for v in released[t]
            if v["disposition"] == "WITHHOLD"
        }
        capture = []
        if p == "bacdive" and labels:
            for label in labels:
                fromcatalog = original[label]
                physical = [
                    (n, v)
                    for n, v in source[sid]
                    if v["label"] == label and v["role"].startswith("native_tested_")
                ]
                capture.extend(
                    {
                        "catalog_position_zero_based": pos,
                        "catalog_material": data,
                        "catalog_material_projection_sha256": sha(
                            json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
                        ),
                        "native_substance_vocabulary_lines": [n for n, _ in physical],
                    }
                    for pos, data in fromcatalog
                    if physical
                )
        status = "review_identity_or_alias" if byname | byid | linked else "review_source_material"
        if targets:
            status = (
                "current_owner_by_identifier_needs_source_check"
                if byid
                else "targeted_material_prior_review"
            )
        elif len(capture) != 1:
            status = "original_material_role_not_unique_or_absent"
        if (
            blocked
            or priorhold
            or cov["prior_reconciliation_required"] == "true"
            or cov["prior_priority"]
        ):
            status = "retain_prior_hold_or_review"
        results.append(
            {
                "producer": p,
                "source_id": sid,
                "supplied_target_ids": sorted(targets),
                "source_labels": labels,
                "source_role_proof": capture,
                "exact_current_native_names": sorted(byname),
                "current_native_target_ids": sorted(byid),
                "exact_chebi_names": sorted(lexical),
                "native_owners_of_lexical_chebi": sorted(linked),
                "native_rejected_targets": sorted(blocked),
                "prior_withheld_registry_owners": sorted(priorhold),
                "source_priority": cov["prior_priority"],
                "retained_scope": status,
                "possible_native_owners": {
                    mid: owners[mid] for mid in sorted(byname | byid | linked)
                },
            }
        )
    return {
        "native": NATIVE,
        "registry_sha256": REGISTRY,
        "native_owner_count": len(owners),
        "source_table_pins": PINS,
        "chebi_db_sha256": CHEBI,
        "bacdive_original_catalog_sha256": PROVIDER,
        "registry_decisions_sha256": sha(d),
        "by_producer": dict(Counter(r["producer"] for r in results)),
        "case_count": len(results),
        "results": results,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("run", "repo", "catalog", "registry-zip", "chebi", "out"):
        p.add_argument("--" + field, required=True, type=Path)
    p.add_argument("--only")
    a = p.parse_args()
    result = run(a)
    with a.out.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
