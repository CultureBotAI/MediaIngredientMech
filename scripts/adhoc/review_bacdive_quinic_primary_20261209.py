"""Independent primary material review evidence, 2026-12-09, BacDive quinic request.

Read the original M1 source, all selected opaque coordinates and current owner.
Write compact material-only evidence and native review staging; no record, source,
Git, graph or release mutation. The scientific decision is authored separately.
"""

import argparse
import ast
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

import ijson
import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'reports/bacdive_quinic_source_review_20261209'
STAGE = ROOT / '.temp/bacdive-quinic-primary-20261209'
RAW = Path('/Users/marcin/Documents/VIMSS/ontology/Mechs/XMechBay/.local/records/m5-kgm-all-source-vocabulary-20261207/common-producer-m1-2009/data/raw/bacdive_strains.json')
RAW_SHA = '57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2'
OWNER = 'data/ingredients/mapped/(-)-quinic_Acid.yaml'
KEY = 'bacdive.material-label:%28-%29-quinic%20acid'
LABEL = '(-)-quinic acid'
SCOPE = ['Physiology and metabolism', 'metabolite utilization']
URL = 'https://www.ebi.ac.uk/ols4/api/ontologies/chebi/terms/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FCHEBI_17521'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            value.update(block)
    return value.hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()
    with path.open('xb') as stream:
        stream.write(raw)
    assert path.read_bytes() == raw


def acquire():
    with urlopen(URL, timeout=45) as response:
        raw = response.read()
    value = json.loads(raw)
    assert value['obo_id'] == 'CHEBI:17521'
    path = OUT / 'primary-chebi-17521.json'
    with path.open('xb') as stream:
        stream.write(raw)
    print(json.dumps({'url': URL, 'path': str(path.relative_to(ROOT)), 'sha256': sha(raw)}))


def audit(first):
    assert file_sha(RAW) == RAW_SHA
    with (OUT / 'occurrences.tsv').open() as stream:
        occurrence_rows = list(csv.DictReader(stream, delimiter='\t'))
    expected = {row['coordinate_sha256']: {k: ast.literal_eval(v) if k == 'field' else v
                for k, v in row.items() if k not in {'source_key', 'focused_writer_result'}}
                for row in occurrence_rows}
    assert len(expected) == len(occurrence_rows) == 96
    selected_key = occurrence_rows[0]['coordinate_sha256'] if first else None
    groups, observations, parents, source_records = Counter(), [], set(), 0
    with RAW.open('rb') as stream:
        first_character = stream.read(1)
        stream.seek(0)
        records = (enumerate(ijson.items(stream, 'item', use_float=True)) if first_character == b'['
                   else ijson.kvitems(stream, '', use_float=True))
        for _, record in records:
            source_records += 1
            block = record.get(SCOPE[0], {}).get(SCOPE[1])
            items = [(SCOPE, block)] if isinstance(block, dict) else [
                ([*SCOPE, index], item) for index, item in enumerate(block or []) if isinstance(item, dict)]
            for field, item in items:
                literal = item.get('metabolite')
                identifier = item.get('Chebi-ID')
                label_match = literal == LABEL
                id_match = type(identifier) in (int, str) and str(identifier) == '17521'
                if not label_match and not id_match:
                    continue
                groups['label_and_id' if label_match and id_match else 'label_only' if label_match else 'id_only'] += 1
                record_sha = sha(canonical(record))
                coordinate_sha = sha(canonical({'record_sha256': record_sha, 'field': field}))
                if selected_key is not None and coordinate_sha != selected_key:
                    continue
                coordinate = {'coordinate_sha256': coordinate_sha, 'record_sha256': record_sha,
                              'field': field, 'item_sha256': sha(canonical(item))}
                assert coordinate == expected[coordinate_sha]
                parents.add(record_sha)
                observations.append({**coordinate, 'literal_material': literal,
                                     'native_chebi_id': identifier,
                                     'native_id_type': type(identifier).__name__})
    assert groups == {'label_and_id': 96}
    assert len(observations) == (1 if first else 96)
    assert len({row['coordinate_sha256'] for row in observations}) == len(observations)
    assert file_sha(RAW) == RAW_SHA
    rows = list(csv.DictReader(io.StringIO('\n'.join(line for line in
           (ROOT / 'mappings/ingredient_mappings.sssom.tsv').read_text().splitlines()
           if not line.startswith('#'))), delimiter='\t'))
    mapping = [row for row in rows if row['subject_id'] == 'MIM:0000002']
    assert len(mapping) == 1 and mapping[0]['object_id'] == 'CHEBI:17521'
    assert mapping[0]['predicate_id'] == 'skos:exactMatch'
    owner = yaml.safe_load((ROOT / OWNER).read_text())
    assert owner['mim_id'] == 'MIM:0000002' and owner['identifier'] == 'CHEBI:17521'
    result = {'scope': 'original literal material and native identifier in every selected typed source field',
              'original_source': {'path': str(RAW), 'sha256': RAW_SHA},
              'source_records_scanned': source_records, 'observed_material_groups': dict(groups),
              'selected_fields_verified': len(observations), 'selected_parent_records': len(parents),
              'selected': sorted(observations, key=lambda row: row['coordinate_sha256']),
              'owner': {'path': OWNER, 'sha256': file_sha(ROOT / OWNER),
                        'mim_id': owner['mim_id'], 'identifier': owner['identifier'],
                        'chemical_properties': owner['chemical_properties']},
              'existing_sssom_row': mapping[0],
              'sssom_sha256': file_sha(ROOT / 'mappings/ingredient_mappings.sssom.tsv'),
              'existing_writer_result_counts': dict(Counter(row['focused_writer_result'] for row in occurrence_rows)),
              'new_source_bindings': 0, 'graph_outputs_verified': 0}
    save(STAGE / 'original-field-canary.json' if first else OUT / 'primary-evidence.json', result)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in {'selected', 'existing_sssom_row', 'owner'}}, sort_keys=True))


