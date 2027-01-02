"""Project pinned PR evidence to public paths and verify the result (#2217, 2026-12-31).

From the repository root run python -m scripts.adhoc.public_evidence_2217 PROFILE.
The default compares the checkout to the projection. --write requires the exact
original Git head. --one --write needs just the canary source. For the full
1999/2033 run, first stage the hash-pinned retained_companion.py from the
cleanup commit. Leave the remaining inputs clean or already projected.
Original attestations and historical hashes refer to the private, original bytes.
"""

import argparse
import hashlib
import json
import posixpath
import re
import subprocess
from functools import cache
from pathlib import Path

from scripts import record_review

MAIN = "a9afbda631dcc5fbb055d52432aa0a12e25da2b8"
SOURCES = {
    "1999": ("55f29309edbf171d7c8c47bb3bb63c5689473a36", 9, 334),
    "2033": ("4bc83c5a9a4488377d3285a74fb7afbfdd5a78a9", 9, 334),
    "1556": ("68bba8a68c79049e7602e4b10a12b1baf700d840", 41, 633),
}
RECORD = "data/ingredients/mapped/Wolfes_Vitamin_Mix.yaml"
MAPPED = "data/curated/mapped_ingredients.yaml"
BROWSER = "docs/data/ingredients.json"
REPORT = "reports/successor_sssom_20261208/"
HOME_PREFIX = b"/" + b"Users/"
LINUX_PREFIX = b"/" + b"home/"
HOME = HOME_PREFIX + rb"[^/ \t\r\n]+/"
# These are literal components of archived input, never a local checkout path.
# Escape the parent separately from the two permitted repository layouts.
ARCHIVE_PARENT = posixpath.join(b"Documents", b"VIMSS", b"ontology")
ROOT = HOME + re.escape(ARCHIVE_PARENT) + rb"/(?:Mechs|KG-Hub/KG-Microbe)/"
SCRATCH = HOME + rb"\.gemini/antigravity-cli/brain/[^/]+/scratch/"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(["git", *args])


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def project(name, raw):
    """Use repository labels for paths and real relative links in archived Markdown."""
    if name.endswith(".md"):
        prefix = posixpath.relpath(".", posixpath.dirname(name)).encode()
        raw = re.sub(rb"file://" + ROOT + rb"MediaIngredientMech/", prefix + b"/", raw)
    raw = re.sub(rb"(?:file://)?" + ROOT, b"", raw)
    raw = re.sub(SCRATCH, b"review-scratch/", raw)
    check_public(name, raw)
    return raw


def check_public(name, raw):
    # The two supplier citation prefixes in these pinned trees use a web
    # navigation segment that also names the Linux home directory (#2230).
    # Exclude only those literal prefixes from the scan, never from the output.
    scanned = raw
    if LINUX_PREFIX in scanned:
        for locale in (b"de/de", b"us/en"):
            url = b"https://www.thermofisher.com/" + locale + LINUX_PREFIX
            scanned = scanned.replace(url, b"")
    require(HOME_PREFIX not in raw and LINUX_PREFIX not in scanned, f"Private root in {name}")


def rebind(raw, old, new, count=1):
    """Only change an expected digest with an exact occurrence count."""
    require(old != new and raw.count(old.encode()) == count, f"Unexpected binding {old}")
    return raw.replace(old.encode(), new.encode())


def catalog(revision, new_record):
    """Recompute the native input fingerprint from Git blobs in one batch."""
    paths = git("ls-tree", "-rz", "--name-only", revision, "--", "data/ingredients/").decode()
    paths = sorted(
        p for p in paths.split("\0") if re.fullmatch(r"data/ingredients/[^/]+/[^/]+\.yaml", p)
    )
    require(len(paths) == 9980 and RECORD in paths, "Unexpected catalogue")
    before, after = hashlib.sha256(), hashlib.sha256()
    request = "".join(f"{revision}:{p}\n" for p in paths).encode()
    output = subprocess.check_output(["git", "cat-file", "--batch"], input=request)
    offset = 0
    for name in paths:
        end = output.index(b"\n", offset)
        _, kind, length = output[offset:end].split()
        require(kind == b"blob", "Unexpected catalogue object")
        offset = end + 1 + int(length)
        original = output[end + 1 : offset]
        require(output[offset : offset + 1] == b"\n", "Invalid Git response")
        offset += 1
        for acc, content in (
            (before, original),
            (after, new_record if name == RECORD else original),
        ):
            acc.update(
                name.removeprefix("data/ingredients/").encode()
                + b"\0"
                + digest(content).encode()
                + b"\n"
            )
    require(offset == len(output), "Extra Git objects")
    return before.hexdigest(), after.hexdigest()


