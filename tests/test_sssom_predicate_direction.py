"""Pin the asymmetric-predicate direction now that both repos have moved (#390).

Until #390 this file asserted something wrong by the SKOS spec, on purpose. MIM
wrote `skos:narrowMatch` for *"MIM:X is a kind-of Y"*, which is the inverse of
the spec -- `skos:narrowMatch` is a sub-property of `skos:narrower`, so
`A narrowMatch B` asserts **B is narrower than A** -- and kg-microbe read it the
same inverted way, so every row still produced a correct `biolink:subclass_of`
edge. A one-sided fix would have inverted every one of them, silently, so the
old test refused `broadMatch` and asked whoever tripped it one question: *is the
kg-microbe half landing too?*

It has landed (Knowledge-Graph-Hub/kg-microbe#822, `97d458f75`), and not as the
branch-swap this file once anticipated but as something order-independent: the
mapping set declares its own semantics in its header,

    # predicate_semantics: skos

and a reader treats absence as the legacy convention. The consolidator reads the
declaration and re-emits it into the unified set, so the whole chain follows it.
Verified with kg-microbe's own indexer at the cutover: the legacy file under the
legacy reading and the flipped file under the SKOS reading yield identical
parent edges, 166 of 166 -- and the flipped file with the declaration stripped
inverts all of them. The header line is load-bearing, which is why Rule L and
the tests below pin the rows and the declaration *together*.
"""

import ast
import csv
from pathlib import Path

import pytest
import yaml

from mediaingredientmech.export.reviewed_sssom import capture_permanent_identity, permanent_subject
from tests.stable_id_helpers import legacy_registry_slug

ROOT = Path(__file__).parent.parent
SSSOM = ROOT / "mappings" / "ingredient_mappings.sssom.tsv"

ASYMMETRIC = {"skos:narrowMatch", "skos:broadMatch"}
ADDITIONAL_MAPPING_PATH = Path("src/mediaingredientmech/additional_mappings.py")


def _rows():
    with SSSOM.open(encoding="utf-8") as fh:
        return list(csv.DictReader(
            (line for line in fh if not line.startswith("#")), delimiter="\t"))


def _header():
    with SSSOM.open(encoding="utf-8") as fh:
        return [line for line in fh if line.startswith("#")]


def test_parent_anchoring_rows_are_broadmatch():
    """ "MIM:X is a kind-of Y" is `skos:broadMatch`: Y is the broader concept."""
    rows = _rows()
    asym = [r for r in rows if r["predicate_id"] in ASYMMETRIC]
    narrow = [r for r in asym if r["predicate_id"] == "skos:narrowMatch"]
    assert asym, "no asymmetric rows at all — has the corpus changed shape?"
    assert not narrow, (
        f"{len(narrow)} skos:narrowMatch row(s) found, e.g. "
        f"{[(r['subject_label'], r['object_id']) for r in narrow[:3]]}.\n"
        f"Since #390 the set declares SKOS semantics, under which narrowMatch "
        f"asserts the OBJECT is narrower. For a MIM record anchored to an OBO "
        f"parent that is backwards: kg-microbe would index the ontology term as "
        f"a child of the MIM record. Use skos:broadMatch. A genuine narrowMatch "
        f"(the MIM record is the broader concept) is possible but was absent from "
        f"the corpus at the cutover, so check it is not a legacy-convention row."
    )


def test_the_set_declares_skos_semantics_at_the_top_level():
    """The declaration is load-bearing: without it every parent edge inverts."""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "validate_sssom_invariants", ROOT / "scripts" / "validate_sssom_invariants.py"
    )
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    assert validator.declared_predicate_semantics(_header()) == "skos"


