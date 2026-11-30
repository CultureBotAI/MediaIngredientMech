"""Fail early when a source revision lacks reviewed publication qualification (#1423)."""

import csv
import io
from hashlib import sha256
from pathlib import Path

import pytest

from mediaingredientmech.curate import curation_successor as successor
from mediaingredientmech.curate import stable_sssom_publication as publication
from tests.test_curation_successor import ref
from tests.test_curation_successor_publication import publication as generate_publication
from tests.test_curation_successor_representative import SOURCE, TARGET, representative_fixture
from tests.test_curation_successor_transition import maintained, prepared
from tests.test_stable_id_adoption import api, write

CURRENT_REVIEWED_SOURCE = "6c64a13dad8fec92fcccce230fce53c545672325a2732d4ca4b3e2f930d9d908"
HISTORICAL_QUALIFIED_SOURCES = frozenset(
    {
        "6b34ede05a681531d07715ea68a847692b90c51f25a0884d6f8a577eecd13766",
        "a5ac25dbdbbbb0fecb88a3d7fb3a0bc338175be98ac09d71ae8e52644c28cd1b",
        "d64bb16c03c65566f466bec34fdc89d04d05357d8296c986aa40fe6e9a404798",
        "7b37340f59057386c0ba4a4c85e70e14752b75ce4d362213749c90a9511648a0",
        "ed8dcf4328c17fc8e78dab08f357fa53b60bd5c037ca85b3810dc6b3440973c9",
        "30182aa967f4a78f3afc76b4cee3a9f82d4d58fc43617f8e31e804fa2b0b2e4f",
    }
)


def test_current_source_bytes_require_an_explicit_publication_counterpart():
    """A source edit must fail here before expensive publication fixtures run."""
    current_bytes = Path(successor.__file__).read_bytes()
    assert sha256(current_bytes).hexdigest() == CURRENT_REVIEWED_SOURCE
    assert publication.SOURCE_HANDOFF_SOURCE_SHA == CURRENT_REVIEWED_SOURCE
    assert CURRENT_REVIEWED_SOURCE in publication.SOURCE_HANDOFF_SOURCE_SHAS


def test_only_the_reviewed_successor_is_added_to_historical_qualification():
    assert publication.SOURCE_HANDOFF_SOURCE_SHAS == (
        HISTORICAL_QUALIFIED_SOURCES | {CURRENT_REVIEWED_SOURCE}
    )


def test_representative_restoration_reaches_native_publication_without_new_support(
    tmp_path, monkeypatch
):
    """Qualify #1423 with the actual #1587 operation, preserving its rejection."""
    f, after = representative_fixture(tmp_path, monkeypatch, publication_baseline=True)
    predecessor = maintained(f.predecessor)
    target_bytes = (f.target / TARGET).read_bytes()
    baseline_suppressions = (f.target / publication.SUPPRESSIONS).read_bytes()
    assert baseline_suppressions == publication._tsv(publication.SIDECAR_FIELDS, [])
    stage, acceptance, manifest = prepared(f)
    receipt = f.target / ".temp/representative-publication-source"
    result = successor.apply(f.target, stage, acceptance, receipt, enabled=True)
    assert result["state"] == "COMPLETE"
    assert result["release_approval_added"] is False
    assert (
        successor.verify_completed(f.target, stage, receipt / "application.json")["status"]
        == "COMPLETE_CURRENT_SOURCE_SUCCESSOR"
    )
    source_receipt = (receipt / "application.json").read_bytes()
    source_manifest = (stage / "manifest.json").read_bytes()
    endpoint = f.target / "correction/representative-endpoint.json"
    write(
        endpoint,
        {
            "schema_version": 1,
            "capability": successor.CAPABILITY,
            "root": str(f.target),
            "stage": str(stage.relative_to(f.target)),
            "manifest": ref(f.target, stage / "manifest.json"),
            "receipt": ref(f.target, receipt / "application.json"),
            "producer": manifest["producer"],
        },
    )
    p = generate_publication(f, endpoint, tmp_path)
    request, publication_stage, _ = p.prepare()
    publication_acceptance = p.accept(request, publication_stage)
    destination = p.destination(request, "representative-published")
    published = publication.apply(
        f.target, publication_stage, publication_acceptance, destination, enabled=True
    )
    assert published["state"] == "COMPLETE"
    assert published["scientific_approval_added"] is False
    verified = publication.verify_completed(
        f.target, publication_stage, destination / "application.json"
    )
    assert verified["status"] == "COMPLETE_CURRENT_CANONICAL_CANDIDATE"
    assert verified["ordinary_release_review_required"] is True
    assert api.load_yaml((f.target / SOURCE).read_bytes()) == after
    assert after["mapping_status"] == "REJECTED"
    assert (f.target / TARGET).read_bytes() == target_bytes
    assert f.request["operations"][0]["residual_holds"] == [
        {"issue_key": "synthetic-chemistry-hold", "reason": "Unrelated properties remain held"}
    ]
    assert (receipt / "application.json").read_bytes() == source_receipt
    assert (stage / "manifest.json").read_bytes() == source_manifest
    assert maintained(f.predecessor) == predecessor
    assert (f.predecessor / publication.SUPPRESSIONS).read_bytes() == baseline_suppressions
    table = "\n".join(
        line
        for line in (f.target / publication.CANONICAL).read_text().splitlines()
        if not line.startswith("#")
    )
    rows = list(csv.DictReader(io.StringIO(table), delimiter="\t"))
    assert rows
    assert all(row["subject_id"] != after["mim_id"] for row in rows)
    assert all("wrong substance" not in row.get("other", "").split("|") for row in rows)
    with pytest.raises(ValueError):
        successor.verify_completed(f.target, stage, receipt / "application.json")
