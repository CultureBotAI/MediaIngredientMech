"""Compare the 17 newly held MIM assertions with a physically reproduced native generation.

MIM #1698 and #1701, 2026-12-09. Inputs are the two decision editions, November
SSSOM and original or relocated native manifest. Output records complete rows,
owner bytes and literal field differences. Comparing an assertion adds no vote.
"""

import argparse
import hashlib
import io
import json
import subprocess
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from successor_withheld_priorities import CHANGED, DECEMBER, DECEMBER_SHA, rows, verify

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256

ROOT = Path(__file__).resolve().parents[2]
CURRENT = "783620bbf7b891aca8e849891b40f255c98f6e98"
RELEASE = "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9"
GENERATED = "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670"
MANIFESTS = {
    "98039a72d330009ce2de60b2562720d0f4d70b06c28dcf99426e15f4c5f05963",
    "86754be99eaf3b0d6f2f74c4e1720c842a8a2d6bbad631fb7b5c0bde057ce0e6",
}
FIELDS = ("source_position", "subject_id", "predicate_id", "object_id", "row_sha256")


def source_owners(manifest):
    raw = manifest.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest not in MANIFESTS:
        raise ValueError("Unexpected native generation manifest")
    # Stream the large manifest on M5 while hashing and parsing the same captured bytes.
    query = (
        'fromstream(2 | truncate_stream(inputs | select(.[0][0] == "source_inputs")))'
        ' | select(.sha256 != null and (.path | contains("/data/ingredients/"))) | [.path, .sha256]'
    )
    result = subprocess.run(
        ["jq", "-cn", "--stream", query], input=raw, capture_output=True, check=True
    )
    owners = {}
    for line in result.stdout.splitlines():
        path, checksum = json.loads(line)
        relative = "data/ingredients/" + path.rsplit("/data/ingredients/", 1)[1]
        if relative in owners:
            raise ValueError(f"Repeated historical owner path: {relative}")
        owners[relative] = checksum
    return digest, owners


def selected_rows(release):
    with tarfile.open(
        fileobj=io.BytesIO(verify(release.read_bytes(), RELEASE, "release pair's SSSOM")),
        mode="r:gz",
    ) as archive:
        decisions = list(rows(archive.extractfile("mapping-dispositions.tsv").read()))
        held = archive.extractfile("withheld_mappings.sssom.tsv").read()
    _, _, held_rows = read_sssom(Path("withheld_mappings.sssom.tsv"), content=held)
    by_digest = {row_sha256(row): row for row in held_rows}
    previous = {
        int(r["source_position"]): r
        for r in rows(verify((ROOT / DECEMBER).read_bytes(), DECEMBER_SHA, "December decisions"))
    }
    groups = {pos: group for group, positions in CHANGED.items() for pos in positions}
    selected = {}
    for decision in decisions:
        position = int(decision["source_position"])
        old = previous.get(position)
        if decision["disposition"] != "WITHHOLD" or not old or old["disposition"] != "SUPPORTED":
            continue
        if any(decision[field] != old[field] for field in FIELDS):
            raise ValueError(f"Changed assertion in the two original ledgers at {position}")
        selected[position] = decision, by_digest[decision["row_sha256"]]
    if set(selected) != set(groups):
        raise ValueError(
            "The two physical ledgers do not identify the declared 17 newly held positions"
        )
    return groups, selected


def compare(release, generated, manifest, only):
    groups, selected = selected_rows(release)
    if only is not None and only not in selected:
        raise ValueError("The requested position is outside the 17 newly held assertions")
    manifest_sha, historical_owners = source_owners(manifest)
    _, _, generated_rows = read_sssom(
        generated, content=verify(generated.read_bytes(), GENERATED, "native SSSOM")
    )
    siblings = defaultdict(list)
    for number, row in enumerate(generated_rows, 1):
        siblings[row["subject_id"]].append((number, row))
    result = []
    for position in sorted(selected if only is None else [only]):
        decision, held = selected[position]
        path = decision["owner_record"]
        owner_bytes = subprocess.check_output(["git", "-C", str(ROOT), "show", f"{CURRENT}:{path}"])
        owner = yaml.safe_load(verify(owner_bytes, decision["owner_record_sha256"], path))
        if owner["mim_id"] != held["subject_id"]:
            raise ValueError(f"Unexpected current owner at {position}")
        historical_sha = historical_owners.get(path)
        rejected = {
            s["synonym_text"].casefold()
            for s in owner.get("synonyms", [])
            if s["synonym_type"] == "REJECTED_LABEL"
        }
        candidates, matches = [], 0
        for number, row in siblings[held["subject_id"]]:
            same = (row["predicate_id"], row["object_id"]) == (
                held["predicate_id"],
                held["object_id"],
            )
            matches += int(same)
            candidates.append(
                {
                    "historical_position": number,
                    "row_sha256": row_sha256(row),
                    "row": row,
                    "same_predicate_and_target": same,
                    "changed_fields_for_same_triple": [key for key in held if held[key] != row[key]]
                    if same
                    else None,
                    "rejected_by_current_owner_in_other": [
                        x for x in row["other"].split("|") if x and x.casefold() in rejected
                    ],
                }
            )
        result.append(
            {
                "source_position": position,
                "queue": groups[position],
                "current_hold_reason": decision["review_reason"],
                "held_row_sha256": decision["row_sha256"],
                "held_row": held,
                "owner_record": path,
                "current_owner_sha256": decision["owner_record_sha256"],
                "historical_input_owner_sha256": historical_sha,
                "same_owner_bytes": historical_sha == decision["owner_record_sha256"],
                "same_triple_rows": matches,
                "historical_rows_for_subject": candidates,
            }
        )
    return {
        "current_mim_revision": CURRENT,
        "current_release_sha256": RELEASE,
        "prior_ledger_sha256": DECEMBER_SHA,
        "historical_native_sssom_sha256": GENERATED,
        "historical_native_manifest_sha256": manifest_sha,
        "source_decisions_added": 0,
        "release_decisions_added": 0,
        "held_positions": len(result),
        "same_owner_bytes": sum(r["same_owner_bytes"] for r in result),
        "same_triple_multiplicities": dict(
            sorted(Counter(r["same_triple_rows"] for r in result).items())
        ),
        "rows": result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("release", "generated", "manifest"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--only-position", type=int)
    args = parser.parse_args()
    print(
        json.dumps(
            compare(args.release, args.generated, args.manifest, args.only_position),
            indent=2,
            ensure_ascii=False,
        )
    )