def successor(read, out, revision):
    """Refresh live pins only. Never rewrite the hashes in historical decisions."""

    def update(name, *dependencies):
        raw = read(name)
        for dep in dependencies:
            raw = rebind(raw, digest(read(dep)), digest(out[dep]))
        out[name] = raw

    update("conf/review-history.json", *(n for n in out if n.startswith("reviews/structured/")))
    update(REPORT + "flat-downloads.sha256", BROWSER)
    old, new = catalog(revision, out[RECORD])
    for name in (
        "UNIFIED_INGREDIENT_MAPPING.provenance.json",
        "scripts/reviewed_recipe_membership.py",
    ):
        out[name] = rebind(read(name), old, new)
    script = "scripts/reviewed_recipe_membership.py"
    out[script] = rebind(out[script], digest(read(MAPPED)), digest(out[MAPPED]))
    proof = REPORT + "evidence/rows-029.json"
    mapping = REPORT + "mapping-review.json"
    update(proof, RECORD)
    update(mapping, RECORD, proof)

    claims = REPORT + "companion-claims.json"
    evidence = REPORT + "companion-evidence.json"
    companion = REPORT + "companion-review.json"
    entries = read(evidence)
    review = read(companion)
    changed = 0
    for original, public in zip(
        json.loads(read(claims))["claims"], json.loads(out[claims])["claims"], strict=True
    ):
        if original == public:
            continue
        require(
            original["kind"] == "occurrence" and original["payload"]["review_status"] == "WITHHOLD",
            "Unexpected changed claim",
        )
        previous = digest(canonical(original))
        current = digest(canonical(public))
        original["payload"]["source_payload"]["path"] = public["payload"]["source_payload"]["path"]
        require(original == public, "Non-locator change in occurrence")
        entries = rebind(entries, previous, current)
        review = rebind(review, previous, current, 2)
        changed += 1
    require(changed == 7, "Unexpected occurrence count")
    out[evidence] = entries
    code = "src/mediaingredientmech/retained_companion.py"
    out[code] = Path(code).read_bytes()
    require(
        digest(out[code]) == "0aa0fe57fc7b8533ddb9236e07278f0aaa59f7dceccf96fb8f41de1b89ef33f0",
        "Unexpected occurrence comparison code",
    )
    for name in (RECORD, mapping, proof, claims, evidence, code):
        review = rebind(review, digest(read(name)), digest(out[name]))
    out[companion] = review
    update(REPORT + "release-selection.json", mapping, companion)


def projection(profile, *, one=False):
    rev, expected_files, expected_lines = SOURCES[profile]

    @cache
    def read(name):
        return git("--no-replace-objects", "show", f"{rev}:{name}")

    if one:
        return rev, read, {RECORD: project(RECORD, read(RECORD))}, None
    diff = git("diff", "--name-only", "-z", "--diff-filter=ACMRT", MAIN + "..." + rev)
    matches = git("grep", "-Ilz", "-F", "-e", HOME_PREFIX.decode(), rev, "--")
    names = sorted(
        set(diff.decode().split("\0"))
        & {p.split(":", 1)[1] for p in matches.decode().split("\0") if p}
    )
    require(len(names) == expected_files, "Unexpected affected file count")
    lines = sum(sum(HOME_PREFIX in line for line in read(n).splitlines()) for n in names)
    require(lines == expected_lines, "Unexpected affected line count")
    result = {n: project(n, read(n)) for n in names}
    for name in names:
        if name.startswith("reviews/structured/") and name.endswith("/review.yaml"):
            md = name.removesuffix("yaml") + "md"
            record_review.parse_review_bundle(name, read(name), read(md))
            public = record_review.load_document(result[name])
            result[md] = record_review.render_markdown(public).encode()
            record_review.parse_review_bundle(name, result[name], result[md])
    if profile != "1556":
        projected = result.copy()
        successor(read, result, rev)
        for name, raw in projected.items():
            require(result[name] == raw, f"Projected bytes overwritten for {name}")
    receipt = {
        "source_revision": rev,
        "original_path_lines": lines,
        "scope": "Public locator projection only. Original scientific attestations bind the archived inputs. No new review or release approval.",
        "files": {
            p: {"original_sha256": digest(read(p)), "public_sha256": digest(data)}
            for p, data in sorted(result.items())
        },
    }
    # Both successor branches share the same projection except their existing unified provenance.
    return rev, read, result, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=SOURCES)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--one", action="store_true", help="only the single source-record canary")
    args = parser.parse_args()
    if args.write:
        require(
            git("rev-parse", "HEAD").decode().strip() == SOURCES[args.profile][0],
            "Unexpected source head",
        )
    _, read, changes, receipt = projection(args.profile, one=args.one)
    report = f"reports/public_paths_2217/{args.profile}.json"
    if not args.one:
        changes[report] = (json.dumps(receipt, indent=2) + "\n").encode()
    for name, public in changes.items():
        check_public(name, public)
        path = Path(name)
        require(not any(p.is_symlink() for p in (path, *path.parents)), f"Linked path {name}")
        if path.exists():
            require(path.is_file() and path.stat().st_nlink == 1, f"Unsafe path {name}")
            actual = path.read_bytes()
            if actual == public:
                continue
            require(
                args.write and name != report and actual == read(name),
                f"Unexpected bytes in {name}",
            )
        else:
            require(args.write and name == report, f"Missing {name}")
    if args.write:
        for name, public in changes.items():
            path = Path(name)
            if path.exists() and path.read_bytes() == public:
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb" if name == report else "wb") as stream:
                stream.write(public)
    for name, public in changes.items():
        require(Path(name).read_bytes() == public, f"Readback failed for {name}")
    print(f"Verified {len(changes)} public files from {SOURCES[args.profile][0]}")


if __name__ == "__main__":
    main()
