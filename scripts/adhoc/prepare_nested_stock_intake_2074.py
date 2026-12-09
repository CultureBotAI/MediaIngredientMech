"""Prepare one occurrence-bound material intake for KG-Microbe #2074 (2026-12-09).

Inputs: frozen provider triplet, native nested-position audit, real KG census,
two paired December MIM assets, two native stock reviews and original Git blobs.
Output: reproducible, identifier/hash-only JSON, with no ingredient-graph grant.
"""

import argparse
import csv
import io
import json
import sys
import tarfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import yaml
from prioritize_withheld_mediadive_endpoints import capture, mapping_rows
from rank_nested_mediadive_materials import PINS, ROOT, encoded, provider_uri, require, sha

from mediaingredientmech.identity_projection import revision_files
from mediaingredientmech.stable_ids import LIFECYCLE_PATH, REGISTRY_PATH, parse_registry

sys.path.insert(0, str(ROOT / "scripts"))
import record_review as native


@dataclass(frozen=True)
class Stock:
    number: int
    owner: str
    owner_sha: str
    positions: int
    definition_copies: int
    reviews: dict
    review_evidence: dict
    homonyms: tuple[int, ...] = ()
    embedded_references: int | None = None
    reference_parents: int | None = None
    review_source_revisions: dict[str, str] | None = None
    external_mapping_commitments: tuple[dict, ...] = ()
    source_id_only: bool = False

    @property
    def source_id(self):
        return f"mediadive.solution:{self.number}"


