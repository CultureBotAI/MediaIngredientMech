"""The ChEBI bytes used by row 2108 must also supply its digest (MIM #1865)."""

import hashlib
import io
import json
from unittest.mock import Mock

import pytest

from scripts.adhoc import review_nicotinic_acid_scope_1862 as review


class OnePassInput(io.BytesIO):
    def seek(self, *args):
        raise io.UnsupportedOperation("This input supports one pass")


def test_hash_the_parsed_authority_bytes(monkeypatch):
    nodes = [
        {"id": f"http://purl.obolibrary.org/obo/{curie.replace(':', '_')}"}
        for curie in sorted(review.TARGETS)
    ]
    raw = json.dumps({"graphs": [{"nodes": nodes}]}).encode()
    path = Mock()
    path.open.side_effect = [OnePassInput(raw), OnePassInput(raw + b"\n")]
    monkeypatch.setattr(review, "CHEBI", hashlib.sha256(raw).hexdigest())
    assert set(review.read_authorities(path)) == review.TARGETS
    with pytest.raises(ValueError, match="Changed ChEBI release"):
        review.read_authorities(path)
