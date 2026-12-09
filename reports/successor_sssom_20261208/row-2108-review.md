# Nicotinic acid and tablet product names

Keep the submitted row at position 2108 withheld. The permanent owner `MIM:0001893` and `CHEBI:15940` identify the same neutral acid. The full corrected row still exports Niacor and Niaspan as names of that acid. Both products contain niacin plus inactive ingredients. [Niacor label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=bf287412-160b-403f-8eb4-57f29a475902) · [Niaspan label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ccc64ee7-f581-493b-b8c2-6147a0db197e)

The M1 and M5 replays used the original ChEBI graph and #1729 trial table. Both reproduced the [field-level review input](row-2108-scope.json), SHA-256 `3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030`. The owner's InChI matches the neutral acid. ChEBI gives the conjugate base and the amide separate structures, and includes “niacin” among the related names on both acid and amide. Its entries for the two tablet brands have related-synonym scope and the brand-name type. [ChEBI acid](https://www.ebi.ac.uk/chebi/CHEBI:15940) · [Conjugate base](https://www.ebi.ac.uk/chebi/CHEBI:32544) · [Amide](https://www.ebi.ac.uk/chebi/CHEBI:17154)

| Input to the KG-Microbe single-row test | What the literal-name writer emitted |
|---|---|
| Original held assertion | 23 rows, including nicotinate, Niacor and Niaspan |
| #1729 correction | 22 rows, including both product names. Removing nicotinate resolved the original base-name objection. |
| Historical row narrowed to the exact IUPAC name | Three rows for the acid label, the systematic name and the permanent MIM cross-reference |

These tests used the ordinary KG-Microbe writer with each row supplied individually. None resulted in a typed CAS cross-reference or a source ingredient admission. The narrow trial retains historical source metadata. Fresh generation uses current provenance, and its complete assertion requires its own assessment. [Physical KG-Microbe readback](row-2108-kgm-lexical-transport.json)

The proposed MIM source correction preserves both product spellings and their original provenance. It marks them as rejected labels for exact matching on the neutral-acid owner. The two synonym classifications and the appended curation history are the only changes. Both label XML files were verified at their recorded versions, and the proposed owner was validated with the maintained ingredient schema. Its application belongs in the reviewed source transition. [Proposed change and original label digests](row-2108-owner-correction.json)