def inspect():
    native = json.loads((ROOT / '.temp/bacdive-source-keys/quinic-native-inspection.json').read_text())
    targets = native['targets']
    save(STAGE / 'targets.json', {'targets': targets})
    required = [targets[0]['path'], 'reports/bacdive_quinic_source_review_20261209/occurrences.tsv', OWNER,
                'data/ids/mim_id_registry.tsv', 'data/ids/mim_id_lifecycle.tsv']
    extra = ['reports/bacdive_quinic_source_review_20261209/' + name for name in
             ['primary-evidence.json', 'primary-chebi-17521.json', 'primary-context.json',
              'source-evidence.json', 'source-roles.tsv']]
    extra += ['scripts/adhoc/review_bacdive_quinic_primary_20261209.py',
              'mappings/ingredient_mappings.sssom.tsv']
    command = [str(Path(__import__('sys').executable)), 'scripts/record_review.py', 'inspect',
               '--targets', str(STAGE / 'targets.json')]
    for path in required + extra:
        command.extend(['--input', path])
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    save(STAGE / 'native-primary-inspection.json', json.loads(result.stdout))
    save(STAGE / 'timing.json', {'captured_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')})
    print(json.dumps({'input_count': len(json.loads(result.stdout)['source']['inputs']),
                      'target_sha256': targets[0]['semantic_digest']['sha256']}))


