# Inspecting selected source identities

`--inspect-selected` creates native review targets for proposals already in hand while other proposals are pending. It reads the complete source and occurrence tables, permanent ingredient corpus and registry. With a combined source declaration it verifies the CultureMech package selection, external review evidence, original authorities, and physical KG-Microbe source conservation before constructing targets.

Use the same top-level fields as the [complete native request](SOURCE_IDENTITY_CANDIDATES.md), replacing `cases` with `inspection_cases`. Supply the full path and hash inventories. Each inspection case has four required fields.

| Field | Value |
| --- | --- |
| `source_position` | Original one-based position in the complete nodes table. Select distinct positions in increasing order. |
| `source_id` | Exact identifier in that row's configured ID column. |
| `owner_record` | The proposed permanent owner's exact record path, or `null` for an explicitly ownerless proposal. |
| `holds` | The proposed list of scientific holds, preserving its wording and order. |

Include a case only when its owner choice and holds have been supplied. Keep the original source rows and all occurrence positions. Store primary and skeptical report references in the eventual complete request.

```bash
PYTHONPATH=src python -B -m mediaingredientmech.export.source_bindings \
  --root . --review path/to/selected.json --inspect-selected
```

The JSON on stdout records `selected_inspection_only`, the selected Git revision, full source and occurrence counts, the selected case count, the native targets and complete per-case payloads, and the input hashes required for this inspection. Original positions appear in the selectors, target IDs, source rows and occurrences. A proposal at the same position with the same source definition, row, occurrences, owner bytes and holds has the same target and digest in a complete inspection.

In a combined selected request every explicit generic input counts as evidence. There are no report references to exclude. A complete combined request can exclude its own authenticated native report pairs to avoid circular hashes. Later evidence added to that complete request must be bound by both scientific reports even if a target digest stays the same. Export and validation still require every source row, current evidence, and the primary and independent skeptical assessments. An inspection has no scientific disposition.

For the December M5 canary, first inspect the supplied proposal for original position 740 against the frozen 5,514-row source and all 215,825 occurrences. Verify its literal source ID, the original occurrence coordinates, owner bytes and holds, and retain the hashed result privately. Once it passes, inspect the supplied proposals at positions 740 and 4662 together against the same files and compare the complete first target and payload with the one-case result. When all owner choices are available, compare both selected targets and payloads with the corresponding positions in the complete native inspection, and compare each review's evidence inventory with the final required inputs.
