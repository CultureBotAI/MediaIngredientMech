# Ordinary intake for source-qualified stock 4178

This implements [#1981](https://github.com/CultureBotAI/MediaIngredientMech/issues/1981)
on the existing nested-stock producer at `d68027a7ed551c1a5a7731e536f6f5ff31429977`.
It binds `mediadive.solution:4178` to the frozen permanent whole-stock owner
`MIM:0002523` at exactly 21 original positions. The output is an intake packet;
it grants zero graph positions and changes no release decisions.

The original producer refused this owner with `New external assertion` because
the three earlier stocks have zero external rows. The baseline probe reopens
that exact producer, verifies the paired archives, and recomputes both physical
SSSOM row hashes. Its receipt SHA256 is
`99c1e170d2c56f11a81fefb34f5cfeefefb11044bc45b7adc65d6b59533aa9e1`.

| Existing source position | Predicate and object | Retained decision | Full-row SHA256 |
| --- | --- | --- | --- |
| 2826 | `skos:closeMatch`, `NCIT:C896` | WITHHOLD | `017b1b545de5f9520de357d2d0a51138395a95d2bf874b41c58fc4744c136a42` |
| 2827 | `skos:exactMatch`, `kgmicrobe.ingredient:trace_element_solution_sl-10` | SUPPORTED | `472f18436b319321c8d0e73ccf4a294e7610d86725e19cf8f5d41b3566784fac` |

The new owner metadata records `external_assertions: 2` and the exact ordered
`external_mapping_commitments`. The producer rejects missing, extra, changed or
mispartitioned rows. These pre-existing external assertions confer no source
occurrence authority.

The frozen owner SHA256
`f027dd33ff5f061453b3bd0557d456a32a239eb11c23aba4732c66684e8ccc62` has a structured
`RECIPE_TRANSCRIPTION` / `COMPLETE` / `RECIPE_SOURCE` declaration naming the exact
4178 provider PDF. The source title is its preferred term; this extension does
not invent a rejected synonym. The packet uses `SOURCE_ID_ONLY` and retains the
five-ID homonym set. Sources 595, 2243, 2996 and 3527 are excluded.

The actual primary role is pinned at
`c572f83c96e11dae2c18f7e1715bb6aac9b85393`, source
`9fc69b60765625d756cf90be8e7c7f19b2fea9ff`. The actual independent skeptic is
pinned at `91aefb606525ae986631f37c5c353f89448ddbb6`, source
`ec393267cef930967e707d81b0b9c9bf11498bd6`. Their YAML/Markdown pairs are copied
byte-identically as original inputs. This implementation authors no scientific
vote. The ordinary native reader checks both pairs, source provenance, selected
owner bytes, evidence digests, required checks, assessment and independence.

## Real native outputs

The ordinary producer first wrote and reread one position. The complete run
required and reopened that persisted canary, compared its entire packet with
the same native calculation, and then wrote all 21 selected positions. Source
JSON and native audit originals stay at their captured locations; these packets
contain identifiers and hashes only.

| Artifact | SHA256 |
| --- | --- |
| `canary.json` | `08bdc562619ea8add28cf609cc9830952134efae83c7b54707ea67dc19f7e188` |
| `complete.json` | `c296287fd98694ff2c1b63ee36ef71e98791d4e58b6be057084c69d33c4bb1ec` |

The 25 focused tests cover native row/role binding, every excluded homonym,
complete structured citation requirements, actual paired review bytes and
physical-partition/ledger mismatch controls. The old three stock fixtures remain
included. Native original packet replay is recorded separately in
`native-regressions.json`.

The real native regressions passed: 5980's one-position canary reproduced first,
then the complete 5980, 777 and 241 packets matched their original committed
bytes exactly (308, 178 and 170 positions). The regression receipt SHA256 is
`ecb92420c40818120748e917fae15b620b6397d5ab8e112d5ead1b35331b4c2d`.
The new 4178 coordinate-set digest is
`b4cbf5ebc4f5cb8cd6b96e6937a0fb5991a8dec33c03a4b470fce5b6ad7a2176`.

The separate technical reviews found two diagnostic freshness gaps, #1986 and
#1987. The corrected baseline records the validated captured companion. The
final replay child verifies and executes the captured producer bytes instead
of opening the mutable helper pathname. Five freshness tests passed, including
a real subprocess with transient path replacement. Final replay receipt SHA256:
`597c0d34a0d76c0164297f981258c43bd4147e88e5e067e2b19cc2541d729518`
(`native-regressions-captured.json`). All three original packets again match
exactly. Earlier boundary-only evidence is retained; see `adversarial-review.md`.

## Reproduction

Use the existing project Python 3.13 environment with `PYTHONPATH=src:.`.
The inputs are the same frozen files used by the earlier three intakes.
`--out` must name a fresh file; artifacts are read back after writing.

```sh
python scripts/adhoc/prepare_nested_stock_intake_2074.py --stock 4178 --canary \
  --raw ../kgm-nested-stock-material-2074/data/raw/mediadive/generations/resolution-admitted-r2 \
  --ledger ../kgm-nacl-input-manifest-2037/data/transformed/mediadive/mediadive_nested_solution_identity.tsv \
  --census ../../records/m5-kgm-all-source-vocabulary-20261207/nested-mixture-census-2072-f1de12310.json \
  --companion ../mim-registry-sssom-kgx-20261209/.temp/registered-kgx/roles-full/mim-registered-owner-kgx.tar.gz \
  --sssom ../mim-mediadive-ferrous-sulfate/.temp/ferrous-source/mim-reviewed-sssom.tar.gz \
  --out .temp/4178-canary.json
```

Then use the same command with `--canary-receipt .temp/4178-canary.json`, remove
`--canary`, and select a fresh complete output path. The baseline probe and
`verify_stock_intake_regressions_1981.py` preserve the refusal and check the real
earlier packets. KG's separately reviewed consumer remains responsible for any
future source-profile selection and physical graph admission. No full M5 source
qualification job was launched here.
