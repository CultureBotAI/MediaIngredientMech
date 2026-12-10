# Prospective source mapping-review option

Related issue: [#1990](https://github.com/CultureBotAI/MediaIngredientMech/issues/1990).
Base: `24c616e646ba57f4e517efd813e0dd6c47a28195`, the existing v1/v2 producer on
[PR #1717](https://github.com/CultureBotAI/MediaIngredientMech/pull/1717).
Observed on M1, 2026-12-10 UTC.

The optional v2 case field `mapping_justification: semapv:MappingReview`
requires a preselected owner and an explicit method attestation in both
referenced native identity assessments. Each attestation binds the exact
subject, predicate, object and activity, with captured supporting evidence.
Identity payloads, all occurrences, holds and external partitions retain their
existing contracts. Inspection grants no approval.

This addresses only the prospective review of a preselected pair. Default
v1/v2 behavior still reproduces the legacy manual-curation value without
proving human provenance. **Issue #1990 remains open** pending a genuine
case readback and a release/adoption gate for future selections. These tests
are synthetic contracts; they are not scientific or human attestations.

## Validation

The retained Python 3.13 environment was used with this checkout's `src`
on `PYTHONPATH`, bytecode disabled, coverage disabled and unique private test
directories. Available disk space was checked immediately before every run.
No dependency installation or full-project suite was started.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src /path/to/reviewed/python -m pytest \
  tests/test_source_binding_mapping_review.py tests/test_source_bindings.py \
  --no-cov -p no:cacheprovider --basetemp=NEW_PRIVATE_DIRECTORY -q
```

Replace the executable placeholder with the reviewed Python 3.13 interpreter.
The actual interpreter was the existing MIM `.venv/bin/python` on M1.

- Initial native canary: 1 passed in 25.28 s. Its physical candidate included
  the selected MappingReview row, four synthetic source entities, five synthetic
  occurrences and `production_authorized: false`.
- Formatted-code canary: 1 passed in 38.18 s. The same path exercised native
  export, maintained SSSOM validation, validate-only and consumer claims;
  external product bytes were unchanged by the opt-in.
- Focused source-binding modules: 86 passed and one test failed in 708.39 s.
  The native schema correctly refused a duplicate method dimension during
  review rendering, before the test's expected export-time refusal.
- The assertion was corrected to expect that earlier native refusal. Its
  targeted rerun passed in 9.44 s. Production code did not change after the
  focused run. A second complete 87-case run was not performed.
- Black, Ruff and `git diff --check` passed on the final code and test files.

The retained refusal coverage includes missing method attestations in either
role, changed subjects/objects/predicates/methods/activities, duplicate dimensions,
missing or non-supporting method evidence, v1 opt-in, unsupported explicit methods
and ownerless requests. A method attestation does not clear a withheld identity.
The existing producer-capture, native provenance, independence, source drift,
external conservation and v2 label-policy regressions also ran.

Final producer source SHA256:
`7cb8beae8c676c2af3f8e2cd752a46c77db4c1996af85eb00e7b05bfb9f49ed8`.
Final new test SHA256:
`eca61abc51596f364bf91e25b4c4744cf82f3fa12fe6ed78cd285e1d7ae014f5`.

## Retained logs

| File | SHA256 |
| --- | --- |
| `canary.log` | `471acfddca053c0fe830e841ff2c964fdfd28b558a9dc68278fbc272c211692a` |
| `formatted-canary.log` | `ab8fc7ece142f3e809dcf7e51c6a6bd0ce490800a7c874a18b370bbc01328b97` |
| `focused-initial.log` | `3b1e8a6f59aac9dc70e7fb71a68cd73182b2b25dac1504f9daae76c54acfe0e1` |
| `duplicate-recheck.log` | `ab24c8b5f6c23fa04cbffbb07d489351669637150d3c4a4c041b36ab3b79e95b` |

Historical source candidates and native scientific review bundles were not
rewritten. The existing #1717 checkout was observed clean and idle before a
temporary stacked branch was created. Its existing ignored evidence was left
in place. New private test artifacts are under `.temp/source-method-1990/`.
