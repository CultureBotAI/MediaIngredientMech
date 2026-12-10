"""Bind the two saved BacDive quinic-acid reviews to the native request, KG #2002, 2026-12-09.

Read the unsigned request and two canonical YAML/Markdown report pairs. Write a
separate request with exact references. The native source exporter determines
the disposition from the assessments and verifies each report's underlying evidence.
"""

import argparse
import json
from pathlib import Path

from prepare_bacdive_quinic_source_review import OUT, ROOT, document, require, sha

UNSIGNED = "649b17b5c11e39cd8c680f752a8fe0cb0f88488a3283e8add9dc55b370c4a5e5"


def bind(primary, skeptic):
    unsigned = (ROOT / OUT / "source-review.json").read_bytes()
    require(sha(unsigned) == UNSIGNED, "Different unsigned quinic-acid request")
    request = json.loads(unsigned)
    (case,) = request["cases"]
    require(primary[0] != skeptic[0], "Separate reports are required")
    for role, (name, target, assessment) in (("primary", primary), ("skeptic", skeptic)):
        path = Path(name)
        require(
            len(path.parts) == 4
            and path.parts[:2] == ("reviews", "structured")
            and ".." not in path.parts
            and path.name == "review.yaml",
            "Expected a canonical repository-relative structured review",
        )
        for member in (path, path.with_name("review.md")):
            selected = ROOT / member
            require(selected == selected.resolve(strict=True), "Aliased review path")
            contents = selected.read_bytes()
            require(contents, "Empty review")
            request["inputs"][member.as_posix()] = sha(contents)
        case[role] = {"path": path.as_posix(), "target_id": target, "assessment_id": assessment}

    result = document(request)
    output = ROOT / OUT / "reviewed-source-review.json"
    if not output.exists():
        with output.open("xb") as stream:
            stream.write(result)
    require(output.read_bytes() == result, "Different reviewed request already exists")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for role in ("primary", "skeptic"):
        parser.add_argument(
            f"--{role}",
            required=True,
            nargs=3,
            metavar=("REPORT_YAML", "TARGET_ID", "ASSESSMENT_ID"),
        )
    args = parser.parse_args()
    print(bind(args.primary, args.skeptic).relative_to(ROOT))
