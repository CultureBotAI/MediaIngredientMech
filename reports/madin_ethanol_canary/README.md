# One original Madin material field through the ordinary writer

The ordinary `MadinEtAlTransform.run` writer preserved a literal ethanol token
from one unchanged complete original parent as `CHEBI:16236`. The material node
and selected original-parent endpoint agree with the exact output retained on
M5. `MIM:0001030` is the existing material candidate. The two selected Madin source
views remain **OPEN**: this canary creates **zero source bindings and zero release
decisions**.

The frozen inventory has 113 source-typed substrate views and 103 original
spelling views for Madin, all 216 open. These are source views, not 216 distinct
substances or occurrence counts. Existing material-intake work remains in
[MIM #1646](https://github.com/CultureBotAI/MediaIngredientMech/pull/1646),
[#1694](https://github.com/CultureBotAI/MediaIngredientMech/pull/1694), and
[#1696](https://github.com/CultureBotAI/MediaIngredientMech/pull/1696). Their heads
were checked before this narrow writer experiment; no owner or review work is
duplicated here.

## Physical scope and result

- Source: original `madin_etal.csv`, SHA-256
  `6100fc11679cd9facae65cad37a2969978bc64c3e57984d896f8147f78db6440`.
- Selection: the first original parent containing an exact comma-delimited
  `ethanol` token in `carbon_substrates`. Every parsed field of that parent is
  preserved and round-trip checked. The complete parent and writer files remain
  private; only material identifiers, aggregate checks and digests are committed.
- Operator: KG `f10fb3909ed32898a54176ca77e509a950d16b84`, invoked from its archived
  native tree with the original cache, template and chemical-database bytes.
  The isolated interpreter was CPython 3.11.5. No source or mapping code was patched.
- Material evidence: the exact native NER cache maps the selected token only to
  `CHEBI:16236`; the frozen read-only ChEBI database labels this term `ethanol`
  without a deprecated or replacement marker. The unchanged MIM owner at
  `data/ingredients/mapped/Ethanol.yaml` has SHA-256
  `a6505916142efedb3228c23b7c0c35d9fc9a27028467efe5298d3975fcea4c93`.
- Actual side effects: nonempty native node and edge tables were written and
  reopened. They contain one selected material node and one selected-parent
  material endpoint matching the frozen output. Source and native identifiers
  remain unchanged.
- A subsequent read-only check verified all **351 native Git files**, all staged
  source inputs, all retained M5 files, the complete parent, both writer outputs,
  and the existing owner. See [verification.json](verification.json).

The documented M5 checkout `next-build-checks/december-integrated-20261205` did
not contain the expected Madin output. An ignore-independent search within the
retained `next-build-checks` workspace located the exact files under
`mim-successor-1979-7df7f041f/ordinary-jcm1855/selected-code`. A one-file
`source_finalization.json` transport canary passed before the node and edge
tables were copied. All three files match the original frozen inventory, with
zero M5 writes. The matching finalization is
`50516eeaf3727988edd88377787a8827c08ef00b323c783bebfceac6b4add63d`.

The older local M1 finalization,
`81b8cd6058e5c8a2b7c5062d5713127a52196e38f312959907d89e13b9e4af2c`,
does not match that inventory and was excluded from the result.

## Reproduction

Use a fresh checkout for a new physical canary. The launcher refuses to overwrite
an existing run. Set `raw_root` to the original M1 raw directory, `kg_checkout`
to a KG checkout retaining the frozen revision, and `inventory_root` to the
retained `m5-kgm-all-source-vocabulary-20261207` record directory. These are
existing private inputs; this procedure does not fetch or rebuild them.

```sh
madin_m5_selected_root=/Users/marcin/agent-work/kg-microbe/next-build-checks/mim-successor-1979-7df7f041f/ordinary-jcm1855/selected-code
python scripts/adhoc/capture_madin_frozen_inputs.py \
  --remote-root "$madin_m5_selected_root" \
  --inventory "$inventory_root/source-inputs/other-sources.json" --mode canary
python scripts/adhoc/capture_madin_frozen_inputs.py \
  --remote-root "$madin_m5_selected_root" \
  --inventory "$inventory_root/source-inputs/other-sources.json" --mode full
python scripts/adhoc/prepare_madin_ethanol_canary.py \
  --raw "$raw_root" --kg "$kg_checkout" --inventory-root "$inventory_root" \
  --frozen-output .temp/madin-material-canary/retained-m5/b58befb99b46/data/transformed/madin_etal
MADIN_CANARY_PYTHON="$kg_python" bash scripts/adhoc/run_madin_ethanol_canary.sh
"$kg_python" scripts/adhoc/verify_madin_ethanol_canary.py \
  --inventory-root "$inventory_root"
```

Preparation used the MIM Python 3.13 environment; the ordinary writer and final
readback used the existing KG CPython 3.11.5 environment. Source tables and the
chemical database were copied into a new private native tree before the writer
was constructed. The four Python helpers pass Ruff lint and formatting checks;
the shell launcher passes `bash -n`. The real writer invocation and physical
readback are the behavioral validation. No broad suite was added for these
evidence-only helpers.

## Boundary retained

This verifies one material identity and its native transport. It does not approve
the complete owner record, every cached material, an organism association, a
culture condition, a larger source cohort, source finalization, or a merged
graph. Both original source views still lack accepted source-to-MIM authority.
The next distinct step would be a bounded source-specific binding proposal with
its exact original evidence and independent native assessments. No such vote,
proposal enrollment or production switch is made here.
