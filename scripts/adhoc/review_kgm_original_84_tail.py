"""Prepare and verify private standalone material reviews 43–84 for MIM #1638, 2026-12-07.

Examine complete original controlled catalog labels/roles, current ChEBI form,
the signed December source-intake ledger, native MIM name/identity archives
and previous unpublished allocations. No use outcomes or organism data are read.
"""

import argparse
import csv
import hashlib
import json
import sqlite3
import subprocess
from collections import defaultdict
from pathlib import Path

import yaml
from collect_other_kgm_material_vocabulary import CHEBI, digest

PUBLIC = "865c13d8e6be03144d555babcc4e916ba98eef68"
STAGED = "68bba8a68c79049e7602e4b10a12b1baf700d840"
ROLE_PRIORITY = (
    "hydrolysis",
    "carbon source",
    "assimilation",
    "degradation",
    "oxidation",
    "reduction",
    "respiration",
    "fermentation",
    "builds acid from",
    "builds base from",
    "builds gas from",
    "aerobic catabolization",
    "anaerobic catabolization",
    "aerobic growth",
    "anaerobic growth",
    "anaerobic growth in the dark",
    "anaerobic growth with light",
    "required for growth",
    "energy source",
    "nitrogen source",
    "electron donor",
    "electron acceptor",
    "sulfur source",
    "growth",
)
ROOT_QUALIFIED = "9f1b46f4b7e2c5401dbe82d3a9a65e566d84dabd07555b8849b38205213cba75"
RESOLUTION = {
    50: "The original Madin carbon-source field includes 2-butanol without an S or R designation. The normalized graph selects the S enantiomer; the source does not distinguish it from the R form.",
    58: "The finalized source selects a deprotonated peptide. An independently bound source-specific charge and stereochemical form is still needed; a reaction input does not resolve which material the source meant.",
    84: "The transformed material ID and its generated display label agree, but the original supplier spelling and same-form binding are not independently established in this source proof.",
}
BOUNDARY = {
    43: "The source explicitly distinguishes L-mannitol from unspecific mannitol.",
    44: "The source specifies picolinate; its carboxylate charge is explicit, and no counterion is assigned.",
    45: "The label and neutral structure identify free benzylamine without assigning a salt.",
    46: "Beta and D are specified on the source material itself; the alpha anomer is a distinct case.",
    47: "The C14 unbranched alkane is distinct in chain length from the other reviewed hydrocarbon entries.",
    48: "This input specifies both the alpha anomer and L configuration.",
    49: "The C7 unbranched alkane is individually identified in the source.",
    51: "The C11 unbranched alkane has its own chemical identity.",
    52: "The source explicitly supplies alpha, L configuration and the pyranose ring form.",
    53: "The neutral C4 acid amide is distinct from butyrate and butyric acid.",
    54: "This is the tricarballylate trianion; no free acid or counterion is asserted.",
    56: "The C36 unbranched alkane is independently distinguishable by its fixed chain length.",
    57: "The original supplier identifies the ordered Phe-Ala-Pro tripeptide and its exact compound ID.",
    59: "The provider explicitly identifies the D 1,4-lactone. A source row carrying the chemical ID is required because the separate catalog entry lacks one.",
    60: "The neutral primary amine is distinguished from pentylammonium and from other pentanamine regioisomers.",
    61: "The catalog and source independently identify the same neutral thioether for the observed test category.",
    62: "The original ID-bearing material row specifies melibionic acid rather than an unspecified disaccharide; the separate catalog lacks a chemical ID.",
    63: "Tripalmitin is the explicitly identified triester, distinct from free palmitate.",
    65: "The neutral secondary amine is explicitly named; no ammonium salt is assigned.",
    67: "The ester is identified as the intact assay material, separately from its hydrolysis products.",
    68: "The complete disulfide compound is explicitly named and typed in provider utilization data; no nutrient-use outcome is inferred.",
    69: "The C34 unbranched material is distinct from the C36 and other individually reviewed hydrocarbons.",
    70: "The 4-nitrophenyl moiety, alpha anomer and L sugar are explicit.",
    71: "The alpha-L fucoside is a separate material from the beta-L fucoside in the neighboring source entry.",
    72: "The beta-L fucoside is a separate material from the alpha-L fucoside in the neighboring source entry.",
    73: "The intact beta-lactoside is the test material; neither the free sugar nor the aglycone is an equivalent entry.",
    74: "The glycine 2-naphthylamide is recognized intact, without attributing the role to glycine or the leaving group.",
    75: "The source names the intact L-cysteine 2-naphthylamide and its stereochemical form.",
    76: "The L-leucine amide is distinct from the free amino acid, its salt, and the other naphthylamide test substrates.",
    77: "The intact L-lysine 2-naphthylamide is selected; no hydrochloride or additional counterion is inferred.",
    78: "The phenylalanine 2-naphthylamide is selected in its explicit L configuration.",
    79: "The intact L-valine 2-naphthylamide is distinguished from valine and from the alternate amino-acid derivatives.",
    80: "Both L-alanyl residues, their sequence and the terminal naphthylamide are preserved.",
    81: "Both L-glutamyl residues and their terminal naphthylamide are explicit in the selected chemical entity.",
    82: "The N-glutaryl substituent differentiates this material from the unsubstituted L-phenylalanine naphthylamide.",
    83: "Syringate is the carboxylate species; this source does not assign syringic acid or any salt counterion.",
}


