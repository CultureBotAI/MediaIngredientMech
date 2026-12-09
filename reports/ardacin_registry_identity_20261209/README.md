# Ardacin B registry identity proposal

**Current review target.** The proposed full-row digest is `9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75`. The first December 9 proposal inherited `semapv:ManualMappingCuration`. The current SEMAPV definition of that term requires human judgment. An agent independently checked the specific triple already present at held row 429 against the original KG and MIM records. SSSOM 1.0 defines `semapv:MappingReview` for that activity. The revision changes that single field and requires fresh review of the complete row. Both hosts reproduced the revised JSON (SHA-256 `45f96efbbdc77cfe2fffd8826ac9d6d69421020a0753e6e645be54c67ecdbf9d`) and TSV. [Current proposal](mapping-review-proposal.json) · [Current TSV](mapping-review-row.tsv) · [SSSOM mapping review](https://mapping-commons.github.io/sssom/1.0/mapping-justifications/#mapping-review) · [SEMAPV definitions](https://mapping-commons.github.io/semantic-mapping-vocabulary/)

KG-Microbe declared `kgmicrobe.compound:ardacin_b` on April 14, 2026. MIM's April 25 import explicitly copied that handle. The December owner still uses it and carries permanent ID `MIM:0000376`. These records support a candidate exact match from the permanent MIM entry to the originating KG record. The proposal concerns only these two identifiers. [KG declaration](https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L79) · [Original MIM import](https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ardacin_B.yaml) · [Permanent owner](https://github.com/CultureBotAI/MediaIngredientMech/blob/783620bbf7b891aca8e849891b40f255c98f6e98/data/ingredients/mapped/Ardacin_B.yaml)

The December 9 proposal retains the prior subject, object, labels and predicate. Its mapping date records when the new assertion was prepared. Its source and comment describe the identifier chain. Its confidence is empty because the registry declaration supplies no calibrated probability. The previous comment revision retained the exporter score and evidence about the chemical class. The class relationship has a separate mapping row. December canonical rows 428 and 429 both have disposition `WITHHOLD`. This packet adds zero release decisions or graph bindings. [Candidate row](candidate-row.tsv) · [Provenance and row fingerprints](provenance.json) · [Earlier comment revision](../successor_sssom_20261208/qualified-reviewed-comments/ardacin-canary.json)

## Reproduction

The primary and skeptical reviews both support the corrected 13-field row. The MIM native review reader checked each committed YAML/Markdown pair, the complete proposal digest, the frozen owner as an explicit input, and the reviewers' distinct identities. M1 and M5 produced the same paired receipt, SHA-256 `cf01e09afc21a5b7b9e4ec18149a7a3c4c34ac8c575b21cf4ff8f504f15a988d`. A review of the earlier proposal and a duplicate reviewer each produced zero receipt bytes. The canonical registry and parent rows are still withheld pending native publication. [Paired receipt](paired-review-readback.json) · [Primary](https://github.com/CultureBotAI/MediaIngredientMech/pull/1957) · [Skeptic](https://github.com/CultureBotAI/MediaIngredientMech/pull/1951) · [Native publication requirement](https://github.com/CultureBotAI/MediaIngredientMech/issues/1955)

After fetching the two review commits, verify the pair from the MIM checkout.

```sh
PYTHONPATH=.:src python scripts/adhoc/check_ardacin_registry_reviews.py . \
  --primary 9fa6a31fe00a21543d1588804fb2d541db0c9ecb 20261209T223538Z-ardacin-mapping-review-primary-owner \
  --skeptic 9923f0f845945ebebbec176af551844172cc0839 20261209T222942Z-ardacin-mapping-review-skeptic
```

The structured assessment target contains the complete row, its full-row digest, the frozen owner, and distinct digests for the original November generated row and December withheld row. The verifier parses the TSV and JSON independently and checks that all 13 fields agree. The JSON file SHA-256 is `efae492e35e2338fd9d21836224bcbf7c947fe8a60ad89fbce0799f61842fd2d`. [Structured assessment target](proposal.json)

Use checkouts containing the pinned MIM and KG commits, the November native candidate and the December successor withheld table. From the review branch, run the preparation and then repeat the command with `--check` to verify all retained outputs. The script checks the original file bytes before extracting the material identifiers. M1 and M5 produced identical TSV and JSON bytes. The November generation was copied to the M5 replay directory. M5 used its own retained December withheld table and its own two Git histories.

```sh
PYTHONPATH=src python scripts/adhoc/prepare_ardacin_registry_row.py \
  . "$KG_REPO" "$NOVEMBER_CANDIDATE" "$DECEMBER_WITHHELD" \
  reports/ardacin_registry_identity_20261209 --check
```

The superseded first December 9 proposal has full-row SHA-256 `03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6`. Its 13-column TSV has SHA-256 `3d9e8488f3eb119248a84ad62ea97d71cbdcf2dff56db0a70c818aa3228dc835`. Scientific reviews must identify the full row they assessed. Inclusion requires the native publisher to reproduce the reviewed row against the release inputs.
