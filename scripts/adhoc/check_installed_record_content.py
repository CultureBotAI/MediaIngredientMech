"""Verify a non-editable ingredient wheel's pinned assets and public directory render.

Run with an isolated interpreter containing the wheel. Input is the installed
package; output is a temporary one-record HTML index and a receipt (issue #2108,
2026-12-12).
"""

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from mediaingredientmech import content_profile, render_ingredient_pages
from mediaingredientmech_claw_facets import facets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-revision", required=True, help="Full SHA of the reviewed CLAW release")
    expected_revision = parser.parse_args().expected_revision
    for module in (content_profile, render_ingredient_pages, facets):
        assert Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), (
            f"Expected a wheel-installed module inside the environment: {module.__file__}"
        )
    release = Path(facets.__file__).parent
    revision = facets.verify(release)
    if revision != expected_revision:
        raise SystemExit(f"Installed release {revision} differs from expected revision {expected_revision}.")
    record = {"identifier": "TEST:1", "preferred_term": "Example"}
    assert content_profile.content_vector(record) == "--/"
    with TemporaryDirectory() as directory:
        output = Path(directory)
        render_ingredient_pages.write_index(output, [{"ingredient": record, "slug": "example"}])
        html = (output / "index.html").read_text()
        assert 'href="ingredient/example.html"' in html
        assert 'data-state="inapplicable"' in html
        assert 'data-content-filter="aliases"' in html
    print(f"Wheel-installed public directory rendered one record; all shared release hashes matched {revision}.")


if __name__ == "__main__":
    main()
