"""Acquire the real NaCl review pair and prepare its native export request.

MIM #1933, 2026-12-09. Inputs are two immutable review commits and their exact
local evidence roots. Outputs are verified local inputs, acquisition receipts,
and a separate reviewed request. Original proposals and review bytes stay fixed.
"""

import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL = "reports/nacl_open_source_cohort_20261209/successor-request.json"
PROPOSAL_SHA = "180c735e8ace0dbe89080f3a37412a16ded81a19f2a0344cd0d54925aeec828a"
TARGET_SHA = "12c3bd33f0c688c83acc52eb901a51279622ce35f9c31441b591130df9e9e4a9"
CANARY = ".temp/mediadive-release-inputs/mediadive-catalog-download.json"
OUT = ROOT / ".temp/nacl-pair-acquisition"
PAIRS = {
    "primary": {
        "commit": "14b7edf0c1935f482b97e57140e5c1e8aa25f339",
        "path": "reviews/structured/20261209T202431Z-nacl-successor-primary/review.yaml",
        "sha256": "a3caf2b40285b5bed1b482d56e55c14d34d997fa53eec5c8f9ada5c92a64f94c",
        "markdown_sha256": "447505075e61c0fd1b1a544ece204d99f4b1fd83b15c4bb6f1de0a928525048f",
    },
    "skeptic": {
        "commit": "23a5179450124e770f012ba39463ea3573631010",
        "path": "reviews/structured/20261209T203542Z-nacl-successor-skeptic/review.yaml",
        "sha256": "24681b48e09aa09cf61ed11ffd47a4a188d40d2fde90585f5bfd33b2fec1ecc0",
        "markdown_sha256": "03b0bcba05814d79092ff4209a9a2be2a8c1fbac69145f923b454ac190853d2b",
    },
}
CORRECTED_SKEPTIC = {
    "commit": "80f4c243a0a59bda358b60115b965962e3fce07f",
    "path": "reviews/structured/20261209T205214Z-nacl-skeptic-native-vote/review.yaml",
    "sha256": "cf968289674b43511eea4cde9d5b5c59a50814e068f9c07cbabcec5c859bbe5e",
    "markdown_sha256": "9f97eaaa178e2e80ec87ddf0a9ce55b4fd4538884346fe63b9e038775113c8d6",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(root, path, expected):
    relative = Path(path)
    require(not relative.is_absolute() and ".." not in relative.parts, "Unsafe input path")
    physical = root / relative
    require(not any(p.is_symlink() for p in (physical, *physical.parents)), "Symlink input")
    raw = physical.read_bytes()
    require(sha(raw) == expected, f"Different declared input: {path}")
    return raw


def persist(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, f"Persisted bytes differ: {path}")


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def inventory(roots):
    members, reports = {}, {}

    def add(path, expected, role):
        if path in members:
            require(members[path]["sha256"] == expected, "Conflicting review inputs")
            members[path]["reviewers"].append(role)
        else:
            members[path] = {"sha256": expected, "reviewers": [role]}

    for role, pin in PAIRS.items():
        path = pin["path"]
        md = str(Path(path).with_name("review.md"))
        for name, digest in ((path, pin["sha256"]), (md, pin["markdown_sha256"])):
            committed = subprocess.check_output(
                ["git", "show", f"{pin['commit']}:{name}"], cwd=ROOT
            )
            require(sha(committed) == digest, "Review differs from its immutable commit")
            require(read(roots[role], name, digest) == committed, "Source review differs from Git")
            add(name, digest, role)
        reports[role] = yaml.safe_load(read(roots[role], path, pin["sha256"]))
        for item in reports[role]["source"]["inputs"]:
            add(item["path"], item["sha256"], role)
    for name, entry in members.items():
        for role in entry["reviewers"]:
            read(roots[role], name, entry["sha256"])
    return dict(sorted(members.items())), reports


def acquire(mode, roots):
    members, _ = inventory(roots)
    if mode == "plan":
        return {
            "status": "verified_source_inventory",
            "reviews": PAIRS,
            "files": members,
            "file_count": len(members),
            "writes": 0,
        }
    if mode == "all":
        previous = json.loads((OUT / "canary.json").read_bytes())
        require(previous["files"] == {CANARY: members[CANARY]}, "Different acquisition canary")
        read(ROOT, CANARY, members[CANARY]["sha256"])
    selected = {CANARY: members[CANARY]} if mode == "canary" else members
    acquired, reused = [], []
    for name, entry in selected.items():
        destination = ROOT / name
        if destination.exists():
            read(ROOT, name, entry["sha256"])
            reused.append(name)
        else:
            raw = read(roots[entry["reviewers"][0]], name, entry["sha256"])
            persist(destination, raw)
            read(ROOT, name, entry["sha256"])
            acquired.append(name)
    return {
        "status": "acquired_and_verified",
        "reviews": PAIRS,
        "files": selected,
        "file_count": len(selected),
        "acquired": acquired,
        "reused": reused,
    }


def bind(diagnostic=False):
    from mediaingredientmech.export import source_bindings

    receipt = json.loads((OUT / "all.json").read_bytes())
    for name, entry in receipt["files"].items():
        read(ROOT, name, entry["sha256"])
    request = json.loads(read(ROOT, PROPOSAL, PROPOSAL_SHA))
    require(request["primary"] is None and request["skeptic"] is None, "Original proposal changed")
    inspected = source_bindings.inspect_candidates(ROOT, Path(PROPOSAL))
    (target,) = inspected["targets"]
    require(target["semantic_digest"]["sha256"] == TARGET_SHA, "Different source target")
    spec = importlib.util.spec_from_file_location(
        "native_pair_review", ROOT / "scripts/record_review.py"
    )
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    identities = []
    for role, pin in PAIRS.items():
        report = native.parse_review_bundle(
            pin["path"],
            read(ROOT, pin["path"], pin["sha256"]),
            read(ROOT, str(Path(pin["path"]).with_name("review.md")), pin["markdown_sha256"]),
            ROOT / "schema/record_review.yaml",
        )
        require(
            native.source_provenance(ROOT, report)["status"] not in {"invalid", "unverified"},
            "Invalid retained review provenance",
        )
        require(
            report["targets"] == [target]
            and report["completion"] == "completed"
            and report["scientific_review"] is True,
            "Review does not assess the exact scientific target",
        )
        (assessment,) = (
            a
            for a in report["assessments"]
            if a["area"] == "identity" and a["target_ids"] == [target["target_id"]]
        )
        dimensions = {item["name"]: item["value"] for item in assessment["dimensions"]}
        require(
            assessment["outcome"] == "supported"
            and dimensions["source_identity_disposition"] == "same_material",
            "No supported material decision",
        )
        identities.append(report["reviewer"]["identity"])
        if role == "skeptic":
            require(
                report["reviewer"]["independence"] == "independent", "Skeptic is not independent"
            )
        request[role] = {name: pin[name] for name in ("path", "sha256", "markdown_sha256")}
        if not diagnostic:
            require(
                assessment["assessment_id"] == "disposition",
                "Native coordinate wrapper requires disposition",
            )
        request[role].update(
            target_id="coordinate-cohort", assessment_id=assessment["assessment_id"]
        )
    require(len(set(identities)) == 2, "Review identities are not distinct")
    name = "diagnostic-incompatible-request.json" if diagnostic else "reviewed-request.json"
    path = "reports/nacl_successor_binding_1933/" + name
    body = json_bytes(request)
    persist(ROOT / path, body)
    require(
        source_bindings.inspect_candidates(ROOT, Path(path)) == inspected,
        "Binding changed source target",
    )
    return {
        "status": "diagnostic_request_prepared" if diagnostic else "native_request_prepared",
        "request": path,
        "request_sha256": sha(body),
        "target_sha256": TARGET_SHA,
        "reviews": PAIRS,
        "production_authorized": False,
    }


def main():
    global PAIRS, OUT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "canary", "all", "bind", "diagnostic"))
    parser.add_argument("--primary-root", type=Path)
    parser.add_argument("--skeptic-root", type=Path)
    parser.add_argument("--pair", choices=("original", "corrected"), default="original")
    args = parser.parse_args()
    if args.pair == "corrected":
        PAIRS = {**PAIRS, "skeptic": CORRECTED_SKEPTIC}
        OUT = ROOT / ".temp/nacl-corrected-pair-acquisition"
    result = (
        bind(diagnostic=args.mode == "diagnostic")
        if args.mode in {"bind", "diagnostic"}
        else acquire(args.mode, {"primary": args.primary_root, "skeptic": args.skeptic_root})
    )
    body = json_bytes(result)
    persist(OUT / f"{args.mode}.json", body)
    print(
        json.dumps(
            {
                "mode": args.mode,
                "sha256": sha(body),
                "file_count": result.get("file_count"),
                "request": result.get("request"),
            }
        )
    )


if __name__ == "__main__":
    main()
