"""The deployed artifact, rather than a local renderer preview, covers every record."""

import importlib.util
import json
import re
from pathlib import Path

import pytest
import yaml

from mediaingredientmech.stable_ids import (
    LIFECYCLE_PATH, REGISTRY_PATH, Lifecycle, Mint, Registry,
    dump_lifecycle, dump_registry, resolver_url,
)

ROOT = Path(__file__).resolve().parents[1]


def test_optional_card_rows_match_rendered_content():
    from mediaingredientmech.content_profile import content_vector
    from mediaingredientmech.render_ingredient_pages import make_env

    record = {"preferred_term": "A", "identifier": "TEST:1", "synonyms": [
        None, {"synonym_text": "   "}, {"synonym_text": " ", "synonym_type": "REJECTED_LABEL"},
    ], "ontology_mapping": {"evidence": [None, {"pmid": "  ", "doi": " "}]}}
    assert content_vector(record) == "---"
    template = make_env().get_template("ingredient.html.j2")
    html = template.render(ingredient=record)
    assert 'id="rejected-labels"' not in html and 'id="synonyms"' not in html
    assert 'href="https://pubmed.ncbi.nlm.nih.gov/' not in html
    assert 'href="https://doi.org/' not in html
    record["synonyms"].extend([{"synonym_text": "First"}, {"synonym_text": "Old", "synonym_type": "REJECTED_LABEL"}])
    record["ontology_mapping"]["evidence"].append({"pmid": 123})
    assert content_vector(record) == "+++"
    assert 'href="https://pubmed.ncbi.nlm.nih.gov/123/"' in template.render(ingredient=record)
    record["ontology_mapping"] = {}
    assert content_vector(record) == "++/"


def test_check_only_rejects_matching_drift_in_both_public_asset_copies(corpus, builder, tmp_path):
    repo, _ = corpus
    output = tmp_path / "site"
    builder.build_site(repo, output)
    for directory in (repo / "docs", output):
        (directory / "record-facets.js").write_text("stale release")
    with pytest.raises(ValueError, match="pinned release"):
        builder.check_site(repo, output)
    with pytest.raises(ValueError, match="pinned release"):
        builder.build_site(repo, tmp_path / "second")


