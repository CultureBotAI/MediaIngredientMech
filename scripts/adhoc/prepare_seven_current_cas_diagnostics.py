"""Prepare the seven current CAS diagnostic selections for MIM #1726 (2026-12-09).

Inputs are the frozen December acquisition, original November diagnostic claims,
pinned Claw and, for producing claims, the actual selected generation repository
and completed source application. A preflight reads evidence only. No mode votes
on a claim or updates a mapping.
"""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from types import ModuleType

import prepare_five_held_cas_diagnostics as five

OLD_SHA = "fa167316cc8208e8b950d5108e172d46bbcfc725f2886c787ce7155c6793c14b"
OLD_HEAD = "7bcc5a5b156b4117970b76ed6cb617e7b3c89a6e"
APPLICATION = "reports/native_expanded_intake_20261209/application.json"
FINAL_REVIEW = "reports/successor_sssom_20261208/mapping-review.json"
FINAL_SHA = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
GENERATION_HEAD = "715419acf1258bc45146f8a2dfd30839c4b8e84d"
INHERITED_HOLDS = "reports/stable_ids_1265_20261108/mapping-evidence.json"
CLAIMS = "reports/successor_sssom_20261208/seven-cas-diagnostic-claims.json"
RETIRE = {953: ("MIM:0000862", "CHEBI:15382"), 2487: ("MIM:0002227", "CHEBI:16680")}
POSITIONS = sorted({*five.CASES, *RETIRE})


def write_once(path, raw):
    """Expose only complete bytes and accept identical concurrent or repeated runs."""
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".pending-diagnostic-") as staging:
        temporary = Path(staging) / "payload"
        temporary.write_bytes(raw)
        five.expect(temporary.read_bytes() == raw, "staged diagnostic differs")
        try:
            os.link(temporary, path)
        except FileExistsError:
            pass
        five.expect(
            not path.is_symlink() and path.is_file() and path.read_bytes() == raw,
            "existing immutable diagnostic differs",
        )


def final_votes(root, head):
    raw = (root / FINAL_REVIEW).read_bytes()
    five.expect(
        five.sha(raw) == FINAL_SHA and raw == five.git(root, "show", f"{head}:{FINAL_REVIEW}"),
        "Different final successor mapping review",
    )
    decisions = json.loads(raw)["decisions"]
    five.expect(len(decisions) == 9620, "Incomplete final successor mapping review")
    return decisions


def require_final_hold(votes, position, digest, owner_path):
    selected = votes[position - 1]
    five.expect(
        (
            selected["source_position"],
            selected["row_sha256"],
            selected["owner_record"],
            selected["disposition"],
        )
        == (position, digest, owner_path, "WITHHOLD"),
        f"Final successor hold differs at {position}",
    )


def require_retained_claim(item, prior, physical_row):
    five.expect(
        item["row"] == physical_row == prior["row"]
        and all(item[field] == prior[field] for field in ("action", "owner", "invalid_tokens")),
        f"retained diagnostic differs at {prior['row_position']}",
    )


def check_claim_rows(publication, inputs, claims):
    """Compare complete claim rows with the native publisher's captured canonical bytes."""
    reference = claims["canonical"]
    content = inputs.read(reference["path"], reference["sha256"])
    _, _, rows = publication.read_sssom(Path(reference["path"]), content=content)
    for item in claims["entries"]:
        position = item["row_position"]
        publication.require(
            type(position) is int
            and 1 <= position <= len(rows)
            and item["row"] == rows[position - 1],
            f"CAS claim payload differs from captured canonical row {position}",
        )