def context():
    audit = json.loads((OUT / 'primary-evidence.json').read_text())
    chebi = json.loads((OUT / 'primary-chebi-17521.json').read_text())
    chemistry = audit['owner']['chemical_properties']
    annotations = chebi['annotation']
    assert chebi['obo_id'] == 'CHEBI:17521' and chebi['label'] == LABEL
    assert not chebi['is_obsolete']
    assert chemistry['inchi'] == annotations['inchi_string'][0]
    assert chemistry['smiles'] == annotations['smiles_string'][0]
    assert chemistry['molecular_formula'] == annotations['generalized_empirical_formula'][0]
    assert annotations['charge'] == [0.0]
    source = json.loads((OUT / 'source-evidence.json').read_text())
    kg = Path('/Users/marcin/Documents/VIMSS/ontology/KG-Hub/KG-Microbe/kg-microbe')
    captured = {}
    for name, expected in source['kg_files'].items():
        raw = subprocess.check_output(['git', '-C', str(kg), 'show', source['kg_commit'] + ':' + name])
        assert sha(raw) == expected
        captured[name] = json.loads(raw)
    original = captured['docs/bacdive-material-readback-2002/quinic-occurrences/source-full.json']
    writer = captured['docs/bacdive-material-readback-2002/quinic-occurrences/writer-full.json']
    selected = [{key: row[key] for key in ('coordinate_sha256', 'record_sha256', 'field', 'item_sha256')}
                for row in audit['selected']]
    assert selected == original['selected']
    assert len(writer['material_coordinates']) == 94 and len(writer['fields_without_native_predicate']) == 2
    assert {row['coordinate_sha256'] for row in selected} == (
        {row['coordinate_sha256'] for row in writer['material_coordinates']} |
        set(writer['fields_without_native_predicate']))
    assert captured['kg_microbe/transform_utils/prefixmap.json']['bacdive.material-label'] == source['kg_prefix_base']
    save(OUT / 'primary-context.json', {
        'chemical_comparison': {'term': chebi['obo_id'], 'label': chebi['label'],
                                'is_obsolete': chebi['is_obsolete'], 'formula_equal': True,
                                'stereochemical_inchi_equal': True, 'isomeric_smiles_equal': True,
                                'formal_charge': 0, 'inchi_key': annotations['inchi_key_string'][0]},
        'database_source_url': URL, 'database_snapshot_sha256': file_sha(OUT / 'primary-chebi-17521.json'),
        'kg_commit': source['kg_commit'], 'kg_files_verified': source['kg_files'],
        'original_coordinates_reproduced': 96, 'historical_writer_coordinates': 94,
        'historical_fields_without_predicate': 2, 'writer_rerun_in_this_assessment': False,
        'new_binding_or_graph_admission': False})
    print('Exact stereochemical structure, 96 original coordinates and 94/2 historical accounting verified.')


