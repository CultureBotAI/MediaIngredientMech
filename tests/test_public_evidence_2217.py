"""Check the single-file canary and post-render privacy invariant (#2227, #2228)."""

import sys
from pathlib import Path

import pytest

from scripts.adhoc import public_evidence_2217 as evidence


def test_public_citation_preserved_without_masking_a_private_path():
    link = b"https://www.thermofisher.com/us/en" + evidence.LINUX_PREFIX + b"technical-resources/"
    assert evidence.project("source.yaml", link) == link
    for root in (evidence.HOME_PREFIX, evidence.LINUX_PREFIX):
        with pytest.raises(ValueError, match="Private root"):
            evidence.project("source.yaml", link + b" " + root + b"account/local")


@pytest.mark.parametrize("profile", sorted(evidence.SOURCES))
def test_canary_needs_only_the_source_record(tmp_path, monkeypatch, profile):
    monkeypatch.chdir(tmp_path)
    original = evidence.HOME_PREFIX + b"sample-account/Documents/VIMSS/ontology/Mechs/CultureMech/x"
    revision = evidence.SOURCES[profile][0]
    path = Path(evidence.RECORD)
    path.parent.mkdir(parents=True)
    path.write_bytes(original)

    def git(*args):
        if args == ("rev-parse", "HEAD"):
            return revision.encode()
        assert args == ("--no-replace-objects", "show", revision + ":" + evidence.RECORD)
        return original

    monkeypatch.setattr(evidence, "git", git)
    monkeypatch.setattr(sys, "argv", ["public_evidence", profile, "--one", "--write"])
    evidence.main()
    assert path.read_bytes() == b"CultureMech/x"
    assert [p for p in Path().rglob("*") if p.is_file()] == [path]


@pytest.mark.parametrize("prefix", [evidence.HOME_PREFIX, evidence.LINUX_PREFIX])
def test_final_output_checked_before_any_write(tmp_path, monkeypatch, prefix):
    monkeypatch.chdir(tmp_path)
    revision = evidence.SOURCES["1999"][0]
    Path("first").write_bytes(b"original")
    Path("second").write_bytes(b"original")
    changes = {"first": b"safe", "second": prefix + b"account"}
    monkeypatch.setattr(evidence, "git", lambda *args: revision.encode())
    monkeypatch.setattr(
        evidence,
        "projection",
        lambda *args, **kwargs: (revision, lambda name: b"original", changes, {}),
    )
    monkeypatch.setattr(sys, "argv", ["public_evidence", "1999", "--write"])
    with pytest.raises(ValueError, match="Private root"):
        evidence.main()
    assert Path("first").read_bytes() == Path("second").read_bytes() == b"original"
