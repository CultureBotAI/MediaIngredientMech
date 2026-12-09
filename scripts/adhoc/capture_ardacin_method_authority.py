"""Capture the mapping-method authority for the Ardacin review finding, 2026-12-09.

Inputs: exact public SEMAPV and SSSOM source revisions. Outputs: original files
in durable private staging, a small authority projection and ingestion metadata.
No messages, identifiers of people, mapping changes or release writes.
"""

from __future__ import annotations

import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from scripts.adhoc.inspect_ardacin_registry_skeptic import OUT, ROOT, require, sha, write

VOCAB_REV = "0db5676d4ce4854543281a6c983a55fd9a6ef521"
SSSOM_REV = "0d7a1472c87f45dea4df76e0e7d22cc63bdc59db"


def main():
    stage = ROOT / ".temp/ardacin-method-authority"
    stage.mkdir(parents=True, exist_ok=True)
    originals = []

    def fetch(repo, revision, path, local):
        url = f"https://raw.githubusercontent.com/{repo}/{revision}/{path}"
        with urllib.request.urlopen(url, timeout=45) as response:
            require(response.status == 200, "Authority request failed")
            raw = response.read()
        require(len(raw) > 100, "Empty authority")
        target = stage / local
        with target.open("xb") as stream:
            stream.write(raw)
        require(target.read_bytes() == raw, "Original not persisted")
        originals.append({"repository": repo, "revision": revision, "path": path, "source_url": url,
                          "sha256": sha(raw), "local_original": str(target), "bytes": len(raw)})
        return raw

    owl = fetch("mapping-commons/semantic-mapping-vocabulary", VOCAB_REV, "semapv.owl", "semapv.owl")
    tree = ET.fromstring(owl)
    ns = {"owl": "http://www.w3.org/2002/07/owl#", "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#"}
    wanted = {"ManualMappingCuration", "MappingReview", "AgentBasedMatching"}
    terms = {}
    for node in tree.findall("owl:Class", ns):
        iri = node.get(f"{{{ns['rdf']}}}about", "")
        name = iri.rsplit("/", 1)[-1]
        if name in wanted:
            terms[name] = {"iri": iri, "annotations": [{"property": child.tag, "text": child.text.strip()}
                           for child in node if child.text and child.text.strip()]}
    require(set(terms) == wanted, "Requested original vocabulary terms absent")
    manual = " ".join(a["text"] for a in terms["ManualMappingCuration"]["annotations"])
    require("performed by a human agent" in manual, "Manual term definition differs")
    review = " ".join(a["text"] for a in terms["MappingReview"]["annotations"])
    require('otherwise determined' in review, "Review term definition differs")
    # Verify the persisted first authority before acquiring its corroborating guidance.
    require(sha((stage / "semapv.owl").read_bytes()) == sha(owl), "First authority canary failed")
    guidance = fetch("mapping-commons/sssom", SSSOM_REV, "src/docs/mapping-justifications.md", "mapping-justifications.md")
    require(b"Review as an independent justification" in guidance, "Guidance does not permit independent review")
    require(b"usually human" in guidance and b"alternative mappings" in guidance, "Guidance scope differs")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    write(ROOT / OUT / "method-authority.json", {
        "accessed_at": now, "originals": originals, "semapv_terms": terms,
        "sssom_guidance": {"manual_section": "Broader narrative wording permits a usually-human expert agent; this conflicts with the vocabulary's specific human-performed definition.",
                           "mapping_review_section": "A specified existing mapping can be independently evaluated without searching alternatives; review may be the independent justification."},
        "judgment": "The ManualMappingCuration field is not warranted for this newly agent-authored candidate. MappingReview is a valid independent justification for assessing the already-specified pair, provided the new complete row is independently reviewed.",
        "shared_catalog": "Exact artifact identifier absent in list; get did not retrieve content. No shared-publication success claimed.",
        "scope": "Method provenance only; chemical identity evidence is unaffected."})
    write(stage / "semapv-provenance.json", {
        "provider": "Mapping Commons", "dataset": "Semantic Mapping Vocabulary", "dataset_version": VOCAB_REV,
        "retrieved_at": now, "source_modified_at": None,
        "request": {"method": "GET", "parameters": {"version": VOCAB_REV, "format": "RDF/XML"},
                    "body_sha256": None, "summary": "Exact SEMAPV release source for mapping-method definitions"}})
    print("Persisted and parsed both original authorities; projection SHA256 " + sha((ROOT / OUT / "method-authority.json").read_bytes()))


if __name__ == "__main__":
    main()