def author():
    """Format this reviewer's authored judgment after inspecting source and chemistry evidence."""
    inspected = json.loads((STAGE / 'native-primary-inspection.json').read_text())
    now = datetime.now(timezone.utc)
    finished = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    started = json.loads((STAGE / 'timing.json').read_text())['captured_at']
    evidence = []
    references = [
        ('original-fields', 'primary_source', 'primary-evidence.json', 'supports',
         'Independently reopened original source SHA57344e55…; every one of 96 captured typed fields matches the original whole-parent, field and whole-item hashes and the exact literal (-)-quinic acid / native17521 pair. No label-only or ID-only conflict was found within the complete frozen typed-field scan.'),
        ('chebi-structure', 'database', 'primary-chebi-17521.json', 'supports',
         'Official ChEBI through OLS identifies CHEBI:17521 as the negative enantiomer of quinic acid, net charge zero, C7H12O6, and supplies the exact stereochemical InChI and isomeric SMILES held by the current owner.'),
        ('context-readback', 'validation', 'primary-context.json', 'supports',
         'Exact owner/database structure equality and immutable KG namespace/readback inputs were checked independently. All 96 source coordinates agree; the historical writer accounts for94 events and2 fields without an eligible predicate. That writer was not rerun in this assessment.'),
        ('original-provenance', 'record_content', 'source-evidence.json', 'context_only',
         'Frozen upstream KG commit, source digest, namespace and complete opaque coordinate accounting supplied with the unsigned request.'),
    ]
    for identifier, kind, filename, support, summary in references:
        path = OUT / filename
        evidence.append({'evidence_id': identifier, 'kind': kind, 'reference': str(path.relative_to(ROOT)),
                         'snapshot_sha256': file_sha(path), 'accessed_at': finished, 'support': support,
                         'summary': summary})
    for identifier, filename, kind, summary in [
        ('owner', OWNER, 'record_content', 'Current maintained owner MIM:0000002, its explicit stereochemistry, CHEBI:17521 identifier, mapping status and retained provenance were read.'),
        ('external-chemistry', 'mappings/ingredient_mappings.sssom.tsv', 'record_content', 'Physical row2 is MIM:0000002 skos:exactMatch CHEBI:17521. Its chemical scope agrees with the owner and captured ChEBI structure. Historical0.99 and accumulated source/method credits are retained context, not new calibration or authorship claims from this assessment.'),
        ('registry', 'data/ids/mim_id_registry.tsv', 'authority', 'Current permanent-owner registry bytes are explicitly captured for native identity admission.'),
        ('lifecycle', 'data/ids/mim_id_lifecycle.tsv', 'authority', 'Current lifecycle bytes are explicitly captured; this review does not allocate or retire an identity.'),
    ]:
        evidence.append({'evidence_id': identifier, 'kind': kind, 'reference': filename,
                         'snapshot_sha256': file_sha(ROOT / filename), 'accessed_at': finished,
                         'support': 'supports', 'summary': summary})
    command = 'python scripts/adhoc/review_bacdive_quinic_primary_20261209.py '
    checks = [
        ('original-canary', 'One original material field readback', 'canary', 'One actual source coordinate matched the whole-parent, field and item hashes; the nonempty canary receipt was read back.', ['original-fields']),
        ('original-full', 'Complete selected original material readback', 'audit', 'All96 distinct coordinates in95 original parent records reproduced; complete typed-field scan found96 exact pairs, zero label-only and zero ID-only conflicts.', ['original-fields']),
        ('chemical-context', 'Stereochemistry and frozen source context', 'context', 'Exact full InChI, isomeric SMILES, formula and charge agree; all four immutable KG evidence pins and the96/94/2 accounting match.', ['chebi-structure', 'context-readback']),
        ('native-inspection', 'Native snapshot and explicit inputs', 'inspect', 'Native record_review.inspect captured the exact snapshot target and the five required source/owner/ledger pins plus actual reviewed evidence.', ['owner', 'registry', 'lifecycle']),
    ]
    record = {
        'schema_version': '1.0.0', 'review_id': now.strftime('%Y%m%dT%H%M%SZ') + '-bacdive-quinic-primary',
        'kind': 'record', 'repository': 'CultureBotAI/MediaIngredientMech',
        'title': 'Primary scientific source identity: frozen BacDive (-)-quinic acid',
        'started_at': started, 'finished_at': finished,
        'reviewer': {'identity': 'GPT-Rosalind primary agent /root/xanthine_primary', 'kind': 'agent',
                     'model': 'GPT-Rosalind', 'independence': 'independent',
                     'independence_basis': 'Separate from the unsigned packet author and skeptical reviewer. I independently read the original material fields, current owner and official chemical record; no skeptical review was read or copied. Prior computational coverage inspection supplies no vote.'},
        'skill': 'lbnl-mech-record-review; curate-yaml-record; native source identity contract',
        'completion': 'completed', 'verdict': 'pass_with_limitations',
        'native_verdict': 'same_material', 'scientific_review': True,
        'summary': 'Support the exact declared source entity as the same material as MIM:0000002. All96 frozen typed source occurrences explicitly name (-)-quinic acid and carry native CHEBI:17521; every opaque coordinate and item was reopened and matched. The current owner and authoritative ChEBI record agree in the full stereochemical structure and neutral acid form. Preserve the94 historical writer observations and2 non-emitting fields as separate accounting. This review creates no binding, releases no external hold and certifies no graph output.',
        'source': inspected['source'], 'targets': inspected['targets'],
        'scope': {'description': 'One original source entity and all96 captured typed material occurrences, present maintained owner, chemical structure and exact external chemistry. Source identity is limited to the declared frozen material scope.',
                  'selection': 'Exact native inspection source-1, source position1, bacdive.material-label:%28-%29-quinic%20acid, full payload digest9256a9445372d076d345dd1a1e04d835ac46ba115cc4f204c779203286d942e7.',
                  'coverage': 'full', 'population_size': 1, 'reviewed_target_ids': ['source-1'],
                  'exclusions': [
                      {'target': 'Other source entities and corpus owners', 'reason': 'They are outside this one-entity scientific assessment; corpus membership is independently checked by the native unsigned request.'},
                      {'target': 'Organism associations, biological activity, preparations and graph publication', 'reason': 'No such claims are assessed or authorized by material identity.'}]},
        'checks': [{'check_id': cid, 'name': name, 'status': 'passed', 'required': True,
                    'target_ids': ['source-1'], 'command': command + action, 'exit_code': 0,
                    'expected_exit_code': 0, 'summary': summary, 'evidence_ids': ids}
                   for cid, name, action, summary, ids in checks],
        'evidence': evidence,
        'assessments': [{
            'assessment_id': 'identity-1', 'area': 'identity', 'topic': 'Complete frozen source entity to current material owner',
            'outcome': 'supported', 'target_ids': ['source-1'],
            'evidence_ids': ['original-fields', 'chebi-structure', 'context-readback', 'owner', 'external-chemistry', 'registry', 'lifecycle'],
            'summary': 'The entire declared entity denotes neutral (-)-quinic acid at the same stereochemical specificity as MIM:0000002. Support is grounded in actual original label/identifier pairs, complete coordinate reconciliation and independent structural agreement, with no residual conflict in this scope.',
            'dimensions': [
                {'name': 'source_identity_scope', 'value': 'all_source_occurrences', 'definition': 'All96 physical typed fields captured for this exact frozen source entity, including two without a writer predicate.', 'evidence_ids': ['original-fields', 'context-readback']},
                {'name': 'source_identity_disposition', 'value': 'same_material', 'definition': 'Positive scientific source identity at the declared material scope; separate from external release and graph admission.', 'evidence_ids': ['original-fields', 'chebi-structure', 'owner']},
                {'name': 'chemical_triage_status', 'value': 'CHEBI_EXACT_MATCH', 'definition': 'Full stereochemical InChI and isomeric SMILES equality to CHEBI:17521; formulaC7H12O6 and formal charge0 also agree.', 'evidence_ids': ['chebi-structure', 'context-readback']},
                {'name': 'predicate_semantics', 'value': 'skos', 'definition': 'Reviewed matching material scope; no inference of owl:sameAs, generic-parent equivalence or subclass relations.', 'evidence_ids': ['owner', 'external-chemistry']}],
            'details': 'Preserve the negative optical-rotation qualifier and stereochemical layers. Do not broaden to unspecified quinic acid, the positive enantiomer, quinate, a salt, a mixture or a preparation. The two non-emitting source fields remain chemically identifiable and in the complete96-field target; identity does not assert an eligible biological predicate for them.'}],
        'findings': [], 'actions': [],
        'limitations': [
            'The declared frozen typed source fields are fully covered; this is not a claim about every context or future version of the provider database.',
            'Source annotations identify a material concept; batch composition, enantiomeric purity, stock preparation and physical sample characterization were not measured or inferred.',
            'The existing SSSOM chemical subject-predicate-object is supported here. Its historical0.99 is not a newly calibrated probability, and inherited method/source credits are not re-certified by this source-identity decision.',
            'The94/2 writer accounting is independently verified against immutable retained evidence; no writer or graph production run was performed in this review.',
            'No skeptical report was read. Native paired export, independent second review and all later consumer/release gates remain separate.'],
        'links': ['https://www.ebi.ac.uk/chebi/CHEBI:17521', URL],
    }
    save(STAGE / 'completed-review.json', record)
    print(record['review_id'])


