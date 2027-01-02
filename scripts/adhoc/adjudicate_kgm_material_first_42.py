"""Review the first 42 original BacDive/KGM chemical identity cases for MIM #1638, 2026-12-07.
Use the immutable source catalog, ChEBI SQLite, public and dependent owner corpora, first draft and historical decisions.
Write scalar private review JSON with no native changes. Run --one 1 before --all.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import subprocess
import unicodedata
from collections import defaultdict
from pathlib import Path

import yaml
from rdkit import Chem, RDLogger

PUBLIC = "865c13d8e6be03144d555babcc4e916ba98eef68"
DEPENDENT = "68bba8a68c79049e7602e4b10a12b1baf700d840"
DRAFT = "ebd3fea0f08f3caec76a8573bd8a63af2d3b8350"
PIN = {
    "second-cohort/roster.tsv": "e9c9dc1933c9981c4e4810b9a3298715044aec686f697ddaf6c05b83ac163e76",
    "structure-shortlist-qualified/administrative-shortlist.tsv": "9f1b46f4b7e2c5401dbe82d3a9a65e566d84dabd07555b8849b38205213cba75",
    "structure-shortlist-qualified/source-assessments.tsv": "b92f5a6595d25fdcbf9997066bc236ad8dc2b190bcd68f23f09450fcef67cf9f",
    "coverage/material-coverage.tsv": "2003f01cf322a82dbed1c4f14a7556056812925c02681cdae19984737bc38f78",
    "intake/owner-intake.tsv": "752d4660bbc51ace1c6997c87b9e26701a0b3c27cd517022c4a0fa97d94f3aeb",
    "defined-substrate-batch/applied.json": "69159b4e73a0bdf3334c70e8df71a940cc0c28c5b51c5d6aab256f5d9694f211",
    "source-inputs/bacdive.tsv": "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969",
    "assay_kits_simple.json": "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205",
    "chebi.db": "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7",
    "mapping-dispositions.tsv": "f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c",
}
ROLES = (
    "carbon source",
    "nitrogen source",
    "energy source",
    "sulfur source",
    "electron donor",
    "electron acceptor",
    "assimilation",
    "degradation",
    "fermentation",
    "oxidation",
    "reduction",
    "hydrolysis",
    "respiration",
)
ACID_BASE = {"RO:0018033", "RO:0018034", "RO:0018036", "RO:0018037"}


def tsv(p):
    with p.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def sha(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def norm(s):
    return " ".join(
        unicodedata.normalize("NFKC", str(s))
        .strip()
        .casefold()
        .replace("α", "alpha")
        .replace("β", "beta")
        .split()
    )


def git(repo, *cmd):
    return subprocess.check_output(["git", "-C", str(repo), *cmd])


def records(blob):
    return yaml.load(blob, Loader=yaml.CSafeLoader)["ingredients"]


def owner_corpora(repo, inventory):
    corpora = {}
    for rev, n in [(PUBLIC, 2956), (DEPENDENT, 3368)]:
        pairs = []
        for group in ("mapped", "unmapped"):
            pairs.extend(records(git(repo, "show", f"{rev}:data/curated/{group}_ingredients.yaml")))
        assert len({p["mim_id"] for p in pairs}) == n
        corpora[rev] = pairs
    receipt = json.loads((inventory / "defined-substrate-batch/applied.json").read_bytes())
    pub = receipt["draft_sha256"]["data/curated/mapped_ingredients.yaml"]
    draft = git(repo, "show", f"{DRAFT}:data/curated/mapped_ingredients.yaml")
    if hashlib.sha256(draft).hexdigest() != pub:
        raise ValueError("First-draft native authority differs")
    add = records(draft)
    add.extend(records(git(repo, "show", f"{DEPENDENT}:data/curated/unmapped_ingredients.yaml")))
    assert len({p["mim_id"] for p in add}) == 3382
    corpora["draft_3382"] = add
    by_id, by_text, by_struct = defaultdict(set), defaultdict(set), defaultdict(set)
    for recs in corpora.values():
        for r in recs:
            owner = r["mim_id"]
            om = r.get("ontology_mapping") or {}
            props = r.get("chemical_properties") or {}
            for val in [
                r["identifier"],
                owner,
                *r.get("legacy_identifiers", []),
                om.get("ontology_id"),
                props.get("cas_rn"),
                "cas:" + str(props.get("cas_rn", "")),
            ]:
                if val:
                    by_id[norm(val)].add(owner)
            for name in [
                r["preferred_term"],
                *(s["synonym_text"] for s in r.get("synonyms") or []),
            ]:
                by_text[norm(name)].add(owner)
            for col in ("inchi", "inchi_key", "inchikey"):
                if props.get(col):
                    by_struct[props[col]].add(owner)
    return by_id, by_text, by_struct


def facts(db, cid):
    d = defaultdict(set)
    for p, v in db.execute(
        "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=?",
        (cid,),
    ):
        if v is not None:
            d[p].add(v)
    return d


def strong(cid, r):
    vals = {cid, *r["oio:hasAlternativeId"], *r["chemrof:inchi_key_string"]}
    vals.update(
        v for v in r["oio:hasDbXref"] if not v.lower().startswith(("pubmed:", "wikipedia."))
    )
    vals.update(v.split(":", 1)[1] for v in r["oio:hasDbXref"] if v.lower().startswith("cas:"))
    return vals


def archives(repo, facts_by_id):
    refs = sorted(set.union(*(strong(cid, rec) for cid, rec in facts_by_id.items())))
    inputs = "\n".join(refs) + "\n"
    result = defaultdict(set)
    for rev in (PUBLIC, DEPENDENT):
        run = subprocess.run(
            [
                "git",
                "-C",
                str(repo),
                "grep",
                "-I",
                "-z",
                "-w",
                "-o",
                "-i",
                "-F",
                "-f",
                "-",
                rev,
                "--",
                "data/ingredients",
                "data/ids",
                "mappings",
                "reports",
                "history",
            ],
            input=inputs.encode(),
            capture_output=True,
        )
        if run.returncode not in (0, 1):
            raise RuntimeError("Historical ID inventory failed")
        for line in run.stdout.decode().splitlines():
            path, term = line.split("\0", 1)
            result[norm(term)].add(path.removeprefix(rev + ":"))
    return result


def unique(d, name):
    x = d[name]
    return next(iter(x)) if len(x) == 1 else ""


def cas_values(f):
    result = []
    for raw in f["oio:hasDbXref"]:
        if raw.startswith("cas:"):
            v = raw[4:]
            digits = v.replace("-", "")
            if not re.fullmatch(r"[0-9]{2,7}-[0-9]{2}-[0-9]", v) or sum(
                i * int(c) for i, c in enumerate(digits[-2::-1], 1)
            ) % 10 != int(digits[-1]):
                raise ValueError("Malformed ChEBI CAS reference")
            result.append(v)
    return sorted(result)


def chemistry(f):
    label, formula, key, charge = (
        unique(f, p)
        for p in [
            "rdfs:label",
            "chemrof:generalized_empirical_formula",
            "chemrof:inchi_key_string",
            "chemrof:charge",
        ]
    )
    smiles = unique(f, "chemrof:smiles_string")
    mol = Chem.MolFromSmiles(smiles) if smiles else None
    if (
        not all((label, formula, key, charge))
        or mol is None
        or "." in smiles
        or "*" in smiles
        or Chem.MolToInchiKey(mol) != key
    ):
        return (
            None,
            "A complete single-form ChEBI structure and independent InChIKey could not be established.",
        )
    if any(x.specified == Chem.StereoSpecified.Unspecified for x in Chem.FindPotentialStereo(mol)):
        return (
            None,
            "The structure has an unspecified stereochemical feature; the intended form needs direct source review.",
        )
    if any(a.GetNumRadicalElectrons() for a in mol.GetAtoms()):
        return (
            None,
            "The indexed entity is an open-shell radical. A transformed endpoint alone cannot establish a separately supplied material.",
        )
    return {
        "label": label,
        "formula": formula,
        "inchikey": key,
        "charge": str(charge),
        "cas": cas_values(f),
    }, ""


def adjudicate(args):
    inventory = args.inventory
    paths = {s: inventory / s for s in PIN}
    paths.update(
        {
            "chebi.db": args.chebi_db,
            "assay_kits_simple.json": args.material_catalog,
            "mapping-dispositions.tsv": args.decisions,
        }
    )
    for name, pin in PIN.items():
        path = paths[name]
        if sha(path) != pin:
            raise ValueError(f"Input SHA differs: {path.name}")
    roster = tsv(paths["second-cohort/roster.tsv"])
    assert [(int(x["ordinal"]), int(x["chebi_id"][6:])) for x in roster] == sorted(
        (i, int(x["chebi_id"][6:])) for i, x in enumerate(roster, 1)
    )
    selected = [x for x in roster[:42] if not args.one or int(x["ordinal"]) == args.one]
    surviving = {
        x["chebi_id"]
        for x in tsv(paths["structure-shortlist-qualified/administrative-shortlist.tsv"])
    }
    byterm = defaultdict(list)
    for r in tsv(paths["structure-shortlist-qualified/source-assessments.tsv"]):
        byterm[r["current_chebi"]].append(r)
    raw = json.loads(args.material_catalog.read_bytes())["metabolites"]
    material = tsv(paths["source-inputs/bacdive.tsv"])
    releases = defaultdict(set)
    for r in tsv(args.decisions):
        releases[norm(r["object_id"])].add(r["subject_id"])
    owner, names, struct = owner_corpora(args.mim_repo, inventory)
    db = sqlite3.connect(args.chebi_db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    FF = {row["chebi_id"]: facts(db, row["chebi_id"]) for row in selected}
    archive = archives(args.mim_repo, FF)
    direct_structure = defaultdict(set)
    family_owners = defaultdict(set)
    for cid, key in db.execute(
        "SELECT subject,value FROM statements WHERE predicate='chemrof:inchi_key_string' AND value IS NOT NULL"
    ):
        direct_structure[key].add(cid)
        if owner.get(norm(cid)):
            family_owners[key.split("-")[0]].update(owner[norm(cid)])
    items = []
    audits = []
    for row in selected:
        cid = row["chebi_id"]
        ix = int(row["ordinal"])
        f = FF[cid]
        anchors = strong(cid, f)
        normalized = {norm(v) for v in anchors}
        related = {norm(n) for n in f["oio:hasRelatedSynonym"]}
        exact = {norm(n) for n in f["oio:hasExactSynonym"] | f["rdfs:label"]}
        direct = set().union(
            *(owner.get(n, set()) for n in normalized),
            *(names.get(n, set()) for n in exact),
        )
        near = set().union(*(names.get(n, set()) for n in related))
        held = set().union(*(releases.get(x, set()) for x in normalized))
        paths = set().union(*(archive.get(x, set()) for x in normalized))
        form, error = chemistry(f)
        key = unique(f, "chemrof:inchi_key_string")
        all_ids = direct_structure[key]
        variants = family_owners[key.split("-")[0]]
        variants.update(struct.get(unique(f, "chemrof:inchi_string"), set()))
        conjugate = set()
        for rel, other in db.execute(
            "SELECT predicate,object FROM edge WHERE subject=? UNION SELECT predicate,subject FROM edge WHERE object=?",
            (cid, cid),
        ):
            if rel in ACID_BASE:
                conjugate.update(owner.get(norm(other), set()))
        physical = [
            r
            for r in byterm[cid]
            if r["producer"] == "bacdive"
            and r["status"] == "qualified_for_independent_owner_review"
        ]
        admissible_keys = {r["source_id"] for r in physical}
        labels = {
            r["label"]
            for r in material
            if r["source_id"] in admissible_keys
            and r["target_id"] == cid
            and r["role"].startswith("native_tested_")
            and not r["role"].endswith("_withheld")
        }
        indexes = []
        for pos, r in enumerate(raw):
            if (
                r["name"] in labels
                and norm(r["name"]) in exact
                and r["chebi_id"] in ([cid], [cid[6:]])
            ):
                for role in ROLES:
                    if role in r["utilization_test_types"]:
                        indexes.append((pos, r["name"], role))
                        break
        d = {"ordinal": ix, "chebi_id": cid}
        reasons = []
        if cid not in surviving:
            reasons.append(
                "The stricter source/ChEBI whole-name or structure uniqueness check withheld this previously proposed term."
            )
        if error:
            reasons.append(error)
        if len(all_ids) > 1:
            reasons.append(
                "The exact InChIKey is also declared by another current or historical ChEBI identifier; the canonical entry needs adjudication."
            )
        if not indexes:
            reasons.append(
                "No separately corroborated original BacDive catalog row supplies the same whole material name, chemical ID and typed substrate role."
            )
        if direct or held:
            reasons.append(
                "The complete owner or December assertion corpus contains matching identity evidence for "
                + ", ".join(sorted(direct | held))
                + "."
            )
        if near or variants or conjugate:
            reasons.append(
                "A related synonym, connected structure or explicitly related chemical form is already represented by "
                + ", ".join(sorted(near | variants | conjugate))
                + "; distinguish those forms before minting."
            )
        if paths:
            reasons.append(
                f"{len(paths)} tracked historical archive member(s) contain an exact external identifier. The previous disposition or component-only scope needs reconciliation."
            )
        if form and len(form["cas"]) > 1:
            reasons.append(
                "Multiple ChEBI-linked CAS accessions require exact form-by-form reconciliation."
            )
        if reasons:
            d.update(
                decision="EXCLUDE" if "open-shell radical" in error else "HOLD",
                reason=" ".join(reasons),
            )
        else:
            pos, label, role = indexes[0]
            d.update(
                decision="ADMIT",
                reason=f"The original BacDive material field supplies {cid} for its exact ChEBI name and a typed substrate role. The {form['formula']} structure has formal charge {form['charge']}, all stereochemical features specified where applicable and a matching independently computed InChIKey. Checks of three owner lineages, released decisions, secondary identifiers, exact/related names, neighboring registered forms and the two archive histories found no competing owner or hold.",
                source={
                    "kind": "bacdive_catalog",
                    "position": pos,
                    "label": label,
                    "role": role,
                },
                chemistry=form,
            )
        audits.append(
            {
                "ordinal": ix,
                "chebi_id": cid,
                "catalog_role_count": len(indexes),
                "owner_matches": sorted(direct),
                "related_name_owners": sorted(near),
                "related_form_owners": sorted(variants | conjugate),
                "historical_identifier_hit_members": len(paths),
                "historical_identifier_hit_list_sha256": hashlib.sha256(
                    json.dumps(sorted(paths), separators=(",", ":")).encode()
                ).hexdigest(),
                "released_owner_matches": sorted(held),
                "same_full_key_ids": sorted(all_ids),
            }
        )
        items.append(d)
    db.close()
    if not args.one and len(items) != 42:
        raise ValueError("Missing ordinal")
    if not args.one:
        if args.canary is None:
            raise ValueError("Supply the completed first-ordinal canary")
        original = json.loads(args.canary.read_bytes())
        if items[:1] != original:
            raise ValueError("Canary differs in full run")
    for path, body in [
        (args.output, items),
        (
            args.output.with_suffix(".evidence.json"),
            {
                "source_pins": PIN,
                "draft": DRAFT,
                "public": PUBLIC,
                "pending": DEPENDENT,
                "owner_counts": [2956, 3368, 3382],
                "case_audits": audits,
                "script_sha256": sha(Path(__file__)),
            },
        ),
    ]:
        with path.open("x") as out:
            json.dump(body, out, sort_keys=True, indent=2)
            out.write("\n")
        assert json.loads(path.read_bytes()) == body
    print(
        json.dumps(
            {
                "cases": len(items),
                "outcomes": {
                    x: sum(c["decision"] == x for c in items) for x in ("ADMIT", "HOLD", "EXCLUDE")
                },
                "review_sha256": sha(args.output),
            }
        )
    )


if __name__ == "__main__":
    RDLogger.DisableLog("rdApp.*")
    p = argparse.ArgumentParser()
    for flag in ("inventory", "chebi-db", "material-catalog", "decisions", "mim-repo"):
        p.add_argument("--" + flag, required=True, type=Path)
    p.add_argument("--canary", type=Path, help="Output of --one 1; required with --all.")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--one", type=int, choices=range(1, 43))
    group.add_argument("--all", action="store_true")
    p.add_argument("--output", required=True, type=Path)
    adjudicate(p.parse_args())
