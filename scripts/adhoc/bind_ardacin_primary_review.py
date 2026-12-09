"""Bind an authored Ardacin primary review to its actual native inspection.

Inputs: independently authored YAML and the native inspector JSON. Output: a
fresh complete review draft for native validation/save. No verdict is inferred.
Ardacin B review, 2026-12-09.
"""

import argparse
import json
from pathlib import Path

import yaml


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("authored", "inspection", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    review = yaml.safe_load(args.authored.read_text())
    inspection = json.loads(args.inspection.read_bytes())
    if "source" in review or "targets" in review:
        raise ValueError("Authored draft must not override inspected source or targets")
    if review["scope"]["reviewed_target_ids"] != [target["target_id"] for target in inspection["targets"]]:
        raise ValueError("Authored scope differs from inspected targets")
    review.update(source=inspection["source"], targets=inspection["targets"])
    with args.output.open("x") as stream:
        yaml.safe_dump(review, stream, sort_keys=False, allow_unicode=True)
    if yaml.safe_load(args.output.read_text()) != review:
        raise ValueError("Saved draft differs")


if __name__ == "__main__":
    main()
