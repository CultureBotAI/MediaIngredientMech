"""Trace five changed duplicate families from the pre-adoption registry to the successor.

Inputs: native collections, historical duplicate baseline, and reviewed dispositions.
Output: a TSV of the original owners and their current identities. MIM #1431, 2026-12-09.
"""

import argparse
import csv
import hashlib
import io
import subprocess
import sys
from pathlib import Path

import yaml

BEFORE = "91b7384e136e146350426b96648a3eb1e06cb899"
CURRENT = "fc845f3d7e3de7ca2b6bfbea70b8dfbff7e2feba"
DISPOSITION_SHA = "0f6c2307610609902551d9c1982c8eae592819b44e50c5801728fc36b85a5b61"
FAMILIES = {"CHEBI:86477", "FOODON:03315719", "FOODON:03315720", "MICRO:0000178", "MICRO:0001363"}


def blob(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path}"])


def owners(commit):
    records = {}
    for category in ("mapped", "unmapped"):
        raw = blob(commit, f"data/curated/{category}_ingredients.yaml")
        for record in yaml.load(raw, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))[
            "ingredients"
        ]:
            accession = record["mim_id"]
            if accession in records:
                raise ValueError(f"Duplicate permanent ID in {commit}: {accession}")
            records[accession] = record
    return records


def trace(dispositions):
    raw = dispositions.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DISPOSITION_SHA:
        raise ValueError("Expected the reviewed successor's mapping-dispositions.tsv")
    decisions = {}
    for row in csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"):
        decisions.setdefault(row["subject_id"], []).append(row)
    baseline_text = blob(BEFORE, "mappings/duplicate_identifier_baseline.tsv").decode()
    baseline = csv.DictReader(io.StringIO(baseline_text), delimiter="\t")
    old, current = owners(BEFORE), owners(CURRENT)
    result = []
    for family in baseline:
        prior = family["identifier"]
        if prior not in FAMILIES:
            continue
        members = [
            r
            for r in old.values()
            if r["identifier"] == prior and r["mapping_status"] != "REJECTED"
        ]
        if sorted(r["preferred_term"] for r in members) != sorted(
            family["preferred_terms"].split(" | ")
        ):
            raise ValueError(f"Historical owner set disagrees with the baseline: {prior}")
        for record in sorted(members, key=lambda r: r["mim_id"]):
            accession = record["mim_id"]
            now = current[accession]
            if now["preferred_term"] != record["preferred_term"]:
                raise ValueError(f"Owner label changed; review explicitly: {accession}")
            claims = decisions.get(accession, [])
            exact = {}
            for claim in claims:
                if claim["predicate_id"] == "skos:exactMatch":
                    target = claim["object_id"]
                    decision = claim["disposition"]
                    if exact.setdefault(target, decision) != decision:
                        raise ValueError(f"Competing exact decisions for {accession} and {target}")
            if prior != now["identifier"]:
                retained = any(
                    e["action"] == "ADOPTED_CAMPAIGN_MIM_ID" and accession in e["changes"]
                    for e in now["curation_history"]
                )
                if (
                    not retained
                    or prior not in now["legacy_identifiers"]
                    or exact.get(prior) != "WITHHOLD"
                ):
                    raise ValueError(
                        f"Unverified transition from the prior identifier: {accession}"
                    )
            result.append(
                (
                    prior,
                    accession,
                    record["preferred_term"],
                    now["identifier"],
                    now["mapping_status"],
                    exact.get(prior, "NO_EXACT_ROW"),
                    exact.get(now["identifier"], "NO_EXACT_ROW"),
                )
            )
    if {r[0] for r in result} != FAMILIES:
        raise ValueError("Incomplete historical family inventory")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dispositions", type=Path)
    rows = trace(parser.parse_args().dispositions)
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(
        (
            "prior_identifier",
            "mim_id",
            "preferred_term",
            "current_identifier",
            "mapping_status",
            "review_of_exact_prior_target",
            "review_of_exact_current_target",
        )
    )
    writer.writerows(rows)
