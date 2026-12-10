"""Portable replay of frozen primary evidence, 2026-12-09; no new scientific vote.

Inputs: explicit original raw file and KG checkout, frozen primary helper/receipts.
Output: one new material-only replay receipt. Original artifacts remain unchanged.
"""

import argparse
import contextlib
import importlib.util
import io
import json
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', required=True, type=Path)
    parser.add_argument('--kg-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--first', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    helper = root / 'scripts/adhoc/review_bacdive_quinic_primary_20261209.py'
    import hashlib
    assert hashlib.sha256(helper.read_bytes()).hexdigest() == '50f083332c298afd24a2aa786cd9b409346a758a9d8f04d82876b503fb9db03a'
    spec = importlib.util.spec_from_file_location('frozen_quinic_primary', helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.RAW = args.raw.resolve()
    captured = []
    # Only the frozen helper's output sink is redirected to memory; no source code
    # or historical receipt is changed, and its complete original audit still runs.
    module.save = lambda path, value: captured.append(value)
    with contextlib.redirect_stdout(io.StringIO()):
        module.audit(args.first)
    (actual,) = captured
    expected = json.loads((module.OUT / 'primary-evidence.json').read_text())
    expected['original_source']['path'] = str(args.raw.resolve())
    if args.first:
        assert actual['selected'] == expected['selected'][:1]
        assert actual['selected_fields_verified'] == actual['selected_parent_records'] == 1
    else:
        assert actual == expected
    evidence = json.loads((module.OUT / 'source-evidence.json').read_text())
    for name, digest in evidence['kg_files'].items():
        raw = subprocess.check_output(['git', '-C', str(args.kg_root), 'show', evidence['kg_commit'] + ':' + name])
        assert module.sha(raw) == digest
    owner = actual['owner']['chemical_properties']
    chebi = json.loads((module.OUT / 'primary-chebi-17521.json').read_text())
    assert owner['inchi'] == chebi['annotation']['inchi_string'][0]
    assert owner['smiles'] == chebi['annotation']['smiles_string'][0]
    assert owner['molecular_formula'] == chebi['annotation']['generalized_empirical_formula'][0]
    result = {'status': 'REPRODUCED', 'selected_fields_verified': actual['selected_fields_verified'],
              'original_source_sha256': actual['original_source']['sha256'],
              'frozen_primary_evidence_sha256': module.file_sha(module.OUT / 'primary-evidence.json'),
              'kg_revision': evidence['kg_commit'], 'kg_pins_verified': len(evidence['kg_files']),
              'historical_path_treated_as_provenance_only': True,
              'scientific_decision_changed': False, 'new_source_bindings': 0, 'graph_outputs_verified': 0}
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    assert json.loads(args.output.read_text()) == result
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
