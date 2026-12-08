"""MIM Rhea substrate scope, 2026-12-07. Read native Git owner and chemical identifier histories.

Read only administrative chemical fields and extract only accession/registry/structure
tokens from historical evidence. Return physical owner hashes and hold evidence.
Do not expose evidence text, source names from history or biological associations.
"""

import csv
import hashlib
import io
import re
import subprocess
from collections import defaultdict

import yaml
from rdkit import Chem

PUBLIC = "865c13d8e6be03144d555babcc4e916ba98eef68"
PENDING = "68bba8a68c79049e7602e4b10a12b1baf700d840"
REGISTERED_73 = "bd66e14e3b78a24bac7cf30344f1671c68cb626c"
STRONG = re.compile(
    rb"(?<![A-Za-z0-9])(?:CHEBI:[0-9]+|[0-9]{2,7}-[0-9]{2}-[0-9]|[A-Z]{14}-[A-Z]{10}-[A-Z])(?![A-Za-z0-9])",
    re.I,
)
TEXT = {
    ".tsv",
    ".csv",
    ".yaml",
    ".yml",
    ".json",
    ".jsonl",
    ".ndjson",
    ".txt",
    ".md",
    ".diff",
    ".patch",
    ".log",
    ".obo",
    ".owl",
    ".rdf",
    ".xml",
    ".sssom",
    ".ttl",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def norm(v):
    raw = " ".join(str(v).strip().split())
    return raw if len(raw) <= 3 else raw.casefold()


def ref(v):
    return str(v).strip().lower().removeprefix("cas:")


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def members(repo, rev, *paths):
    result = {}
    for line in git(repo, "ls-tree", "-rz", rev, "--", *paths).split(b"\0"):
        if line:
            descr, name = line.split(b"\t", 1)
            _, kind, oid = descr.split()
            if kind == b"blob":
                result[name.decode()] = oid.decode()
    return result


def contents(repo, oids):
    with subprocess.Popen(
        ["git", "-C", str(repo), "cat-file", "--batch"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as process:
        for oid in oids:
            process.stdin.write((oid + "\n").encode())
            process.stdin.flush()
            returned, kind, size = process.stdout.readline().split()
            if returned.decode() != oid or kind != b"blob":
                raise ValueError("Git member changed")
            raw = process.stdout.read(int(size))
            if len(raw) != int(size) or process.stdout.read(1) != b"\n":
                raise ValueError("Truncated Git object")
            yield oid, raw
        process.stdin.close()
        if process.wait() != 0:
            raise ValueError("Git failed during native object read")


def native_index(repo, revision, expected_count):
    paths = members(repo, revision, "data/ingredients")
    files = {oid: path for path, oid in paths.items() if path.endswith((".yaml", ".yml"))}
    if sum(name.endswith((".yaml", ".yml")) for name in paths) != len(files):
        raise ValueError("Multiple physical ingredient files share the same owner bytes")
    index = defaultdict(set)
    direct = defaultdict(set)
    owners = {}
    for _oid, raw in contents(repo, files):
        item = yaml.load(raw, Loader=yaml.CSafeLoader)
        owner = item.get("mim_id")
        if not re.fullmatch(r"MIM:\d{7}", owner or "") or owner in owners:
            raise ValueError("Invalid native owner")
        mapping = item.get("ontology_mapping") or {}
        props = item.get("chemical_properties") or {}
        names = {item["preferred_term"]} | {
            s["synonym_text"] for s in item.get("synonyms") or [] if s.get("synonym_text")
        }
        terms = {item["identifier"], mapping.get("ontology_id", "")} | set(
            item.get("legacy_identifiers") or []
        )
        for name in names:
            index[("name", norm(name))].add(owner)
        for term in terms:
            if term:
                index[("ref", ref(term))].add(owner)
        if props.get("cas_rn"):
            index[("ref", ref(props["cas_rn"]))].add(owner)
        if props.get("inchi"):
            inchi = str(props["inchi"]).strip()
            index[("structure", inchi)].add(owner)
            if inchi.startswith("InChI=1"):
                k = Chem.InchiToInchiKey(inchi)
                if k:
                    index[("structure", k)].add(owner)
        if props.get("inchi_key"):
            index[("structure", str(props["inchi_key"]))].add(owner)
        primary = item["identifier"]
        if item.get("mapping_status") == "MAPPED" and re.fullmatch(r"CHEBI:\d+", primary):
            if (
                mapping.get("ontology_id") == primary
                and mapping.get("mapping_quality") == "EXACT_MATCH"
            ):
                direct[primary].add(owner)
        owners[owner] = {
            "record_sha256": sha(raw),
            "mapping_status": item.get("mapping_status"),
            "current_exact_ontology_id": mapping.get("ontology_id")
            if item.get("mapping_status") == "MAPPED"
            and mapping.get("mapping_quality") == "EXACT_MATCH"
            else None,
            "category": item.get("ingredient_type"),
            "inventory_categories": item.get("inventory_categories") or [],
            "native_id": primary,
        }
    registry = git(repo, "show", revision + ":data/ids/mim_id_registry.tsv")
    active = [
        r["mim_id"]
        for r in csv.DictReader(io.StringIO(registry.decode()), delimiter="\t")
        if r["status"] == "active"
    ]
    registered = set(active)
    if (
        len(active) != len(registered)
        or set(owners) != registered
        or len(registered) != expected_count
    ):
        raise ValueError("Native record files and active registry differ")
    return owners, index, direct, sha(registry)


def historical_tokens(repo, revisions, interested, wanted_names):
    """Union by content across lineages. Hits remain advisory unless the typed rejection registry agrees."""
    groups = defaultdict(set)
    for rev in dict.fromkeys(revisions):
        for name, oid in members(
            repo, rev, "data/ingredients", "mappings", "reports", "history"
        ).items():
            if any(name.lower().endswith(s) for s in TEXT):
                groups[oid].add(
                    "native_member" if name.startswith("data/ingredients/") else "archive"
                )
    marks = defaultdict(set)
    historical_names = defaultdict(set)
    current_members = set(members(repo, revisions[-1], "data/ingredients").values())
    for oid, raw in contents(repo, groups):
        if b"\0" in raw[:8192]:
            continue
        if "native_member" in groups[oid] and oid not in current_members:
            old = yaml.load(raw, Loader=yaml.CSafeLoader)
            if isinstance(old, dict) and re.fullmatch(r"MIM:\d{7}", old.get("mim_id", "")):
                for text in [
                    old["preferred_term"],
                    *(
                        s["synonym_text"]
                        for s in old.get("synonyms") or []
                        if s.get("synonym_text")
                    ),
                ]:
                    if norm(text) in wanted_names:
                        historical_names[norm(text)].add(old["mim_id"])
        for handle in set(STRONG.findall(raw)):
            term = ref(handle.decode("ascii"))
            if term in interested:
                marks[term].add(oid)
    rejects = defaultdict(set)
    rejection_pins = {}
    for rev in dict.fromkeys(revisions):
        raw = git(repo, "show", rev + ":mappings/unified_mapping_rejections.tsv")
        rejection_pins[rev] = sha(raw)
        for r in csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"):
            rejects[ref(r["rejected_id"])].add(norm(r["ingredient_name"]))
    return (
        marks,
        rejects,
        historical_names,
        {"text_history_git_blobs": len(groups), "rejection_tables_sha256": rejection_pins},
    )