def select(acquisition, claw_root, historical, positions):
    raw = historical.read_bytes()
    five.expect(five.sha(raw) == OLD_SHA, "different historical diagnostic input")
    old = json.loads(raw)
    historical_rows = {item["row_position"]: item for item in old["entries"]}
    five.expect(
        old["head"] == OLD_HEAD
        and sorted(historical_rows) == POSITIONS
        and len(old["entries"]) == len(POSITIONS),
        "wrong original selection",
    )
    current = five.build(acquisition, claw_root, [p for p in positions if p in five.CASES])
    from kg_microbe_utils import stable_mim as claw

    current_rows = five.tables(acquisition / five.CANONICAL)
    final = final_votes(acquisition, five.REVISION)
    current["evidence_inputs"][FINAL_REVIEW] = FINAL_SHA
    decisions = {int(r["source_position"]): r for r in five.tables(acquisition / five.DECISIONS)}
    historical_hold_bytes = (acquisition / INHERITED_HOLDS).read_bytes()
    five.expect(
        historical_hold_bytes
        == five.git(acquisition, "show", f"{five.REVISION}:{INHERITED_HOLDS}"),
        "inherited hold evidence is dirty",
    )
    inherited = json.loads(historical_hold_bytes)["entries"]
    if len(positions) == len(POSITIONS):
        five.expect(
            [p for p, row in enumerate(current_rows, 1) if claw._cas_invalid_tokens(row)]
            == POSITIONS,
            "the complete canonical invalid-CAS population changed",
        )
    for position in positions:
        prior = historical_rows[position]
        row = current_rows[position - 1]
        decision = decisions[position]
        owner = prior["owner"]
        path = owner["path"]
        require_final_hold(final, position, claw._cas_digest(row), path)
        owner_raw = (acquisition / path).read_bytes()
        five.expect(
            row == prior["row"]
            and decision["row_sha256"] == claw._cas_digest(row)
            and decision["disposition"] == "WITHHOLD"
            and (decision["subject_id"], decision["object_id"])
            == (row["subject_id"], row["object_id"])
            and decision["owner_record"] == path
            and owner["mim_id"] == row["subject_id"]
            and five.sha(owner_raw) == owner["sha256"]
            and owner_raw == five.git(acquisition, "show", f"{five.REVISION}:{path}"),
            f"original row, owner, or December hold differs at {position}",
        )
        if position in RETIRE:
            previous = inherited[str(position)]
            five.expect(
                decision["review_evidence"] == INHERITED_HOLDS
                and decision["evidence_key"] == str(position)
                and all(
                    decision[k] == previous[k]
                    for k in ("row_sha256", "owner_record", "owner_record_sha256", "disposition")
                )
                and decision["owner_record_sha256"] != owner["sha256"],
                "the inherited row hold and corrected current owner require separate evidence",
            )
            material, primary = RETIRE[position]
            record = claw.load_owner_record(owner_raw)
            five.expect(
                record["mim_id"] == material == owner["mim_id"]
                and record["identifier"] == record["ontology_mapping"]["ontology_id"] == primary
                and prior["action"] == claw.CAS_RETIRE,
                "retired alias owner changed",
            )
            entries = [path, five.DECISIONS, INHERITED_HOLDS]
            entry = {
                "entry_id": "withdraw-cas-" + material.removeprefix("MIM:"),
                "row_position": position,
                "row": row,
                "owner": owner,
                "invalid_tokens": prior["invalid_tokens"],
                "action": claw.CAS_RETIRE,
                "hold": None,
                "reason": f"The historical CAS object and annotation are invalid. The current {material} record grounds to {primary} and no longer resolves the rejected token. Omission applies only to diagnostic generation. Canonical removal requires review with history.",
                "evidence": entries,
            }
            claw._cas_selected(entry, row, material, record)
            current["entries"].append(entry)
            current["evidence_inputs"][path] = owner["sha256"]
            current["evidence_inputs"][INHERITED_HOLDS] = five.sha(historical_hold_bytes)
        else:
            item = next(e for e in current["entries"] if e["row_position"] == position)
            require_retained_claim(item, prior, row)
    current["entries"].sort(key=lambda entry: entry["row_position"])
    for entry in current["entries"]:
        entry["evidence"].append(FINAL_REVIEW)
    return current


def bind_source(root, head, endpoint_sha, claims):
    five.expect(
        five.git(root, "rev-parse", "HEAD").decode().strip() == head and head == GENERATION_HEAD,
        "wrong ordinary generation target",
    )
    five.git(root, "merge-base", "--is-ancestor", five.REVISION, head)
    for name, pin in {
        claims["canonical"]["path"]: claims["canonical"]["sha256"],
        **claims["evidence_inputs"],
    }.items():
        raw = (root / name).read_bytes()
        five.expect(
            raw == five.git(root, "show", f"{head}:{name}") and five.sha(raw) == pin,
            "integrated generation data differ at " + name,
        )
    loader_name = "src/mediaingredientmech/curate/stable_publication_producer.py"
    loader_path = root / loader_name
    raw = loader_path.read_bytes()
    five.expect(raw == five.git(root, "show", f"{head}:{loader_name}"), "uncaptured publisher")
    loader = ModuleType("_selected_mim_publication_loader")
    loader.__file__ = str(loader_path)
    exec(compile(raw, str(loader_path), "exec", dont_inherit=True), loader.__dict__)
    sys.path.insert(0, str(root / "src"))
    capture, publisher = loader.load(root, raw)
    ref = {"path": APPLICATION, "sha256": endpoint_sha}
    inputs = publisher.native().Inputs(root)
    check_claim_rows(publisher, inputs, claims)
    endpoint = publisher._successor(root, ref, inputs, generation=True)
    five.expect(
        endpoint.reference.get("capability") == publisher.INTAKE_GENERATION,
        "current whole-source acquisition required",
    )
    prepared = endpoint.reference["manifest"]
    claims["author"] = "December MIM diagnostic review of seven original CAS assertions"
    claims["head"] = head
    claims["source_correction"] = ref
    claims["evidence_inputs"][prepared["path"]] = prepared["sha256"]
    for entry in claims["entries"]:
        if entry["action"] == "RETIRE_INVALID_CAS":
            entry["evidence"].append(prepared["path"])
    publisher._cas_source_correction({"cas_dispositions": {"content": claims}}, endpoint, ref)
    endpoint.check()
    inputs.verify()
    capture.verify()
    return claims


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acquisition", required=True, type=Path)
    parser.add_argument("--claw", required=True, type=Path)
    parser.add_argument("--historical", required=True, type=Path)
    parser.add_argument("--position", type=int, choices=POSITIONS)
    parser.add_argument("--generation", type=Path)
    parser.add_argument("--head")
    parser.add_argument("--endpoint-sha256")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    bound = [args.generation, args.head, args.endpoint_sha256]
    if (any(bound) and not all(bound)) or (args.write and (not all(bound) or args.position)):
        parser.error("producing claims requires the full selection and exact target and endpoint")
    claims = select(
        args.acquisition.resolve(),
        args.claw.resolve(),
        args.historical,
        [args.position] if args.position else POSITIONS,
    )
    if not all(bound):
        print("Source rows and owners checked:", len(claims["entries"]))
        return
    root = args.generation.resolve()
    claims = bind_source(root, args.head, args.endpoint_sha256, claims)
    raw = five.json_bytes(claims)
    if args.write:
        write_once(root / CLAIMS, raw)
    print(f"{len(claims['entries'])} source-bound diagnostic selections, SHA-256 {five.sha(raw)}")


if __name__ == "__main__":
    main()