REVISION = "783620bbf7b891aca8e849891b40f255c98f6e98"
COMPANION_REVISION = "3d44f8229e58e9d35783473b71ba2435095e088a"
WOLIN_OWNER_SHA = "4144014788e64526a4f17239854549a54e2a8002904a8faf7bc4e2b574446b37"
WOLIN = Stock(
    number=5980,
    owner="MIM:0002997",
    owner_sha=WOLIN_OWNER_SHA,
    positions=308,
    definition_copies=308,
    reviews={
        "primary": (
            "a1b63da1bf4fc0599e66a5d7ee7c43c2269775a7",
            "20261209T161914Z-mediadive-solution-5980-owner",
            "08c12609ca6d92e8f1a48b592f0193c8c6564ea703ff9e359da97b505b66ea40",
            "26eda19eed44ab500573fb380fded59fc7a0bd556659d0a192ddb0b23ffa5129",
        ),
        "skeptic": (
            "6bbd0b69f515e9311600a5b84fd198cac40cd9a8",
            "20261209T162601Z-mediadive-5980-stock-skeptic",
            "75604ee40064183e29f828d474dbfe662b6aa2f28ff4155bfd3141939539fd9a",
            "6cbc61b43a4e532526837f1bb48e3048782d736421b313644086256ebcf61ae7",
        ),
    },
    review_evidence={
        "primary": {
            "provider": PINS["solutions"],
            "native": WOLIN_OWNER_SHA,
            "registry": PINS["companion"],
            "producer": PINS["audit"],
            "gate": PINS["census"],
        },
        "skeptic": {
            "provider": PINS["solutions"],
            "second-view": PINS["media_detailed"],
            "owner": WOLIN_OWNER_SHA,
            "register": PINS["companion"],
            "alternatives": PINS["solutions"],
        },
    },
)
KEY = WOLIN.source_id  # Original entry point for the 5980 intake.
SELENITE_OWNER_SHA = "228b46221d1d039a00feee7ed3e78dc526a2cad36f7858bb9f776192e11410c6"
JCM_EVIDENCE = {
    "jcm431": "7fd2ade8460cf30b9611f7bb474ee2d8133d7bf54631c22345fb52e07366ac32",
    "jcm852": "442a790157a6d9ddc061611a31f6cf52b38b3766f2960085acedf1bd475cf62a",
}
SELENITE_TUNGSTATE = Stock(
    number=777,
    owner="MIM:0003232",
    owner_sha=SELENITE_OWNER_SHA,
    positions=178,
    definition_copies=179,
    embedded_references=179,
    homonyms=(777, 1725, 1915, 2804, 3177, 4172, 5543),
    reviews={
        "primary": (
            "55f883987e71310bf8c4af832036b0d482519a38",
            "20261209T171500Z-mediadive-stock-777-source-identity",
            "0a7d08061934a798d57149a6040bbdcde39693bb6d021cfc981aed5281854281",
            "c5e36804275c7b59918cc3ea2504e23e10421677f3d528658f06ce3df92bc398",
        ),
        "skeptic": (
            "d0bde7d3112cb526459bf2af0208f8526046021d",
            "20261209T172030Z-mediadive-777-stock-skeptic",
            "b2c925c8ef39489cf26ed02087d958c8cab8a45cecabec71e4dd7747f55a7bf4",
            "073e8de95119d9057a24150f6ea03733173fc612c56b8a248ac61c0793d4014b",
        ),
    },
    review_evidence={
        "primary": {
            "original": PINS["solutions"],
            "embedded": PINS["media_detailed"],
            "native": SELENITE_OWNER_SHA,
            "registry": PINS["companion"],
            **JCM_EVIDENCE,
            "producer": PINS["audit"],
            "candidate": "c993215c4e12e12eb91d4ac630f1f4dbe66ce64646ade06eeac8bf613757f9b8",
        },
        "skeptic": {
            "solutions": PINS["solutions"],
            "second-view": PINS["media_detailed"],
            "native-audit": PINS["audit"],
            "owner": SELENITE_OWNER_SHA,
            "registry": PINS["companion"],
            **JCM_EVIDENCE,
        },
    },
)
MODIFIED_WOLIN_OWNER_SHA = "fc76866fea7b95fa4d08b056926166186610dcc30e30d101f8d08d37c38f5e4b"
MODIFIED_WOLIN = Stock(
    number=241,
    owner="MIM:0002999",
    owner_sha=MODIFIED_WOLIN_OWNER_SHA,
    positions=170,
    definition_copies=169,
    embedded_references=182,
    reference_parents=169,
    homonyms=(241,),
    reviews={
        "primary": (
            "a45114d7534a41049eacb47714ca9505861a2497",
            "20261209T174500Z-mediadive-stock-241-primary",
            "3498560ed64c07df24b1fc3edcfd39674c9a9561e06878b89d7e7446e1761a89",
            "d32302f1e4e6f0a717f48087fa85fbe160788f39018a2467a6cd6d0a16f34dd1",
        ),
        "skeptic": (
            "369cdbf5aa22f97a56c0b114439c62994bbf635d",
            "20261209T175121Z-mediadive-stock-241-skeptic",
            "fcfde151d1d6da6dec136995fd2d51561a3a4243527b51226ab0d98ae1b142fb",
            "8edcaa5d0ffdfa5ae1a360cdfdfecbb0be09edcfab0f65fcfcdfc914a5a1ed76",
        ),
    },
    review_source_revisions={
        "primary": "d0bde7d3112cb526459bf2af0208f8526046021d",
        "skeptic": "a45114d7534a41049eacb47714ca9505861a2497",
    },
    review_evidence={
        "primary": {
            "original": PINS["solutions"],
            "embedded": PINS["media_detailed"],
            "audit": PINS["audit"],
            "owner": MODIFIED_WOLIN_OWNER_SHA,
            "register": PINS["companion"],
            "inventory": "b8d1c705829f69aba249d171a77d699235fc0f40f7f626586404086deaf556ef",
            "canary": "2b88e8f60e7403a8ab72ccee03101c73bf19a5dc3c14113ac4134356d9311e2d",
            "result": "24d1e38cf26376e680ae2af02688905ca57aafe60e4ffba91152082477e15ba2",
        },
        "skeptic": {
            "source": PINS["solutions"],
            "embedded": PINS["media_detailed"],
            "audit": PINS["audit"],
            "owner": MODIFIED_WOLIN_OWNER_SHA,
            "second-stock": "72b1645ea0b6e07002603249a9d7bc70c3807a6b94870ca4120467510e72eb73",
            "registry": PINS["companion"],
        },
    },
)
TRACE_SL10_OWNER_SHA = "f027dd33ff5f061453b3bd0557d456a32a239eb11c23aba4732c66684e8ccc62"
TRACE_SL10 = Stock(
    number=4178,
    owner="MIM:0002523",
    owner_sha=TRACE_SL10_OWNER_SHA,
    positions=21,
    definition_copies=21,
    embedded_references=21,
    reference_parents=21,
    homonyms=(595, 2243, 2996, 3527, 4178),
    source_id_only=True,
    external_mapping_commitments=(
        {
            "source_position": 2826,
            "row_sha256": "017b1b545de5f9520de357d2d0a51138395a95d2bf874b41c58fc4744c136a42",
            "predicate_id": "skos:closeMatch",
            "object_id": "NCIT:C896",
            "disposition": "WITHHOLD",
        },
        {
            "source_position": 2827,
            "row_sha256": "472f18436b319321c8d0e73ccf4a294e7610d86725e19cf8f5d41b3566784fac",
            "predicate_id": "skos:exactMatch",
            "object_id": "kgmicrobe.ingredient:trace_element_solution_sl-10",
            "disposition": "SUPPORTED",
        },
    ),
    reviews={
        "primary": (
            "c572f83c96e11dae2c18f7e1715bb6aac9b85393",
            "20261209T233742Z-mediadive-stock-4178-primary",
            "f1b23c6b08bea3346e1f04949e0ad7ab13ef6fcd37abe5b6d0bc014b1e532718",
            "0c80228f31f6390d0b50ed43826a996c0d67133fb514e65c48af1b9736633978",
        ),
        "skeptic": (
            "91aefb606525ae986631f37c5c353f89448ddbb6",
            "20261209T233342Z-mediadive-stock-4178-skeptic",
            "5d76f302e1f009f1ab188f7368e4f8506d88a050dfe6091a7664dc9926f9944a",
            "9e577385b28d5b55747b1277cb129bf4dd408c9af3d8e6be383731f67c79da6b",
        ),
    },
    review_source_revisions={
        "primary": "9fc69b60765625d756cf90be8e7c7f19b2fea9ff",
        "skeptic": "ec393267cef930967e707d81b0b9c9bf11498bd6",
    },
    review_evidence={
        "primary": {
            "original": PINS["solutions"],
            "owner": TRACE_SL10_OWNER_SHA,
            "paired": PINS["companion"],
            "inventory": "347b03eddd486c3fa35f3ea5163cad03336f2f528b113f10908c10aeca80e573",
            "v6": "1d876a4398c531a08a0bcc28422c13efbcf8096cd787da4dcb7ae417da71ed5b",
            "receipt": "1855a99c00bbc394510617943bb6ad8e8633f356b9e838c58a20cbd322cd233b",
            "answer": "7ff39e9aa85e22458aa064cf247d12fc214877cf42530e0fa2cc79bc366584bf",
        },
        "skeptic": {
            "source": PINS["solutions"],
            "embedded": PINS["media_detailed"],
            "audit": PINS["audit"],
            "v6": "1d876a4398c531a08a0bcc28422c13efbcf8096cd787da4dcb7ae417da71ed5b",
            "owner": TRACE_SL10_OWNER_SHA,
            "curation": "c440675ed940726240b94ea04e0563e6496bbff33da7023fd620b3e623276d9a",
            "companion": PINS["companion"],
            "release": PINS["sssom"],
            "closure": "1855a99c00bbc394510617943bb6ad8e8633f356b9e838c58a20cbd322cd233b",
        },
    },
)
STOCKS = {stock.number: stock for stock in (WOLIN, SELENITE_TUNGSTATE, MODIFIED_WOLIN, TRACE_SL10)}


