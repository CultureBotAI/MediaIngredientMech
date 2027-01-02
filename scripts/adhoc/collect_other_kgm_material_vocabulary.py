"""Project organism-independent substrate vocabulary from the frozen KGM producers, 2026-12-07.

Read the selected build's finalized node/edge TSVs, METPO predicate labels and
ChEBI 253. Retain only source-independent chemical identities. No pairs of
organisms and materials, source sample identifiers, quantitative fields, or
recipes are used in outputs. The full and single-producer runs share this code.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

REVISION = "f10fb3909ed32898a54176ca77e509a950d16b84"
GRAPH_CONFIG = "926c238e577931db06f6674ec96bdf0d85d185a7bcc5028ed6f5bde293d5d1d2"
CHEBI = "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7"
PROPERTIES = "8ef8929f3f8d3ed61ba41f062548a3d4d2e058932c522b7ddb3a01d1e06cef63"
MADIN = "6100fc11679cd9facae65cad37a2969978bc64c3e57984d896f8147f78db6440"
MANIFESTS = {
    "madin_etal": "50516eeaf3727988edd88377787a8827c08ef00b323c783bebfceac6b4add63d",
    "metatraits": "a4c6838b80fb698cee8fc51c27a8838655051d147cf8f4e572a8797e76347b6a",
    "metatraits_gtdb": "d7ce35b26577c922a1fc5d6582e4cf89f8d5e33c902be57857104aba9ce88f4c",
    "microbedecoder": "fbf3ee8c63b2ad2db5cfd3b53acaf31bf760723daf7cd12c1787de3b8bf16220",
    "rhea_mappings": "359c1aad4fa1bd76d090c840c155caaa9c779b94bbc4bf1771bed1c343a89276",
    "bactotraits": "c2e0b97a83ebb0274d7b42191667f1a66941f1b693557471a258525a2725b75d",
    "gold": "83ede769ae73a5208324d1daef9272f5ed88b6cccee1c3d317054c7138edb05f",
    "prego_habitat": "ea62faf5f57d9b3d8f33f9519be79764ba68ce1b898c11782ac65e70d5ece66f",
    "lpsn": "a7c513cf6683362c58e3a6094acdf3ac84894bda2cebde5c69f5d2d19c50468b",
    "lpsn_api": "6b972cb2b7b30c3379d0fe9d8a3ca127378a0ac772cf223e19e52fb0643ac02c",
    "gtdb": "1fef0cf1af9918c856a5cb72605df2b7e10ab30c2fe6eed92cb931fd242c09c0",
}
POSITIVE = {*range(2, 21), 32, 43, 48, 49, 50, 51, 601, 603, 605}
NEGATIVE = {*range(21, 32), *range(33, 43), *range(44, 48), 602, 604, 606}
VARIANTS = {
    "merge.minimal.yaml": "6b34f252c841fb58130fb05045154c378ab3e228c697ec34665040c1a421c5ee",
    "merge_bakta.yaml": "02ea12fe2015f378569473316af7c851f9c60dfc78e4797298aa9c51fdcf4386",
    "merge.no_metatraits.yaml": "53106dfc58592b1c7eac16511ee663bf78566b5e69e83146a7fbe470df177e6c",
    "merge.prego-full.yaml": "28312161e390e7e0e6752e39a5e2b1d0dc8f4c521b99e119331ecc4f5c0da014",
    "merge.noprego.yaml": "12e2f0838bb6013a85eaf1f3f13b050ce74a9baf1ac164af6819ca4e4fe39866",
    "config/merge_variants.yaml": "3288bed4e1e9545261f6f34b892867f60a228f1fc287df0f721409953502ef30",
}
ONTOLOGIES = {
    "ontologies": "a2075f77e2eb4c2caf8ea32d326a4fdb5418ffc80096d6fc266ba6f88d532a7d",
    "ontologies_stubs": "10795b00c43bcc5db1d2f18a3f2d8730c620d5d6c0b0fa8af2ff77aa1ee5a508",
}
ONTOLOGY_ROOTS = {
    "CHEBI:33284": "nutrient",
    "CHEBI:15022": "electron_donor",
    "CHEBI:17654": "electron_acceptor",
}
CHEBI_ID = re.compile(r"CHEBI:[0-9]+\Z")
OPAQUE_CONTEXT = re.compile(
    r"\b(?:strain|medium|media|extract|solution|organism|isolate|subsp|virus|from|coli|bacillus|salmonella|escherichia|staphylococcus|mycobacterium|pseudomonas|clostridium|candida|saccharomyces|mg/l|ml|incubat\w*)\b|https?://|[%<>\t\n\r]",
    re.I,
)
CHEM_KEYS = (
    "rdfs:label",
    "oio:hasExactSynonym",
    "owl:deprecated",
    "IAO:0100001",
    "chemrof:inchi_key_string",
    "chemrof:inchi_string",
    "chemrof:generalized_empirical_formula",
    "chemrof:smiles_string",
)
HEADER = ("producer", "role", "source_id", "label", "target_id")
PRODUCERS = {
    "metatraits": "MetaTraits",
    "metatraits_gtdb": "MetaTraits + GTDB",
    "microbedecoder": "MicrobeDecoder",
    "madin_etal": "Madin et al.",
    "rhea_mappings": "Rhea",
}
SIDECARS = {
    "microbedecoder": (
        "unmapped_labels.tsv",
        "49ce65201af4e6034cab02a8de48cd5982913881862bc9a66293a178c96240a1",
    ),
    "metatraits": (
        "unmapped_traits.tsv",
        "1d96828219c07c62e639975946961c654d613e44b79f02cbf65f5626e48951a9",
    ),
    "metatraits_gtdb": (
        "unmapped_traits.tsv",
        "f4ff0d4e8e1d54703fdcaa806f6583515c01532360a8694b347148ae0836c1da",
    ),
}
MDC_COLUMNS = {
    "BacDive_Metabolite_utilization",
    "Bergey_Substrates_for_end_products",
    "bergey:substrates",
    "literature:substrates",
}
ELEMENTS = set(
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split()
)


def require(flag, message):
    if not flag:
        raise ValueError(message)


def digest(path, expected):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    require(actual == expected, "Source pin differs: " + path.name)
    return actual


def native_role(producer, predicate):
    if producer == "rhea_mappings":
        return "reaction_input" if predicate == "biolink:has_input" else ""
    if predicate == "biolink:consumes":
        return "carbon_source" if producer == "madin_etal" else "utilization_substrate"
    if predicate.startswith("METPO:2000") and predicate.split(":")[1].isdigit():
        code = int(predicate.split(":")[1]) - 2000000
        if code in POSITIVE:
            return "carbon_source" if code == 6 else "utilization_substrate"
        if code in NEGATIVE:
            return "tested_substrate_negative"
    return ""


def safe_name(label):
    return bool(label.strip() and len(label) <= 300 and not OPAQUE_CONTEXT.search(label))


def norm(label):
    return label.strip().casefold()


def key_for(kind, producer, text):
    digest = hashlib.sha256((producer + "\0" + kind + "\0" + text).encode()).hexdigest()
    return "KGMVOCABv1:" + digest


def scoped_id(oid, producer, label):
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]*:[A-Za-z]*[0-9][0-9_.-]*", oid):
        return oid
    if (
        label
        and re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]*:[^\s%<>]+", oid)
        and not OPAQUE_CONTEXT.search(oid)
    ):
        suffix = oid.split(":", 1)[1]
        if re.sub(r"[^a-z0-9]", "", norm(suffix)) == re.sub(r"[^a-z0-9]", "", norm(label)):
            return oid
    return key_for("endpoint", producer, oid)


def fields(path, names):
    """Yield only requested physical fields in native unquoted TSVs, skipping all association columns."""
    with path.open("rb") as src:
        columns = [w.decode() for w in src.readline().rstrip(b"\r\n").split(b"\t")]
        indices = [columns.index(name) for name in names]
        last = max(indices)
        for line in src:
            parts = line.rstrip(b"\r\n").split(b"\t", last + 1)
            yield tuple(parts[i].decode("utf-8") for i in indices)


def project(root, producer, pins):
    folder = root / "data/transformed" / producer
    fp = folder / "source_finalization.json"
    pins[str(fp.relative_to(root))] = digest(fp, MANIFESTS[producer])
    receipt = json.loads(fp.read_bytes())
    require(receipt["tsv_quoting"] == "none", "Unknown finalized TSV codec")
    for name in ("edges.tsv", "nodes.tsv"):
        path = folder / name
        require(path.stat().st_size == receipt["members"][name]["bytes"], "Incomplete native TSV")
        pins[str(path.relative_to(root))] = digest(path, receipt["members"][name]["sha256"])
    result = defaultdict(set)
    predicates, other_predicates = Counter(), Counter()
    for predicate, oid in fields(folder / "edges.tsv", ("predicate", "object")):
        role = native_role(producer, predicate)
        if role:
            result[oid].add(role)
            predicates[predicate] += 1
        else:
            other_predicates[predicate] += 1
    labels = {}
    for oid, label in fields(folder / "nodes.tsv", ("id", "name")):
        if oid in result:
            if oid in labels and labels[oid] != label:
                raise ValueError("Conflicting native endpoint label")
            labels[oid] = label
    return result, labels, dict(sorted(predicates.items())), dict(sorted(other_predicates.items()))


def original_terms(root, producer, pins):
    """Read scalar source terms with an explicit substrate role, without observation data."""
    values = set()
    if producer == "madin_etal":
        name = "data/raw/madin_etal.csv"
        pins[name] = digest(root / name, MADIN)
        with (root / name).open(newline="") as src:
            reader = csv.reader(src)
            col = next(reader).index("carbon_substrates")
            for row in reader:
                values.update(
                    ("", w.strip()) for w in row[col].split(",") if w.strip() not in ("", "NA")
                )
        return values
    if producer not in SIDECARS:
        return values
    file, pin = SIDECARS[producer]
    name = f"data/transformed/{producer}/{file}"
    pins[name] = digest(root / name, pin)
    if producer == "microbedecoder":
        for oid, word, cols in fields(
            root / name, ("placeholder_curie", "label", "source_columns")
        ):
            if set(cols.split("|")) <= MDC_COLUMNS:
                values.add((oid, word))
    else:
        for (trait,) in fields(root / name, ("trait_name",)):
            match = re.fullmatch(
                r"(?:growth|carbon source|builds (?:acid|base|gas) from|fermentation|assimilation|ferments|hydrolyzes|oxidizes|reduces|degrades|utilizes|electron (?:acceptor|donor)|respiration|reduction|oxidation(?: in darkness)?|denitrification|ammonification|(?:aerobic|anaerobic) catabolization|degradation|hydrolysis):\s*(.+)",
                trait,
                re.I,
            )
            if match:
                values.add(("", match[1].strip()))
    return values


def cross_names(db, words):
    """Retain whole names which address a unique term in the full pinned vocabulary."""
    found = defaultdict(set)
    query = "SELECT subject,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym') AND value IS NOT NULL"
    for oid, word in db.execute(query):
        if CHEBI_ID.fullmatch(oid) and norm(word) in words:
            found[norm(word)].add(oid)
    return {word: next(iter(ids)) for word, ids in found.items() if len(ids) == 1}


def chemistry(db, ids):
    """Bind names to current ChEBI terms with a fixed source structure and formula."""
    approved, names = {}, defaultdict(set)
    ordered = sorted(ids)
    ph = ",".join("?" for _ in CHEM_KEYS)
    for index in range(0, len(ordered), 300):
        group = ordered[index : index + 300]
        q = ",".join("?" for _ in group)
        data = defaultdict(lambda: defaultdict(set))
        for sid, p, v, o in db.execute(
            f"SELECT subject,predicate,value,object FROM statements WHERE subject IN ({q}) AND predicate IN ({ph})",
            (*group, *CHEM_KEYS),
        ):
            if v is not None or o is not None:
                data[sid][p].add(str(v if v is not None else o))
        for sid, terms in data.items():
            if (
                terms["IAO:0100001"]
                or any(v.lower() not in ("false", "0") for v in terms["owl:deprecated"])
                or len(terms["rdfs:label"]) != 1
            ):
                continue
            if not all(len(terms[k]) == 1 for k in CHEM_KEYS[4:]):
                continue
            key, inchi, formula, smiles = (next(iter(terms[k])) for k in CHEM_KEYS[4:])
            label = next(iter(terms["rdfs:label"]))
            if (
                not re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", key)
                or not inchi.startswith("InChI=1S/")
                or not re.fullmatch(r"(?:[A-Z][a-z]?[0-9]*)+", formula)
                or not smiles
                or not set(re.findall(r"[A-Z][a-z]?", formula)) <= ELEMENTS
                or any(x in smiles for x in ("*", "|", "~"))
                or not safe_name(label)
            ):
                continue
            approved[sid] = label
            for word in terms["oio:hasExactSynonym"] | {label}:
                if safe_name(word):
                    names[norm(word)].add(sid)
    return approved, names


def profile_inventory(root, pins):
    """Catalog every frozen merge variant and installed transform, including nonmaterial inputs."""
    profiles = {}
    for name, pin in {"merge.yaml": GRAPH_CONFIG, **VARIANTS}.items():
        path = root / name
        pins[name] = digest(path, pin)
        if name.startswith("merge"):
            profiles[name] = re.findall(r"^    ([a-z0-9_]+):$", path.read_text(), re.M)
    rules = {
        "bakta": "genome annotation, without physical substrate or reaction input",
        "cog": "functional protein orthology; available raw category/definition text",
        "kegg": "KO gene families/pathway hierarchy; the available raw KO list/JSON lack curated reaction input records",
        "ctd": "chemical/disease associations; exposure or disease links do not declare substrate roles",
        "disbiome": "disease-association source",
        "wallen_etal": "cohort/condition associations",
        "uniprot_human": "protein and GO annotations, without a release of substrate-specific chemical-role rows",
        "uniprot_functional_microbes": "protein and GO annotations, without a release of substrate-specific chemical-role rows",
        "uniprot_trembl": "protein annotation; no frozen native output",
        "prego": "processed habitat graph is separately counted; experimental raw profile associates habitat, GO and disease without substrate-specific assertions",
        "mim_ingredients": "source-scoped identity registry and binding authority reviewed separately",
        "mim_registry": "source-independent registry layer introduced after this frozen source build",
        "example_transform": "example code",
        "bacdive": "covered by the dedicated empirical ingredient inventory",
        "mediadive": "covered by the dedicated original and ordinary ingredient inventories",
        "ontologies": "ontology-level role census, intrinsically asserted role candidates only",
        "ontologies_stubs": "imported reference vocabulary only; predicates audited separately",
    }
    installed = {
        d.name
        for d in (root / "kg_microbe/transform_utils").iterdir()
        if d.is_dir() and (d / "__init__.py").is_file() and d.name != "__pycache__"
    }
    require(installed <= rules.keys() | MANIFESTS.keys(), "Unclassified installed transform")
    inventory = {}
    for prod in sorted(installed | {"mim_registry"}):
        folder = root / "data/transformed" / prod
        native = folder / "source_finalization.json"
        code = root / "kg_microbe/transform_utils" / prod / (prod + ".py")
        inventory[prod] = {
            "installed_in_frozen_source": prod in installed,
            "analysis": "all finalized native predicates counted"
            if prod in MANIFESTS
            else rules[prod],
            "default_or_variant_profiles": [
                name
                for name, names in profiles.items()
                if prod in names or (prod == "bakta" and any(n.startswith("bakta_") for n in names))
            ],
            "native_finalized": native.is_file(),
            "expected_native_edge_file_available": (folder / "edges.tsv").is_file(),
            "native_extent": "scanned"
            if prod in MANIFESTS or prod in ONTOLOGIES
            else "separately_scoped"
            if prod in {"bacdive", "mediadive", "mim_ingredients", "mim_registry"}
            else "no_finalized_role_table"
            if not native.is_file()
            else "metadata_only",
        }
        if code.is_file():
            with code.open("rb") as stream:
                pins[str(code.relative_to(root))] = hashlib.file_digest(
                    stream, "sha256"
                ).hexdigest()
    gold = "data/raw/gold/GOLD_edges.tsv"
    pins[gold] = digest(
        root / gold, "54982c25de9d2c820eeebc1452aeac0b034595921d04d55b810bf1d2b1e127e0"
    )
    inventory["gold"]["raw_structured_predicates"] = dict(
        Counter(pred for (pred,) in fields(root / gold, ("predicate",)))
    )
    for prod in ("cog", "kegg"):
        inventory[prod]["available_raw_catalog_files"] = sorted(
            p.name for p in (root / "data/raw" / prod).iterdir() if p.is_file()
        )
    inventory["prego"]["full_profile_finalized_members_present"] = sum(
        (root / "data/transformed/prego" / name).is_file() for name in ("nodes.tsv", "edges.tsv")
    )
    return profiles, inventory


def ontology_inputs(root, pins):
    """Use only directionally explicit chemical terms and controlled nutrient/donor/acceptor roles."""
    audit = {}
    output = defaultdict(set)
    expected_roles = set(ONTOLOGY_ROOTS)
    scientific_scope = Counter()
    for family, fingerprint in ONTOLOGIES.items():
        directory = root / "data/transformed" / family
        manifest = directory / "source_finalization.json"
        pins[str(manifest.relative_to(root))] = digest(manifest, fingerprint)
        receipt = json.loads(manifest.read_bytes())
        for fn, member in sorted(receipt["members"].items()):
            if not fn.endswith("_edges.tsv"):
                continue
            p = directory / fn
            pins[str(p.relative_to(root))] = digest(p, member["sha256"])
            rels = Counter()
            links = []
            roles = []
            for subject, pred, object_, relation in fields(
                p, ("subject", "predicate", "object", "relation")
            ):
                rels[(pred, relation)] += 1
                if (
                    CHEBI_ID.fullmatch(object_)
                    and pred == "biolink:has_input"
                    and relation in {"RO:0002233", "RO:0004009"}
                ):
                    source = fn.removesuffix("_edges.tsv").upper() + " ontology"
                    output[(source, object_)].add(
                        "candidate_only_ontology_explicit_input_" + relation.replace(":", "_")
                    )
                    scientific_scope[fn] += 1
                if fn != "chebi_edges.tsv" or not (
                    CHEBI_ID.fullmatch(subject) and CHEBI_ID.fullmatch(object_)
                ):
                    continue
                if pred == "biolink:subclass_of" and relation == "rdfs:subClassOf":
                    links.append((subject, object_))
                if pred == "biolink:has_chemical_role" and relation == "RO:0000087":
                    roles.append((subject, object_))
            if fn == "chebi_edges.tsv":
                nodes = directory / "chebi_nodes.tsv"
                pins[str(nodes.relative_to(root))] = digest(
                    nodes, receipt["members"][nodes.name]["sha256"]
                )
                role_names = {
                    sid: n for sid, n in fields(nodes, ("id", "name")) if sid in expected_roles
                }
                require(
                    {sid: n.replace(" ", "_") for sid, n in role_names.items()} == ONTOLOGY_ROOTS,
                    "Unexpected ontology role root",
                )
                children = defaultdict(set)
                for child, parent in links:
                    children[parent].add(child)
                eligible = defaultdict(set)
                for top, title in ONTOLOGY_ROOTS.items():
                    seen, frontier = set(), [top]
                    while frontier:
                        term = frontier.pop()
                        if term not in seen:
                            seen.add(term)
                            frontier.extend(children.get(term, ()))
                    for term in seen:
                        eligible[term].add(title)
                for sid, specific in roles:
                    for title in eligible.get(specific, ()):
                        output[("ChEBI ontology", sid)].add(
                            "candidate_only_ontology_" + title + "_" + specific.replace(":", "_")
                        )
                    if specific in eligible:
                        scientific_scope[fn] += 1
            audit[family + "/" + fn] = {
                "all_rows": sum(rels.values()),
                "candidate_only_relevant_rows": scientific_scope[fn],
                "predicate_and_source_relation": {
                    " / ".join(pair): n for pair, n in sorted(rels.items())
                },
            }
    return output, audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--comparison-root",
        type=Path,
        help="Optional independently qualified later KGM configuration checkout, metadata only.",
    )
    parser.add_argument("--only-producer", choices=[*MANIFESTS, "ontologies"])
    args = parser.parse_args()
    root, dest = args.root, args.out
    os.umask(0o077)
    selected = [p for p in MANIFESTS if args.only_producer in {None, p}]
    pins = {}
    for name, pin in (
        ("merge.yaml", GRAPH_CONFIG),
        ("data/raw/metpo-properties.tsv", PROPERTIES),
        ("data/raw/chebi.db", CHEBI),
    ):
        pins[name] = digest(root / name, pin)
    inventory = {p: project(root, p, pins) for p in selected}
    profiles, production_inventory = profile_inventory(root, pins)
    later = {}
    if args.comparison_root:
        cfgroot = args.comparison_root
        configs = set(cfgroot.glob("merge*.yaml")) | set((cfgroot / "config").glob("merge*.yaml"))
        for cfg in sorted(configs):
            if cfg.name == "merged_graph_stats.yaml":
                continue
            raw = cfg.read_bytes()
            scope = cfg.relative_to(cfgroot).as_posix()
            if cfg.name == "merge_variants.yaml":
                members = re.findall(r"^  ([\w.-]+\.yaml):$", raw.decode(), re.M)
            else:
                members = re.findall(r"^    ([a-z0-9_]+):$", raw.decode(), re.M)
            later[scope] = {
                "sha256": hashlib.sha256(raw).hexdigest(),
                "configured_members": members,
            }
    ontology, ontology_audit = (
        ontology_inputs(root, pins) if args.only_producer in {None, "ontologies"} else ({}, {})
    )
    originals = {p: original_terms(root, p, pins) for p in selected}
    words = {norm(word) for items in originals.values() for _, word in items if safe_name(word)}
    words.update(
        norm(word)
        for targets, labels, _, _ in inventory.values()
        for oid, word in labels.items()
        if oid in targets and not CHEBI_ID.fullmatch(oid) and safe_name(word)
    )
    dbpath = (root / "data/raw/chebi.db").resolve()
    with sqlite3.connect(dbpath.as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        exact = cross_names(db, words)
        ids = {
            oid
            for targets, _, _, _ in inventory.values()
            for oid in targets
            if CHEBI_ID.fullmatch(oid)
        }
        approved, _ = chemistry(db, ids | set(exact.values()) | {oid for _, oid in ontology})
    result = set()
    for (producer_name, oid), roles in ontology.items():
        for role in roles:
            result.add((producer_name, role, oid, approved.get(oid, ""), oid))
    counts = {}
    for p, (targets, labels, predicates, other_predicates) in inventory.items():
        corroborated, opaque = set(), set()
        for oid, roles in targets.items():
            label = approved.get(oid)
            if not label and not CHEBI_ID.fullmatch(oid):
                observed = labels.get(oid, "")
                if (
                    safe_name(observed)
                    and exact.get(norm(observed)) in approved
                    and re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]*:[^\s%<>]+", oid)
                    and not OPAQUE_CONTEXT.search(oid)
                ):
                    label = observed
            if label:
                corroborated.add(oid)
            else:
                label = ""
            sid = scoped_id(oid, p, label)
            if sid != oid:
                opaque.add(oid)
            for role in roles:
                result.add((PRODUCERS.get(p, p), role, sid, label, oid if sid == oid else ""))
        counts[p] = {
            "censused_distinct_role_endpoints": len(targets),
            "corroborated_defined_ids": len(corroborated),
            "unresolved_or_generic_role_endpoints_retained": len(targets) - len(corroborated),
            "opaque_source_keys": len(opaque),
            "explicit_predicate_counts": predicates,
            "out_of_scope_edge_rows": sum(other_predicates.values()),
            "out_of_scope_by_predicate": other_predicates,
        }
    for p, native in originals.items():
        if p not in SIDECARS and p != "madin_etal":
            continue
        emitted = {
            (oid, w)
            for oid, w in native
            if safe_name(w) and exact.get(norm(w)) in approved and not OPAQUE_CONTEXT.search(oid)
        }
        for oid, word in native:
            role = (
                "original_carbon_substrate_label"
                if p == "madin_etal"
                else "original_substrate_label"
            )
            display = word if (oid, word) in emitted else ""
            if p == "madin_etal" and ("kgmicrobe.carbon_substrate:" + word) in inventory[p][0]:
                oid = "kgmicrobe.carbon_substrate:" + word
            sid = scoped_id(oid, p, display) if oid else key_for("lexeme", p, word)
            result.add((PRODUCERS.get(p, p), role, sid, display, ""))
        counts[p]["original_distinct_terms_in_selected_columns"] = len(native)
        counts[p]["preserved_source_lexemes"] = len(emitted)
        counts[p]["unqualified_original_terms"] = len(native) - len(emitted)
    policy = {
        "mediadive": "Ordinary equivalent vocabularies, including external and KGM-local routes, covered in the dedicated provider table.",
        "bacdive": "Covered in the separate provider inventory.",
        "culturemech": "Distinct source-reference corpus addressed separately.",
        "mim_ingredients": "Identifier registry and mapping authority, not another substrate evidence source.",
        "ontologies / ontologies_stubs": "Term and stub authorities; generic ontology relationships do not establish source material use.",
        "prego": "Default habitat projection checked; experimental full PREGO is an association corpus without a native specific substrate-use role assessed here.",
        "bakta / cog / kegg": "Optional genome-annotation variants; KO/COG/protein membership is not direct substrate identity evidence.",
        "uniprot_functional_microbes / uniprot_human / uniprot_trembl": "Optional protein/function annotations; external protein annotations alone were not expanded into substrate vocabularies.",
        "ctd / disbiome / wallen_etal": "Optional or biomedical variants; chemical exposure, disease and cohort associations were not interpreted as substrate records.",
        "example_transform": "Example only.",
    }
    limitations = [
        "Rhea reaction inputs are a distinct biochemical role. Products and undirected participants are excluded.",
        "Negative substrate tests provide vocabulary only, independently of positive utilization and actual medium membership.",
        "An endpoint target is its own observed native CURIE; it supplies no new MIM mapping. Opaque source keys denote native terms or endpoints requiring contextual redaction. Pre-transform terms with no native ID use a producer-scoped scalar digest. Lexemes and transformed endpoints are different views of source vocabulary; do not add them as unique substances.",
        "Fixed-structure ChEBI terms qualify for a readable chemical label, as do non-ChEBI endpoints whose complete native name matches one qualifying vocabulary entry. Other classes, mixtures, missing labels and ambiguous objects are retained for intake with an empty label. Untrusted semantic local IDs are represented by opaque source keys with no target claim.",
        "Source lexemes cover the Madin carbon field and the explicit substrate fields in the frozen MicrobeDecoder/MetaTraits/GTDB unresolved-label sidecars. Unretained original synonyms of resolved traits, raw labels lost before those files, and optional variants remain unquantified.",
        "This census measures the frozen source revision. The final two-source identifier supplement and public release contain separately reviewed link evidence.",
    ]
    buff = io.StringIO(newline="")
    writer = csv.writer(buff, delimiter="\t", lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(sorted(result))
    raw = buff.getvalue().encode()
    dest.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (dest / "other.tsv").open("xb") as out:
        out.write(raw)
    with (dest / "other-sources.json").open("x") as out:
        json.dump(
            {
                "selected_kgm_revision": REVISION,
                "scope": "single-producer canary"
                if args.only_producer
                else "frozen producer audit",
                "sha256": hashlib.sha256(raw).hexdigest(),
                "vocabulary_rows": len(result),
                "producers": counts,
                "default_producers": re.findall(
                    r"^    ([a-z0-9_]+):$", (root / "merge.yaml").read_text(), re.M
                ),
                "other_producers": policy,
                "production_source_inventory": production_inventory,
                "all_merge_profiles": profiles,
                "comparison_config_path": str(args.comparison_root) if later else None,
                "later_reviewed_profile_metadata": later,
                "ontology_role_audit": ontology_audit,
                "candidate_only_ontology_distinct_ids": len({oid for _, oid in ontology}),
                "candidate_only_ontology_producer_source_pairs": len(ontology),
                "candidate_only_ontology_distinct_defined_ids": len(
                    {oid for _, oid in ontology} & set(approved)
                ),
                "nonstandard_GLU_PETRO_predicates": [
                    pid
                    for pid in sorted(
                        {
                            s
                            for _, _, used, other in inventory.values()
                            for s in set(used) | set(other)
                        }
                    )
                    if pid.upper().startswith(("GLU:", "PETRO:"))
                ],
                "excluded_ontology_direction_policy": "Generic disassembly, output/primary output, mixed input-or-output and participant relationships are not accepted as explicit substrate evidence. RO:0002233 has input; RO:0004009 has primary input. Every non-ChEBI ontology result is isolated by producer and original relation.",
                "ontology_role_scope": "Explicit input references and ChEBI has-role statements at nutrient/electron donor/acceptor or a more specific subclass. Specific asserted role IDs are preserved. Count separately from measured media/usage/reaction inputs.",
                "predicate_catalog": {
                    pid: label
                    for pid, label in fields(
                        root / "data/raw/metpo-properties.tsv", ("ID", "label")
                    )
                    if any(pid in a or pid in b for _, _, a, b in inventory.values())
                },
                "limits": limitations,
                "inputs": pins,
            },
            out,
            indent=2,
            sort_keys=True,
        )
        out.write("\n")
    require((dest / "other.tsv").read_bytes() == raw, "Output readback failed")
    print(
        json.dumps(
            {"rows": len(result), "sha256": hashlib.sha256(raw).hexdigest(), "selected": selected}
        )
    )


if __name__ == "__main__":
    main()
