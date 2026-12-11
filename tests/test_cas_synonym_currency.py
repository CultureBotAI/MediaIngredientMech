"""Preserve legacy CAS transport and separately verified node annotations.

The eleven #762 identities deliberately transport CAS as KGX node xref,
outside SSSOM synonyms. Only the exact subject/target/CAS triples captured
by the committed KG-Microbe runtime audit can use that route. Other rows
retain the original #403 `other`-column contract below.

`CAS:<rn>` in the `other` column is how the orderable number reaches KGX as a
synonym: kg-microbe's consolidator splits `other` on `|` and extends the
ontology entity's synonym list, but **only for symmetric rows**. The KG node
optimises for how it reads; the CAS keeps it findable (#398).

The tokens are fragile in a specific way that no existing check catches. They
are written into a *column*, and the file is regenerated wholesale by
`culturebotai-claw/scripts/build_mim_ingredient_sssom.py` followed by
`publish_sssom.py`. That publisher refuses to promote when the **row count**
would drop — which is exactly the wrong invariant here, because rebuilding
`other` without CAS support changes no row count at all. The whole 1,733-token
population can vanish through a green pipeline.

So this asserts the property against the published artifact and the bounded
node-xref audit: a symmetric row with a CAS must retain a verified transport
route. An unrelated row cannot inherit a reviewed annotation allowance.

Deliberately NOT asserted:

* a fixed count. Merges and regroundings legitimately move rows, and a hard
  1,733 would fail for reasons unrelated to CAS loss.
* anything about asymmetric rows. A CAS there is dropped by kg-microbe and
  would wrongly imply the broader parent is purchasable under the child's
  number, so its absence is correct, and the test pins that too.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import pytest
import yaml

from mediaingredientmech.export.reviewed_sssom import read_sssom
from mediaingredientmech.stable_ids import validate_id
from tests.stable_id_helpers import current_record, current_subject

ROOT = Path(__file__).resolve().parent.parent
SSSOM = ROOT / "mappings" / "ingredient_mappings.sssom.tsv"
MAPPED = ROOT / "data" / "curated" / "mapped_ingredients.yaml"
SYMMETRIC = {"skos:exactMatch", "skos:closeMatch"}
ANNOTATION_AUDIT = ROOT / "tests/resources/kgmicrobe_cas_transport_20260924.json"


@pytest.fixture(scope="module")
def annotation_routes():
    """Load exact triples whose separate node-xref transport was verified."""
    audit = json.loads(ANNOTATION_AUDIT.read_text())
    result = set()
    for item in audit["annotations"]:
        assert "cas:" + item["cas_rn"] in item["node_xrefs"]
        result.add((current_subject(item["subject_id"]), item["object_id"], item["cas_rn"]))
    return result


def _has_verified_node_xref(row, cas, annotation_routes):
    return (
        row["predicate_id"] == "skos:exactMatch"
        and (row["subject_id"], row["object_id"], cas) in annotation_routes
    )


def _cas_for(rec: dict) -> str | None:
    """The CAS a lab would order by — supplied form wins over the denoted one."""
    for sf in rec.get("supplied_form") or []:
        if (sf or {}).get("cas_rn") and str(sf["cas_rn"]).strip():
            return str(sf["cas_rn"]).strip()
    rn = str((rec.get("chemical_properties") or {}).get("cas_rn") or "").strip()
    return rn or None


def read_cas_rows(path, *, content=None):
    _, _, entries = read_sssom(path, content=content)
    if not entries:
        raise ValueError("CAS currency requires a nonempty SSSOM table")
    return entries


@pytest.fixture(scope="module")
def rows() -> list[dict]:
    return read_cas_rows(SSSOM)


def _mapped_ingredients():
    return yaml.safe_load(MAPPED.read_text(encoding="utf-8"))["ingredients"]


@pytest.fixture(scope="module")
def records() -> dict[str, dict]:
    """Historical by-label view used to reproduce the diagnostic in #1774."""
    return {str(r.get("preferred_term")): r for r in _mapped_ingredients()}


def index_mapped_owners(ingredients):
    owners = {}
    for record in ingredients:
        subject = validate_id(record["mim_id"])
        if subject in owners:
            raise ValueError(f"Duplicate mapped aggregate owner: {subject}")
        owners[subject] = record
    return owners