def committed_external_rows(archive, stock):
    """Bind the pre-existing decisions and recompute both physical full-row hashes."""
    expected = list(stock.external_mapping_commitments)
    ledger = [
        r
        for r in mapping_rows(archive, "mapping-dispositions.tsv")
        if r["subject_id"] == stock.owner
    ]
    commitments = [
        {
            "source_position": int(r["source_position"]),
            **{key: r[key] for key in ("row_sha256", "predicate_id", "object_id", "disposition")},
        }
        for r in ledger
    ]
    require(commitments == expected, "Existing external mapping commitments differ")
    for member, disposition in (
        ("ingredient_mappings.sssom.tsv", "SUPPORTED"),
        ("withheld_mappings.sssom.tsv", "WITHHOLD"),
    ):
        rows = [r for r in mapping_rows(archive, member) if r["subject_id"] == stock.owner]
        selected = [r for r in expected if r["disposition"] == disposition]
        require(
            len(rows) == len(selected)
            and sorted((sha(encoded(r)), r["predicate_id"], r["object_id"]) for r in rows)
            == sorted((r["row_sha256"], r["predicate_id"], r["object_id"]) for r in selected),
            "Physical external mapping partition differs",
        )
    return commitments


def complete_pdf_source(record, stock, source_name):
    """4178 uses an explicit whole-stock PDF citation, with no rejected preferred title."""
    require(
        stock.number == 4178
        and stock.owner == "MIM:0002523"
        and stock.owner_sha == TRACE_SL10_OWNER_SHA
        and record["preferred_term"] == source_name,
        "Different source-only stock selection",
    )
    assertion = record["component_assertion"]
    require(
        assertion["method"] == "RECIPE_TRANSCRIPTION"
        and assertion["completeness"] == "COMPLETE"
        and len(
            [
                e
                for e in assertion["evidence"]
                if e.get("evidence_type") == "RECIPE_SOURCE"
                and e.get("source") == "https://mediadive.dsmz.de/download/solution/4178/pdf"
                and e.get("source_record") == "DSMZ solution 4178 Trace element solution SL-10"
            ]
        )
        == 1,
        "Missing exact complete whole-stock provider PDF citation",
    )