def role_check():
    import sys
    sys.path.insert(0, str(ROOT / 'src'))
    from mediaingredientmech.export import source_bindings as native
    draft = json.loads((STAGE / 'completed-review.json').read_text())
    path = 'reviews/structured/' + draft['review_id'] + '/review.yaml'
    inputs = native._Inputs(ROOT)
    inputs.read(path)
    inputs.read(path.replace('review.yaml', 'review.md'))
    helper = native._native(inputs)
    unsigned = json.loads((ROOT / '.temp/bacdive-source-keys/quinic-native-inspection.json').read_text())
    required = {name: unsigned['inputs'][name] for name in [unsigned['targets'][0]['path'],
                'reports/bacdive_quinic_source_review_20261209/occurrences.tsv', OWNER,
                'data/ids/mim_id_registry.tsv', 'data/ids/mim_id_lifecycle.tsv']}
    result = native._assessment(inputs, helper, {'path': path, 'target_id': 'source-1', 'assessment_id': 'identity-1'},
                                unsigned['payloads'][0], required)
    inputs.recheck()
    assert result['supported'] is True
    save(STAGE / 'native-primary-role-check.json', result)
    print(json.dumps({'supported': result['supported'], 'reference': result['reference'],
                      'provenance': result['provenance'], 'input_count': len(inputs.hashes)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['acquire', 'canary', 'audit', 'context', 'inspect', 'author', 'role-check'])
    choice = parser.parse_args().action
    if choice == 'acquire':
        acquire()
    elif choice == 'inspect':
        inspect()
    elif choice == 'context':
        context()
    elif choice == 'author':
        author()
    elif choice == 'role-check':
        role_check()
    else:
        audit(choice == 'canary')
