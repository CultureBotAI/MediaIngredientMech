"""Review the 217 changed December SSSOM owners for MIM issue 1697, 2026-12-08.

Input: the published mapping-dispositions.tsv and two immutable MIM Git trees.
Output: a decision bound to the complete unchanged row and current owner bytes.
Use --position to reproduce a single case. No checkout or native record is edited.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import yaml

DECEMBER = "f1040cf7ab66d14326e592a50596058fa6ec6f45"
CANDIDATE = "1aadd0e69040c2a331b8e1e6c009fcdd921b36c0"
DECISIONS_SHA = "f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c"
POLICY_SHA = "a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58"
SOURCE = "mappings/ingredient_mappings.sssom.tsv"
CATEGORY = "BIOCHEMICAL_REACTION_SUBSTRATE"
KEY = ("subject_id", "predicate_id", "object_id")

# Individual scientific assessment of substantive native changes. Reasons apply
# only to the bound assertion, with its original labels, aliases and comments.
RETAIN = {
    80: "The synonym-method correction retains the atrazine identity, structural name variants, and corrected CAS. The row explicitly explains the manual identity adjudication.",
    277: "The Abyssomicin B fallback grade documents the same local material. Both labels retain congener B and the row has no external target, aliases or structural claim.",
    279: "The Abyssomicin G fallback grade documents the same local material. Both labels retain congener G and the row has no external target, aliases or structural claim.",
    280: "The Abyssomicin H fallback grade documents the same local material. Both labels retain congener H and the row has no external target, aliases or structural claim.",
    297: "Manual mixture adjudication preserves the NCIt acriflavine identity and the GSRS distinction between primary and superseded CAS stated in the original row.",
    300: "The revised notes, material type, and evidence narrow the unresolved Actinomycetin material. The local registry target, both labels and original scoped payload remain compatible.",
    326: "The fallback grade and new native evidence preserve the local Alboverticillin material; the row makes no external identity or synonym assertion.",
    405: "The revised synonym grade agrees with the published manual adjudication of the dimethyl ether isomer and its corrected CAS 5128-44-9.",
    582: "The additional supplier and fraction details describe supplied forms of generic bovine albumin. The original row already restricts its NCIt identity and family CAS to generic albumin.",
    656: "The supplied form specifies cut carrot tissue. The unchanged NCIt row describes the generic carrot material and makes no claim about an extract.",
    751: "The added provenance separates the chocolate agar material from supplemental material. The generic MICRO target, labels and original alias-free assertion retain their scope.",
    1213: "The new alias and its evidence specify iron(II) sulfate heptahydrate. The published variants retain the seven-water form and its native CAS 7782-63-0.",
    1403: "The new selenium-acid alias evidence retains the H2SeO3 material. The published synonyms and CAS 7783-00-8 refer to that same acid.",
    1451: "The fallback grade and revised evidence retain the local Hortesin material. Its alias-free registry row makes no external structure assertion.",
    1741: "Manual adjudication retains the local lysozyme identity. The published comment explicitly limits the assignment to the unresolved material with no supplier, CAS or external identity established.",
    1815: "The supplier qualification applies to a supplied form. The published FOODON row identifies generic meat extract and has no product-specific identity, CAS or synonym.",
    1816: "The added supplied-form notes retain the distinction from a branded peptone. The unchanged MICRO row identifies generic meat peptone only.",
    2081: "The revised evidence distinguishes netropsin from its hydrochloride. The published MeSH row names netropsin and includes no salt identifier or product alias.",
    2085: "The new formula spelling and source evidence corroborate ammonium carbonate. The row has the original ChEBI target and has no exported competing synonym.",
    2321: "The supplier-specific serum is confined to a native supplied form. The unchanged MICRO assertion identifies generic porcine serum without claiming product or batch equivalence.",
    2540: "The form and classification changes distinguish dehydrated skim milk from liquid material. The published generic skim-milk-powder identity carries no supplier or catalog claim.",
    2642: "The method correction preserves the local unresolved sorbitan monooleate material. The full row already withholds molecular, external and CAS equivalence for the unspecified product.",
    2646: "The candidate explicitly supports soy flour as a synonym of soybean flour. The original lexical justification and FOODON target describe the generic product.",
    2944: "The candidate removes fixed-monohydrate structure strings. The published row identifies variable-n vanadyl sulfate hydrate, with variable-hydrate names and the retained CAS 123334-20-3.",
    2962: "The revised notes retain the local placeholder Xanthocidin material. The published registry row has identical labels and no external target, CAS, or additional alias.",
}

WITHHOLD = {
    429: "The local Ardacin B handle remains traceable, but the published comment names NCIT:C169786 as its current parent. The native record has replaced that primary grounding with CHEBI:24396.",
    440: "The new evidence limits the native claim to generic artificial seawater. Two exported other tokens point to a separately specified preparation; the current evidence does not establish their whole-form identity.",
    482: "The local peptide handle persists. The row also exports specific peptide aliases; current evidence leaves the exact source peptide and structure unresolved. Reconcile the full name list.",
    1078: "The native record distinguishes the molecular water identity from grade and use qualifiers. The published other field still exports two medium-use-qualified distilled water strings as synonyms.",
    1082: "The published other field contains Lipoate, which the current lipoic-acid owner explicitly rejects.",
    1118: "The candidate corrects the preferred and local ontology labels to (E)-4-Aminostyryl acetate; both published label fields still contain the superseded spelling.",
    1122: "The EDTA owner rejects two exported tetraacetate names with distinct charge descriptions. Both names still occur in the full row.",
    1196: "The candidate ferric ammonium citrate owner rejects FerriSeltz, which remains a published synonym.",
    1571: "The candidate recognizes the exact NCIt L-asparagine monohydrate as primary. The published comment still calls that term a broader parent and the earlier local handle primary.",
    1822: "The current menadione owner rejects Hemodal, which remains in the published other field.",
    1959: "The updated monomer evidence distinguishes an upstream term error. The original other field includes a supplier-qualified N-acetyl-D-glucosamine label whose full same-subject scope still needs verification.",
    2108: "The candidate nicotinic acid owner rejects Nicotinate, which remains a published synonym.",
    2161: "The cis oleic-acid owner gains a supplier-specific form. The published other field also includes Octadec-9-enoic acid without stereochemistry; equivalence to the cis material remains unestablished for that token.",
    2459: "The revised method supports a curated family-level identity. Additional source-observation claims in the published comment exceed this chemical identity assessment and require separate evidence.",
    2719: "The current elemental sulfur owner explicitly corrects the establishing method to manual curation. The published row still asserts lexical matching.",
    2936: "Both published label columns use the rejected earlier title for the JCM 403 vitamin-solution owner.",
    2961: "The native owner expressly corrects the asserted grounding method from CAS lookup to manual scope review. The published comment still describes the ingredient as CAS-grounded.",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def blob(repo, revision, path):
    return git(repo, "cat-file", "blob", revision + ":" + path)


def tabular(raw):
    return list(
        csv.DictReader(io.StringIO(raw.decode("utf8"), newline=""), delimiter="\t", strict=True)
    )


def assertions(raw):
    lines = raw.decode("utf8").splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if not line.startswith("#"))
    reader = csv.DictReader(lines[start:], delimiter="\t", strict=True)
    left = start + 1
    output = {}
    owners = defaultdict(set)
    for row in reader:
        key = tuple(row[k] for k in KEY)
        require(key not in output, f"Duplicate complete assertion: {key}")
        right = start + reader.line_num
        output[key] = (row, "".join(lines[left:right]).encode("utf8"))
        owners[key[1:]].add(key[0])
        left = right
    return output, owners


def native_blobs(repo, rev):
    tree = git(repo, "ls-tree", "-r", "-z", rev, "--", "data/ingredients")
    result = {}
    for entry in tree.split(b"\0"):
        if entry:
            info, path = entry.split(b"\t", 1)
            result[path.decode()] = info.split()[-1]
    return result


def owner_paths(repo, rev):
    lines = git(repo, "grep", "-z", "^mim_id: MIM:", rev, "--", "data/ingredients/*.yaml")
    owners = {}
    for line in lines.splitlines():
        path, declaration = line.decode().split("\0")
        owner = declaration.removeprefix("mim_id: ")
        require(owner not in owners, f"Duplicate permanent owner: {owner}")
        owners[owner] = path.split(":", 1)[1]
    return owners


def entry_at(rev, repo, path, key):
    return {row[key]: row for row in tabular(blob(repo, rev, path))}


def names(row):
    values = [row["subject_label"], row["object_label"], *row["other"].split("|")]
    return {name.strip().casefold() for name in values if name.strip()}


def decide(position, old, current, row, fields):
    if position in WITHHOLD:
        return "WITHHOLD", WITHHOLD[position]
    rejected = {
        v["synonym_text"].strip().casefold()
        for v in current.get("synonyms") or []
        if v.get("synonym_type") == "REJECTED_LABEL"
    }
    require(not names(row) & rejected, f"{position}: unresolved rejected label")
    require(
        current["preferred_term"] == row["subject_label"], f"{position}: current label mismatch"
    )
    if position in RETAIN:
        return "SUPPORTED", RETAIN[position]
    if "inventory_categories" in fields:
        require(
            current["inventory_categories"] == [*old.get("inventory_categories", []), CATEGORY],
            f"{position}: category scope changed",
        )
        events = [
            e
            for e in current["curation_history"]
            if e.get("action") == "RECORDED_REACTION_INPUT_CATEGORY"
        ]
        evidence = [
            e["inventory_category_evidence"]
            for e in events
            if e.get("inventory_category_evidence", {}).get("source_material_id")
            == row["object_id"]
        ]
        require(
            len(evidence) == 1
            and evidence[0]["category"] == CATEGORY
            and evidence[0]["source"] == "Rhea"
            and evidence[0]["source_role"] == "reaction_input",
            f"{position}: missing category evidence",
        )
    history = iter(current.get("curation_history", []))
    require(
        all(
            any(new == old_event for new in history)
            for old_event in old.get("curation_history", [])
        ),
        f"{position}: history was replaced",
    )
    substantive = fields - {"curation_history", "inventory_categories"}
    if not substantive and "inventory_categories" in fields:
        return (
            "SUPPORTED",
            "The current owner adds a separately evidenced Rhea category. The identity, underlying mapping, names and complete December assertion retain their reviewed scope.",
        )
    if substantive == {"synonyms"}:
        remaining = list(current["synonyms"])
        for earlier in old.get("synonyms") or []:
            remaining.remove(earlier)
        require(
            remaining
            and all(v["synonym_text"].strip().casefold() not in names(row) for v in remaining),
            f"{position}: an altered alias reaches the published row",
        )
        reason = "Every existing native name entry remains. All added names lie outside the published assertion."
        if "inventory_categories" in fields:
            reason += " A separately evidenced new Rhea category also leaves the published identity unchanged."
        return "SUPPORTED", reason
    require(
        substantive
        in (
            {"notes"},
            {"component_assertion", "components"},
            {"component_assertion", "components", "notes"},
        ),
        f"{position}: unreviewed change {fields}",
    )
    require(
        row["object_id"].startswith(("kgmicrobe.compound:", "kgmicrobe.ingredient:"))
        and row["object_id"] == current["identifier"] == old["identifier"]
        and not row["comment"]
        and not row["other"],
        f"{position}: local identity scope exceeded",
    )
    return (
        "SUPPORTED",
        "The original registry row retains the same local material, label and identifier. Its fields make no assertion about components or the additional native notes.",
    )


def run(args):
    decisions = args.release_decisions.read_bytes()
    require(digest(decisions) == DECISIONS_SHA, "Expected the official December mapping decisions")
    prior = tabular(decisions)
    require(
        len(prior) == 3014 and len({r["source_position"] for r in prior}) == 3014,
        "Incomplete prior release",
    )
    old_rows, old_targets = assertions(blob(args.repo, DECEMBER, SOURCE))
    new_rows, new_targets = assertions(blob(args.repo, CANDIDATE, SOURCE))
    require(
        digest(blob(args.repo, CANDIDATE, "MAPPING_SEMANTICS.md")) == POLICY_SHA,
        "Candidate policy mismatch",
    )
    old_blobs = native_blobs(args.repo, DECEMBER)
    new_blobs = native_blobs(args.repo, CANDIDATE)
    paths = owner_paths(args.repo, CANDIDATE)
    cohort = [
        r
        for r in prior
        if r["disposition"] == "SUPPORTED"
        and new_blobs[paths[r["subject_id"]]] != old_blobs[r["owner_record"]]
    ]
    require(
        len(cohort) == 217 and len({r["subject_id"] for r in cohort}) == 217, "Wrong change cohort"
    )
    require(
        (set(WITHHOLD) | set(RETAIN)) <= {int(r["source_position"]) for r in cohort}
        and len(WITHHOLD) + len(RETAIN) == 42,
        "Substantive cases differ",
    )
    if args.position:
        cohort = [r for r in cohort if int(r["source_position"]) == args.position]
        require(len(cohort) == 1, "Requested position outside cohort")
    registry = "data/ids/mim_id_registry.tsv"
    lifecycle = "data/ids/mim_id_lifecycle.tsv"
    old_mints = entry_at(DECEMBER, args.repo, registry, "mim_id")
    new_mints = entry_at(CANDIDATE, args.repo, registry, "mim_id")
    old_events = entry_at(DECEMBER, args.repo, lifecycle, "mim_id")
    new_events = entry_at(CANDIDATE, args.repo, lifecycle, "mim_id")
    result = []
    for earlier in cohort:
        position = int(earlier["source_position"])
        key = tuple(earlier[k] for k in KEY)
        subject, predicate, target = key
        row, raw = new_rows[key]
        payload_sha = digest(
            json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        )
        require(
            payload_sha == earlier["row_sha256"] and (row, raw) == old_rows[key],
            f"{position}: complete historical assertion differs",
        )
        require(not new_targets[key[1:]] - old_targets[key[1:]], f"{position}: new competing owner")
        require(
            old_mints[subject] == new_mints[subject]
            and new_mints[subject]["status"] == "active"
            and not new_mints[subject]["replaced_by"]
            and subject not in new_events
            and subject not in old_events,
            f"{position}: subject mint or lifecycle differs",
        )
        old_raw = blob(args.repo, DECEMBER, earlier["owner_record"])
        new_raw = blob(args.repo, CANDIDATE, paths[subject])
        require(
            digest(old_raw) == earlier["owner_record_sha256"], f"{position}: wrong December owner"
        )
        old = yaml.safe_load(old_raw)
        current = yaml.safe_load(new_raw)
        require(
            old["mim_id"] == current["mim_id"] == subject
            and current["mapping_status"] == "MAPPED"
            and predicate == "skos:exactMatch",
            f"{position}: subject/predicate change",
        )
        fields = {k for k in set(old) | set(current) if old.get(k) != current.get(k)}
        disposition, reason = decide(position, old, current, row, fields)
        if disposition == "SUPPORTED":
            require(
                target in {current["identifier"], current["ontology_mapping"]["ontology_id"]},
                f"{position}: target not grounded",
            )
        result.append(
            {
                "source_position": position,
                "subject_id": subject,
                "predicate_id": predicate,
                "object_id": target,
                "row_sha256": payload_sha,
                "raw_row_sha256": digest(raw),
                "owner_record": paths[subject],
                "owner_record_sha256": digest(new_raw),
                "prior_owner_sha256": digest(old_raw),
                "changed_fields": "|".join(sorted(fields)),
                "disposition": disposition,
                "review_reason": reason,
            }
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=list(result[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(result)
    written = tabular(args.output.read_bytes())
    require(
        [r["row_sha256"] for r in written] == [r["row_sha256"] for r in result], "Incomplete output"
    )
    print(json.dumps(Counter(r["disposition"] for r in written), sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--release-decisions", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--position", type=int)
    run(parser.parse_args())
