**Supported:** `mediadive.solution:4178` → `MIM:0002523` at complete-stock scope. The 9,980-owner inventory and receipt support this: historical and frozen owners cite the specific [4178 PDF](https://mediadive.dsmz.de/download/solution/4178/pdf) as `RECIPE_SOURCE` for a `COMPLETE` assertion, and the companion registers an active stock. Comparisons cover original/embedded sources and both KG audits.

`STOCK_SOLUTION` describes the registered mixture type; blank `typed_matches` documents no typed identity match. A constituent-scoped typed provider reference alone cannot establish whole-stock identity.

Only numeric provider ID **4178** qualifies, covering **all 21 verified occurrences**: 21 complete embedded copies in 21 distinct parents, matching the 21 original references. Repeated record digests do not collapse distinct coordinates. **595** has zero selected occurrences and a different provider attribute; matching ordered typed constituents does not establish identical complete-source identity. **2243, 2996, 3527** remain unverified same-name candidates. No alias expansion is supported.

Neither external assertion needs changing:

- Row **2827**: retain **SUPPORTED** `skos:exactMatch` to `kgmicrobe.ingredient:trace_element_solution_sl-10`.
- Row **2826**: retain **WITHHOLD** for `skos:closeMatch` to `NCIT:C896`.

These separately scoped assertions do not inherit support from each other.

**0 source bindings** and **0 release decisions** were added. No build or release effect is established by this evidence.