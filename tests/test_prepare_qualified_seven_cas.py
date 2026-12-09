"""Exercise the input selection around the native corrected-source CAS verifier (#1879)."""

import copy
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
import prepare_qualified_seven_cas as selected  # noqa: E402


def test_changed_original_operator_record_fails_before_loading_any_program(tmp_path):
    witness = tmp_path / "operator.json"
    witness.write_text("{}")
    with pytest.raises(ValueError, match="unrecognized qualified operator witness"):
        selected.operator(tmp_path, witness)


@pytest.mark.parametrize(
    "filename,digest_name",
    [
        ("m5-repaired-operator.json", "REPAIRED_OPERATOR_RECORD_SHA"),
        ("m5-composed-operator.json", "COMPOSED_OPERATOR_RECORD_SHA"),
    ],
)
def test_preflight_names_the_selected_m5_capture(monkeypatch, filename, digest_name):
    root = Path(__file__).resolve().parents[1]
    path = (
        root / "reports/successor_sssom_20261208/qualified-seven-cas-1879" / filename
    )
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == getattr(selected, digest_name)
    monkeypatch.setitem(
        sys.modules, "kg_microbe_utils", SimpleNamespace(stable_mim=SimpleNamespace())
    )
    result = selected.preflight(
        {"canonical": {}, "entries": []}, json.loads(raw)["operator_revision"], digest
    )
    assert result["operator_witness_sha256"] == digest != selected.OPERATOR_RECORD_SHA
    assert result["bound_claims_written"] is result["scientific_approval_added"] is False


def test_composed_m5_capture_keeps_the_complete_roster_and_historical_runtime():
    directory = Path(__file__).resolve().parents[1] / "reports/successor_sssom_20261208/qualified-seven-cas-1879"
    composed = json.loads((directory / "m5-composed-operator.json").read_bytes())
    prior_raw = (directory / "m5-repaired-operator.json").read_bytes()
    assert hashlib.sha256(prior_raw).hexdigest() == selected.REPAIRED_OPERATOR_RECORD_SHA
    prior = json.loads(prior_raw)
    assert composed["operator_revision"] == "a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2"
    assert composed["runtime"] == prior["runtime"]
    assert len(composed["source_files"]) == 50
    assert len(composed["publication_files"]) == 53
    assert set(composed["publication_files"]) == set(prior["publication_files"])
    assert all(composed["publication_files"][path] == pin for path, pin in composed["source_files"].items())
    assert {
        path for path, pin in prior["publication_files"].items()
        if composed["publication_files"][path] != pin
    } == {
        "docs/EXPANDED_SOURCE_CORRECTION.md",
        "src/mediaingredientmech/curate/expanded_source_qualification.py",
        "src/mediaingredientmech/curate/qualified_correction_producer.py",
        "src/mediaingredientmech/curate/stable_sssom_publication.py",
    }


def test_bind_cli_reports_the_verified_operator_without_changing_the_claims(
    tmp_path, monkeypatch, capsys
):
    witness = (
        Path(__file__).resolve().parents[1]
        / "reports/successor_sssom_20261208/qualified-seven-cas-1879/m5-repaired-operator.json"
    )
    revision = json.loads(witness.read_bytes())["operator_revision"]
    digest = hashlib.sha256(witness.read_bytes()).hexdigest()
    claims = {"entries": [], "source_correction": {"path": "endpoint.json", "sha256": "a" * 64}}
    monkeypatch.setattr(selected, "operator", lambda root, path: (None, None, revision, digest))
    monkeypatch.setattr(selected.seven, "select", lambda *args: {})
    monkeypatch.setattr(selected, "bind", lambda *args, **kwargs: claims)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "prepare_qualified_seven_cas",
            "--acquisition",
            str(tmp_path),
            "--claw",
            str(tmp_path),
            "--historical",
            str(tmp_path),
            "--operator",
            str(tmp_path),
            "--operator-witness",
            str(witness),
            "bind",
            "--target",
            str(tmp_path),
            "--target-head",
            "b" * 40,
            "--endpoint",
            "endpoint.json",
            "--endpoint-sha256",
            "a" * 64,
        ],
    )
    selected.main()
    receipt = json.loads(capsys.readouterr().out)
    assert (receipt["operator_revision"], receipt["operator_witness_sha256"]) == (revision, digest)
    assert receipt["claims"] == {
        "path": selected.CLAIMS,
        "sha256": selected.five.sha(selected.five.json_bytes(claims)),
    }
    assert receipt["written"] is receipt["scientific_approval_added"] is False


def test_first_source_read_and_separate_original_row_must_agree_in_every_cell():
    prior = {
        "row_position": 1841,
        "row": {"other": "held", "comment": "original"},
        "owner": {"mim_id": "MIM:0001639"},
        "action": "RETAIN_INVALID_CAS_WITHHOLD",
        "invalid_tokens": [{"field": "other", "token": "CAS:89471-28-0"}],
    }
    selected.seven.require_retained_claim(copy.deepcopy(prior), prior, prior["row"])
    first_read = copy.deepcopy(prior)
    first_read["row"]["comment"] = "changed between reads"
    with pytest.raises(ValueError, match="retained diagnostic differs at 1841"):
        selected.seven.require_retained_claim(first_read, prior, prior["row"])


