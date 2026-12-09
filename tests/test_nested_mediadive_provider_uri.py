"""The nested inventory resolves only complete MediaDive solution URLs (#1975)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
from rank_nested_mediadive_materials import provider_uri  # noqa: E402


@pytest.mark.parametrize(
    "route",
    [
        "download/solution/4178/pdf",
        "download/solution/4178",
        "rest/solution/4178",
        "solution/4178/",
    ],
)
def test_recognizes_the_original_provider_record(route):
    assert provider_uri(f"https://mediadive.dsmz.de/{route}") == "mediadive.solution:4178"


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/download/solution/4178/pdf",
        "https://mediadive.dsmz.de/download/medium/4178/pdf",
        "https://mediadive.dsmz.de/rest/solution/4178/pdf",
        "https://mediadive.dsmz.de/download/solution/4178//pdf",
        "https://mediadive.dsmz.de/download/solution/4178/pdf?x=595",
        "https://mediadive.dsmz.de/download/solution/4178/pdf#595",
        "https://mediadive.dsmz.de/download/solution/4178/pdf, see stock 595",
        "https://mediadive.dsmz.de/download/solution/41\t78/pdf",
        "https://mediadive.dsmz.de/down\nload/solution/4178/pdf",
        "https://media\rdive.dsmz.de/download/solution/4178/pdf",
        "https://mediadive.dsmz.de/download/solution/4178/pdf?",
        "https://mediadive.dsmz.de/download/solution/4178/pdf#",
    ],
)
def test_does_not_bind_an_unrelated_or_ambiguous_reference(url):
    assert provider_uri(url) is None