@pytest.fixture(scope="module")
def mapped_owners():
    return index_mapped_owners(_mapped_ingredients())


def _tokens(row: dict) -> set[str]:
    return {p.strip().lower() for p in (row.get("other") or "").split("|") if p.strip()}


def _subject_record(row: dict) -> dict:
    subject = row["subject_id"]
    if not subject.startswith("MIM:"):
        raise ValueError(f"Expected a MIM mapping subject: {subject}")
    return current_record(subject)


def cas_currency_findings(row, mapped_owners, annotation_routes):
    """Report each transport, mapped-owner or stale-token finding for one assertion."""
    owner = _subject_record(row)
    cas = _cas_for(owner)
    tokens = _tokens(row)
    subject = row["subject_id"]
    label = row["subject_label"]
    if row["predicate_id"] in SYMMETRIC:
        if (
            cas
            and f"cas:{cas}".lower() not in tokens
            and not _has_verified_node_xref(row, cas, annotation_routes)
        ):
            yield "missing_transport", (subject, label, cas, row["object_id"])
        mapped = mapped_owners.get(owner["mim_id"])
        if (
            mapped is None
            or mapped["preferred_term"] != label
            or label != owner["preferred_term"]
            or mapped["identifier"] != owner["identifier"]
            or _cas_for(mapped) != cas
        ):
            yield "mapped_owner_or_label", (subject, label, row["object_id"])
    for token in sorted(tokens):
        if token.startswith("cas:") and token[4:] != (cas or "").lower():
            yield "stale_cas", (subject, label, token, cas)


@pytest.fixture(scope="module")
def findings(rows, mapped_owners, annotation_routes):
    results = defaultdict(list)
    for row in rows:
        for kind, detail in cas_currency_findings(row, mapped_owners, annotation_routes):
            results[kind].append(detail)
    return results


def test_symmetric_rows_carry_their_records_cas(findings):
    """Every symmetric row must retain CAS through a verified output route."""
    missing = findings["missing_transport"]
    assert not missing, (
        f"{len(missing)} symmetric row(s) have no CAS token in `other` and no "
        f"verified node-xref transport (#403, #762).\n"
        f"Check the source-specific publication route; a row-count gate cannot "
        f"detect a lost annotation. Do not restore historical or invalid CAS.\n"
        f"First few: {missing[:5]}"
    )


def test_verified_annotation_routes_still_match_current_rows(rows, annotation_routes):
    """The bounded alternative cannot hide a changed target or corrected CAS."""
    actual = set()
    for row in rows:
        rec = _subject_record(row)
        if _has_verified_node_xref(row, _cas_for(rec), annotation_routes):
            assert rec["identifier"] == row["object_id"]
            actual.add((row["subject_id"], row["object_id"], _cas_for(rec)))
    assert actual == annotation_routes


@pytest.mark.parametrize("change", ["subject_id", "object_id", "predicate_id", "cas"])
def test_annotation_route_cannot_approve_an_unreviewed_triple(change, annotation_routes):
    """One changed component must lose the narrowly reviewed transport allowance."""
    row = {
        "subject_id": current_subject("MIM:Acriflavine"),
        "object_id": "NCIT:C76253",
        "predicate_id": "skos:exactMatch",
    }
    cas = "65589-70-0"
    assert _has_verified_node_xref(row, cas, annotation_routes)
    if change == "cas":
        cas = "8048-52-0"
    else:
        row[change] = "unreviewed:value"
    assert not _has_verified_node_xref(row, cas, annotation_routes)


def test_every_symmetric_row_resolves_to_a_record(findings):
    """The published label must identify the same owner in the mapped aggregate."""
    mismatches = findings["mapped_owner_or_label"]
    assert not mismatches, (
        f"{len(mismatches)} symmetric row(s) differ from their mapped owner or CAS: {mismatches[:5]}"
    )


def test_no_cas_tokens_on_asymmetric_rows(rows):
    """kg-microbe drops `other` on narrow/broadMatch — a CAS there is a claim
    that the broader parent is purchasable under the child's number."""
    stray = [
        (r["subject_label"], r["object_id"], r["predicate_id"])
        for r in rows
        if r["predicate_id"] not in SYMMETRIC and any(t.startswith("cas:") for t in _tokens(r))
    ]
    assert not stray, (
        f"{len(stray)} asymmetric row(s) carry a CAS in `other`: {stray[:5]}. "
        f"kg-microbe does not merge `other` into the parent entity for these, so "
        f"the token is dead weight — and if it were merged it would assert the "
        f"broader term is orderable under this record's number."
    )


