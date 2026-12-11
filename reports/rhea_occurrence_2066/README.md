# Proposed media-use declarations for Rhea material identities

The December MIM source at `55f29309edbf171d7c8c47bb3bb63c5689473a36` has
6,532 newly reviewed Rhea chemical identities. For each owner, the KG-Microbe
material vocabulary supplies a stable ChEBI identifier and the recorded
source role. Its selected columns supply no complete media-use measurement.
The retained CultureMech lookup contains 201,486 material–recipe rows under
948 material keys. Neither the permanent MIM ID nor its current record
identifier appears in that column for any of these 6,532 owners.

The unselected companion records `UNKNOWN` with two null counts and an empty
observation list. The evidence covers the exact input vocabulary and the
specified keys in this membership revision. No reaction or organism data are
needed for this check. The declaration is specific to each current owner file
and the reviewed identity of its complete material or declared class.

| Identity evidence | Owners |
| --- | ---: |
| Source identifier, formula, charge and structure key | 5,375 |
| Declared molecular form and original InChI | 539 |
| Whole chemical class and ChEBI definition | 618 |

## Native readback

The one-owner canary used benzyl acetate, MIM:0003444 / CHEBI:52051. On the
full mapped aggregate of 9,761 records, selecting this one declaration took
the missing-address audit from 6,921 to 6,920. After independent inspection
of its source and two material keys, the same procedure checked the full
cohort. Selecting only the Rhea proposal took the missing-address count to
389. All other audit entries matched the baseline. The release still uses its
existing selection.

The proposal records the fixed evidence snapshot time of December 11, 2026
at 15:50:03 UTC. The initial native canary receipt was written at 15:52:02 UTC,
and the complete native receipt at 15:54:44 UTC. The source revision is
`55f29309e`; the helper used for both runs is preserved at `f8766b679`.
The subsequent helper formatting, proposal and readback commit documents
that fixed source. The receipts and compact evidence in the repository
contain material IDs, counts and checksums.

## Reproduction

Use the original KG-Microbe material projection `other.tsv`, SHA-256
`30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e`.
Its fields are producer, role, source ID, label and target ID. These inputs
support the source-role and material joins. The procedure rechecks the
published corrected ledger, physical owner bytes, permanent registry,
source-role fingerprint, and the appropriate original structural, molecular
or class evidence. The shared membership evidence fingerprints the complete
physical lookup and its distinct material keys. The validator reopens every
selected physical owner, and the native occurrence audit reads the complete
mapped collection.

From the proposal checkout, set `MATERIALS` to the original file and
`SCRATCH` to a private scratch directory. The canary and full output
directories must each be new.

```sh
python scripts/adhoc/prepare_rhea_occurrence_2066.py --materials "$MATERIALS" \
  --only MIM:0003444 --output "$SCRATCH/canary"
cmp "$SCRATCH/canary/native-readback.json" reports/rhea_occurrence_2066/canary.json

python scripts/adhoc/prepare_rhea_occurrence_2066.py --materials "$MATERIALS" \
  --output "$SCRATCH/full"
cmp "$SCRATCH/full/native-readback.json" reports/rhea_occurrence_2066/full.json
cmp "$SCRATCH/full/occurrence_coverage.proposed-rhea-2066.yaml" \
  mappings/occurrence_coverage.proposed-rhea-2066.yaml
diff -r "$SCRATCH/full/occurrence-evidence/rhea-2066" mappings/occurrence-evidence/rhea-2066
```
