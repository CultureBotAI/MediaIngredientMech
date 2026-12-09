"""Independently read the two original provider views for MIM #1798 (2026-12-09).

Inputs are the frozen local request, inspection, provider snapshots and MIM records.
Print aggregate observations only. Optionally save the separate skeptical scientific review.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import record_review as rr  # noqa: E402

BOX = ".temp/coordinate-1798/"
OWNER = "MIM:0000963"
HOLD = "ffde678f2543c2e5d822dad6cdc206f06fb2cab9dff2aa0c9694b0e9eb538e7a"
TARGET = "fc4ef961ee31fc88114296b8bbd1069c2b366d846317cf5018792f954e874739"
REQUEST_SHA = "ed24dd12ddf67e5eb10db9e4ac1a50de491babe1a5bc84f43a8e521cc59b8b70"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(obj):
    return sha(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def table(raw):
    return csv.DictReader(
        (line for line in io.StringIO(raw.decode()) if not line.startswith("#")), delimiter="\t"
    )


def source_views(raw, payload, selected):
    solutions = json.loads(raw["solutions"])
    detailed = json.loads(raw["media_detailed"])
    compound = json.loads(raw["compounds"])["4"]
    require(
        compound["compound_id"] == 4
        and compound["compound"] == "Distilled water"
        and digest(compound) == payload["catalogue_row_sha256"],
        "catalogue spelling or identity differs",
    )
    originals = {}
    for sid, parent in solutions.items():
        require(sid == str(parent["id"]), "different parent ID")
        for index, row in enumerate(parent.get("recipe", []), 1):
            if row.get("compound_id") == 4:
                key = f"mediadive.solution:{sid}#recipe/{index}"
                require(
                    key not in originals
                    and row["compound"] == "Distilled water"
                    and row["optional"] == 0,
                    "nonliteral, optional or duplicate water row",
                )
                originals[key] = (parent, row)
    copies = defaultdict(list)
    flags = defaultdict(set)
    selected_media = set()
    names = set()
    for mid, medium in detailed.items():
        medium_digest = None
        components = medium.get("solutions", [])
        for j, sub in enumerate(components):
            for i, row in enumerate(sub.get("recipe", []), 1):
                key = f"mediadive.solution:{sub['id']}#recipe/{i}"
                if row.get("compound_id") != 4 and key not in originals:
                    continue
                require(key in originals, "orphan embedded source row")
                parent, original = originals[key]
                require(
                    original == row and parent.get("steps") == sub.get("steps"),
                    "changed ingredient or parent steps in embedded view",
                )
                if medium_digest is None:
                    medium_digest = digest(medium)
                copies[key].append([mid, j, medium_digest])
                if (row.get("condition") or "").strip() or (row.get("attribute") or "").strip():
                    flags[key].add("ingredient")
                if any(p.get(k) for p in (parent, sub) for k in ("steps", "equipment")):
                    flags[key].add("parent")
                if (medium["medium"].get("description") or "").strip() or any(
                    (other.get("steps") or other.get("equipment"))
                    for n, other in enumerate(components)
                    if n != j
                ):
                    flags[key].add("medium")
                if key in selected:
                    require(
                        sub["name"] == parent["name"] and sub["recipe"] == parent["recipe"],
                        "selected parent identity differs in second view",
                    )
                    require(
                        any(
                            type(other.get("compound_id")) is int
                            and other["compound_id"] != 4
                            and other.get("compound")
                            for other in parent["recipe"]
                        ),
                        "water is not a constituent of a multi-ingredient preparation",
                    )
                    names.update((parent["name"], medium["medium"]["name"]))
                    selected_media.add(mid)
    require(
        set(copies) == set(originals) and {key for key in originals if not flags[key]} == selected,
        "selected set or complement differs from direct raw qualifier screening",
    )
    observed = []
    for key, (parent, row) in sorted(originals.items()):
        context = {"original_solution_sha256": digest(parent), "medium_copies": sorted(copies[key])}
        observed.append(
            {
                "coordinate": key,
                "source_context_sha256": digest(context),
                "source_row_sha256": digest(row),
                "medium_detail_copies": len(copies[key]),
                "scope": "SELECTED" if key in selected else "OPEN",
            }
        )
    require(
        observed == payload["coverage"],
        "native position, digest, scope or embedded readback differs",
    )
    counts = Counter(
        next((kind for kind in ("ingredient", "parent", "medium") if kind in flags[key]), "clear")
        for key in originals
    )
    require(
        counts == {"ingredient": 9, "parent": 2895, "medium": 936, "clear": 118},
        "different context counts",
    )
    # Inspect water-quality phrases without exporting recipe payloads or organism names.
    spelling = re.compile(
        r"(?:artificial\s+sea\s*water|sea\s*water|double[- ]distilled|de[- ]?ioni[sz]ed|deminerali[sz]ed|tap water|ultrapure|sterile water|distilled water)",
        re.I,
    )
    title_terms = Counter(term.casefold() for title in names for term in spelling.findall(title))
    return {
        "originals": len(originals),
        "selected": len(selected),
        "open": len(originals) - len(selected),
        "detail_copies": sum(map(len, copies.values())),
        "selected_copies": sum(len(copies[k]) for k in selected),
        "selected_media": len(selected_media),
        "context": dict(counts),
        "water_terms_in_enclosing_titles": dict(title_terms),
        "title_set_sha256": digest(sorted(names)),
    }


def owner_scope(raw, payload, source):
    owner = yaml.safe_load(raw["owner"])
    rejected = {
        s["synonym_text"].casefold()
        for s in owner["synonyms"]
        if s["synonym_type"] == "REJECTED_LABEL"
    }
    require(
        owner["mim_id"] == OWNER
        and owner["preferred_term"] == "Distilled water"
        and owner["ingredient_type"] == "SINGLE_INGREDIENT"
        and {"double distilled water", "tap water", "demineralized water"} <= rejected,
        "incorrect material owner or water quality constraints",
    )
    registry = [r for r in table(raw["registry"]) if r["mim_id"] == OWNER]
    require(
        len(registry) == 1
        and registry[0]["status"] == "active"
        and registry[0]["label_at_minting"] == "Distilled water"
        and not registry[0]["replaced_by"]
        and not any(r["mim_id"] == OWNER for r in table(raw["lifecycle"])),
        "permanent owner is not active",
    )
    ledger = json.loads(raw["mapping_review"])
    decision = ledger["decisions"][1077]
    row = list(table(raw["canonical"]))[1077]
    require(
        decision["source_position"] == 1078
        and decision["disposition"] == "WITHHOLD"
        and decision["owner_record"] == source["owner"]["path"]
        and decision["row_sha256"] == digest(row) == HOLD
        and (row["subject_id"], row["predicate_id"], row["object_id"])
        == (OWNER, "skos:exactMatch", "CHEBI:15377"),
        "wrong canonical claim or disposition",
    )
    with tarfile.open(fileobj=io.BytesIO(raw["archive"]), mode="r:gz") as archive:

        def member(name):
            item = archive.getmember(name)
            require(item.isfile(), "unexpected archive member")
            return archive.extractfile(item).read()

        votes = [
            r for r in table(member("mapping-dispositions.tsv")) if r["source_position"] == "1078"
        ]
        require(
            len(votes) == 1
            and votes[0]["row_sha256"] == HOLD
            and votes[0]["disposition"] == "WITHHOLD",
            "archive lost source hold",
        )
        for name, expected in (
            ("ingredient_mappings.sssom.tsv", 0),
            ("withheld_mappings.sssom.tsv", 1),
        ):
            require(
                sum(
                    r["subject_id"] == OWNER
                    and r["predicate_id"] == "skos:exactMatch"
                    and r["object_id"] == "CHEBI:15377"
                    for r in table(member(name))
                )
                == expected,
                "changed archive partition",
            )
    require(
        payload["final_mapping"]["owner_assertions"]
        == [
            {
                "disposition": "WITHHOLD",
                "object": "CHEBI:15377",
                "position": 1078,
                "predicate": "skos:exactMatch",
                "sha256": HOLD,
            }
        ],
        "changed inspected external obligation",
    )


def inspect():
    request_raw = (ROOT / (BOX + "full-request.json")).read_bytes()
    require(sha(request_raw) == REQUEST_SHA, "different cohort request")
    request = json.loads(request_raw)
    inspection = json.loads((ROOT / (BOX + "full-inspection.json")).read_bytes())
    (target,) = inspection["targets"]
    (payload,) = inspection["payloads"]
    refs = request["sources"]
    raw = {role: rr.read_bytes(ROOT, ref["path"]) for role, ref in refs.items()}
    require(
        all(sha(raw[k]) == v["sha256"] for k, v in refs.items())
        and inspection["inputs"] == {r["path"]: r["sha256"] for r in refs.values()},
        "source input drift",
    )
    require(
        target["semantic_digest"]["sha256"] == digest(payload) == TARGET
        and payload["source_id"] == request["source_id"] == "mediadive.ingredient:4"
        and payload["owner_id"] == request["owner_id"] == OWNER
        and request["remainder"] == "OPEN",
        "different native scope",
    )
    selected = request["selected_coordinates"]
    require(
        selected == sorted(set(selected)) and len(selected) == 118 and payload["sources"] == refs,
        "different selected set",
    )
    summary = source_views(raw, payload, set(selected))
    owner_scope(raw, payload, refs)
    return inspection, refs, summary


def save(inspection, refs, summary, finished):
    require(
        summary["selected_copies"] == 120
        and summary["selected_media"] == 116
        and summary["water_terms_in_enclosing_titles"] == {"artificial seawater": 1}
        and summary["title_set_sha256"]
        == "ab35c7c33f5570f3e7fa816da3e03528bfb883db94fd3d269025337200fff52b",
        "enclosing titles or population changed; review again",
    )
    (target,) = inspection["targets"]
    tid = target["target_id"]
    source = rr.inspect_source(ROOT, [target], inspection["inputs"])["source"]
    require(
        {i["path"]: i["sha256"] for i in source["inputs"]} == inspection["inputs"],
        "native inspector reopened different evidence",
    )
    observations = [
        (
            "solutions",
            "primary_source",
            "compound_id=4, 118 listed solution ID and recipe-index pairs",
            "The full unembedded water rows say Distilled water, have no ingredient attribute or condition at the selected positions, and each names one constituent alongside other identified ingredients. The parent solutions at these positions have no preparation or equipment qualifier.",
        ),
        (
            "media_detailed",
            "primary_source",
            "All embedded solution and medium contexts for compound_id=4",
            "The 120 copies in 116 media preserve each selected parent name, complete ordered ingredient list and water row. One enclosing formulation mentions artificial seawater. Its parent has multiple ingredients and its original constituent still says Distilled water. The remaining qualified positions stay open.",
        ),
        (
            "compounds",
            "database",
            "original catalogue key 4",
            "The provider catalogue itself labels compound 4 as Distilled water. The material wording is stronger evidence than a generic water synonym or molecular identifier.",
        ),
        (
            "owner",
            "record_content",
            "MIM:0000963 preferred term, preparation-specific rejected labels and scope notes",
            "The owner names the distilled preparation and rejects tap, demineralized and double-distilled water as equivalent labels. Its CHEBI chemistry field describes molecular water. The proposed occurrence decision requires none of those alternative preparations.",
        ),
        (
            "registry",
            "record_content",
            "MIM:0000963",
            "The registry has a single active permanent owner minted for Distilled water, with no replacement.",
        ),
        (
            "lifecycle",
            "record_content",
            "events for MIM:0000963",
            "No lifecycle event redirects this permanent ingredient owner.",
        ),
        (
            "canonical",
            "record_content",
            "canonical row 1078",
            "The complete row associates this owner with CHEBI:15377 through skos:exactMatch. Its full-row SHA-256 is ffde678f2543c2e5d822dad6cdc206f06fb2cab9dff2aa0c9694b0e9eb538e7a.",
        ),
        (
            "mapping_review",
            "record_content",
            "decisions[1077]",
            "The final row-level review binds the same complete row at source position 1078 to the distilled-water owner and explicitly withholds it.",
        ),
        (
            "archive",
            "record_content",
            "mapping-dispositions.tsv row 1078 and both partitioned SSSOM tables",
            "I reopened the original archive, found the exact reviewed row in the withheld table and disposition ledger, and found no corresponding assertion in the supported partition.",
        ),
    ]
    evidence = [
        {
            "evidence_id": k,
            "kind": kind,
            "reference": refs[k]["path"],
            "locator": loc,
            "snapshot_sha256": refs[k]["sha256"],
            "support": "supports",
            "accessed_at": finished,
            "summary": detail,
        }
        for k, kind, loc, detail in observations
    ]
    keys = [v[0] for v in observations]
    checks = [
        (
            "scoped",
            "Independently rebuild the selected set from all original and embedded contexts",
            ["solutions", "media_detailed", "compounds"],
            "The inspected target contains exactly the 118 selected source coordinates. The 3,840 complementary coordinates comprise 9 with ingredient attributes or conditions, 2,895 with parent instructions or equipment, and 936 with further medium context. Every one remains OPEN.",
        ),
        (
            "denotation",
            "Check constituent identity and water preparation scope",
            ["compounds", "solutions", "media_detailed", "owner", "registry", "lifecycle"],
            "The source and permanent owner name the same distilled preparation. Composite titles describe the enclosing formulation. Each selected water entry is a separately identified constituent.",
        ),
        (
            "external",
            "Test that the reviewed archive keeps the external claim withheld",
            ["canonical", "mapping_review", "archive"],
            "All three records agree on the explicit WITHHOLD at position 1078; the supported table has no such exact assertion.",
        ),
    ]
    dims = [
        (
            "source_identity_scope",
            "listed_source_coordinates",
            "Only the source-row positions in this native digest.",
        ),
        ("source_remainder", "OPEN", "All unselected source positions retain their open status."),
        (
            "external_mapping_effect",
            "preserve_selected_archive",
            "Preserve the external exact-match disposition in the reviewed archive.",
        ),
        (
            "source_identity_disposition",
            "same_material",
            "The constituent at each selected position denotes the named distilled-water preparation.",
        ),
    ]
    rid = finished.replace(":", "").replace("-", "") + "-distilled-water-coordinate-skeptic"
    report = {
        "schema_version": "1.0.0",
        "review_id": rid,
        "repository": "CultureBotAI/MediaIngredientMech",
        "kind": "record",
        "title": "Independent review of the distilled-water constituent at 118 MediaDive coordinates",
        "started_at": "2026-12-09T08:30:00Z",
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex /root/release_state, coordinate material skeptic",
            "kind": "agent",
            "independence": "independent",
            "independence_basis": "I previously investigated the broad source-owner and external hold. I did not select these 118 coordinates, author their proposal or exporter, or conduct the primary review. I reconstructed every coordinate and context from both original provider files with a separate implementation and reopened the owner's evidence and archive.",
        },
        "skill": "lbnl-mech-record-review, bounded primary-source material identity review",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "Support use of MIM:0000963 for the constituent at the 118 listed coordinates.",
        "summary": "Independent enumeration of 3,958 original positions and 6,779 embedded copies reproduced the selected and open populations. The literal source wording, persistence across both views and active named MIM record support the selected 118 positions.",
        "source": source,
        "scope": {
            "description": "Distilled-water ingredient identity at 118 enumerated coordinates in the original MediaDive solutions.",
            "selection": target["selector"],
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": [tid],
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": k,
                "name": title,
                "required": True,
                "status": "passed",
                "target_ids": [tid],
                "evidence_ids": ids,
                "summary": detail,
            }
            for k, title, ids, detail in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "identity",
                "topic": "Identity of the explicitly named constituent",
                "outcome": "supported",
                "target_ids": [tid],
                "evidence_ids": keys,
                "dimensions": [
                    {"name": name, "value": val, "definition": ex, "evidence_ids": keys}
                    for name, val, ex in dims
                ],
                "summary": "Apply the permanent MIM owner to these 118 source coordinates only. Keep 3,840 original positions open and the package's exact ChEBI mapping withheld.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "Only the listed coordinates and the frozen source versions were assessed. No water-quality measurement, chemical equivalence, source-wide assignment, change to the enclosing formulation, graph release or production publication is authorized."
        ],
        "links": [
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1798",
            "https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1988",
        ],
    }
    schema = ROOT / "schema/record_review.yaml"
    relative = f"{rr.REPORT_ROOT}/{rid}/review.yaml"
    if not (ROOT / relative).exists():
        rr.save_review(ROOT, report, schema)
    require(
        rr.read_review(ROOT, relative, schema) == report,
        "original saved skeptical review readback differs",
    )
    print(
        json.dumps(
            {
                "path": relative,
                "sha256": rr.file_sha256(ROOT, relative),
                "markdown_sha256": rr.file_sha256(ROOT, str(Path(relative).with_name("review.md"))),
                "target_id": tid,
                "assessment_id": "disposition",
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--finished-at", help="Save the completed assessment at its actual UTC completion time"
    )
    args = parser.parse_args()
    inspection, refs, summary = inspect()
    if args.finished_at:
        save(inspection, refs, summary, args.finished_at)
    else:
        print(json.dumps(summary, sort_keys=True))
