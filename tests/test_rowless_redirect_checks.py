"""Guard the read-only v7 comparison for #1587 and #2171 without any production writes."""

import os
from pathlib import Path

import pytest

from mediaingredientmech.curate import rowless_redirect_checks as reader


def test_wrong_manifest_stops_before_request_parsing(tmp_path):
    for name in ("manifest.json", "request.json"):
        (tmp_path / name).write_text("untrusted")
    with pytest.raises(ValueError, match="input hash differs: manifest.json"):
        reader.verify_preparation(tmp_path, tmp_path / "request.json", tmp_path, tmp_path, tmp_path)


@pytest.mark.parametrize("extra", ["mapped/Levorin.yaml", "unmapped/.leftover", "ignored/subdir"])
def test_candidate_tree_refuses_unknown_paths(tmp_path, extra):
    root = tmp_path / "candidate"
    expected = ("unmapped/Levorin.yaml", "mapped/stock.yaml")
    for name in expected:
        (root / name).parent.mkdir(parents=True)
        (root / name).write_text("fixture")
    reader.check_candidate_tree(root, expected)
    (root / extra).parent.mkdir(exist_ok=True)
    (root / extra).write_text("extra")
    with pytest.raises(ValueError, match="unexpected candidate entries"):
        reader.check_candidate_tree(root, expected)


@pytest.mark.parametrize("linked", [False, True])
def test_candidate_tree_requires_declared_outputs(tmp_path, linked):
    root = tmp_path / "candidate"
    root.mkdir()
    (root / "unlisted.yaml").write_text("unexpected")
    if linked:
        alias = tmp_path / "alias"
        alias.symlink_to(root, target_is_directory=True)
        root = alias
    for paths in ([], iter(())):
        with pytest.raises(ValueError, match="empty candidate outputs"):
            reader.check_candidate_tree(root, paths)


def test_candidate_tree_refuses_symlink_directory(tmp_path):
    (tmp_path / "original").mkdir()
    root = tmp_path / "candidate"
    root.mkdir()
    (root / "mapped").symlink_to(tmp_path / "original", target_is_directory=True)
    with pytest.raises(ValueError):
        reader.check_candidate_tree(root, ["mapped/stock.yaml"])


def test_extra_levorin_during_last_verification_is_refused(tmp_path):
    for folder in ("mapped", "unmapped"):
        (tmp_path / folder).mkdir()
    paths = ("mapped/stock.yaml", "unmapped/Levorin.yaml")
    frozen = reader.api.Inputs(tmp_path)
    for name in paths:
        (tmp_path / name).write_text("fixture")
        frozen.read(name)
    reader.check_candidate_tree(tmp_path, paths)

    class LateInput:
        def verify(self):
            (tmp_path / "mapped/Levorin.yaml").write_text("stale")

    with pytest.raises(ValueError, match="unexpected candidate entries"):
        reader.verify_snapshot(tmp_path, paths, (frozen, LateInput()))
    assert (tmp_path / "mapped/Levorin.yaml").read_text() == "stale"


def make_pairs(root):
    inventory = {}
    for stem, (old, target, live, identifier) in reader.ROUTES.items():
        for name, mid, status in ((stem, old, "REJECTED"), (target, live, "MAPPED")):
            relative = f"data/ingredients/mapped/{name}.yaml"
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"mim_id: {mid}\nmapping_status: {status}\nidentifier: {identifier}\n")
            inventory[relative] = reader.api.sha(path.read_bytes())
    return {"before_inventory": inventory.copy(), "after_inventory": inventory.copy()}


@pytest.mark.parametrize(
    "mutation",
    ["moved", "stale", "wrong_hydrate", "wrong_id", "previous_redirect", "revived", "wrong_target"],
)
def test_historical_pairs_preserve_holds(tmp_path, mutation):
    manifest = make_pairs(tmp_path)
    assert reader.verify_routes(manifest, reader.api.Inputs(tmp_path)) == 2
    name = "Sodium_Dithionite" if mutation == "wrong_target" else "Niso4_X_6_H2o"
    key = f"data/ingredients/mapped/{name}.yaml"
    path = tmp_path / key
    if mutation == "moved":
        manifest["after_inventory"][key] = "a" * 64
    elif mutation == "stale":
        path.write_text("stale")
    else:
        text = path.read_text()
        if mutation == "wrong_hydrate":
            text = text.replace("CHEBI:53437", "CHEBI:53504")
        elif mutation == "wrong_id":
            text = text.replace("MIM:0001897", "MIM:0001884")
        elif mutation == "previous_redirect":
            text += "representative: CHEBI:53437\n"
        elif mutation == "revived":
            text = text.replace("REJECTED", "MAPPED")
        else:
            text = text.replace("MAPPED", "REJECTED")
        path.write_text(text)
        for inventory in manifest.values():
            inventory[key] = reader.api.sha(path.read_bytes())
    with pytest.raises(ValueError):
        reader.verify_routes(manifest, reader.api.Inputs(tmp_path))


