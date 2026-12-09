"""Owner coverage diagnostics preserve the full graph's separate scientific decisions."""

from scripts.adhoc.check_successor_semantic_owner_coverage import nonmapping_intake, requirements


def test_absent_owner_retains_primary_and_grounding_gap_despite_shared_label():
    record = {
        "mim_id": "MIM:0000001",
        "preferred_term": "Material",
        "identifier": "CHEBI:123",
        "ontology_mapping": {"ontology_id": "CHEBI:123", "mapping_quality": "SYNONYM_MATCH"},
    }
    assert requirements(record, [], {"Material": {"MIM:0000002"}}) == [
        ("subject_absent", "", ""),
        ("preferred_label_binding_differs", "", ""),
        ("primary_exact_absent", "skos:exactMatch", "CHEBI:123"),
        ("declared_grounding_absent", "skos:exactMatch", "CHEBI:123"),
    ]


def test_wrong_direction_cannot_cover_declared_grounding():
    record = {
        "mim_id": "MIM:0000001",
        "preferred_term": "Material",
        "identifier": "kgmicrobe.ingredient:material",
        "ontology_mapping": {"ontology_id": "CHEBI:123", "mapping_quality": "NARROW_MATCH"},
    }
    rows = [
        {"predicate_id": "skos:exactMatch", "object_id": record["identifier"]},
        {"predicate_id": "skos:narrowMatch", "object_id": "CHEBI:123"},
    ]
    assert requirements(record, rows, {"Material": {record["mim_id"]}}) == [
        ("declared_grounding_absent", "skos:broadMatch", "CHEBI:123")
    ]


def test_intake_preserves_repeated_claim_coordinates_without_any_decision():
    claim = {"role": "example"}
    records = {
        "current.yaml": {"mapping_status": "UNMAPPED", "nutritional_roles": [claim, claim]},
        "rejected.yaml": {"mapping_status": "REJECTED", "nutritional_roles": [claim]},
    }
    hashes = {"current.yaml": "a" * 64, "rejected.yaml": "b" * 64}
    rows = list(nonmapping_intake(records.items(), hashes, "c" * 64))
    assert len(rows) == len({row["assertion_id"] for row in rows}) == 2
    assert {row["source_position"] for row in rows} == {"1", "2"}
    assert len({row["assertion_sha256"] for row in rows}) == 1
    assert {row["source_record_sha256"] for row in rows} == {hashes["current.yaml"]}
    assert {row["intake_status"] for row in rows} == {"PENDING_CURRENT_REVIEW"}
