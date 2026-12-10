"""Portable replay of frozen primary evidence, #1992/#1993, 2026-12-10.

Inputs: explicit original raw file and KG checkout, frozen primary helper/receipts.
Output: one new material-only replay receipt. Original artifacts remain unchanged.
One bounded immutable buffer supplies both raw-source authentication and parsing.
"""

import argparse
import contextlib
import hashlib
import io
import json
import os
import stat
import subprocess
import sys
from pathlib import Path
from types import MappingProxyType, ModuleType

import yaml

REVIEW = 'reviews/structured/20261210T005911Z-bacdive-quinic-primary/review.yaml'
REVIEW_SHA = '18221fa7a30a6f789001ac04f0e12adbaf7a4734749a98e4366387ab0ab29cfc'
HELPER = 'scripts/adhoc/review_bacdive_quinic_primary_20261209.py'
HELPER_SHA = '50f083332c298afd24a2aa786cd9b409346a758a9d8f04d82876b503fb9db03a'
RAW_SHA = '57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2'
EVIDENCE = 'reports/bacdive_quinic_source_review_20261209/'
MAX_DOCUMENT_BYTES = 16 * 1024 * 1024
MAX_ORIGINAL_BYTES = 1024 * 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError('Quinic portable replay: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def capture(path, expected, limit):
    """Authenticate the exact bounded bytes retained for later evaluation."""
    with path.open('rb') as stream:
        metadata = os.fstat(stream.fileno())
        require(stat.S_ISREG(metadata.st_mode), 'input is not a regular file: ' + str(path))
        require(metadata.st_size <= limit, 'input exceeds snapshot bound: ' + str(path))
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, 'input grew beyond snapshot bound: ' + str(path))
    require(sha(raw) == expected, 'input digest differs: ' + str(path))
    return raw


class SnapshotPath:
    """The frozen helper's small read-only path interface, backed entirely by bytes."""

    def __init__(self, path, snapshots):
        self.path = path
        self.snapshots = snapshots

    def __truediv__(self, part):
        return SnapshotPath(self.path / part, self.snapshots)

    def __str__(self):
        return str(self.path)

    def read_bytes(self):
        require(self.path in self.snapshots, 'uncaptured helper input: ' + str(self.path))
        return self.snapshots[self.path]

    def read_text(self):
        return self.read_bytes().decode('utf-8')

    def open(self, mode='r'):
        require(mode in {'r', 'rb'}, 'snapshot writes are forbidden')
        stream = io.BytesIO(self.read_bytes())
        return stream if mode == 'rb' else io.TextIOWrapper(stream, encoding='utf-8')


def replay(root, raw_path, kg_root, first):
    review_raw = capture(root / REVIEW, REVIEW_SHA, MAX_DOCUMENT_BYTES)
    review = yaml.safe_load(review_raw)
    pins = {entry['path']: entry['sha256'] for entry in review['source']['inputs']}
    require(len(pins) == len(review['source']['inputs']) == 12, 'different primary input closure')
    require(pins.get(HELPER) == HELPER_SHA, 'different primary helper pin')
    snapshots = {}
    for name, expected in pins.items():
        path = Path(name)
        require(not path.is_absolute() and '..' not in path.parts, 'unsafe reviewed input path')
        snapshots[root / path] = capture(root / path, expected, MAX_DOCUMENT_BYTES)
    require(raw_path not in snapshots, 'original source aliases a selected evidence document')
    snapshots[raw_path] = capture(raw_path, RAW_SHA, MAX_ORIGINAL_BYTES)
    frozen = MappingProxyType(snapshots)

    # Compile the authenticated buffer directly; no loader can reopen the pathname
    # or substitute a timestamp-valid bytecode cache after the hash check.
    module = ModuleType('frozen_quinic_primary')
    module.__file__ = str(root / HELPER)
    exec(compile(frozen[root / HELPER], module.__file__, 'exec', optimize=0), module.__dict__)
    module.ROOT = SnapshotPath(root, frozen)
    module.OUT = module.ROOT / EVIDENCE.rstrip('/')
    module.RAW = SnapshotPath(raw_path, frozen)
    captured = []
    # audit() keeps its original assertions and parser. Its input reads and hashes
    # now consume the same immutable buffers, including the original raw stream.
    module.save = lambda path, value: captured.append(value)
    with contextlib.redirect_stdout(io.StringIO()):
        module.audit(first)
    require(len(captured) == 1, 'expected exactly one material result')
    (actual,) = captured
    expected_raw = frozen[root / EVIDENCE / 'primary-evidence.json']
    expected = json.loads(expected_raw)
    expected['original_source']['path'] = str(raw_path)
    if first:
        expected['selected'] = expected['selected'][:1]
        expected['selected_fields_verified'] = expected['selected_parent_records'] = 1
    require(actual == expected, 'material readback differs from the frozen primary evidence')

    evidence = json.loads(frozen[root / EVIDENCE / 'source-evidence.json'])
    for name, digest in evidence['kg_files'].items():
        raw = subprocess.check_output([
            'git', '--no-replace-objects', '-C', str(kg_root), 'cat-file', 'blob',
            evidence['kg_commit'] + ':' + name,
        ])
        require(sha(raw) == digest, 'immutable KG evidence differs: ' + name)
    owner = actual['owner']['chemical_properties']
    chebi = json.loads(frozen[root / EVIDENCE / 'primary-chebi-17521.json'])
    require(owner['inchi'] == chebi['annotation']['inchi_string'][0], 'stereochemical InChI differs')
    require(owner['smiles'] == chebi['annotation']['smiles_string'][0], 'stereochemical SMILES differs')
    require(owner['molecular_formula'] == chebi['annotation']['generalized_empirical_formula'][0],
            'molecular formula differs')
    return {
        'status': 'REPRODUCED', 'selected_fields_verified': actual['selected_fields_verified'],
        'original_source_sha256': sha(frozen[raw_path]),
        'frozen_primary_evidence_sha256': sha(expected_raw),
        'kg_revision': evidence['kg_commit'], 'kg_pins_verified': len(evidence['kg_files']),
        'historical_path_treated_as_provenance_only': True,
        'scientific_decision_changed': False, 'new_source_bindings': 0, 'graph_outputs_verified': 0,
        'authenticated_primary_review_sha256': sha(review_raw),
        'executed_helper_sha256': sha(frozen[root / HELPER]),
        'authenticated_evidence_sha256': pins,
        'original_snapshot_bytes': len(frozen[raw_path]),
        'original_snapshot_limit_bytes': MAX_ORIGINAL_BYTES,
        'parser_consumed_authenticated_snapshot': True,
        'assertion_processing_enabled': True,
    }


def main():
    # The unchanged historical helper uses assertions. Refuse both -O and -OO
    # before reading inputs or creating a receipt instead of weakening its checks.
    require(__debug__ and sys.flags.optimize == 0, 'optimized Python is unsupported; no receipt written')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', required=True, type=Path)
    parser.add_argument('--kg-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--first', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    require(not args.output.exists(), 'output already exists; preserve the previous receipt')
    result = replay(root, args.raw.resolve(), args.kg_root, args.first)
    encoded = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    with args.output.open('xb') as stream:
        stream.write(encoded)
    require(args.output.read_bytes() == encoded, 'persisted receipt differs')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