@pytest.mark.parametrize("mutation", ["duplicate", "changed_md", "changed_yaml", "other_request"])
def test_both_review_files_are_required(tmp_path, mutation):
    report = {
        "path": "role/review.yaml",
        "sha256": reader.api.sha(b"yaml"),
        "markdown_sha256": reader.api.sha(b"md"),
    }
    (tmp_path / "role").mkdir()
    (tmp_path / report["path"]).write_bytes(b"changed" if mutation == "changed_yaml" else b"yaml")
    (tmp_path / "role/review.md").write_bytes(b"changed" if mutation == "changed_md" else b"md")
    request = {
        "review_inputs": {
            report["path"]: report["sha256"],
            "role/review.md": (
                "unknown" if mutation == "other_request" else report["markdown_sha256"]
            ),
        }
    }
    reviews = {"reviews": [{"primary": report, "skeptic": report}]}
    reason = {"duplicate": "duplicate", "other_request": "different review input"}.get(
        mutation, "input hash differs"
    )
    with pytest.raises(ValueError, match=reason):
        reader.verify_reports(reviews, reader.api.Inputs(tmp_path), request)


def test_registered_evidence_before_application():
    required = ("MIM_1587_V7_MANIFEST", "MIM_V7_REVIEWS", "MIM_ROWLESS_COPY", "MIM_1587_V7_REQUEST")
    if not all(os.environ.get(k) for k in required):
        pytest.skip("requires the original prepared v7 evidence")
    api = reader.api
    source, scientists, packet, request = [Path(os.environ[k]) for k in required]
    folder = packet / ".temp/rowless-four-v7" / reader.V7_SOURCE
    manifest = api.document(source.read_bytes())
    receipt = api.document((folder / "complete.json").read_bytes())
    reviews = api.document((scientists / "linked-reviews.json").read_bytes())
    rows = api.document((folder / "classification.json").read_bytes())
    rows.extend(api.document((folder / "identity.json").read_bytes()))
    reader.rowless_packet(manifest, receipt, reviews, rows)
    assert len(rows) == 5 and rows[0]["after_path"] != rows[1]["after_path"]
    raw = request.read_bytes()
    assert api.sha(raw) == manifest["request"]["sha256"]
    operations = {op["mim_id"]: op for op in api.document(raw)["operations"]}
    records = {}
    for op in operations.values():
        path = op["after_path"]
        data = (source.parent / "candidate" / path).read_bytes()
        assert api.sha(data) == manifest["outputs"][path]
        records[path] = api.load_yaml(data)
    scopes = reader.rowless_scopes(manifest, receipt, reviews, rows, operations, records)
    owners = scopes["prior_owner_restrictions"]
    assert set(owners) == reader.FOUR
    for kind in ("classification", "identity"):
        levorin = owners["MIM:0001521"][kind]["review_scope"]
        assert levorin["intermediate_export_allowed"] is False
        assert levorin["release_obligations"]["active_external_assertions"] == []
        assert levorin["release_obligations"]["historical_exact"] == "WITHHOLD"
        assert levorin["release_obligations"]["proposed_broad"] == "WITHHOLD"
    for mid in reader.FOUR - {"MIM:0001521"}:
        assert owners[mid]["identity"]["review_scope"]["release_obligations"] == {
            "fallback": "INSTALL_WITHHOLD",
            "source_label": "RAW_TEXT",
        }
    operations["MIM:0001521"]["residual_holds"] = [{"changed": True}]
    with pytest.raises(ValueError, match="restrictions differ"):
        reader.rowless_scopes(manifest, receipt, reviews, rows, operations, records)
    assert {"changed": True} not in owners["MIM:0001521"]["residual_holds"]
    with pytest.raises(ValueError, match="different v7 prepared manifest"):
        reader.rowless_packet(dict(manifest, moves={}), receipt, reviews, rows)
    with pytest.raises(ValueError, match="different v7 inspection"):
        reader.rowless_packet(manifest, dict(receipt, transferred_votes=1), reviews, rows)
    with pytest.raises(ValueError, match="different v7 review index"):
        reader.rowless_packet(manifest, receipt, dict(reviews, reviews=[]), rows)
    with pytest.raises(ValueError, match="different v7 classification"):
        reader.rowless_packet(manifest, receipt, reviews, rows[1:])
    with pytest.raises(ValueError, match="different v7 identities"):
        reader.rowless_packet(manifest, receipt, reviews, rows[:-1])


def test_retained_files_reproduce_the_scope_without_approval():
    required = (
        "MIM_1587_V7_MANIFEST",
        "MIM_1587_V7_REQUEST",
        "MIM_ROWLESS_COPY",
        "MIM_V7_REVIEWS",
        "MIM_1587_V7_OWNERS",
    )
    if not all(os.environ.get(name) for name in required):
        pytest.skip("requires original M1 evidence directories")
    manifest, request, packet, reviews, owners = [Path(os.environ[name]) for name in required]
    result = reader.verify_preparation(manifest.parent, request, packet, reviews, owners)
    assert result["candidate_outputs"] == 7
    assert result["reports"] == 10
    assert result["verified_target_pairs"] == 2
    assert result["restrictions_sha256"] == reader.V7_RESTRICTIONS
    for key in ("scientific_approval_added", "endpoint_reopened", "installation_authorized"):
        assert result[key] is False