def tsv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def archive_terms(repo, ref, terms):
    cmd = [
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
        ref,
        "--",
        "data/ingredients",
        "data/ids",
        "mappings",
        "reports",
        "history",
    ]
    result = subprocess.run(
        cmd, input=("\n".join(sorted(terms)) + "\n").encode(), capture_output=True
    )
    if result.returncode not in {0, 1}:
        raise ValueError(result.stderr.decode()[:200])
    out = defaultdict(set)
    for line in result.stdout.decode().splitlines():
        path, match = line.split("\0")
        out[match.casefold()].add(path.removeprefix(ref + ":"))
    return out


def fold(value):
    return " ".join(str(value).casefold().replace("α", "alpha").replace("β", "beta").split())


def facts(db, cid):
    out = defaultdict(set)
    for p, v in db.execute(
        "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=?", (cid,)
    ):
        if v is not None:
            out[p].add(str(v))
    return out


def single(values):
    if len(values) != 1:
        raise ValueError("Expected one exact authority value")
    return next(iter(values))


def run(a):
    digest(a.native_fields, a.native_sha256)
    raw = json.loads(a.native_fields.read_bytes())
    roster_path = a.run / "second-cohort/roster.tsv"
    digest(roster_path, "e9c9dc1933c9981c4e4810b9a3298715044aec686f697ddaf6c05b83ac163e76")
    roster = [
        r
        for r in tsv(roster_path)
        if 43 <= int(r["ordinal"]) <= 84 and (not a.only or int(r["ordinal"]) == a.only)
    ]
    if len(roster) != (1 if a.only else 42):
        raise ValueError("Wrong cohort extent")
    selected = a.run / "structure-shortlist-qualified/administrative-shortlist.tsv"
    digest(selected, ROOT_QUALIFIED)
    eligible = {r["chebi_id"] for r in tsv(selected)}
    prior_roles = a.run / "source-inputs/bacdive.tsv"
    digest(prior_roles, "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969")
    native_rows = defaultdict(set)
    scalar_rows = defaultdict(list)
    for line, r in enumerate(tsv(prior_roles), 2):
        if r["role"].startswith("native_tested_"):
            native_rows[r["target_id"]].add(r["label"])
            scalar_rows[r["target_id"]].append((line, r))
    digest(a.terms, "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205")
    catalog = json.loads(a.terms.read_bytes())["metabolites"]
    recent = a.run / "defined-substrate-batch/applied.json"
    digest(recent, "69159b4e73a0bdf3334c70e8df71a940cc0c28c5b51c5d6aab256f5d9694f211")
    allocated = set(json.loads(recent.read_bytes())["new_owners"].values()) | {"CHEBI:30860"}
    digest(a.chebi, CHEBI)
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        metadata = {r["chebi_id"]: facts(db, r["chebi_id"]) for r in roster}
    words = defaultdict(set)
    for cid, meta in metadata.items():
        words[cid] = {
            cid,
            *meta["oio:hasAlternativeId"],
            *meta["chemrof:inchi_key_string"],
            *(v for v in meta["oio:hasDbXref"] if not v.startswith(("pubmed:", "wikipedia."))),
            *(v[4:] for v in meta["oio:hasDbXref"] if v.lower().startswith("cas:")),
        }
    archive = {
        ref: archive_terms(a.repo, ref, set.union(*words.values())) for ref in (PUBLIC, STAGED)
    }
    prior_names = defaultdict(set)
    finfo = json.loads((a.run / "intake/summary.json").read_bytes())["inputs_sha256"]
    for section in ("mapped", "unmapped"):
        rel = f"data/curated/{section}_ingredients.yaml"
        path = a.pending / rel
        digest(path, finfo[STAGED + ":" + rel])
        for entity in yaml.load(path.read_bytes(), Loader=yaml.CSafeLoader)["ingredients"]:
            for val in (
                entity["preferred_term"],
                *(s["synonym_text"] for s in (entity.get("synonyms") or [])),
            ):
                prior_names[fold(val)].add(entity["mim_id"])
    output = []
    details = []
    for r in roster:
        num = int(r["ordinal"])
        cid = r["chebi_id"]
        meta = metadata[cid]
        pre = single(meta["rdfs:label"])
        cas = sorted(v[4:] for v in meta["oio:hasDbXref"] if v.startswith("cas:"))
        extra_names = set().union(*(prior_names[fold(n)] for n in meta["oio:hasRelatedSynonym"]))
        seen_archive = {
            ref: sorted(set().union(*(lookup[w.casefold()] for w in words[cid])))
            for ref, lookup in archive.items()
        }
        item = {"ordinal": num, "chebi_id": cid}
        raw_for_case = raw["native_roles"].get(cid, {})
        role_names = meta["rdfs:label"] | meta["oio:hasExactSynonym"]
        hits = [
            (pos, e)
            for pos, e in enumerate(catalog)
            if {cid} == {"CHEBI:" + str(z) for z in e["chebi_id"]}
            and e["name"] in native_rows[cid]
            and fold(e["name"]) in {fold(s) for s in role_names}
            and e["name"] in raw_for_case
        ]
        if cid in allocated:
            reason = "The same ChEBI concept is already covered by the separate fourteen-owner native transaction."
        elif cid not in eligible:
            reason = "The final whole-authority name or exact-structure ambiguity gate did not uniquely establish this entry independently of the competing ChEBI record."
        elif num in RESOLUTION:
            reason = RESOLUTION[num]
        elif extra_names:
            reason = (
                "A ChEBI related name overlaps an existing published or pending MIM owner. The present role and preferred-name agreement do not settle the form boundary: "
                + ", ".join(sorted(extra_names))
                + "."
            )
        elif any(seen_archive.values()):
            reason = "An exact substance identifier or its authority cross-reference is present in prior MIM archive material. The earlier source-specific decision must be reconciled before an additional owner is allocated."
        elif num in {59, 62} and len(hits) == 0:
            scalar = [
                (line, row)
                for line, row in scalar_rows[cid]
                if row["label"] in raw_for_case
                and fold(row["label"]) in {fold(s) for s in role_names}
                and any(role in ROLE_PRIORITY for role in raw_for_case[row["label"]])
            ]
            if len(scalar) == 1:
                line, row = scalar[0]
                item.update(
                    source={
                        "kind": "scalar",
                        "producer": row["producer"],
                        "source_id": row["source_id"],
                        "role": row["role"],
                        "label": row["label"],
                        "table_sha256": "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969",
                        "line": line,
                    }
                )
                reason = ""
            else:
                reason = "A unique original provider material, literal source identifier and explicit role were not recovered."
        elif len(hits) != 1:
            reason = "A unique original catalog identity and corroborating ID-bearing provider material row were not recovered."
        else:
            pos, entry = hits[0]
            role = next(
                (
                    rr
                    for rr in ROLE_PRIORITY
                    if rr in entry["utilization_test_types"] and rr in raw_for_case[entry["name"]]
                ),
                None,
            )
            if role is None:
                reason = "No affirmative controlled material-role category qualified for this catalog entry."
            else:
                chem = {
                    "label": pre,
                    "formula": single(meta["chemrof:generalized_empirical_formula"]),
                    "inchikey": single(meta["chemrof:inchi_key_string"]),
                    "charge": single(meta["chemrof:charge"]),
                    "cas": cas,
                }
                item.update(
                    source={
                        "kind": "bacdive_catalog",
                        "position": pos,
                        "label": entry["name"],
                        "role": role,
                    },
                    chemistry=chem,
                )
                reason = ""
        if reason:
            item.update(decision="HOLD", reason=reason)
        else:
            item["chemistry"] = {
                "label": pre,
                "formula": single(meta["chemrof:generalized_empirical_formula"]),
                "inchikey": single(meta["chemrof:inchi_key_string"]),
                "charge": single(meta["chemrof:charge"]),
                "cas": cas,
            }
            item.update(
                decision="ADMIT",
                reason=f"{BOUNDARY[num]} The original provider material ID and controlled test role agree. ID, name, structure, prior-archive and fourteen-allocation checks found no competing owner. This review concerns the named test material only.",
            )
        details.append(
            {
                "ordinal": num,
                "chebi_id": cid,
                "decision": item["decision"],
                "competing_related_name_owners": sorted(extra_names),
                "archived_identifier_members": seen_archive,
                "qualified_native_catalog_positions": [p for p, _ in hits],
                "original_matching_material_roles": raw_for_case,
                "charge": single(meta["chemrof:charge"]),
                "cas": cas,
                "name": pre,
            }
        )
        output.append(item)
    for path, rows in ((a.out, output), (a.out.with_suffix(".evidence.json"), details)):
        with path.open("x") as dst:
            json.dump(rows, dst, indent=2, ensure_ascii=False)
            dst.write("\n")
    print(hashlib.sha256(a.out.read_bytes()).hexdigest(), len(output))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "repo", "pending", "chebi", "terms", "out", "native-fields"):
        ap.add_argument("--" + name, required=True, type=Path)
    ap.add_argument("--only", type=int)
    ap.add_argument("--native-sha256", required=True)
    run(ap.parse_args())