@pytest.fixture
def builder():
    spec = importlib.util.spec_from_file_location(
        "mim_site_builder", ROOT / "scripts/build_pages_site.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def corpus(tmp_path, builder, monkeypatch):
    repo = tmp_path / "repo"
    docs = repo / "docs"
    docs.mkdir(parents=True)
    for name in ("index.html", "browser.html", "theme-toggle.js", "map-record-navigation.js", "ingredient_umap.html", "ingredient_graph.html", *builder.CONTENT_ASSETS):
        (docs / name).write_text((ROOT / "docs" / name).read_text())
    (docs / "data").mkdir()
    for name in ("ingredient_umap.json", "ingredient_graph.json"):
        (docs / "data" / name).write_text(json.dumps({"points": [{"id": "MIM:0000001"}]}))
    source = repo / "data/ingredients/mapped/Mix + tea.yaml"
    source.parent.mkdir(parents=True)
    source.write_text(
        yaml.safe_dump(
            {
                "mim_id": "MIM:0000001",
                "legacy_identifiers": ["MIM:Mix_tea", "CHEBI:123"],
                "identifier": "CHEBI:123",
                "preferred_term": "Tea <script>alert(1)</script>",
                "mapping_status": "MAPPED",
                "ingredient_type": "UNDEFINED_MIXTURE",
                "components": [
                    {
                        "component_name": "water",
                        "component_id": "CHEBI:15377",
                        "reference_scope": "EXTERNAL_TERM",
                    }
                ],
                "component_assertion": {"method": "LABEL_ENUMERATION", "completeness": "COMPLETE"},
            }
        )
    )
    registry = Registry((Mint("MIM:0000001", "Tea", "2026-11-08"),))
    (repo / REGISTRY_PATH).parent.mkdir(parents=True)
    (repo / REGISTRY_PATH).write_bytes(dump_registry(registry))
    (repo / LIFECYCLE_PATH).write_bytes(dump_lifecycle(registry))
    monkeypatch.setattr(builder.render, "REPO_ROOT", repo)
    return repo, source


def test_public_catalog_routes_render_typed_components_and_escape_index(corpus, builder, tmp_path):
    repo, _ = corpus
    output = tmp_path / "site"
    assert builder.build_site(repo, output) == 1
    builder.check_site(repo, output)
    data = json.loads((output / "data/ingredients.json").read_text())
    assert data["ingredients"][0]["content_vector"] == "--/"
    tree = (output / "tree.html").read_text()
    payload = re.search(r'<script id="tree-records" type="application/json">(.*?)</script>', tree, re.S)
    assert payload
    row, = json.loads(payload[1])
    assert row["id"] == "MIM:0000001"
    assert row["categories"] == ["UNDEFINED_MIXTURE"]
    assert row["url"] == data["ingredients"][0]["detail_page"] and (output / row["url"]).is_file()
    assert 'href="tree.html"' in (output / "index.html").read_text()
    assert [f["key"] for f in data["metadata"]["content_profile"]["features"]] == ["aliases", "rejected", "citations"]
    assert 'data-state="inapplicable"' in (output / "records/index.html").read_text()
    receipt = json.loads((output / "records/build.json").read_text())
    pinned = json.loads((builder.CONTENT_DIR / "release.json").read_text())["files"]
    for file, checksum in pinned.items():
        assert receipt["build_inputs"]["shared-content/" + file] == checksum
    for file in builder.CONTENT_ASSETS:
        assert receipt["assets"][file] == pinned[file]
    page = output / data["ingredients"][0]["detail_page"]
    assert page.is_file()
    assert page.relative_to(output).as_posix() == "records/ingredient/mapped/Mix_tea.html"
    html = page.read_text()
    assert "Material components" in html and "LABEL_ENUMERATION" in html
    assert "EXTERNAL_TERM" in html and "CHEBI:15377" in html
    assert "Permanent record ID" in html and "MIM:0000001" in html
    assert "Mapping identifier" in html and "CHEBI:123" in html
    assert "Legacy identifiers" in html and "MIM:Mix_tea" in html
    assert '<main id="main-content">' in html
    assert 'href="../../../browser.html"' in html
    assert 'src="../../../theme-toggle.js"' in html
    assert "<script>alert(1)</script>" not in (output / "records/index.html").read_text()
    assert "&lt;script&gt;" in (output / "records/index.html").read_text()
    assert data["ingredients"][0]["record_id"] == "MIM:0000001"
    assert data["ingredients"][0]["stable_url"] == resolver_url("MIM:0000001")
    resolver = (output / "ingredient/MIM_0000001/index.html").read_text()
    assert 'href="../../records/ingredient/mapped/Mix_tea.html"' in resolver
    assert "&lt;script&gt;" in resolver and "<script>alert(1)</script>" not in resolver


@pytest.mark.parametrize("mutation", ["source", "page", "catalog", "asset", "build-input", "resolver"])
def test_site_checker_rejects_missing_or_stale_generated_content(
    corpus, builder, tmp_path, mutation
):
    repo, source = corpus
    output = tmp_path / "site"
    builder.build_site(repo, output)
    catalog = output / "data/ingredients.json"
    page = output / json.loads(catalog.read_text())["ingredients"][0]["detail_page"]
    if mutation == "source":
        source.write_text(source.read_text().replace("water", "salt"))
    elif mutation == "page":
        page.unlink()
    elif mutation == "catalog":
        data = json.loads(catalog.read_text())
        data["ingredients"] = []
        catalog.write_text(json.dumps(data))
    elif mutation == "asset":
        (output / "records/style.css").write_text("broken")
    elif mutation == "resolver":
        (output / "ingredient/MIM_0000001/index.html").write_text("stale destination")
    else:
        (repo / "docs/browser.html").write_text("changed source")
    with pytest.raises((ValueError, FileNotFoundError)):
        builder.check_site(repo, output)


def test_slug_collision_refuses_build_before_overwriting_record(corpus, builder, tmp_path):
    repo, source = corpus
    source.with_name("Mix   tea.yaml").write_text(source.read_text())
    output = tmp_path / "site"
    with pytest.raises(ValueError, match="collide"):
        builder.build_site(repo, output)
    assert not output.exists()


@pytest.mark.parametrize("name", ["ingredient_umap.json", "ingredient_graph.json"])
def test_visualization_source_identity_changes_invalidate_site(corpus, builder, tmp_path, name):
    repo, _ = corpus
    output = tmp_path / "site"
    builder.build_site(repo, output)
    path = repo / "docs/data" / name
    path.write_text(path.read_text().replace("MIM:0000001", "MIM:9999999"))
    with pytest.raises(ValueError, match="build inputs are stale"):
        builder.check_site(repo, output)


@pytest.mark.parametrize("name", ["ingredient_umap.json", "ingredient_graph.json"])
def test_visualization_output_identity_changes_invalidate_site(corpus, builder, tmp_path, name):
    repo, _ = corpus
    output = tmp_path / "site"
    builder.build_site(repo, output)
    path = output / "data" / name
    path.write_text(path.read_text().replace("MIM:0000001", "MIM:9999999"))
    with pytest.raises(ValueError, match="Changed generated site asset"):
        builder.check_site(repo, output)


def test_pages_and_required_check_build_the_same_public_artifact():
    deploy = yaml.safe_load((ROOT / ".github/workflows/generate-pages.yaml").read_text())
    steps = deploy["jobs"]["deploy"]["steps"]
    build = next(s for s in steps if "build_pages_site.py" in s.get("run", ""))
    upload = next(s for s in steps if s.get("uses", "").startswith("actions/upload-pages-artifact"))
    assert "--output site" in build["run"]
    assert upload["with"]["path"] == "site"
    triggers = deploy.get("on", deploy.get(True))
    assert "data/ingredients/**" in triggers["push"]["paths"]
    ci = yaml.safe_load((ROOT / ".github/workflows/qc-flat-coverage.yaml").read_text())
    assert any("build_pages_site.py" in s.get("run", "") for s in ci["jobs"]["qc"]["steps"])


@pytest.mark.parametrize(
    "dependency",
    [
        "micro_source.py",
        "ontology_sources/micro/manifest.json",
        "synonym_policy.py",
        "utils/yaml_handler.py",
    ],
)
def test_checker_rejects_dependency_only_drift(corpus, builder, tmp_path, monkeypatch, dependency):
    import shutil

    repo, _ = corpus
    package = tmp_path / "package"
    shutil.copytree(builder.PACKAGE_ROOT, package, ignore=shutil.ignore_patterns("__pycache__"))
    monkeypatch.setattr(builder, "PACKAGE_ROOT", package)
    output = tmp_path / "site"
    builder.build_site(repo, output)
    changed = package / dependency
    changed.write_text(changed.read_text() + "\n")
    with pytest.raises(ValueError, match="build inputs are stale"):
        builder.check_site(repo, output)


def test_stable_route_survives_label_filename_and_directory_change(corpus, builder, tmp_path):
    repo, source = corpus
    before = tmp_path / "before"
    builder.build_site(repo, before)
    original = json.loads((before / "data/ingredients.json").read_text())["ingredients"][0]
    assert (before / original["detail_page"]).is_file()
    record = yaml.safe_load(source.read_text())
    record["preferred_term"] = "Corrected name"
    replacement = repo / "data/ingredients/unmapped/Corrected_Name.yaml"
    replacement.parent.mkdir(parents=True)
    replacement.write_text(yaml.safe_dump(record))
    source.unlink()
    after = tmp_path / "after"
    builder.build_site(repo, after)
    current = json.loads((after / "data/ingredients.json").read_text())["ingredients"][0]
    assert current["stable_url"] == original["stable_url"]
    assert current["record_id"] == original["record_id"] == "MIM:0000001"
    assert current["detail_page"] != original["detail_page"]
    assert (after / current["detail_page"]).is_file()
    resolver = (after / "ingredient/MIM_0000001/index.html").read_text()
    assert "../../records/ingredient/unmapped/Corrected_Name.html" in resolver
    assert "mapped/Mix_tea.html" not in resolver


def test_retired_and_merged_ids_keep_tombstones_through_replacement_chain(corpus, builder, tmp_path):
    repo, source = corpus
    registry = Registry(
        tuple(Mint(f"MIM:{n:07d}", f"Mint label {n}", "2026-11-08") for n in (1, 2, 3)),
        (
            Lifecycle("MIM:0000001", "retired", "MIM:0000002", "2026-11-08T01:00:00Z", "Corrected identity"),
            Lifecycle("MIM:0000002", "merged", "MIM:0000003", "2026-11-08T02:00:00Z", "Merged duplicate"),
        ),
    )
    (repo / REGISTRY_PATH).write_bytes(dump_registry(registry))
    (repo / LIFECYCLE_PATH).write_bytes(dump_lifecycle(registry))
    record = yaml.safe_load(source.read_text())
    record["mim_id"] = "MIM:0000003"
    source.write_text(yaml.safe_dump(record))
    output = tmp_path / "site"
    builder.build_site(repo, output)
    first = (output / "ingredient/MIM_0000001/index.html").read_text()
    second = (output / "ingredient/MIM_0000002/index.html").read_text()
    assert "Mint label 1" in first and "identifier is retired" in first
    assert 'href="../MIM_0000002/"' in first
    assert 'href="../MIM_0000003/"' in first
    assert "identifier is merged" in second and 'href="../MIM_0000003/"' in second
    assert "../../records/ingredient/mapped/Mix_tea.html" in first
    assert len(json.loads((output / "records/build.json").read_text())["resolvers"]) == 3


@pytest.mark.parametrize("relative", [REGISTRY_PATH, LIFECYCLE_PATH])
def test_registry_and_lifecycle_are_bound_to_site_freshness(corpus, builder, tmp_path, relative):
    repo, source = corpus
    if relative == LIFECYCLE_PATH:
        registry = Registry(
            (Mint("MIM:0000001", "Old tea", "2026-11-08"), Mint("MIM:0000002", "Tea", "2026-11-08")),
            (Lifecycle("MIM:0000001", "merged", "MIM:0000002", "2026-11-08T01:00:00Z", "Duplicate reviewed"),),
        )
        (repo / REGISTRY_PATH).write_bytes(dump_registry(registry))
        (repo / LIFECYCLE_PATH).write_bytes(dump_lifecycle(registry))
        record = yaml.safe_load(source.read_text())
        record["mim_id"] = "MIM:0000002"
        source.write_text(yaml.safe_dump(record))
    output = tmp_path / "site"
    builder.build_site(repo, output)
    ledger = repo / relative
    # Valid structural changes leave the current page routes unchanged. Only
    # the input digest binding can detect these provenance-only differences.
    old = ledger.read_text()
    new = old.replace("Duplicate reviewed", "Duplicate rechecked") if relative == LIFECYCLE_PATH else old.replace("Tea", "Original tea")
    assert old != new
    ledger.write_text(new)
    with pytest.raises(ValueError, match="build inputs are stale"):
        builder.check_site(repo, output)


def test_site_refuses_duplicate_stable_id_before_promotion(corpus, builder, tmp_path):
    repo, source = corpus
    source.with_name("Distinct.yaml").write_text(source.read_text())
    output = tmp_path / "site"
    with pytest.raises(ValueError, match="Duplicate MIM ID"):
        builder.build_site(repo, output)
    assert not output.exists()


def test_site_refuses_unknown_record_id(corpus, builder, tmp_path):
    repo, source = corpus
    source.write_text(source.read_text().replace("MIM:0000001", "MIM:0000099"))
    with pytest.raises(ValueError, match="unknown or retired"):
        builder.build_site(repo, tmp_path / "site")


def test_tree_noscript_reaches_a_native_record(corpus, builder, tmp_path):
    repo, _ = corpus
    output = tmp_path / "site"
    builder.build_site(repo, output)
    tree = (output / "tree.html").read_text()
    fallback = re.search(r'<noscript>.*?<a href="([^"]+)"', tree, re.S)
    assert fallback and fallback[1] == "records/index.html"
    index = output / fallback[1]
    record = re.search(r'<a href="(ingredient/[^"]+\.html)"', index.read_text())
    assert record and "MIM:0000001" in (index.parent / record[1]).read_text()


def test_tree_navigation_from_catalogue_maps_and_records(corpus, builder, tmp_path):
    repo, _ = corpus
    text_map = (builder.render.TEMPLATES_DIR / "text_map.html").read_text()
    (repo / "docs/text_map.html").write_text(text_map.replace("__MAP_DATA_JSON__", "{}"))
    output = tmp_path / "site"
    builder.build_site(repo, output)
    pages = {
        "index.html": "tree.html",
        "browser.html": "tree.html",
        "text_map.html": "tree.html",
        "ingredient_umap.html": "tree.html",
        "ingredient_graph.html": "tree.html",
        "records/index.html": "../tree.html",
        "records/ingredient/mapped/Mix_tea.html": "../../../tree.html",
        "ingredient/MIM_0000001/index.html": "../../tree.html",
    }
    for page, href in pages.items():
        path = output / page
        assert re.search(
            rf'<a href="{re.escape(href)}"[^>]*>Ingredient Tree</a>', path.read_text()
        ), page
        assert (path.parent / href).resolve() == output / "tree.html"


def test_tree_category_labels_preserve_bookmarks(corpus, builder, tmp_path):
    import shutil
    import subprocess

    if not shutil.which("node"):
        pytest.skip("Node.js runs the local tree adapter")
    repo, _ = corpus
    output = tmp_path / "site"
    builder.build_site(repo, output)
    tree = (output / "tree.html").read_text()
    # Use the actual wrapper and portable adapter, stopping where the viewer mounts.
    payload = re.search(r'<script id="tree-records" type="application/json">(.*?)</script>', tree, re.S)
    wrapper = re.findall(r"<script>(.*?)</script>", tree, re.S)[-1]
    adapter = (builder.render.TEMPLATES_DIR / "mech_tree/portable-adapter.js").read_text()
    result = subprocess.run(
        [
            "node",
            "-e",
            """
            const document = {
              getElementById: () => ({textContent: process.argv[1]}),
              querySelector: () => ({addEventListener() {}}),
            };
            const MechTree = {mount(_, adapter) {
              const group = adapter.groups()[0];
              const rows = adapter.records('Ingredients', 'UNDEFINED_MIXTURE');
              console.log(JSON.stringify([group.children[0], rows.items[0].id]));
            }};
            """
            + adapter
            + wrapper,
            payload[1],
        ],
        text=True,
        capture_output=True,
        check=True,
    )
    category, member = json.loads(result.stdout)
    assert category == {"id": "UNDEFINED_MIXTURE", "label": "Undefined mixture", "count": 1}
    assert member == "MIM:0000001"


@pytest.mark.parametrize("fields", [{}, {"preferred_term": " \t "}], ids=["absent", "blank"])
def test_tree_falls_back_to_permanent_id_and_keeps_safe_text(corpus, builder, tmp_path, fields):
    repo, _ = corpus
    registry = Registry(
        (Mint("MIM:0000001", "Tea", "2026-11-08"), Mint("MIM:0000002", "Mint", "2026-11-08"))
    )
    (repo / REGISTRY_PATH).write_bytes(dump_registry(registry))
    (repo / LIFECYCLE_PATH).write_bytes(dump_lifecycle(registry))
    source = repo / "data/ingredients/unmapped/Mint + salt.yaml"
    source.parent.mkdir()
    source.write_text(yaml.safe_dump({"mim_id": "MIM:0000002", "identifier": "TEST:2", **fields}))
    output = tmp_path / "site"
    builder.build_site(repo, output)
    tree = (output / "tree.html").read_text()
    payload = re.search(r'<script id="tree-records" type="application/json">(.*?)</script>', tree, re.S)
    assert payload and "<script>" not in payload[1]
    rows = json.loads(payload[1])
    assert rows == [
        {
            "id": "MIM:0000001",
            "label": "Tea <script>alert(1)</script>",
            "group": "Ingredients",
            "categories": ["UNDEFINED_MIXTURE"],
            "url": "records/ingredient/mapped/Mix_tea.html",
        },
        {
            "id": "MIM:0000002",
            "label": "MIM:0000002",
            "group": "Ingredients",
            "categories": ["Unassigned ingredient type"],
            "url": "records/ingredient/unmapped/Mint_salt.html",
        },
    ]
    for row in rows:
        detail = (output / row["url"]).read_text()
        assert row["id"] in detail and 'href="../../../tree.html"' in detail
    assert 'href="browser.html"' in tree
    assert 'href="tree.html"' in (output / "browser.html").read_text()
    index = (output / "records/index.html").read_text()
    assert 'href="ingredient/unmapped/Mint_salt.html">MIM:0000002</a>' in index


def test_tree_ships_viewer_assets_literally(corpus, builder, tmp_path, monkeypatch):
    import shutil

    repo, _ = corpus
    templates = tmp_path / "templates"
    shutil.copytree(builder.render.TEMPLATES_DIR, templates)
    monkeypatch.setattr(builder.render, "TEMPLATES_DIR", templates)
    assets = templates / "mech_tree"
    for name, close in [
        ("mech-tree.js", "</script>"),
        ("portable-adapter.js", "</script>"),
        ("mech-tree.css", "</style>"),
        ("LICENSE-CODE", "-->"),
    ]:
        with (assets / name).open("ab") as stream:
            stream.write(b"\n/* literal fixture {{ harmless }} " + close.encode() + b" */\n")
    output = tmp_path / "site"
    builder.build_site(repo, output)
    tree = (output / "tree.html").read_text()
    assert "ProteinTraitsMech" in tree
    assert "literal fixture" not in tree
    for source in assets.iterdir():
        relative = f"mech_tree/{source.name}"
        assert f'"{relative}"' in tree
        assert (output / relative).read_bytes() == source.read_bytes()