def request_fixture(tmp_path):
    """Model the binder interface only. Native scientific authority is tested on real inputs separately."""
    head = "b" * 40
    rows = [
        {"subject": str(i), "comment": "original"}
        for i in range(1, max(selected.seven.POSITIONS) + 1)
    ]
    payloads = {
        "canonical.tsv": json.dumps(rows).encode(),
        "final-holds.json": b"original holds",
        "stage/manifest.json": b"selected stage",
        "receipts/application.json": b"selected receipt",
    }

    def pin(path):
        return hashlib.sha256(payloads[path]).hexdigest()

    claims = {
        "canonical": {"path": "canonical.tsv", "sha256": pin("canonical.tsv")},
        "evidence_inputs": {"final-holds.json": pin("final-holds.json")},
        "entries": [
            {
                "row_position": pos,
                "row": rows[pos - 1].copy(),
                "action": (
                    "RETIRE_INVALID_CAS"
                    if pos in selected.seven.RETIRE
                    else "RETAIN_INVALID_CAS_WITHHOLD"
                ),
                "evidence": ["final-holds.json"],
            }
            for pos in selected.seven.POSITIONS
        ],
    }
    return head, payloads, pin, claims


@pytest.mark.parametrize(
    "defect",
    [
        None,
        "write",
        "partial",
        "target_head",
        "changed_input",
        "row_comment",
        "incomplete",
        "ancestry",
    ],
)
def test_claims_are_bound_only_after_native_current_selection_and_final_checks(tmp_path, defect):
    head, payloads, pin, claims = request_fixture(tmp_path)
    if defect == "partial":
        claims["entries"].pop()
    if defect == "row_comment":
        claims["entries"][0]["row"]["comment"] = "unreviewed"
    original = copy.deepcopy(claims)
    called = []
    ref = {"path": "endpoint.json", "sha256": "a" * 64}

    def git(root, command, *args):
        if command == "rev-parse":
            return ("c" * 40 if defect == "target_head" else head).encode()
        if command == "merge-base":
            assert args == ("--is-ancestor", selected.five.REVISION, head)
            return b""
        assert command == "show"
        return payloads[args[0].split(":", 1)[1]]

    def read(name, digest):
        assert digest == pin(name)
        return b"different" if defect == "changed_input" else payloads[name]

    inputs = SimpleNamespace(read=read, verify=lambda: called.append("inputs"))
    api = SimpleNamespace(
        require=selected.five.expect,
        git=git,
        root_path=lambda root, role: root,
        Inputs=lambda root: inputs,
    )
    endpoint = SimpleNamespace(
        reference={
            k: {"path": path, "sha256": pin(path)}
            for k, path in (
                ("manifest", "stage/manifest.json"),
                ("receipt", "receipts/application.json"),
            )
        },
        check=lambda: called.append("endpoint"),
    )

    def successor(root, reference, captured, *, generation):
        assert (root, reference, captured, generation) == (tmp_path, ref, inputs, True)
        if defect == "incomplete":
            raise ValueError("native endpoint incomplete")
        called.append("successor")
        return endpoint

    def check(proof, active, reference):
        assert (
            proof["cas_dispositions"]["content"]["source_correction"] == ref
            and active is endpoint
            and reference is ref
        )
        if defect == "ancestry":
            raise ValueError("native ancestry rejected")
        called.append("cas")

    pub = SimpleNamespace(
        native=lambda: api,
        _successor=successor,
        _cas_source_correction=check,
        require=selected.five.expect,
        read_sssom=lambda path, *, content: ({}, [], json.loads(content)),
    )
    files = object()
    persisted = []

    def store(root, directory, path, raw, terminal, review_files):
        assert (root, directory, path, review_files) == (
            tmp_path,
            str(Path(selected.CLAIMS).parent),
            selected.CLAIMS,
            files,
        )
        terminal()
        persisted.append(json.loads(raw))
        terminal()

    scripts = {
        "src/mediaingredientmech/curate/immutable_source_evidence.py": SimpleNamespace(store=store),
        "scripts/record_review.py": files,
    }
    cap = SimpleNamespace(
        root=tmp_path,
        check_context=lambda root, revision: called.append("producer"),
        script=scripts.__getitem__,
    )
    if defect not in (None, "write"):
        match = {
            "partial": "all seven",
            "target_head": "wrong corrected target",
            "changed_input": "original CAS evidence differs",
            "row_comment": "CAS claim payload differs from captured canonical row",
            "incomplete": "native endpoint incomplete",
            "ancestry": "native ancestry rejected",
        }[defect]
        with pytest.raises(ValueError, match=match):
            selected.bind(claims, cap, pub, head, tmp_path, head, ref)
        assert claims == original
        assert "producer" not in called
        return

    result = selected.bind(claims, cap, pub, head, tmp_path, head, ref, write=defect == "write")
    assert claims == original
    assert called == ["successor", "cas"] + ["endpoint", "inputs", "producer"] * (
        2 if defect == "write" else 1
    )
    assert persisted == ([result] if defect == "write" else [])
    assert result["head"] == head and result["source_correction"] == ref
    for before, after in zip(original["entries"], result["entries"], strict=True):
        assert after == {
            **before,
            "evidence": [*before["evidence"], "stage/manifest.json", "receipts/application.json"],
        }
    assert result["evidence_inputs"] == {
        **original["evidence_inputs"],
        "stage/manifest.json": pin("stage/manifest.json"),
        "receipts/application.json": pin("receipts/application.json"),
    }
