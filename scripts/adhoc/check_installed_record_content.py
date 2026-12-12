"""Verify a non-editable ingredient wheel's pinned assets and public directory render.

Run with an isolated interpreter containing the wheel. Input is the installed
package; output is a temporary one-record HTML index and a receipt (issue #2108,
2026-12-12).
"""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from mediaingredientmech import content_profile, render_ingredient_pages
from mediaingredientmech_claw_facets import facets


def main():
    for module in (content_profile, render_ingredient_pages, facets):
        assert Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), (
            f"Expected a wheel-installed module inside the environment: {module.__file__}"
        )
    release = Path(facets.__file__).parent
    revision = facets.verify(release)
    assert revision == "374033ba41f4fe3cccb9ee1c0f8744d2f2f5035b"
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
