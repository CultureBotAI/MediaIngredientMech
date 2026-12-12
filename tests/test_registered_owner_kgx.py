"""Check registry completeness, source status, mapping partitions and physical replay."""

import hashlib

import pytest

from mediaingredientmech import inventory_categories as inventory
from mediaingredientmech.export import registered_owner_kgx as export
from mediaingredientmech.export import sssom_release_package as package
from mediaingredientmech.stable_ids import Lifecycle, Mint, Registry, StableIdError


def test_unmapped_owner_is_bound_to_its_published_git_blob():
    raw = b"native owner"
    objects = {"no-mapping.yaml": hashlib.sha1(b"blob 12\0native owner").hexdigest()}
    export.verify_blobs({"no-mapping.yaml": raw}, objects)
    with pytest.raises(ValueError, match="different selected Git blob"):
        export.verify_blobs({"no-mapping.yaml": b"changed owner"}, objects)


def test_owner_declarations_keep_rejection_distinct_from_lifecycle():
    identifiers = [f"MIM:{i:07d}" for i in range(1, 5)]
    registry = Registry(
        tuple(Mint(i, "at mint", "2026-11-08") for i in identifiers),
        (Lifecycle(identifiers[-1], "merged", identifiers[0], "2026-11-09T01:00:00Z", "fixture"),),
    )
    records = {
        identifier: {
            "mim_id": identifier,
            "preferred_term": "shared label",
            "mapping_status": status,
            "identifier": "unreviewed:external",
            "synonyms": ["unreviewed alias"],
        }
        for identifier, status in zip(
            identifiers[:3], ("MAPPED", "AMBIGUOUS", "REJECTED"), strict=True
        )
    }
    blobs = dict.fromkeys(records, b"source")
    records[identifiers[0]].update(
        ingredient_type="SINGLE_INGREDIENT",
        inventory_categories=[inventory.REACTION_CATEGORY],
        curation_history=[
            {
                "curator": "fixture",
                "timestamp": "2026-12-08T12:00:00Z",
                "action": inventory.REACTION_ACTION,
                inventory.EVIDENCE_FIELD: {
                    "category": inventory.REACTION_CATEGORY,
                    "source": "Rhea",
                    "source_role": "reaction_input",
                    "source_material_id": "CHEBI:123",
                    "source_evidence_sha256": "a" * 64,
                    "identity_evidence_sha256": "b" * 64,
                },
            }
        ],
    )
    counts = {identifiers[1]: {"WITHHOLD": 1}}
    nodes, table = export.owner_declarations(registry, records, blobs, counts)
    assert [n["id"] for n in nodes] == identifiers[:2]
    assert all(n["name"] == "shared label" and n["category"] == "biolink:NamedThing" for n in nodes)
    assert all(
        set(n)
        == {
            "id",
            "name",
            "category",
            "provided_by",
            "node_kind",
            "source_record",
            "ingredient_type",
            export.INVENTORY_FIELD,
        }
        for n in nodes
    )
    assert (
        nodes[0][export.INVENTORY_FIELD]
        == table[0][export.INVENTORY_FIELD]
        == inventory.REACTION_CATEGORY
    )
    assert nodes[0]["ingredient_type"] == table[0]["ingredient_type"] == "SINGLE_INGREDIENT"
    assert nodes[1][export.INVENTORY_FIELD] == table[1][export.INVENTORY_FIELD] == ""
    assert nodes[1]["ingredient_type"] == table[1]["ingredient_type"] == ""
    assert table[1]["withheld_sssom_rows"] == 1
    assert table[2]["registry_status"] == "active" and table[2]["ingredient_node"] == "false"
    assert table[3]["registry_status"] == "merged" and table[3]["replaced_by"] == identifiers[0]
    assert table[2]["resolver_uri"].endswith("MIM_0000003")
    with pytest.raises(StableIdError, match="each have exactly one"):
        export.owner_declarations(registry, {i: records[i] for i in identifiers[:2]}, blobs, counts)
    records[identifiers[0]]["curation_history"].clear()
    with pytest.raises(ValueError, match="requires a RECORDED_REACTION_INPUT_CATEGORY"):
        export.owner_declarations(registry, records, blobs, counts)


@pytest.mark.parametrize("fault", ["", "physical_partition", "owner", "position", "row_digest"])
def test_decode_every_complete_original_and_physical_partition(monkeypatch, fault):
    names = ["A", "B"]
    original = [
        {
            "subject_id": f"MIM:{i:07d}",
            "subject_label": "label",
            "predicate_id": "skos:exactMatch",
            "object_id": f"external:{i}",
        }
        for i in (1, 2)
    ]
    raw = {name: name.encode() for name in names}
    records = {
        name: {"mim_id": row["subject_id"], "mapping_status": "MAPPED"}
        for name, row in zip(names, original, strict=True)
    }
    fields = tuple(original[0])

    def sssom(rows):
        return b"# mapping_set_id: https://example.org/identity\n" + export._tsv(fields, rows)

    raw[export.CANONICAL] = sssom(original)
    ledger = []
    for position, (name, row, disposition) in enumerate(
        zip(names, original, ("SUPPORTED", "WITHHOLD"), strict=True), 1
    ):
        ledger.append(
            {
                "source_position": position,
                "row_sha256": export.row_sha256(row),
                **{k: row[k] for k in ("subject_id", "predicate_id", "object_id")},
                "owner_record": name,
                "owner_record_sha256": export.ip.sha(raw[name]),
                "disposition": disposition,
            }
        )
    if fault == "owner":
        ledger[0]["owner_record"] = "B"
    if fault == "position":
        ledger[1]["source_position"] = 1
    if fault == "row_digest":
        ledger[1]["row_sha256"] = ledger[0]["row_sha256"]
    contents = {
        export.SUPPORTED: sssom(original[:1]),
        export.WITHHELD: sssom(original[:1] if fault == "physical_partition" else original[1:]),
        "mapping-dispositions.tsv": export._tsv(export.DISPOSITION_FIELDS, ledger),
    }
    manifest = {
        "files": {k: export.ip.sha(v) for k, v in contents.items()},
        "source_sha256": export.ip.sha(raw[export.CANONICAL]),
        "counts": {"source": 2, "supported": 1, "withhold": 1},
    }
    archive = package.archive({**contents, "manifest.json": export._json(manifest)})
    monkeypatch.setattr(export, "ARCHIVE_SHA", export.ip.sha(archive))
    if fault:
        with pytest.raises(ValueError):
            export._counts(archive, raw, records)
    else:
        counts, _ = export._counts(archive, raw, records)
        assert counts == {
            original[0]["subject_id"]: {"SUPPORTED": 1},
            original[1]["subject_id"]: {"WITHHOLD": 1},
        }


def test_readback_refuses_extra_graph_assertions_and_missing_members(tmp_path):
    files = {"mim_edges.tsv": b"id\n", "registered-identities.tsv": b"mim_id\n"}
    for path, data in files.items():
        (tmp_path / path).write_bytes(data)
    export.readback(tmp_path, files)
    (tmp_path / "mim_edges.tsv").write_bytes(b"id\ninvented\n")
    with pytest.raises(ValueError, match="different registry companion member"):
        export.readback(tmp_path, files)
    (tmp_path / "registered-identities.tsv").unlink()
    with pytest.raises(ValueError, match="different registry companion members"):
        export.readback(tmp_path, files)
    with pytest.raises(ValueError, match="different reviewed SSSOM package"):
        export.products(tmp_path, b"unselected package")
