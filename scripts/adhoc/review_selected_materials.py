"""Check individual standalone BacDive source names against exact current and preceding native owner identities, December 2026."""

import argparse
import json
import re
import sqlite3
import subprocess
import unicodedata
import zipfile
from pathlib import Path
from urllib.parse import quote

import yaml
from triage_substrate_owners import (
    CHEBI,
    NATIVE,
    digestfile,
    key,
    names_and_ids,
    native,
    require,
    rows,
    sha,
)

DONOR = "0e846179c5cb9d8e02388300ab6f68e13e2cffbc"
SELECTION = "57dde9d6a7527f6561b957eacd7464bf9ca22f46d030b1230b673b1ea4ad08fe"


def structural_family(label, polymers):
    value = re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFC", label).casefold())
    if ("poly" not in value and "oligo" not in value) or "carbonat" not in value:
        return set()
    return {
        p
        for p, variants in polymers.items()
        if any(re.sub(r"[^a-z0-9]", "", s) in value for s in variants)
    }


def adjudicate(a):
    scope = json.loads(a.cases.read_bytes())
    require(
        digestfile(a.cases) == "736e6707873d5de9bb6f7572572b260b8c3a373c5d28cf9d5d7ae41c59e58197",
        "Wrong whole-scope census",
    )
    require(digestfile(a.chebi) == CHEBI, "Changed chemical authority")
    raw = a.selection.read_bytes()
    require(sha(raw) == SELECTION, "Reviewed source selection changed")
    selection = json.loads(raw)
    pairs = selection["pairs"]
    polymers = selection["polymer_variants"]
    selectors = {**pairs, **polymers}
    if a.only:
        selectors = {a.only: selectors[a.only]}
    corpus, index, idindex, neg = native(a.repo)
    cmd = ["git", "-C", str(a.repo)]

    def blob(rev, path):
        return subprocess.check_output([*cmd, "show", rev + ":" + path])

    newest = rows(blob(DONOR, "data/ids/mim_id_registry.tsv"))
    require(len(newest) == 9976, "Changed donor")
    extra = subprocess.check_output(
        [
            *cmd,
            "diff",
            "--name-only",
            NATIVE,
            DONOR,
            "--",
            "data/ingredients/mapped",
            "data/ingredients/unmapped",
        ],
        text=True,
    ).splitlines()
    for path in extra:
        if not re.fullmatch(r"data/ingredients/(mapped|unmapped)/[^/]+\.yaml", path):
            continue
        raw = blob(DONOR, path)
        r = yaml.load(raw, Loader=yaml.CSafeLoader)
        primary, aliases, ids = names_and_ids(r)
        mid = r["mim_id"]
        corpus[mid] = {"primary": primary, "aliases": aliases}
        for v in {primary, *aliases}:
            index[v].add(mid)
        for v in ids:
            idindex[v].add(mid)
    require(
        {r["mim_id"] for r in newest if r["status"] == "active"} == set(corpus),
        "Incomplete native owner corpus",
    )
    grouped = {p: [] for p in polymers}
    for mid, owner in corpus.items():
        for name in {owner["primary"], *owner["aliases"]}:
            for p in structural_family(name, polymers):
                grouped[p].append([mid, name])
    lookup = {p: [] for p in polymers}
    specifics = {}
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for sid, v in db.execute(
            "SELECT subject,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym','oio:hasRelatedSynonym','oio:hasBroadSynonym','oio:hasNarrowSynonym') AND value LIKE '%carbonat%' AND subject LIKE 'CHEBI:%'"
        ):
            for p in structural_family(v, polymers):
                lookup[p].append([sid, v])
        for label, (mid, sid) in pairs.items():
            facts = list(
                db.execute(
                    "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=?",
                    (sid,),
                )
            )
            require(
                not any(
                    pred == "owl:deprecated" and str(val).lower() in {"true", "1"}
                    for pred, val in facts
                ),
                "Obsolete declaration",
            )
            exact = [
                (p, v)
                for p, v in facts
                if p in {"rdfs:label", "oio:hasExactSynonym"} and key(v) == key(label)
            ]
            require(exact, "Authority lacks exact label")
            specifics[label] = {"authority_matching_names": exact, "native_id": mid, "chebi_id": sid}
    require(
        digestfile(a.registry_zip)
        == "91925ea2de16236bea1f48068cc593b3c2dfd907dc1f4618ee532815616573b0",
        "Changed official decision archive",
    )
    with zipfile.ZipFile(a.registry_zip) as pack:
        official = rows(pack.read("mapping-decisions.tsv"))
    sssom = blob(DONOR, "mappings/ingredient_mappings.sssom.tsv")
    table = rows(b"\n".join(line for line in sssom.splitlines() if not line.startswith(b"#")))
    packets = []
    for label in selectors:
        sid = "bacdive.material-label:" + quote(label, safe="")
        case = next(
            r for r in scope["results"] if r["producer"] == "bacdive" and r["source_id"] == sid
        )
        require(
            case["source_labels"] == [label]
            and not case["supplied_target_ids"]
            and len(case["source_role_proof"]) == 1
            and not case["native_rejected_targets"]
            and not case["prior_withheld_registry_owners"]
            and not case["source_priority"],
            "Reviewed source hold or mismatch",
        )
        orig = case["source_role_proof"][0]
        record = orig["catalog_material"]
        require(
            record["name"] == label
            and not record["chebi_id"]
            and not record["pubchem_cid"]
            and len(orig["native_substance_vocabulary_lines"]) >= 1
            and record["utilization_test_types"],
            "Unverified source catalogue scope",
        )
        item = {"source_id": sid, "source_label": label, "source_role_proof": orig}
        require(
            case["retained_scope"] != "retain_prior_hold_or_review", "Prior reconciliation required"
        )
        if label in pairs:
            mid, cid = pairs[label]
            data = case["possible_native_owners"][mid]
            sure = [
                r for r in table if r["predicate_id"] == "skos:exactMatch" and r["object_id"] == cid
            ]
            before = blob(NATIVE, data["path"])
            now = blob(DONOR, data["path"])
            require(
                now == before
                and sha(now) == data["sha"]
                and data["primary"] == key(label)
                and index[key(label)] == idindex[cid] == {mid}
                and case["exact_chebi_names"] == [cid]
                and case["native_owners_of_lexical_chebi"] == [mid]
                and data["mapping_quality"] == "EXACT_MATCH"
                and data["ontology_id"] == cid
                and data["state"] == "MAPPED",
                "Native owner or granularity differs",
            )
            require(
                len(sure) == 1
                and sure[0]["subject_id"] == mid
                and not any(
                    r["disposition"] == "WITHHOLD" and r["object_id"] in {cid, sid}
                    for r in official
                ),
                "Curation evidence differs",
            )
            item.update(
                disposition="PROPOSE_SOURCE_NAME_TO_EXISTING_OWNER",
                mim_id=mid,
                owner_path=data["path"],
                owner_sha256=data["sha"],
                basis="Exact original material name, sole registered owner/ChEBI term at the same granularity, and original canonical exact assertion. No provider-supplied target or source edge.",
                **specifics[label],
            )
        else:
            require(
                not any(
                    key(r["ingredient_name"]) == key(label)
                    or label in structural_family(r["ingredient_name"], polymers)
                    for r in neg
                ),
                "Unresolved native rejection",
            )
            native_hits = grouped[label]
            authority_hits = lookup[label]
            propose = not (
                index.get(key(label)) or case["exact_chebi_names"] or native_hits or authority_hits
            )
            item.update(
                disposition="PROPOSE_SOURCE_DEFINED_UNMAPPED_CLASS"
                if propose
                else "HOLD_POSSIBLE_ALTERNATIVE_POLYMER_NAME",
                candidate_native_identifier=None,
                external_target=None,
                defining_scope="Source-named polycarbonate with a specified alkylene segment and unspecified chain length/end groups.",
                excluded_claims=[
                    "individual molecular structure",
                    "molecular mass",
                    "fixed degree of polymerization",
                    "external mapping",
                ],
                current_native_name_or_alias_matches=native_hits,
                chebi_current_or_synonym_family_matches=authority_hits,
            )
        packets.append(item)
    return {
        "source_census_sha256": digestfile(a.cases),
        "native_original": NATIVE,
        "native_original_count": 9437,
        "native_repeat": DONOR,
        "native_repeat_count": 9976,
        "bacdive_catalog_sha256": scope["bacdive_original_catalog_sha256"],
        "source_material_vocabulary_sha256": scope["source_table_pins"][
            "source-inputs/bacdive.tsv"
        ],
        "chebi_sha256": CHEBI,
        "current_native_sssom_sha256": sha(sssom),
        "scientific_decisions_changed": 0,
        "cases": packets,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("selection", "cases", "repo", "registry-zip", "chebi", "out"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--only")
    a = p.parse_args()
    out = adjudicate(a)
    with a.out.open("x") as f:
        json.dump(out, f, sort_keys=True, indent=2)
        f.write("\n")