def original_positions(directory, stock=WOLIN):
    catalogue, media, solutions = (
        json.loads(capture(directory / f"{key}.json", key, PINS))
        for key in ("catalogue", "media_detailed", "solutions")
    )
    definition = solutions[str(stock.number)]
    require(
        type(definition["id"]) is int and definition["id"] == stock.number, "Wrong child definition"
    )
    if stock.homonyms:
        same_name = sorted(
            int(key) for key, value in solutions.items() if value.get("name") == definition["name"]
        )
        require(tuple(same_name) == stock.homonyms, "Different same-name stock definitions")
    positions = {}
    mentions = 0
    parents = set()
    copies = 0
    for entry in catalogue["data"]:
        for embedded in media[str(entry["id"])].get("solutions", []):
            parent = str(embedded["id"])
            original = solutions[parent]
            parents.add(parent)
            if "recipe" not in embedded and "steps" not in embedded:
                continue
            require(encoded(embedded) == encoded(original), "Embedded and standalone parent differ")
            copies += parent == str(stock.number)
            for pos, row in enumerate(embedded.get("recipe") or [], 1):
                if row.get("solution_id") == stock.number:
                    locator = f"mediadive.solution:{parent}#recipe/{pos}"
                    mentions += 1
                    positions[locator] = encoded(row)
    standalone = {
        f"mediadive.solution:{parent}#recipe/{pos}": encoded(row)
        for parent in parents
        for pos, row in enumerate(solutions[parent].get("recipe") or [], 1)
        if row.get("solution_id") == stock.number
    }
    require(
        len(positions) == stock.positions
        and copies == stock.definition_copies
        and standalone == positions,
        "Nested source scope differs",
    )
    require(
        stock.embedded_references is None or mentions == stock.embedded_references,
        "Different embedded reference count",
    )
    if stock.reference_parents is not None:
        require(
            len({locator.split("#", 1)[0] for locator in positions}) == stock.reference_parents,
            "Different distinct reference parent count",
        )
    return definition, positions


