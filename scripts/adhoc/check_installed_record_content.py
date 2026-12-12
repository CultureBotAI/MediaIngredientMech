"""Verify a non-editable ingredient wheel's pinned assets and public directory render.

Run with an isolated interpreter containing the wheel. Input is the installed
package; output is a temporary two-record HTML index and stdout verification (issue #2108,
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
    parser.add_argument(
        "--expected-revision", required=True, help="Full SHA of the reviewed CLAW release"
    )
    expected_revision = parser.parse_args().expected_revision
    for module in (content_profile, render_ingredient_pages, facets):
        if not Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()):
            raise SystemExit(
                f"Expected a wheel-installed module inside the environment: {module.__file__}"
            )
    release = Path(facets.__file__).parent
    revision = facets.verify(release)
    if revision != expected_revision:
        raise SystemExit(
            f"Installed release {revision} differs from expected revision {expected_revision}."
        )
    record = {"identifier": "TEST:1", "preferred_term": "Example"}
    cited = {
        "identifier": "TEST:2",
        "preferred_term": "Documented",
        "synonyms": [
            {"synonym_text": "Alias"},
            {"synonym_text": "Historic", "synonym_type": "REJECTED_LABEL"},
        ],
        "ontology_mapping": {"evidence": [{"pmid": 123}]},
    }
    if [content_profile.content_vector(r) for r in (record, cited)] != ["--/", "+++"]:
        raise SystemExit("Installed classifier disagrees with the two wheel fixtures")
    with TemporaryDirectory() as directory:
        output = Path(directory)
        render_ingredient_pages.write_index(
            output,
            [
                {"ingredient": record, "slug": "example"},
                {"ingredient": cited, "slug": "documented"},
            ],
        )
        html = (output / "index.html").read_text()
        for required in (
            'href="ingredient/example.html"',
            'href="ingredient/documented.html"',
            'data-state="inapplicable"',
            'data-state="present"',
            'data-content-filter="aliases"',
        ):
            if required not in html:
                raise SystemExit(f"Installed static index is missing {required}")
    print(
        f"Wheel-installed public directory rendered both records and matched the release at {revision}."
    )


if __name__ == "__main__":
    main()
