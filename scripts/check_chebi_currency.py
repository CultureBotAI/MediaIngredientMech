#!/usr/bin/env python3
"""Compare ChEBI releases and check archive sizes when the local build is behind.

MIM grounds ingredients against a local semsql ChEBI and publishes those
groundings to kg-microbe. When the local copy is older than the ChEBI release
kg-microbe uses, a term that exists upstream simply does not resolve here — and
the id↔label gate reports it as missing. That verdict is about THIS BUILD, not
about the identifier: "not here" is not "not real", and the repair is upstream.

Six real terms — polymyxin B, colistin sulfate, gentamicin, netilmicin,
carbomycin, lysostaphin — were deleted on that misreading in #193 (see #197,
#198). What made it easy was the CHEBI accession ceiling, then set at 300000 —
below ChEBI's own range — so every term newer than the local build was reported
ID_OUT_OF_RANGE, wording that asserts "a foreign identifier wearing an OBO
prefix". #210 raised the ceiling to 1000000, so a high-but-real accession now
reports ID_NOT_FOUND instead: still fatal, but no longer accusing the id of
coming from another registry. Either verdict on a recent accession still means
"check OLS4 first", which is what this script is for.

The semsql build can lag ChEBI itself. A HEAD request compares compressed
sizes without downloading the archive. It cannot identify the published
release or tell whether refreshing would close the gap (#206).

Advisory and local-only by design: the OAK cache is a multi-gigabyte developer
artifact CI does not have, so failing a build on it would only teach people to
skip the check. `--strict` exits non-zero for anyone who wants it enforced.

Exit codes: 0 = current, or cannot be determined; 1 = behind (with --strict);
2 = usage error.
"""

from __future__ import annotations

import argparse
import gzip
import os
import re
import sqlite3
import sys
import urllib.error
import urllib.request
import zlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# This module is otherwise stdlib-only and is also imported directly via
# `sys.path.insert(0, "scripts")` from the justfile, so it takes the bootstrap
# rather than a bare package import -- the #603 lesson: a script that ran
# standalone must keep running standalone when it starts sharing a rule.
sys.path.insert(0, str(REPO_ROOT / "src"))

from mediaingredientmech.utils.oaklib_cache import (  # noqa: E402
    oaklib_cache_dir as _oaklib_cache_dir,
)

# The semsql artifact oaklib downloads for `sqlite:obo:chebi`.
#
# Was `https://s3.amazonaws.com/bbop-sqlite/...`. INCATools/semantic-sql#112 is
# removing `AllUsers` from that bucket, and this constant bypasses oaklib
# entirely, so bumping the dependency does NOT migrate it -- exactly the
# category tracked in INCATools/semantic-sql#115 (#488).
#
# The env var is oaklib's own escape hatch (`SEMSQL_SQLITE_URL_BASE` in
# oaklib.constants, >= 0.7.2). Honouring it here rather than hardcoding a bare
# string keeps the two in step: pointing oaklib at a mirror points this check at
# the same mirror, instead of silently comparing against a different artifact
# than the one that would actually be downloaded. It is read rather than
# imported so this script stays stdlib-only.
SEMSQL_URL_BASE = os.environ.get(
    "OAKLIB_SEMSQL_SQLITE_URL_BASE", "https://semanticsql.berkeleybop.io"
).rstrip("/")
SEMSQL_URL = f"{SEMSQL_URL_BASE}/chebi.db.gz"

# Anchored on versionIRI AND the full `obo/chebi/NNN/chebi.owl` form. A looser
# `obo/chebi/(\d+)` matches decoy strings earlier in the header — the real file
# carries bare `obo/chebi/2`, `/3` and `/1` in namespace declarations at bytes
# 650-768, before the versionIRI at 982 — so a loose pattern reports release 2.
VERSION_IRI = re.compile(rb"versionIRI[^>]*?obo/chebi/(\d+)/chebi\.owl")

# A semsql versionInfo is a bare release integer. Anything else (a date, a
# dotted version) must NOT be coerced: stripping non-digits turns "2026-08-01"
# into 20260801, which compares as hugely NEWER and yields a confident false OK
# from the one tool whose job is preventing false reassurance.
BARE_INTEGER = re.compile(r"^\s*(\d+)\s*$")


def oaklib_cache_dir() -> Path:
    """Where oaklib actually caches its sqlite builds.

    The rule now lives in ``mediaingredientmech.utils.oaklib_cache``, which is
    its single home across the fifteen scripts that used to derive it by hand
    (#306). Kept as a module-level name here because it is this script's public
    surface and its tests call it at this path.
    """
    return _oaklib_cache_dir()


