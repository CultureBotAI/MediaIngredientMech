# Independent Ardacin B registry assessment

The final scoped decision is **SUPPORT** for the separate `MappingReview` successor from candidate commit `2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d`, full-row SHA-256 `9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75`. The assertion connects permanent `MIM:0000376` to the producer-declared `kgmicrobe.compound:ardacin_b` at the same named B-component scope.

The earlier candidate, digest `03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6`, is **WITHHOLD** because its `ManualMappingCuration` method has a human-performed definition that is not established for this agent-authored row. My first full-row SUPPORT was wrong about that field. The separate adversarial PR pass found the error; [issue #1954](https://github.com/CultureBotAI/MediaIngredientMech/issues/1954) records it. The first pair is unchanged, and a new native pair expressly retracts that complete-row judgment while preserving the supported chemical identity.

- [Original-row method hold](../../reviews/structured/20261209T222845Z-ardacin-original-method-withhold/review.yaml) and [Markdown](../../reviews/structured/20261209T222845Z-ardacin-original-method-withhold/review.md)
- [Separate MappingReview successor](../../reviews/structured/20261209T222942Z-ardacin-mapping-review-skeptic/review.yaml) and [Markdown](../../reviews/structured/20261209T222942Z-ardacin-mapping-review-skeptic/review.md)
- [Pinned method authority](method-authority.json)

SEMAPV's term definition requires a human for manual curation; SSSOM's broader narrative wording and MIM's grading convention do not supply missing human provenance. SEMAPV defines `MappingReview` as determining whether an already-specified candidate is correct, and SSSOM explicitly allows it as an independent justification. This task reviewed the given held pair and did not choose among alternative ontology targets. The complete successor was separately inspected; only `mapping_justification` changes. The same skeptic authored all three pairs, so they are not three independent votes.

Both corrected pairs are immutable at scientific commit `9923f0f845945ebebbec176af551844172cc0839`. Native parsing/readback and all committed/local input pins passed: 18 inputs for the [original-row hold](original-hold-verification.json), receipt SHA-256 `70a3785e44f746a6c7bdf036c20f8f312e9e9a895f87af647cd751a18fb40956`; 21 inputs for the [MappingReview successor](mapping-review-verification.json), receipt SHA-256 `e49085406eb0a42943849009b08566bd1d5b2707ac58f81f7afd5ce2a08340c4`. The verifier also reopened the original canonical TSV and confirmed historical positions 428 and 429 by their complete-row hashes. The first native history check passed 1,027 bundles. The [final check](final-history-check.log), including both appended pairs, exited 0 with **1,029 valid reviews**; coverage remains declared scopes only.

The skeptic independently reopened the original KG declaration, the earlier namespace predecessor, the typed namespace entry and migration, the original loader, the MIM import, the frozen owner and permanent-ID ledgers. These form an explicit identifier lineage rather than a label-only inference. The proposal's 13 TSV fields equal its JSON `proposed_row`; its provenance locators, curation date, method, empty confidence and narrowly worded comment were individually assessed. No historical vote or primary review supplied this judgment.

The original December registry and parent rows remain held. This assessment changes no release selection, binding, ingredient record or graph. Formula, structure, parent mappings, biological annotations, source occurrences, preparations and conditions are outside its scientific scope.

- [First assessment, retained with its method error](../../reviews/structured/20261209T221913Z-ardacin-registry-skeptic/review.yaml)
- [First rendered assessment](../../reviews/structured/20261209T221913Z-ardacin-registry-skeptic/review.md)
- [Independent original-evidence trace](evidence.json)
- [Saved pair digests](saved.json)
- [Captured inputs](input-inspection.json)

The original evidence files were reopened through their exact Git objects; the material-only trace records their full-file SHA-256 values and selected identity fields. It also pins the original native generation and withheld TSVs, without copying source associations. The original import is inspected as documentary evidence; its historical bulk importer is not rerun.

The maintained Python 3.13 runtime and `PYTHONPATH=src:.` were used. The one owner passed strict validation with zero errors. The independent inspector completed for this one target; there is no cohort or batch scientific inference. Helpers are retained under `scripts/adhoc/inspect_ardacin_registry_skeptic.py`, `save_ardacin_registry_skeptic.py` and `verify_ardacin_registry_skeptic.py`. The native all-review check is logged separately when complete.

To reproduce the frozen-original inspection, start at the candidate commit in a separate branch, retain the helper, and provide a KG checkout containing the declared commits and the two physical historical TSVs named in `evidence.json`. The helper refuses a different candidate base or table hash and creates its evidence files exclusively. Native saving creates a new timestamped pair; it does not overwrite this one. To verify the committed pair, run the verification helper with `--revision` set to the scientific commit and `--output` set to a new receipt path.
