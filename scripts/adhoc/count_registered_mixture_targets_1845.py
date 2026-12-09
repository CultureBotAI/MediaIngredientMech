"""Count target and predicate coverage for active registered mixtures from #1845, 2026-12-09.

Input is the original, byte-pinned registered-owner archive. Output is a JSON
summary over active stock-solution and undefined-mixture owners. Use --owner
to exercise the same readback on one registered owner.
"""

import argparse
import csv
import hashlib
import io
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

ARCHIVE = "a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c"
KINDS = {"STOCK_SOLUTION", "UNDEFINED_MIXTURE"}
LOCAL = {"kgmicrobe.ingredient", "kgmicrobe.compound"}
ONTOLOGIES = {"CHEBI", "ENVO", "FOODON", "MICRO", "NCIT", "UBERON", "mesh"}


def check(value, why):
    if not value:
        raise ValueError(why)


def sha(content):
    return hashlib.sha256(content).hexdigest()


def member(archive, name, expected=None):
    match = archive.getmember(name)
    check(match.isfile(), "Expected a regular archive member: " + name)
    data = archive.extractfile(match).read()
    check(expected is None or sha(data) == expected, "Member digest differs: " + name)
    return data


def table(raw):
    stream = io.StringIO(raw.decode(), newline="")
    reader = csv.DictReader(
        (line for line in stream if not line.startswith("#")),
        delimiter="\t",
        quoting=csv.QUOTE_NONE,
    )
    for row in reader:
        check(None not in row and None not in row.values(), "Malformed member TSV")
        yield row


def analyze(archive_path, selected_owner=None):
    raw = archive_path.read_bytes()
    check(sha(raw) == ARCHIVE, "Wrong registered-owner archive")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as outer:
        registry_manifest = json.loads(member(outer, "manifest.json"))
        carrier = member(
            outer,
            "registered-identities.tsv",
            registry_manifest["files"]["registered-identities.tsv"],
        )
        reviewed = member(
            outer, "mim-reviewed-sssom.tar.gz", registry_manifest["sssom_package_sha256"]
        )
    with tarfile.open(fileobj=io.BytesIO(reviewed), mode="r:gz") as inner:
        release = json.loads(member(inner, "manifest.json"))
        supported = member(
            inner,
            "ingredient_mappings.sssom.tsv",
            release["files"]["ingredient_mappings.sssom.tsv"],
        )
        withheld = member(
            inner, "withheld_mappings.sssom.tsv", release["files"]["withheld_mappings.sssom.tsv"]
        )
    all_owners = list(table(carrier))
    by_id = {row["mim_id"]: row for row in all_owners}
    check(
        len(by_id) == len(all_owners) == registry_manifest["registered_identities"],
        "Registry inventory differs",
    )
    supported_rows = defaultdict(list)
    for row in table(supported):
        supported_rows[row["subject_id"]].append(row)
    held = Counter(row["subject_id"] for row in table(withheld))
    check(supported_rows.keys() | held.keys() <= by_id.keys(), "Mapping has no registered owner")
    for identifier, owner in by_id.items():
        check(
            len(supported_rows[identifier]) == int(owner["supported_sssom_rows"])
            and held[identifier] == int(owner["withheld_sssom_rows"]),
            "Mapping count differs for " + identifier,
        )
    statuses, target_owners, predicate_owners = Counter(), Counter(), Counter()
    no_supported, by_kind = Counter(), defaultdict(Counter)
    for identifier, owner in by_id.items():
        if (
            owner["ingredient_type"] not in KINDS
            or owner["ingredient_node"] != "true"
            or (selected_owner and identifier != selected_owner)
        ):
            continue
        targets = [
            (row["object_id"].split(":", 1)[0], row["predicate_id"])
            for row in supported_rows[identifier]
        ]
        check(
            all(prefix in LOCAL | ONTOLOGIES for prefix, _ in targets),
            "Unclassified mixture target namespace",
        )
        external = {(prefix, predicate) for prefix, predicate in targets if prefix in ONTOLOGIES}
        local = {prefix for prefix, _ in targets if prefix in LOCAL}
        group = "no_supported_row"
        if external and local:
            group = "supported_external_and_kg_local"
        elif external:
            group = "supported_external_only"
        elif local:
            group = "supported_kg_local_only"
        else:
            no_supported["withheld_only" if held[identifier] else "no_canonical_row"] += 1
        statuses[group] += 1
        by_kind[owner["ingredient_type"]][group] += 1
        target_owners.update({prefix for prefix, _ in targets})
        if external:
            predicate_owners["|".join(sorted({predicate for _, predicate in external}))] += 1
    check(
        sum(statuses.values()) == 1 if selected_owner else bool(statuses),
        "No unique active selected mixture",
    )
    return {
        "scope": "Candidate assertion coverage for registered owners declared as active ingredient nodes and typed STOCK_SOLUTION or UNDEFINED_MIXTURE. Provider-to-owner identity and graph admission are separate.",
        "outer_archive_sha256": ARCHIVE,
        "registry_member_sha256": sha(carrier),
        "supported_sssom_sha256": sha(supported),
        "withheld_sssom_sha256": sha(withheld),
        "selected_owner": selected_owner,
        "active_mixture_owners": sum(statuses.values()),
        "supported_mapping_groups_by_owner": statuses,
        "by_ingredient_type": by_kind,
        "without_supported_external_ontology_assertion": statuses["no_supported_row"]
        + statuses["supported_kg_local_only"],
        "among_owners_with_no_supported_row": no_supported,
        "supported_target_namespaces_by_distinct_owner": target_owners,
        "supported_external_predicate_sets_by_distinct_owner": predicate_owners,
    }


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("archive", type=Path)
    args.add_argument("--owner")
    selection = args.parse_args()
    print(json.dumps(analyze(selection.archive, selection.owner), indent=2, sort_keys=True))