def bind_coordinate(locator, raw_row, entry, stock_name, stock=WOLIN):
    row = json.loads(raw_row)
    require(
        type(row.get("solution_id")) is int
        and row["solution_id"] == stock.number
        and row.get("compound_id") is None
        and row.get("solution") == stock_name
        and entry["source_assertion_id"] == locator
        and entry["retained_identifier"] == stock.source_id
        and entry["source_input_sha256"] == PINS["solutions"]
        and entry["disposition"] == "native_reference_retained"
        and entry["child_status"] == "present"
        and entry["source_record"].encode() == raw_row
        and entry["source_record_sha256"] == sha(raw_row),
        "Original nested material role, location, row or retained recipe identity differs",
    )
    return {
        "coordinate_sha256": sha(locator.encode()),
        "source_record_sha256": sha(raw_row),
        "native_audit_row_sha256": sha(encoded(entry)),
    }


def retained_positions(ledger, census, positions, stock=WOLIN):
    scope = json.loads(capture(census, "census", PINS))["mediadive_nested_solutions"]
    reader = csv.DictReader(
        io.StringIO(capture(ledger, "audit", PINS).decode()), delimiter="\t", quoting=csv.QUOTE_NONE
    )
    entries = {}
    for row in reader:
        locator = row["source_assertion_id"]
        require(locator not in entries, "Duplicate nested source coordinate in the native audit")
        entries[locator] = row
    counts = Counter(row["retained_identifier"] for row in entries.values())
    selected = {
        loc: row for loc, row in entries.items() if row["retained_identifier"] == stock.source_id
    }
    require(
        len(entries) == scope["occurrences"] == 4821
        and counts == scope["occurrences_by_source_solution"]
        and len(counts) == 1960
        and counts[stock.source_id] == len(positions) == stock.positions
        and selected.keys() == positions.keys()
        and scope["reviewed_whole_material_occurrences"] == 0,
        "Incomplete native nested census",
    )
    return selected