def test_the_population_is_not_silently_empty(rows):
    """A floor, not a fixed count: curation moves rows, but a collapse to near
    zero means the column was rebuilt without CAS support rather than curated."""
    n = sum(1 for r in rows if any(t.startswith("cas:") for t in _tokens(r)))
    assert n > 1000, (
        f"only {n} row(s) carry a CAS token; ~1,700 is the curated population. "
        f"This is the shape of a wholesale rebuild dropping the column, not of "
        f"incremental curation."
    )


def test_no_row_publishes_a_cas_its_record_does_not_carry(findings):
    """The reverse direction, which was unguarded (#501).

    `test_symmetric_rows_carry_their_records_cas` checks that a record's CAS
    REACHES `other`. Nothing checked that a CAS in `other` still corresponds to
    the record. So adding was guarded, correcting was guarded (the old value
    fails the equality check), and REMOVING was not -- the row is simply skipped
    as "no CAS on record".

    Removal is the case where the published value is most likely to be wrong
    rather than merely stale. #500 removed 20 CAS numbers that named a hydrate's
    ANHYDROUS parent, and all 20 kept publishing to KGX until this was added.

    `_cas_for` is deliberately reused rather than reading `chemical_properties`
    directly: a `supplied_form` CAS is the number a lab orders by and is
    legitimate even when the denoted form carries none. Reading the wrong field
    strips D-lyxose's real value.
    """
    orphans = findings["stale_cas"]
    assert not orphans, (
        f"{len(orphans)} row(s) publish a CAS the record does not carry, which "
        f"reaches KGX as a synonym: {orphans[:4]}"
    )


def test_historical_label_cannot_hide_a_missing_or_unowned_cas():
    row = {
        "subject_id": current_subject("MIM:Acriflavine"),
        "subject_label": "old spelling",
        "predicate_id": "skos:exactMatch",
        "object_id": "NCIT:C76253",
        "other": "CAS:other-owner",
    }
    problems = dict(cas_currency_findings(row, {}, set()))
    assert problems["missing_transport"][2] == "65589-70-0"
    assert problems["stale_cas"][2:] == ("cas:other-owner", "65589-70-0")


def test_symmetric_row_cannot_use_another_mapped_owners_label():
    owner = current_record("MIM:Acriflavine")
    row = {
        "subject_id": owner["mim_id"],
        "subject_label": "Other owner",
        "predicate_id": "skos:exactMatch",
        "object_id": "NCIT:C76253",
    }
    other = {"mim_id": "MIM:0000001", "preferred_term": "Other owner"}
    problems = dict(cas_currency_findings(row, index_mapped_owners([owner, other]), set()))
    assert "mapped_owner_or_label" in problems


def test_shared_labels_preserve_both_owners_in_either_order():
    owner = current_record("MIM:Acriflavine")
    other = {**owner, "mim_id": "MIM:0000001", "identifier": "unrelated:record"}
    row = {
        "subject_id": owner["mim_id"],
        "subject_label": owner["preferred_term"],
        "predicate_id": "skos:exactMatch",
        "object_id": owner["identifier"],
        "other": "CAS:65589-70-0",
    }
    for order in ([owner, other], [other, owner]):
        mapped = index_mapped_owners(order)
        assert len(mapped) == 2
        assert list(cas_currency_findings(row, mapped, set())) == []
    with pytest.raises(ValueError, match="Duplicate mapped aggregate owner"):
        index_mapped_owners([owner, owner])


def test_cas_table_rejects_empty_and_malformed_inputs():
    header = b"# mapping_set_id: urn:test\n# predicate_semantics: skos\n"
    fields = b"subject_id\tsubject_label\tpredicate_id\tobject_id\tobject_label\tother\n"
    with pytest.raises(ValueError, match="mapping_set_id"):
        read_cas_rows(SSSOM, content=b"")
    with pytest.raises(ValueError, match="nonempty"):
        read_cas_rows(SSSOM, content=header + fields)
    with pytest.raises(ValueError, match="row width"):
        read_cas_rows(SSSOM, content=header + fields + b"MIM:0000001\n")
