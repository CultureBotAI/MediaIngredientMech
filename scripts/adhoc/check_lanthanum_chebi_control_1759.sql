-- Purpose: verify the retained ChEBI query fields and bounded negative search.
-- Input: M5 chebi.db; output: selected control and any CAS/InChIKey matches.
-- MIM issue 1759; 2026-12-09. Read-only source check.
SELECT subject, predicate, value FROM statements
WHERE subject = 'CHEBI:26710' AND predicate = 'rdfs:label';
SELECT subject, predicate, value FROM statements
WHERE instr(value, '10277-43-7') > 0
   OR instr(value, 'GJKFIJKSBFYMQK-UHFFFAOYSA-N') > 0;
