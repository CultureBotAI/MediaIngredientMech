"""Synthetic raw-parser and strict label-policy regression tests for #1431, 2026-11-29."""

import importlib.util
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/adhoc/validate_raw_ontology_labels.py"
spec = importlib.util.spec_from_file_location("raw_labels", SCRIPT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class RawLabelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def term(self):
        return {
            "labels": ["sodium(1+)"],
            "synonyms": {"hasExactSynonym": ["Na+"], "hasRelatedSynonym": ["sodium"]},
            "deprecated_values": [],
            "sources": [],
        }

    def test_charge_punctuation_and_case_are_preserved(self):
        term = self.term()
        self.assertEqual(audit.classify("sodium(1+)", term)[0], "CANONICAL")
        self.assertEqual(audit.classify("sodium(1-)", term)[0], "LABEL_MISMATCH")
        self.assertEqual(audit.classify("Na+", term)[0], "EXACT_SYNONYM")
        self.assertEqual(audit.classify("Na-", term)[0], "LABEL_MISMATCH")
        self.assertEqual(audit.classify("NA+", term)[0], "LABEL_MISMATCH")

    def test_nonexact_and_missing_do_not_pass(self):
        self.assertEqual(audit.classify("sodium", self.term())[0], "NONEXACT_SYNONYM_ONLY")
        self.assertEqual(audit.classify("x", None)[0], "ABSENT_FROM_SELECTED_RAW_SNAPSHOT")
        self.assertEqual(audit.classify("", self.term())[0], "EMPTY_LABEL")

    def test_obsolete_unknown_and_multilabel_do_not_pass(self):
        term = self.term()
        term["deprecated_values"] = ["true"]
        self.assertEqual(audit.classify("Na+", term)[0], "OBSOLETE")
        term["deprecated_values"] = ["unknown"]
        self.assertEqual(audit.classify("Na+", term)[0], "UNKNOWN_DEPRECATION")
        term["deprecated_values"] = []
        term["labels"].append("other")
        self.assertEqual(audit.classify("Na+", term)[0], "AMBIGUOUS_CANONICAL_LABEL")

    def test_sqlite_keeps_synonym_scope_and_input_bytes(self):
        path = self.root / "test.db"
        with sqlite3.connect(path) as db:
            db.execute(
                "CREATE TABLE statements(subject TEXT,predicate TEXT,object TEXT,value TEXT)"
            )
            db.executemany(
                "INSERT INTO statements VALUES(?,?,?,?)",
                [
                    ("TEST:1", "rdfs:label", None, "sodium(1+)"),
                    ("TEST:1", "oio:hasExactSynonym", None, "Na+"),
                    ("TEST:1", "oio:hasRelatedSynonym", None, "sodium"),
                    ("TEST:2", "rdfs:label", None, "other"),
                ],
            )
        before = audit.digest(path)
        terms = {}
        audit.load_sqlite(path, {"TEST:1", "TEST:3"}, terms)
        self.assertEqual(audit.digest(path), before)
        self.assertNotIn("TEST:2", terms)
        self.assertNotIn("TEST:3", terms)
        self.assertEqual(audit.classify("Na+", terms["TEST:1"])[0], "EXACT_SYNONYM")
        self.assertEqual(audit.classify("sodium", terms["TEST:1"])[0], "NONEXACT_SYNONYM_ONLY")

    def test_obographs_versions_and_obsolete(self):
        path = self.root / "test.json"
        path.write_text(
            json.dumps(
                {
                    "graphs": [
                        {
                            "id": "test",
                            "meta": {"version": "v1"},
                            "nodes": [
                                {
                                    "id": "http://purl.obolibrary.org/obo/TEST_1",
                                    "lbl": "x",
                                    "meta": {
                                        "deprecated": True,
                                        "synonyms": [{"pred": "hasExactSynonym", "val": "y"}],
                                    },
                                },
                            ],
                        }
                    ]
                }
            )
        )
        terms = {}
        meta = audit.load_obographs(path, {"TEST:1"}, terms)
        self.assertEqual(meta["nodes_scanned"], 1)
        self.assertEqual(meta["versions"][0]["meta"]["version"], "v1")
        self.assertEqual(audit.classify("y", terms["TEST:1"])[0], "OBSOLETE")

    def test_rdfxml_internal_entities_and_imports_remain_local(self):
        path = self.root / "test.owl"
        path.write_text("""<?xml version="1.0"?>
<!DOCTYPE rdf:RDF [<!ENTITY obo "http://purl.obolibrary.org/obo/">]>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#" xmlns:owl="http://www.w3.org/2002/07/owl#" xmlns:oio="http://www.geneontology.org/formats/oboInOwl#">
<owl:Ontology rdf:about="urn:test"><owl:versionInfo>v1</owl:versionInfo><owl:imports rdf:resource="https://invalid.example/no-network.owl"/></owl:Ontology>
<owl:Class rdf:about="&obo;TEST_1"><rdfs:label>sodium(1+)</rdfs:label><oio:hasExactSynonym>Na+</oio:hasExactSynonym><oio:hasBroadSynonym>metal</oio:hasBroadSynonym></owl:Class>
</rdf:RDF>""")
        terms = {}
        meta = audit.load_rdfxml(path, {"TEST:1"}, terms)
        self.assertEqual(meta["imports"], ["https://invalid.example/no-network.owl"])
        self.assertEqual(audit.classify("Na+", terms["TEST:1"])[0], "EXACT_SYNONYM")
        self.assertEqual(audit.classify("metal", terms["TEST:1"])[0], "NONEXACT_SYNONYM_ONLY")


class ReviewFixTests(unittest.TestCase):
    def test_missing_and_transitive_imports_refuse(self):
        files = [{"path": "/local/root.owl", "imports": ["https://example.org/a.owl"]}]
        with self.assertRaisesRegex(ValueError, "Unresolved"):
            audit.verify_import_closure(files)
        files.append({"path": "/local/a.owl", "imports": ["https://example.org/b.owl"]})
        with self.assertRaisesRegex(ValueError, "Unresolved"):
            audit.verify_import_closure(files)
        files.append({"path": "/local/b.owl", "imports": []})
        proof = audit.verify_import_closure(files)
        self.assertTrue(proof["complete"])
        self.assertEqual(proof["files"], ["a.owl", "b.owl", "root.owl"])

    def test_ambiguous_import_basename_refuses(self):
        files = [
            {
                "path": "/local/root.owl",
                "imports": ["https://a.example/x.owl", "https://b.example/x.owl"],
            },
            {"path": "/local/x.owl", "imports": []},
        ]
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            audit.verify_import_closure(files)

    def test_only_expected_linkml_synonym_mismatch_is_allowed(self):
        term = {"labels": ["sodium(1+)"]}
        expected = {
            "message": "Label mismatch for TEST:1",
            "meaning": "TEST:1",
            "expected_label": "Na+",
            "actual_label": "sodium(1+)",
            "severity": "ERROR",
        }
        self.assertTrue(audit.linkml_consistent("EXACT_SYNONYM", "Na+", "TEST:1", term, [expected]))
        self.assertFalse(audit.linkml_consistent("CANONICAL", "Na+", "TEST:1", term, [expected]))
        wrong = {**expected, "message": "Could not retrieve label for TEST:1", "actual_label": None}
        self.assertFalse(audit.linkml_consistent("EXACT_SYNONYM", "Na+", "TEST:1", term, [wrong]))
        self.assertFalse(
            audit.linkml_consistent("CANONICAL", "sodium(1+)", "TEST:1", term, [wrong])
        )


if __name__ == "__main__":
    unittest.main()