def stock_owner(companion, external, stock=WOLIN, source_name=None):
    sssom = capture(external, "sssom", PINS)
    with tarfile.open(fileobj=io.BytesIO(capture(companion, "companion", PINS)), mode="r:gz") as ar:
        meta = json.load(ar.extractfile("manifest.json"))
        require(
            meta["source_revision"] == COMPANION_REVISION
            and meta["sssom_package_sha256"] == sha(sssom)
            and ar.extractfile("mim-reviewed-sssom.tar.gz").read() == sssom,
            "MIM pair differs",
        )
        (owner,) = (
            r for r in mapping_rows(ar, "registered-identities.tsv") if r["mim_id"] == stock.owner
        )
        (node,) = (r for r in mapping_rows(ar, "mim_nodes.tsv") if r["id"] == stock.owner)
    with tarfile.open(fileobj=io.BytesIO(sssom), mode="r:gz") as ar:
        if stock.external_mapping_commitments:
            commitments = committed_external_rows(ar, stock)
        else:
            commitments = []
            for member in (
                "mapping-dispositions.tsv",
                "ingredient_mappings.sssom.tsv",
                "withheld_mappings.sssom.tsv",
            ):
                require(
                    all(r["subject_id"] != stock.owner for r in mapping_rows(ar, member)),
                    "New external assertion",
                )
    path = owner["source_record"]
    registry, lifecycle = str(REGISTRY_PATH), str(LIFECYCLE_PATH)
    inputs = [path, registry, lifecycle]
    blobs = revision_files(ROOT, REVISION, inputs)
    require(
        revision_files(ROOT, COMPANION_REVISION, inputs) == blobs,
        "Package and reviewed source differ",
    )
    require(
        sha(blobs[registry]) == meta["registry_sha256"]
        and sha(blobs[lifecycle]) == meta["lifecycle_sha256"],
        "Original MIM identity ledgers differ",
    )
    states = parse_registry(blobs[registry], blobs[lifecycle]).states
    require(
        states[stock.owner] == ("active", "")
        and owner["ingredient_node"] == "true"
        and owner["registry_status"] == "active"
        and not owner["replaced_by"]
        and owner["supported_sssom_rows"]
        == str(sum(r["disposition"] == "SUPPORTED" for r in commitments))
        and owner["withheld_sssom_rows"]
        == str(sum(r["disposition"] == "WITHHOLD" for r in commitments))
        and sha(blobs[path]) == owner["owner_sha256"] == stock.owner_sha,
        "Frozen owner differs",
    )
    record = yaml.safe_load(blobs[path])
    require(
        record["mim_id"] == stock.owner
        and node["source_record"] == path
        and node["name"] == record["preferred_term"]
        and record["mapping_status"] == owner["mapping_status"] == "MAPPED"
        and record["ingredient_type"]
        == owner["ingredient_type"]
        == node["ingredient_type"]
        == "STOCK_SOLUTION",
        "Native whole-stock identity differs",
    )
    if stock.source_id_only:
        complete_pdf_source(record, stock, source_name)
    else:
        for field in ("component_assertion", "ontology_mapping"):
            require(
                any(
                    provider_uri(e.get("source")) == stock.source_id
                    for e in record[field]["evidence"]
                ),
                f"Missing explicit {field} supplier link",
            )
    if stock.homonyms and not stock.source_id_only:
        require(
            any(
                s.get("synonym_text") == source_name and s.get("synonym_type") == "REJECTED_LABEL"
                for s in record["synonyms"]
            )
            and any(
                e.get("evidence_type") == "RECIPE_SOURCE"
                and provider_uri(e.get("source")) == stock.source_id
                for e in record["component_assertion"]["evidence"]
            ),
            "Missing rejected generic label or specific recipe-source evidence",
        )
    result = {
        "mim_id": stock.owner,
        "path": path,
        "owner_sha256": stock.owner_sha,
        "registry_sha256": meta["registry_sha256"],
        "lifecycle_sha256": meta["lifecycle_sha256"],
        "declaration_sha256": sha(encoded(owner)),
        "ingredient_node_sha256": sha(encoded(node)),
        "reviewed_source_revision": REVISION,
        "companion_source_revision": COMPANION_REVISION,
        "ingredient_type": "STOCK_SOLUTION",
        "external_assertions": len(commitments),
    }
    if commitments:
        result["external_mapping_commitments"] = commitments
    return result


def scientific_reviews(owner, stock=WOLIN):
    reviewed = {}
    for role, (revision, name, ypin, mpin) in stock.reviews.items():
        prefix = f"reviews/structured/{name}/review"
        ypath, mpath = prefix + ".yaml", prefix + ".md"
        blobs = revision_files(ROOT, revision, [ypath, mpath])
        require(
            sha(blobs[ypath]) == ypin and sha(blobs[mpath]) == mpin, "Changed scientific review"
        )
        doc = native.parse_review_bundle(
            ypath, blobs[ypath], blobs[mpath], ROOT / "schema/record_review.yaml"
        )
        require(
            native.source_provenance(ROOT, doc)["status"] == "git_commit_verified",
            "Unverified native source",
        )
        (target,) = doc["targets"]
        (assessment,) = doc["assessments"]
        source_revision = (
            stock.review_source_revisions[role] if stock.review_source_revisions else REVISION
        )
        require(
            doc["scientific_review"] is True
            and doc["completion"] == "completed"
            and doc["verdict"] == "pass_with_limitations"
            and doc["source"]["git_revision"] == source_revision
            and target["path"] == owner["path"]
            and target["label"] == stock.owner
            and target["target_id"] == f"stock-{stock.number}"
            and assessment["outcome"] == "supported"
            and assessment["target_ids"] == [f"stock-{stock.number}"]
            and all(c["status"] == "passed" for c in doc["checks"] if c["required"])
            and {e["evidence_id"]: e["snapshot_sha256"] for e in doc["evidence"]}
            == stock.review_evidence[role],
            "Native scientific assessment or evidence differs",
        )
        independence = doc["reviewer"]["independence"]
        require(
            independence == ("self_review" if role == "primary" else "independent"),
            "Wrong scientific role",
        )
        reviewed[role] = {
            "review_id": name,
            "revision": revision,
            "yaml_sha256": ypin,
            "markdown_sha256": mpin,
            "assessment_id": assessment["assessment_id"],
            "target_id": target["target_id"],
            "independence": independence,
            "outcome": assessment["outcome"],
        }
        if stock.review_source_revisions:
            require(
                [item for item in doc["source"]["inputs"] if item["role"] == "target"]
                == [{"path": owner["path"], "sha256": stock.owner_sha, "role": "target"}],
                "Scientific review did not select the frozen permanent owner bytes",
            )
            reviewed[role]["source_revision"] = source_revision
    return reviewed


