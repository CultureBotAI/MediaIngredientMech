"""Audit the intake lineage from the completed CAS-withdrawal endpoint, MIM #1734, 2026-12-09.

Inputs are two immutable MIM Git trees, the original M5 native endpoint and five
pinned early-cohort applications/readbacks. Output is a JSON audit of exact postimages,
ledger appends and receipt coverage per commit. This audit authorizes no changes.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path

import yaml

BASE = "1118cc679d1f5ccb292f2fa1a91e24c58f70ad01"
FINAL = "783620bbf7b891aca8e849891b40f255c98f6e98"
REGISTRY = "data/ids/mim_id_registry.tsv"
LIFECYCLE = "data/ids/mim_id_lifecycle.tsv"
MARKER = "data/curation_successor.json"
AGGREGATES = ["data/curated/mapped_ingredients.yaml", "data/curated/unmapped_ingredients.yaml"]
SSSOM = "mappings/ingredient_mappings.sssom.tsv"
SCOPE = ["data/ingredients", REGISTRY, LIFECYCLE, MARKER, *AGGREGATES]
ENDPOINT = ".temp/full-source-successor-endpoint-v1/ENDPOINT.json"
EP_SHA = "51b7b74ccbb0d7658de54a37e6eb18d15e4450ab315aae87fae314dd6a1b9615"
LEGACY = {
    "MIM:0000862": ("D-limonene", "cas:138-86-7"),
    "MIM:0002227": ("S-adenosyl_Homocysteine", "cas:9789-92-0"),
}
HELD = [
    "Furaltadone_Hydrochloride",
    "Kanamycin_Sulfate",
    "Methyl-2-Hydroxy-Phenylproprionate",
    "Methylglyoxal",
    "Oxalic_Acid",
]
EXTERNAL = {
    "first-14-native-readback.json": "33dd67e5a825b7ca9ea8023a395cd4db18f952245d04698c9471ed8892f506f5",
    "second-59-native-readback.json": "752a8eaff34e974ee5201e4d59b93363b202b9bed157400d9bcf08f8c4a43180",
    "defined-substrate-canary/applied.json": "6b324cb4b3ae52da40e1c38d8bef6a46d803ef7115473b7df823fc1884a95c23",
    "second-cohort/native-canary-readback/readback.json": "ad945e07ce387cbc155b4597b852380daa3828280df6e0ed2b0d14b3902a964c",
    "mediadive-32/1035-native-readback.json": "d3600de4cdfbf1645d0478bea0ed5e88a3502d1fe6778002b08924771cda32e2",
}


def check(value, msg):
    if not value:
        raise ValueError(msg)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


@contextmanager
def reader(root):
    with subprocess.Popen(
        ["git", "-C", str(root), "cat-file", "--batch"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as proc:

        def blob(revision, path):
            proc.stdin.write(f"{revision}:{path}\n".encode())
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            check(
                len(header) == 3 and header[1] == b"blob", f"missing regular blob {revision}:{path}"
            )
            raw = proc.stdout.read(int(header[2]))
            check(proc.stdout.read(1) == b"\n", "truncated object")
            return raw

        try:
            yield blob
        finally:
            proc.stdin.close()


def changed(root, old, new, paths):
    fields = (
        git(root, "diff", "--no-renames", "--name-status", "-z", old, new, "--", *paths)
        .decode()
        .split("\0")[:-1]
    )
    return dict(zip(fields[1::2], fields[::2], strict=True))


def names(root, rev, path):
    return (
        git(root, "ls-tree", "-r", "--name-only", "-z", rev, "--", path).decode().split("\0")[:-1]
    )


def owners(root, rev):
    return [p for p in names(root, rev, "data/ingredients") if p.endswith(".yaml")]


def record(path):
    return "data/ingredients/mapped/" + path + ".yaml"


def verified(root, ref):
    raw = (root / ref["path"]).read_bytes()
    check(sha(raw) == ref["sha256"], "archived artifact digest differs: " + ref["path"])
    return json.loads(raw)


def endpoint_proof(root, archive, blob):
    ep = verified(archive, {"path": ENDPOINT, "sha256": EP_SHA})
    check(
        str(archive) == ep["root"] and git(archive, "rev-parse", "HEAD").decode().strip() == BASE,
        "wrong original endpoint/root/HEAD",
    )
    manifest, receipt = verified(archive, ep["manifest"]), verified(archive, ep["receipt"])
    check(
        receipt["state"] == "COMPLETE"
        and not receipt["recovery_required"]
        and not receipt["release_approval_added"]
        and receipt["manifest"] == ep["manifest"],
        "unexpected application authority",
    )
    marker = blob(BASE, MARKER)
    check((archive / MARKER).read_bytes() == marker == blob(FINAL, MARKER), "source marker changed")
    check(
        json.loads(marker)["request"] == manifest["request"], "marker does not select this request"
    )
    request = verified(archive, manifest["request"])
    before = {p: sha(blob(BASE, p)) for p in owners(root, BASE)}
    check(
        manifest["after_inventory"] == before,
        "full predecessor Git tree disagrees with completed native endpoint",
    )
    protected = {
        record(stem): before[record(stem)]
        for stem in [*HELD, *(stem for stem, token in LEGACY.values())]
    }
    retired = {}
    for mid, (stem, token) in LEGACY.items():
        ops = [op for op in request["operations"] if op["mim_id"] == mid]
        check(len(ops) == 1, "missing actual source operation")
        op = ops[0]
        path = record(stem)
        check(
            token in op["rejected_identifiers"]
            and op["after_path"] == path
            and op["proposal"]["sha256"] == protected[path]
            and op["before"]["sha256"] != protected[path],
            "withdrawal afterimage differs",
        )
        owner = yaml.safe_load(blob(FINAL, path))
        check(
            owner["mim_id"] == mid
            and token
            not in [
                owner["identifier"],
                owner["ontology_mapping"]["ontology_id"],
                *owner["legacy_identifiers"],
            ]
            and owner["chemical_properties"]["cas_rn"] != token.removeprefix("cas:"),
            "withdrawn assertion is active",
        )
        retired[mid] = {
            "rejected": token,
            "owner_path": path,
            "before_sha256": op["before"]["sha256"],
            "after_sha256": protected[path],
        }
    return protected, {
        "endpoint_sha256": EP_SHA,
        "manifest_sha256": ep["manifest"]["sha256"],
        "application_sha256": ep["receipt"]["sha256"],
        "assessed_request_sha256": manifest["request"]["sha256"],
        "marker_sha256": sha(marker),
        "native_owners": len(before),
        "withdrawals": retired,
    }


def receipt_inventory(root, native_dir, blob):
    proof = defaultdict(set)
    registry = defaultdict(set)
    refs = {}
    candidates = [
        p
        for p in names(root, FINAL, "reports")
        if "_20261208/" in p and p.endswith(("-applied.json", "-readback.json"))
    ]
    for name in [*candidates, *EXTERNAL]:
        raw = (native_dir / name).read_bytes() if name in EXTERNAL else blob(FINAL, name)
        if name in EXTERNAL:
            check(sha(raw) == EXTERNAL[name], "M5 readback differs: " + name)
        doc = json.loads(raw)
        members = doc.get("owners") or doc.get("members") or {}
        if not isinstance(members, dict):
            continue
        # Different canaries and final readbacks can bind the same postimage.
        for key, item in members.items():
            if not isinstance(item, dict) or not {"owner_path", "owner_sha256"} <= set(item):
                continue
            mid = item.get("mim_id", key)
            if mid.startswith("MIM:"):
                proof[mid, item["owner_path"], item["owner_sha256"]].add(name)
        if doc.get("registry_sha256"):
            registry[doc["registry_sha256"]].add(name)
        drafts = doc.get("draft_sha256")
        if isinstance(drafts, dict) and REGISTRY in drafts:
            registry[drafts[REGISTRY]].add(name)
            if doc.get("mim_id"):
                for path, pin in drafts.items():
                    if path.startswith("data/ingredients/") and path.endswith(".yaml"):
                        proof[doc["mim_id"], path, pin].add(name)
        refs[name] = sha(raw)
    return proof, registry, refs


def check_step(root, rev, blob, claims, registry_proofs, protected):
    parent = git(root, "rev-parse", rev + "^1").decode().strip()
    changes = changed(root, parent, rev, [*SCOPE, SSSOM])
    updated = {p: s for p, s in changes.items() if p.startswith("data/ingredients/")}
    check(not protected.keys() & updated.keys(), "protected owner changed at " + rev)
    check(
        MARKER not in changes and LIFECYCLE not in changes,
        "protected ledger or marker changed at " + rev,
    )
    old, new = blob(parent, REGISTRY), blob(rev, REGISTRY)
    check(new.startswith(old), "registry changed beyond append at " + rev)
    append = new[len(old) :]
    ids = [
        r["mim_id"]
        for r in csv.DictReader(
            io.StringIO((old.splitlines(keepends=True)[0] + append).decode()), delimiter="\t"
        )
    ]
    added, changed_ids, missing = set(), set(), []
    receipt_paths = set()
    for path, status in sorted(updated.items()):
        check(
            status in {"A", "M"} and path.endswith(".yaml"),
            "unexpected owner change " + status + " " + path,
        )
        raw = blob(rev, path)
        owner = yaml.load(raw, Loader=yaml.CSafeLoader)
        mid = owner["mim_id"]
        if status == "M":
            check(
                yaml.load(blob(parent, path), Loader=yaml.CSafeLoader)["mim_id"] == mid,
                "incumbent reassigned at " + path,
            )
        target = added if status == "A" else changed_ids
        check(mid not in target, "repeated owner " + mid)
        target.add(mid)
        refs = claims.get((mid, path, sha(raw)), set())
        receipt_paths.update(refs)
        if not refs:
            missing.append(
                {"owner": mid, "path": path, "postimage_sha256": sha(raw), "change": status}
            )
    check(
        len(ids) == len(set(ids)) and set(ids) == added and not added & changed_ids,
        "mint/owner mismatch",
    )
    return {
        "revision": rev,
        "first_parent": parent,
        "title": git(root, "show", "-s", "--format=%s", rev).decode().strip(),
        "owners_added": len(added),
        "owners_modified": len(changed_ids),
        "registry_rows_appended": len(ids),
        "registry_after_sha256": sha(new),
        "registry_digest_receipts": sorted(registry_proofs.get(sha(new), set()))
        if REGISTRY in changes
        else [],
        "registry_changed": REGISTRY in changes,
        "changed_aggregates": [p for p in AGGREGATES if p in changes],
        "canonical_changed": SSSOM in changes,
        "owners_with_receipt_postimage": len(updated) - len(missing),
        "receipt_paths": sorted(receipt_paths),
        "owners_without_indexed_postimage": missing,
    }


def receipt_coverage(rows, full_sequence):
    """Count original receipt coverage independently of Git traversal."""
    appends = [step for step in rows if step["registry_changed"]]
    missing_registry = [s["revision"] for s in appends if not s["registry_digest_receipts"]]
    gaps = [
        {"revision": s["revision"], **gap}
        for s in rows
        for gap in s["owners_without_indexed_postimage"]
    ]
    total = sum(s["owners_added"] + s["owners_modified"] for s in rows)
    matched = sum(s["owners_with_receipt_postimage"] for s in rows)
    check(total == matched + len(gaps), "owner receipt denominators disagree")
    return {
        "complete_commit_sequence": full_sequence,
        "selected_commits": len(rows),
        "registry_appends": {
            "matched": len(appends) - len(missing_registry),
            "total": len(appends),
            "complete": not missing_registry,
            "missing_revisions": missing_registry,
        },
        "historical_owner_postimages": {
            "matched": matched,
            "total": total,
            "complete": not gaps,
            "missing": gaps,
        },
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path.cwd())
    p.add_argument("--archive", required=True, type=Path)
    p.add_argument("--native-readbacks", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--commit", help="audit one member of the first-parent sequence only")
    a = p.parse_args()
    root = a.root.resolve()
    path = (
        git(root, "rev-list", "--first-parent", "--reverse", BASE + ".." + FINAL, "--", *SCOPE)
        .decode()
        .splitlines()
    )
    chain = git(root, "rev-list", "--first-parent", FINAL).decode().splitlines()
    check(
        BASE in chain and all(rev in chain[: chain.index(BASE)] for rev in path),
        "base not on first parent lineage",
    )
    if a.commit:
        rev = git(root, "rev-parse", "--verify", a.commit + "^{commit}").decode().strip()
        check(rev in path, "canary is not a source-changing commit")
        path = [rev]
    with reader(root) as blob:
        protected, ep = endpoint_proof(root, a.archive.resolve(), blob)
        claims, registry, refs = receipt_inventory(root, a.native_readbacks.resolve(), blob)
        rows = [check_step(root, rev, blob, claims, registry, protected) for rev in path]
        delta = changed(root, BASE, FINAL, ["data/ingredients"])
        end = owners(root, FINAL)
        check(
            all(sha(blob(FINAL, name)) == pin for name, pin in protected.items()),
            "protected endpoint mismatch",
        )
        result = {
            "schema_version": 1,
            "scope": "source transition evidence inventory only",
            "endpoint_selected_for_candidate": False,
            "base": BASE,
            "candidate": FINAL,
            "complete_sequence": not a.commit,
            "predecessor": ep,
            "protected_owner_postimages": protected,
            "candidate_native_owner_paths": len(end),
            "net_owner_path_changes": dict(Counter(delta.values())),
            "evidence_file_sha256": refs,
            "steps": rows,
            "limitations": [
                "A receipt match means that an indexed native application/readback records the same stable owner, path and byte digest. It does not authenticate the complete operation or imply owner or source admission.",
                "Receipt index covers the candidate-tracked December 8 application/readback JSON and five pinned original cohort/canary files. A missing postimage or registry digest in that index needs source investigation.",
                "The source correction native interface currently cannot represent this expanded inventory. This audit does not select a publication endpoint.",
            ],
        }
    raw = (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    a.output.parent.mkdir(parents=True, exist_ok=True)
    if not a.output.exists():
        with a.output.open("xb") as handle:
            handle.write(raw)
    check(a.output.read_bytes() == raw, "persisted audit differs")
    print(
        json.dumps(
            {"audit_sha256": sha(raw), "receipt_coverage": receipt_coverage(rows, not a.commit)},
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