def test_a_nested_key_does_not_count_as_the_declaration():
    """SSSOM headers are nested YAML; kg-microbe reads top-level keys only (#831)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "validate_sssom_invariants", ROOT / "scripts" / "validate_sssom_invariants.py"
    )
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    nested = ["# extension_definitions:\n", "#   predicate_semantics: skos\n"]
    assert validator.declared_predicate_semantics(nested) == ""
    assert validator.declared_predicate_semantics(["# predicate_semantics: skos\n"]) == "skos"
    assert validator.declared_predicate_semantics(['# predicate_semantics: "skos"\n']) == "skos"


def test_rule_l_rejects_a_flipped_set_with_no_declaration():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "validate_sssom_invariants", ROOT / "scripts" / "validate_sssom_invariants.py"
    )
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    rows = [{"predicate_id": "skos:broadMatch"}]
    assert list(validator.evaluate_rule_l([], rows)), "absence must not pass"
    assert list(validator.evaluate_rule_l(["# predicate_semantics: legacy\n"], rows))
    assert list(validator.evaluate_rule_l(["# predicate_semantics: skos\n"], rows)) == []


def _contains_legacy_predicate(source, node):
    if not isinstance(node, ast.Constant) or not isinstance(node.value, (str, bytes)):
        return False
    # Latin-1 preserves every byte, including an ASCII predicate in binary JSON.
    value = node.value.decode("latin-1") if isinstance(node.value, bytes) else node.value
    predicate = "skos:narrowMatch"
    if predicate not in value:
        return False
    quoted = f'"{predicate}"'
    return (
        value == predicate
        or quoted in value
        or quoted in (ast.get_source_segment(source, node) or "")
    )


def _additional_mapping_legacy_literals(source):
    """Only the closed PREDICATES set used for membership may contain this literal."""
    tree = ast.parse(source)
    nodes = list(ast.walk(tree))
    uses = {node for node in nodes if isinstance(node, ast.Name) and node.id == "PREDICATES"}
    membership_uses = set()
    for node in nodes:
        match node:
            case ast.Compare(
                ops=[ast.In() | ast.NotIn()],
                comparators=[ast.Name(id="PREDICATES") as name],
            ):
                membership_uses.add(name)
    literals = {node for node in nodes if _contains_legacy_predicate(source, node)}
    predicates = {"skos:exactMatch", "skos:closeMatch", "skos:broadMatch", "skos:narrowMatch"}
    for statement in tree.body:
        match statement:
            case ast.Assign(
                targets=[ast.Name(id="PREDICATES") as target],
                value=ast.Set(elts=members),
            ):
                values = {member.value for member in members if isinstance(member, ast.Constant)}
                if (
                    len(members) == len(predicates)
                    and values == predicates
                    and membership_uses
                    and uses == membership_uses | {target}
                ):
                    literals.difference_update(members)
    return sorted(node.lineno for node in literals)


def _legacy_predicate_offenders(root):
    allowed_fragments = ('"skos:narrowMatch", "skos:broadMatch"',)  # direction-agnostic sets
    # These consumers read valid SKOS mappings and project narrowMatch in the
    # inverse direction; neither publishes SSSOM predicates. Their opposite
    # broad/narrow orientations are tested in the KGX and semantic-gate suites.
    input_consumers = {
        Path("src/mediaingredientmech/export/kgx.py"),
        Path("src/mediaingredientmech/validation/semantic_release.py"),
        Path("src/mediaingredientmech/identity_projection.py"),  # historical read-only verifier
    }
    offenders = []
    for folder in ("scripts", "src"):
        for path in (root / folder).rglob("*.py"):
            relative = path.relative_to(root)
            if relative in input_consumers:
                continue
            source = path.read_text(encoding="utf-8")
            if relative == ADDITIONAL_MAPPING_PATH:
                offenders.extend(
                    f"{relative}:{n}" for n in _additional_mapping_legacy_literals(source)
                )
                continue
            for number, line in enumerate(source.splitlines(), 1):
                if '"skos:narrowMatch"' not in line or line.lstrip().startswith("#"):
                    continue
                if any(fragment in line for fragment in allowed_fragments):
                    continue
                offenders.append(f"{relative}:{number}")
    return offenders


def test_no_script_emits_the_legacy_literal():
    """Parent-anchoring writers use PREDICATE_BROAD, never the old inverted literal."""
    offenders = _legacy_predicate_offenders(ROOT)
    assert not offenders, (
        f"hardcoded legacy predicate literal at {offenders}. Import PREDICATE_BROAD "
        f"from mediaingredientmech.sssom_grading for a parent-anchoring row (#390)."
    )


# Same spelling as the captured producer, so the positive test exercises the original failure.
CONTRACT_SET_SOURCE = '{"skos:exactMatch", "skos:closeMatch", "skos:broadMatch", "skos:narrowMatch"}'


@pytest.mark.parametrize(
    ("after_declaration", "after_membership", "lines"),
    [
        ("", "", []),
        ("; emit('skos:narrowMatch')", "", [1]),
        ("", '\nrow["predicate_id"] = "skos:narrowMatch"', [3]),
        ("", '; emit("skos:narrowMatch")', [2]),
        pytest.param("", "\nwriter.write('{\"predicate_id\":\"skos:narrowMatch\"}')", [3], id="serialized-json"),
        pytest.param("", "\nwriter.write(b'{\"predicate_id\":\"skos:narrowMatch\"}')", [3], id="serialized-json-bytes"),
        pytest.param(
            "", "\n" + r'writer.write("{\"predicate_id\":\"skos:narrowMatch\"}")',
            [3], id="escaped-json",
        ),
        pytest.param(
            "", "\n" + r'writer.write(b"{\"predicate_id\":\"skos:narrowMatch\"}")',
            [3], id="escaped-json-bytes",
        ),
        pytest.param(
            "", "\n" + r"""writer.write('{"predicate_id":"skos:' 'narrowMatch"}')""",
            [3], id="adjacent-json",
        ),
        ("", '\nemit(("skos:narrowMatch", "skos:broadMatch")[0])', [3]),
        ("", "\nemit(next(iter(PREDICATES)))", [1]),
        ("", "\nselected = PREDICATES", [1]),
    ],
)
def test_contract_membership_never_excuses_an_emission(
    tmp_path, after_declaration, after_membership, lines
):
    contract = tmp_path / ADDITIONAL_MAPPING_PATH
    contract.parent.mkdir(parents=True)
    contract.write_text(
        f"PREDICATES = {CONTRACT_SET_SOURCE}{after_declaration}\n"
        f'valid = row["predicate_id"] in PREDICATES{after_membership}',
        encoding="utf-8",
    )
    assert _legacy_predicate_offenders(tmp_path) == [f"{ADDITIONAL_MAPPING_PATH}:{n}" for n in lines]


@pytest.mark.parametrize(
    ("path", "members", "usage"),
    [
        ("scripts/writer.py", CONTRACT_SET_SOURCE, "x in PREDICATES"),
        (ADDITIONAL_MAPPING_PATH, '{"skos:broadMatch", "skos:narrowMatch"}', "x in PREDICATES"),
        (ADDITIONAL_MAPPING_PATH, CONTRACT_SET_SOURCE, "True"),
    ],
)
def test_contract_recognition_requires_its_path_closed_set_and_membership(
    tmp_path, path, members, usage
):
    source = tmp_path / path
    source.parent.mkdir(parents=True)
    source.write_text(f"PREDICATES = {members}\nvalid = {usage}\n", encoding="utf-8")
    assert _legacy_predicate_offenders(tmp_path) == [f"{path}:1"]


def test_every_asymmetric_subject_has_its_registry_row():
    """Rule B1, restated as a test.

    The parent-index translates `MIM:<slug>` to a kg-microbe primary using the
    sibling registry exactMatch row. Without it the asymmetric row still parses
    but the subject never resolves, so the edge is dropped rather than inverted —
    a different failure, equally silent.
    """
    rows = _rows()
    by_subject = {}
    for r in rows:
        by_subject.setdefault(r["subject_id"], []).append(r)

    stable = None
    if any(r["predicate_id"] in ASYMMETRIC and permanent_subject(r["subject_id"]) for r in rows):
        metadata = yaml.safe_load("".join(line[1:].removeprefix(" ") for line in _header()))
        stable = capture_permanent_identity(ROOT, metadata)
    missing = []
    for r in rows:
        if r["predicate_id"] not in ASYMMETRIC:
            continue
        subject = r["subject_id"]
        if not subject.startswith("MIM:"):
            continue
        if permanent_subject(subject):
            assert stable is not None
            stable.require(subject, r["subject_label"])
            continue
        slug = legacy_registry_slug(subject)
        ok = any(
            s["predicate_id"] == "skos:exactMatch"
            and s["object_id"].startswith(("kgmicrobe.ingredient:", "kgmicrobe.compound:"))
            and s["object_id"].split(":", 1)[1] == slug
            for s in by_subject[subject]
        )
        if not ok:
            missing.append(subject)
    if stable is not None:
        stable.verify()
    assert not missing, (
        f"{len(missing)} asymmetric subject(s) lack the registry exactMatch row "
        f"whose object local-part equals the subject slug: {sorted(set(missing))[:5]}. "
        f"Note the local part must match the slug EXACTLY, hyphens included — "
        f"`MIM:Dry_Cow-manure` needs `kgmicrobe.ingredient:dry_cow-manure`, not "
        f"`dry_cow_manure`.")