def prepare(args):
    stock = STOCKS[args.stock]
    definition, positions = original_positions(args.raw, stock)
    entries = retained_positions(args.ledger, args.census, positions, stock)
    owner = stock_owner(args.companion, args.sssom, stock, definition["name"])
    reviews = scientific_reviews(owner, stock)
    locators = sorted(entries)
    if args.canary:
        locators = locators[:1]
    rows = sorted(
        (
            bind_coordinate(loc, positions[loc], entries[loc], definition["name"], stock)
            for loc in locators
        ),
        key=lambda r: r["coordinate_sha256"],
    )
    require(len({r["coordinate_sha256"] for r in rows}) == len(rows), "Duplicate coordinate digest")
    packet = {
        "profile": "mediadive-nested-stock-intake-2074-v1",
        "selection": "canary" if args.canary else "complete",
        "source_id": stock.source_id,
        "source_definition_sha256": sha(encoded(definition)),
        "source_files_sha256": PINS,
        "owner": owner,
        "scientific_scope": "source_defined_whole_stock",
        "reviews": reviews,
        "candidate_role": "ingredient",
        "retained_native_role": "nested_recipe_reference",
        "original_cohort_positions": len(entries),
        "packet_positions": len(rows),
        "graph_positions_admitted": 0,
        "production_release_approval": False,
        "coordinates_sha256": sha(encoded(rows)),
        "coordinates": rows,
    }

    if stock.homonyms:
        packet["same_name_source_ids"] = [f"mediadive.solution:{n}" for n in stock.homonyms]
        packet["generic_label_disposition"] = (
            "SOURCE_ID_ONLY" if stock.source_id_only else "REJECTED_LABEL"
        )
    if stock.source_id_only and not args.canary:
        prior_path = getattr(args, "canary_receipt", None)
        require(prior_path is not None, "Reopen the persisted one-position stock canary first")
        first = sorted(entries)[0]
        one = [bind_coordinate(first, positions[first], entries[first], definition["name"], stock)]
        expected = {
            **packet,
            "selection": "canary",
            "packet_positions": 1,
            "coordinates": one,
            "coordinates_sha256": sha(encoded(one)),
        }
        require(json.loads(prior_path.read_bytes()) == expected, "Persisted stock canary differs")
    return packet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("raw", "ledger", "census", "companion", "sssom", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument(
        "--canary", action="store_true", help="Bind one original position through the same intake"
    )
    parser.add_argument(
        "--canary-receipt",
        type=Path,
        help="Persisted one-position receipt required before the 4178 full readback",
    )
    parser.add_argument(
        "--stock",
        type=int,
        choices=sorted(STOCKS),
        default=WOLIN.number,
        help="Select one independently reviewed provider stock by its original numeric ID",
    )
    args = parser.parse_args()
    raw = json.dumps(prepare(args), indent=2, sort_keys=True, ensure_ascii=False).encode() + b"\n"
    with args.out.open("xb") as stream:
        stream.write(raw)
    require(args.out.read_bytes() == raw, "Persisted intake differs")
    print(sha(raw))


if __name__ == "__main__":
    main()
