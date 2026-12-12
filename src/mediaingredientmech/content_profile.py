"""Reader-visible ingredient documentation in the shared record-content order."""

from mediaingredientmech_claw_facets.facets import Facets

from .synonym_policy import is_resolving_synonym

PROFILE = {
    "version": 1,
    "features": [
        {"key": "aliases", "short": "Alias", "label": "Searchable aliases"},
        {"key": "rejected", "short": "Rej", "label": "Rejected labels retained for provenance"},
        {"key": "citations", "short": "Cite", "label": "Mapping references with PMID or DOI"},
    ],
}
FACETS = Facets(PROFILE)


def content_vector(record):
    synonyms = record.get("synonyms") or []
    aliases = any(is_resolving_synonym(item or {}) for item in synonyms)
    rejected = any(item.get("synonym_type") == "REJECTED_LABEL" for item in synonyms)
    vector = ("+" if aliases else "-") + ("+" if rejected else "-")
    mapping = record.get("ontology_mapping")
    if not mapping:
        return vector + "/"
    entries = mapping.get("evidence") or []
    cited = any(row.get("pmid") or row.get("doi") for row in entries)
    return vector + ("+" if cited else "-")
