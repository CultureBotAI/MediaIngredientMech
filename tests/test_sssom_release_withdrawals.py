"""RA2 negative-only selection preserves the complete immutable #1265 proof."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from mediaingredientmech import identity_projection
from mediaingredientmech.export import reviewed_sssom as export
from mediaingredientmech.export import reviewed_sssom_release as release
from mediaingredientmech.export import sssom_withdrawals as withdrawals
from mediaingredientmech.export import supported_kgx
from mediaingredientmech.identity_projection import MAPPING_REVIEW
from mediaingredientmech.validation.frozen_release_proof import load_frozen_review

ROOT = Path(__file__).resolve().parents[1]
ALIAS_POSITIONS = (1082, 1122, 1196, 1822, 2108)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


@pytest.fixture(scope="module")
def original():
    return load_frozen_review(ROOT)


@pytest.fixture
def layer(tmp_path, original):
    """Pure layer fixture; the separate integration case runs the real proof."""
    loaded = deepcopy(original)
    loaded["review_path"] = tmp_path / MAPPING_REVIEW
    loaded["input_snapshot"] = {}
    path = tmp_path / withdrawals.MANIFEST
    manifest = json.loads((ROOT / withdrawals.MANIFEST).read_bytes())
    write(path, manifest)
    for entry in manifest["entries"]:
        for name in (entry["owner_record"], entry["evidence"]["path"]):
            target = tmp_path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            source = original["review_path"].parents[2] if name.startswith("data/") else ROOT
            target.write_bytes((source / name).read_bytes())
    return tmp_path, loaded, path, manifest


@pytest.mark.parametrize(
    "change,reason",
    [
        (lambda m: m["entries"][0].update(to="SUPPORTED"), "only SUPPORTED to WITHHOLD"),
        (lambda m: m["entries"][0].update(source_position=1), "unlisted position"),
        (lambda m: m["entries"][0].update(source_position=True), "unlisted position"),
        (lambda m: m["entries"].append(deepcopy(m["entries"][0])), "duplicate position"),
        (lambda m: m["entries"].pop(), "Missing entry at source position 2289."),
        (
            lambda m: (m["entries"].pop(11), m["entries"].pop(4)),
            "Missing entries at source positions 787, 1614.",
        ),
        (
            lambda m: m["entries"][0].update(row_sha256="0" * 64),
            "source position 276. The mapping row no longer matches.",
        ),
        (
            lambda m: m["entries"][0].update(owner_record="data/ingredients/mapped/Other.yaml"),
            "source position 276. The owner file path no longer matches.",
        ),
        (
            lambda m: m["entries"][0].update(owner_record_sha256="0" * 64),
            "source position 276. The owner file checksum no longer matches.",
        ),
        (lambda m: m.update(review_sha256="0" * 64), "stale review or source"),
        (lambda m: m.update(source_sha256="0" * 64), "stale review or source"),
        (lambda m: m["entries"][0]["evidence"].update(sha256="0" * 64), "stale evidence"),
        (lambda m: m["entries"][0]["evidence"].update(key="1"), "invalid evidence key"),
        (lambda m: m["entries"][0].update(reason=" \n"), "blank reason"),
        (lambda m: m["entries"][0].update(approval=True), "unexpected entry fields"),
    ],
)
def test_each_invalid_selection_is_refused(layer, change, reason):
    root, loaded, path, manifest = layer
    change(manifest)
    write(path, manifest)
    with pytest.raises(ValueError) as exc:
        withdrawals.apply_withdrawals(root, loaded)
    message = str(exc.value)
    assert reason in message
    if "source position" in reason:
        assert withdrawals.MANIFEST in message
        assert "Compare with the pinned review and restore" in message


def test_changed_owner_bytes_are_refused(layer):
    root, loaded, _, manifest = layer
    owner = root / manifest["entries"][0]["owner_record"]
    owner.write_bytes(owner.read_bytes() + b"\n# changed source bytes\n")
    with pytest.raises(ValueError, match="owner file checksum no longer matches"):
        withdrawals.apply_withdrawals(root, loaded)


def test_changed_row_even_with_stale_original_decision_is_refused(layer):
    root, loaded, _, _ = layer
    loaded["rows"][275]["other"] += "|invented alias"
    with pytest.raises(ValueError, match="mapping row no longer matches"):
        withdrawals.apply_withdrawals(root, loaded)


def test_previously_withheld_entry_cannot_be_reinterpreted(layer):
    root, loaded, _, _ = layer
    loaded["decisions"][275]["disposition"] = "WITHHOLD"
    with pytest.raises(ValueError, match="stale prior decision"):
        withdrawals.apply_withdrawals(root, loaded)


def test_missing_selection_fails_closed(layer):
    root, loaded, path, _ = layer
    path.rename(path.with_suffix(".missing"))
    with pytest.raises(ValueError, match="missing regular input"):
        withdrawals.apply_withdrawals(root, loaded)


def test_rehashed_disagreeing_evidence_is_refused(layer):
    root, loaded, path, manifest = layer
    entry = manifest["entries"][0]
    evidence_path = root / entry["evidence"]["path"]
    proof = json.loads(evidence_path.read_bytes())
    proof["entries"][entry["evidence"]["key"]]["disposition"] = "SUPPORTED"
    write(evidence_path, proof)
    for item in manifest["entries"]:
        item["evidence"]["sha256"] = export.digest(evidence_path)
    write(path, manifest)
    with pytest.raises(ValueError, match="evidence disagrees"):
        withdrawals.apply_withdrawals(root, loaded)


def test_input_change_after_layer_is_still_detected(layer):
    root, loaded, path, _ = layer
    result = withdrawals.apply_withdrawals(root, loaded)
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="changed during"):
        export._check_snapshot(result)


def test_proved_frozen_release_moves_only_the_sixteen_rows(original, tmp_path):
    before = deepcopy(original)
    products, manifest = release.products(release.load_historical_release(ROOT))
    assert manifest["counts"] == {"source": 3014, "supported": 1723, "withhold": 1291}
    assert manifest["withdrawals"]["positions"] == sorted(withdrawals.POSITIONS)
    (tmp_path / "output").mkdir()
    for name, raw in products.items():
        (tmp_path / "output" / name).write_bytes(raw)
    _, fields, supported = export.read_sssom(tmp_path / "output/ingredient_mappings.sssom.tsv")
    _, _, held = export.read_sssom(tmp_path / "output/withheld_mappings.sssom.tsv")
    assert fields == original["fields"]
    assert supported == [
        r
        for i, (r, d) in enumerate(zip(original["rows"], original["decisions"], strict=True), 1)
        if d["disposition"] == "SUPPORTED" and i not in withdrawals.POSITIONS
    ]
    assert held == [
        r
        for i, (r, d) in enumerate(zip(original["rows"], original["decisions"], strict=True), 1)
        if d["disposition"] == "WITHHOLD" or i in withdrawals.POSITIONS
    ]
    assert all(original["rows"][i - 1] in supported for i in ALIAS_POSITIONS)
    assert original == before
    assert sum(d["disposition"] == "SUPPORTED" for d in original["decisions"]) == 1739


def test_frozen_proof_must_run_before_layer(monkeypatch):
    def refuse(*args):
        raise ValueError("native frozen proof refused")

    monkeypatch.setattr(release, "load_frozen_review", refuse)
    monkeypatch.setattr(
        release, "apply_withdrawals", lambda *a, **kw: pytest.fail("layer ran first")
    )
    with pytest.raises(ValueError, match="native frozen proof refused"):
        release.load_release_review(ROOT, Path(MAPPING_REVIEW))


def test_ordinary_reviews_are_unchanged():
    original = {"review": {"schema_version": 1}}
    assert withdrawals.apply_withdrawals(ROOT, original) is original


@pytest.mark.parametrize("change", ["none", "manifest", "missing", "edge", "absent"])
def test_graph_selection_checks_each_withdrawn_row(layer, monkeypatch, change):
    root, loaded, path, manifest = layer
    report = root / "graph.json"
    write(
        report,
        {
            "identity_projection": {},
            "mapping_review": MAPPING_REVIEW,
            "bundle": "full",
            "assertion_dispositions": "decisions.tsv",
        },
    )
    # Reuse the verified projection, isolating selection from the full graph replay.
    monkeypatch.setattr(supported_kgx, "validate_full_review", lambda *_: {})
    monkeypatch.setattr(identity_projection, "load_projected_mapping_review", lambda *_: loaded)
    positions = sorted(withdrawals.POSITIONS)
    edges = [
        {
            "source_record": identity_projection.SOURCE,
            "assertion_type": "mapping",
            "source_position": str(i),
            "assertion_json": json.dumps(loaded["rows"][i - 1]),
        }
        for i in [*positions, ALIAS_POSITIONS[0]]
    ]
    # Positions are local to an assertion type and source.
    edges.append(
        {
            "source_record": "a.yaml",
            "assertion_type": "environment",
            "source_position": str(positions[0]),
            "assertion_json": "{}",
        }
    )
    if change == "manifest":
        manifest["entries"][11]["row_sha256"] = "0" * 64
        write(path, manifest)
    if change == "missing":
        manifest["entries"].pop(4)
        write(path, manifest)
    if change == "edge":
        row = json.loads(edges[0]["assertion_json"])
        edges[0]["assertion_json"] = json.dumps(dict(row, comment="changed"))
    if change == "absent":
        edges.pop(0)
    decisions = [dict(edge, resolution_status="APPROVED") for edge in edges]
    files = {"mim_edges.tsv": edges, "mim_nodes.tsv": [], "decisions.tsv": decisions}
    monkeypatch.setattr(supported_kgx, "rows", lambda path, **kw: files[path.name])
    if change != "none":
        with pytest.raises(ValueError, match="withdrawal") as exc:
            supported_kgx._state(root, report)
        if change in {"manifest", "missing"}:
            message = str(exc.value)
            assert withdrawals.MANIFEST in message
            position = 1614 if change == "manifest" else 787
            assert f"source position {position}." in message
            assert "Compare with the pinned review and restore the entry." in message
        return
    _, _, _, selected, excluded, policy = supported_kgx._state(root, report)
    assert policy["positions"] == positions
    assert selected == edges[-2:]
    assert [item["edge"] for item in excluded] == edges[:-2]
    assert all(item["review"]["resolution_status"] == "OPEN" for item in excluded)
    assert [item["review"]["review_reason"] for item in excluded] == [
        entry["reason"] for entry in manifest["entries"]
    ]
    assert all(d["resolution_status"] == "APPROVED" for d in decisions)
