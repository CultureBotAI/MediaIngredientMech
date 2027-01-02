"""Ingredient detail pages expose typed component partonomy (#369)."""

from urllib.parse import quote

import yaml

from mediaingredientmech import render_ingredient_pages as render
from tests.test_browser_accessibility import Elements


def test_ingredient_cross_site_search_uses_the_recipe_browser():
    term = "L-α + Mg/Fe & 5% #1?"
    page = render.make_env().get_template("ingredient.html.j2").render(
        ingredient={"identifier": "CHEBI:1", "preferred_term": term}
    )
    host = "https://culturebotai.github.io/"
    links = [
        a["href"]
        for a in Elements(page).find("a")
        if a.get("href", "").startswith(host) and a["href"] != host + "mechs/"
    ]
    assert links == [host + "CultureMech/app/browser.html?q=" + quote(term, safe="")]
    assert "Search CultureMech" in page


def test_component_partonomy_is_rendered_with_micro_link(tmp_path, monkeypatch):
    monkeypatch.setattr(render, "REPO_ROOT", tmp_path)
    source = tmp_path / "data" / "ingredients" / "mapped" / "Test_Mix.yaml"
    source.parent.mkdir(parents=True)
    source.write_text(
        yaml.safe_dump(
            {
                "identifier": "kgmicrobe.ingredient:test_mix",
                "preferred_term": "Test mix",
                "mapping_status": "MAPPED",
                "ingredient_type": "UNDEFINED_MIXTURE",
                "components": [
                    {
                        "component_name": "clarified rumen fluid",
                        "component_id": "MICRO:0000520",
                        "reference_scope": "EXTERNAL_TERM",
                    }
                ],
                "component_assertion": {
                    "method": "LABEL_ENUMERATION",
                    "completeness": "COMPLETE",
                    "evidence": [
                        {
                            "evidence_type": "SOURCE_LABEL",
                            "source": "microbedecoder",
                            "source_record": "Test mix",
                        }
                    ],
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    output_dir = tmp_path / "pages" / "ingredient"
    status, _, slug = render.render_one(render.make_env(), source, output_dir, force=True)
    assert status == "rendered"
    html = (output_dir / f"{slug}.html").read_text(encoding="utf-8")
    assert "Material components" in html
    assert "LABEL_ENUMERATION" in html
    assert "clarified rumen fluid" in html
    assert "MICRO_0000520" in html


def test_micro_curie_has_an_ols_resolver():
    assert "MICRO_0000520" in render.curie_to_url("MICRO:0000520")


def test_stable_mim_curie_uses_permanent_prefix_only():
    assert render.curie_to_url("MIM:0000001") == (
        "https://culturebotai.github.io/MediaIngredientMech/ingredient/MIM_0000001"
    )
    assert render.curie_to_url("MIM:legacy_slug") == ""
    assert render.curie_to_url("MIM:0000000") == ""


def test_rejected_labels_are_not_rendered_as_synonyms(tmp_path, monkeypatch):
    monkeypatch.setattr(render, "REPO_ROOT", tmp_path)
    source = tmp_path / "data" / "ingredients" / "mapped" / "Reviewed.yaml"
    source.parent.mkdir(parents=True)
    source.write_text(
        yaml.safe_dump(
            {
                "identifier": "CHEBI:1",
                "preferred_term": "Reviewed material",
                "synonyms": [
                    {
                        "synonym_text": "Accepted alias",
                        "synonym_type": "EXACT_SYNONYM",
                        "source": "curator",
                    },
                    {
                        "synonym_text": "Wrong upstream candidate",
                        "synonym_type": "REJECTED_LABEL",
                        "source": "upstream enrichment",
                    },
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    output_dir = tmp_path / "pages" / "ingredient"

    status, _, slug = render.render_one(render.make_env(), source, output_dir, force=True)

    assert status == "rendered"
    html = (output_dir / f"{slug}.html").read_text(encoding="utf-8")
    synonym_section, rejected_section = html.split(
        '<section id="rejected-labels">', maxsplit=1
    )
    assert "Accepted alias" in synonym_section
    assert "Wrong upstream candidate" not in synonym_section
    assert "Rejected enrichment labels" in rejected_section
    assert "Wrong upstream candidate" in rejected_section
    assert "not synonyms and do not resolve" in rejected_section


def test_record_wrapping_is_limited_to_structure_strings_and_urls():
    css = (render.TEMPLATES_DIR / "style.css").read_text()
    assert "body { overflow-wrap: anywhere" not in css
    assert "overflow-x: auto" in css
    assert ".structure, .web-address { overflow-wrap: anywhere; }" in css

    template = render.make_env().get_template("ingredient.html.j2")
    page = template.render(
        ingredient={
            "identifier": "CHEBI:16842",
            "preferred_term": "Formaldehyde",
            "chemical_properties": {"smiles": "C=O", "inchi": "InChI=1S/CH2O/c1-2/h1H2"},
            "ontology_mapping": {
                "evidence": [{"notes": "See https://example.org/ingredients/1 and CHEBI:16842"}],
            },
        },
        path_up="../../",
    )
    assert page.count('class="structure"') == 2
    assert page.count('class="web-address"') == 1
    assert 'placeholder="Name, synonym or ID"' in page
    assert 'placeholder="Name, synonym or ID"' in render.INDEX_TEMPLATE
