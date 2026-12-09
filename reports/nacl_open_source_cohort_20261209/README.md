# NaCl source coordinates proposed for fresh review

The proposed target covers 1,582 of the 1,654 original MediaDive ingredient-43 coordinates. It contains 1,581 proposed additions and the one coordinate previously accepted for `MIM:0001837`. The other 72 coordinates remain open. This is an unreviewed source-identity proposal for [issue 1932](https://github.com/CultureBotAI/MediaIngredientMech/issues/1932). Both native review references are null.

The [successor request](successor-request.json), [native inspection](successor-inspection.json), and [summary](successor-summary.json) identify the exact new target. Its native semantic digest is `12c3bd33f0c688c83acc52eb901a51279622ce35f9c31441b591130df9e9e4a9`. The selected-coordinate digest is `5e3ccf4c702129fb68519f6922ba3edff7f24a966a018ca582bf9f1cd7c4ef89`.

## Evidence and boundaries

The source files, permanent owner, registry, lifecycle, original external archive, and mapping review are the exact inputs used by the original NaCl source proposal at MIM revision `f706b257e96cec2b725f8007bbde58abf86fa6e0`. The [staging receipt](stage-summary.json) records their physical SHA-256 values. The provider catalogue separately identifies ingredient 43 as NaCl with CAS `7647-14-5` and ChEBI 26710. Neither shared identifier is being used as permission to admit source coordinates.

The helper reopens every original ingredient-43 row and reconciles it with the embedded source copies through the maintained native occurrence reader. The proposed material filter requires the exact original name `NaCl`, the expected provider identifier, an unqualified nonoptional entry using the provider's gram unit, no unexpected row fields, and identical canonical embedded parent records. It does not infer a chemical identity from the surrounding medium name or from organisms.

The [plan](plan-summary.json) accounts for all 1,654 coordinates. It identifies 1,581 qualifying open coordinates and separately records the previously reviewed control. The 72 excluded open coordinates include 67 whose units require separate form assessment, 23 carrying an attribute, and two carrying a condition. These reason counts overlap. Their literal qualifiers and preparation details remain in the private originals. Exclusion leaves identity unresolved and does not assert a different substance.

The control at `mediadive.solution:171#recipe/3` passes the same material filter. It is included in the new target because the ordinary KG manifest permits one packet per provider identity. The new target requires two fresh assessments over all 1,582 selected coordinates. It does not inherit the control's earlier votes. Those earlier reviews and their original one-coordinate scope remain unchanged.

The owner's original external exact row to `CHEBI:26710`, position 2048, remains `WITHHOLD`, with full-row hash `0c8769ed4b891e7f340c435a7fd0b1dc9b34d7cffefb2be3c69ab82c5ffe16b1`. The source proposal concerns the permanent material owner. It neither repairs the owner's concentration-qualified raw alias nor changes the external assertion.

## Physical checks

The ordinary KG resolver at `e5f114923620584f303e0a35e347ef0de7bcd1db`, using registered v5 manifest `18b5119f0f931cad20a355cab334a1a7c8f17cf272145ae091350607e5635305`, accepted the previously reviewed control. Its identical canary helper refused the open coordinate `mediadive.solution:1004#recipe/8` with `canary is outside selected scope`. The new coordinate therefore needs fresh scientific review before ordinary admission.

That open coordinate was then exercised end to end through native MIM inspection as a [one-coordinate canary](canary-summary.json). The canary wrote and reread its request and complete inspection. Its target digest is `e5709cc1ccc146d618355eb116e826354a16dc398017fb76204cc13c1d9ef8d5`. Only after this passed was the 1,582-coordinate successor inspection generated and read back. Inspection creates no approval votes or graph changes.

## Reproduction and next step

Use a separate MIM checkout of this proposal and Python 3.13. Supply the original local NaCl input root and the preserved prior coverage member `16e93d0c27ca8e52ae13e44678153ee037351e8230861f22f8c6c5a4421c749d`. The helper refuses changed bytes and existing output files. Run in a fresh output context, retaining the committed expected reports for comparison.

```sh
export PYTHONPATH=src:.
python scripts/adhoc/prepare_nacl_open_source_cohort.py stage --source-root ORIGINAL_NACL_CHECKOUT --output-directory .temp/nacl-replay
python scripts/adhoc/prepare_nacl_open_source_cohort.py plan --prior PRIOR_NACL_COVERAGE.json --output-directory .temp/nacl-replay
python scripts/adhoc/prepare_nacl_open_source_cohort.py canary --prior PRIOR_NACL_COVERAGE.json --output-directory .temp/nacl-replay
python scripts/adhoc/prepare_nacl_open_source_cohort.py successor --prior PRIOR_NACL_COVERAGE.json --output-directory .temp/nacl-replay
```

Fresh primary and independent skeptical native reports must target `successor-inspection.json`'s exact `coordinate-cohort` target and maintained `data/ingredients/mapped/Nacl.yaml`. Each report must include the selected source inputs, this proposal, the catalogue, the plan, and the helper provenance. Review the source material boundary and retained external hold, not culture performance. No new review vote is supplied here.

If both fresh reviews support the target, the next step is native source-binding export and validation, followed by a separately registered KG input version and a one-identity source replay. The existing manifest, frozen archive, full-target, and running M5 build have not been changed.