def default_local_db() -> Path:
    override = os.environ.get("OAK_CHEBI_DB")
    return Path(override) if override else oaklib_cache_dir() / "chebi.db"


def default_kgm_chebi() -> Path:
    override = os.environ.get("KGM_CHEBI_OWL")
    if override:
        return Path(override)
    # Sibling checkout, like scripts/validate_sssom_invariants.py resolves it.
    return REPO_ROOT.parent / "kg-microbe" / "data" / "raw" / "chebi.owl.gz"


def local_release(db: Path) -> tuple[int | None, str]:
    """(release, reason). reason explains a None so the caller can say which."""
    if not db.is_file():
        return None, f"no local build at {db}"
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        row = con.execute(
            "select value from statements "
            "where subject='obo:chebi.owl' and predicate='owl:versionInfo' limit 1"
        ).fetchone()
        con.close()
    except sqlite3.Error as exc:
        return None, f"local build unreadable ({exc})"
    if not row or not row[0]:
        return None, f"local build at {db} records no owl:versionInfo"
    match = BARE_INTEGER.match(str(row[0]))
    if not match:
        return None, f"local versionInfo {row[0]!r} is not a release integer"
    return int(match.group(1)), ""


def kgmicrobe_release(owl_gz: Path) -> tuple[int | None, str]:
    if not owl_gz.is_file():
        return None, f"kg-microbe's ChEBI not found at {owl_gz}"
    opener = gzip.open if owl_gz.suffix == ".gz" else open
    try:
        with opener(owl_gz, "rb") as fh:
            head = fh.read(200_000)
    except (OSError, EOFError, zlib.error) as exc:
        # A partially-downloaded chebi.owl.gz is an ordinary state; it must not
        # traceback out of an advisory check.
        return None, f"kg-microbe's ChEBI unreadable ({type(exc).__name__}: {exc})"
    match = VERSION_IRI.search(head)
    if not match:
        return None, f"no versionIRI in the first 200 kB of {owl_gz}"
    return int(match.group(1)), ""


def compare_archive_sizes(local_db: Path, timeout: float = 15.0) -> str:
    """Report only what the local .gz and the published Content-Length establish."""
    local_gz = Path(str(local_db) + ".gz")
    if not local_gz.is_file():
        return f"no local .gz beside {local_db} to compare against"
    try:
        req = urllib.request.Request(SEMSQL_URL, method="HEAD")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            published = int(resp.headers.get("Content-Length") or 0)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        return f"could not query {SEMSQL_URL} ({exc})"
    if published <= 0:
        return "published artifact reported no Content-Length"
    if published == local_gz.stat().st_size:
        return "the archives have the same size, which leaves their contents unverified"
    return "the archives have different sizes, but both may contain the same release"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-db", type=Path, default=None)
    parser.add_argument("--kgm-chebi", type=Path, default=None)
    parser.add_argument("--strict", action="store_true",
                        help="Exit 1 when behind. Default is advisory (exit 0).")
    parser.add_argument("--no-network", action="store_true",
                        help="Skip the published-artifact comparison.")
    args = parser.parse_args(argv)

    local_db = args.local_db or default_local_db()
    kgm_chebi = args.kgm_chebi or default_kgm_chebi()

    local, local_why = local_release(local_db)
    upstream, up_why = kgmicrobe_release(kgm_chebi)

    if local is None or upstream is None:
        print("ChEBI currency: cannot determine.")
        for why in (local_why, up_why):
            if why:
                print(f"  - {why}")
        return 0

    print(f"ChEBI currency: local build = {local}, kg-microbe = {upstream}")
    if local >= upstream:
        print("  OK: the local build is at least as current as kg-microbe's.")
        return 0

    print(f"\n  BEHIND by {upstream - local} release(s). Terms minted after ChEBI {local} do not")
    print("  resolve locally, so `just validate-products` reports them ID_NOT_FOUND. That verdict")
    print("  is a fact about THIS BUILD, not about the identifier — check OLS4 before demoting")
    print("  anything (#193 deleted six real terms on that misreading; see #197, #198).")

    if args.no_network:
        print("\n  Whether a refresh helps: not checked (--no-network).")
        return 1 if args.strict else 0

    print(f"\n  Whether a refresh helps remains unknown — {compare_archive_sizes(local_db)}.")
    return 1 if args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
