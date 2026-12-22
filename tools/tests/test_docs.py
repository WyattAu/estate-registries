"""Tests for the documentation mechanism (tools/lint_docs.py,
tools/mk_docs.py) using throwaway doc trees."""

import json
import os
import sys
import tempfile
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

import lint_docs  # noqa: E402
import mk_docs  # noqa: E402

GOOD = """---
doc-format: v1
kind: adr
id: ADR-0001
status: accepted
version: 1
oracle: tools/tests
---

# ADR-0001: example
"""


class Tree:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "adr"))
        os.makedirs(os.path.join(self.root, "ontology"))
        with open(os.path.join(self.root, "ontology", "terms.json"), "w") as fh:
            fh.write('{"data": {"terms": [{"term": "estate.data"}]}}')

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def close(self):
        self.tmp.cleanup()


class DocsMechanismTest(unittest.TestCase):
    def setUp(self):
        self.t = Tree()

    def tearDown(self):
        self.t.close()

    def lint(self, strict=False):
        return lint_docs.lint(self.t.root, ["adr"], strict)

    def test_valid_doc_registers_and_indexes(self):
        self.t.write("adr/0001.md", GOOD)
        errors, warnings = self.lint()
        self.assertEqual((errors, warnings), ([], []))
        agg = mk_docs.build_index(self.t.root, ["adr"])
        self.assertEqual(agg["kind"], "estate.docs.index")
        self.assertEqual([d["id"] for d in agg["data"]["docs"]], ["ADR-0001"])
        self.assertEqual(agg["data"]["docs"][0]["title"], "ADR-0001: example")

    def test_unregistered_warns_and_strict_errors(self):
        self.t.write("adr/plain.md", "# no front matter\n")
        errors, warnings = self.lint()
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        errors, warnings = self.lint(strict=True)
        self.assertEqual(len(errors), 1)
        self.assertEqual(warnings, [])

    # REQ-DOCS-FIELDS
    def test_missing_required_field(self):
        self.t.write("adr/0001.md", GOOD.replace("version: 1\n", ""))
        errors, _ = self.lint()
        self.assertTrue(any("missing version" in e for e in errors))

    def test_kind_prefix_mismatch(self):
        self.t.write("adr/0001.md", GOOD.replace("id: ADR-0001", "id: SPEC-0001"))
        errors, _ = self.lint()
        self.assertTrue(any("does not match kind" in e for e in errors))

    # REQ-DOCS-UNIQUE
    def test_duplicate_id(self):
        self.t.write("adr/0001.md", GOOD)
        self.t.write("adr/0002.md", GOOD)
        errors, _ = self.lint()
        self.assertTrue(any("already used" in e for e in errors))

    # REQ-DOCS-SUPERSEDES
    def test_supersedes_requires_bidirectional_integrity(self):
        old = GOOD.replace("status: accepted", "status: superseded").replace(
            "version: 1", "version: 2")
        new = GOOD.replace("id: ADR-0001", "id: ADR-0002").replace(
            "status: accepted", "status: proposed").replace(
            "version: 1", "version: 1\nsupersedes: [ADR-0001]")
        self.t.write("adr/0001.md", old)
        self.t.write("adr/0002.md", new)
        errors, _ = self.lint()
        self.assertTrue(any("does not name its successor" in e for e in errors))
        self.t.write("adr/0001.md", old.replace("version: 2", "version: 2\nsuperseded-by: ADR-0002"))
        errors, _ = self.lint()
        self.assertEqual(errors, [])

    # REQ-DOCS-CHARS
    def test_em_dash_rejected(self):
        self.t.write("adr/0001.md", GOOD + "\nSome text \u2014 with an em-dash.\n")
        errors, _ = self.lint()
        self.assertTrue(any("em-dash" in e for e in errors))

    # REQ-DOCS-ORACLE
    def test_accepted_normative_needs_oracle_or_exemption(self):
        self.t.write("adr/0001.md", GOOD.replace("oracle: tools/tests\n", ""))
        errors, _ = self.lint()
        self.assertTrue(any("needs oracle" in e for e in errors))
        self.t.write("adr/0001.md", GOOD.replace("oracle: tools/tests\n", "") + "\nNo-oracle: prose policy\n")
        errors, _ = self.lint()
        self.assertEqual(errors, [])

    # REQ-DOCS-RELATES
    def test_relates_to_resolves_docs_and_terms(self):
        self.t.write("adr/0001.md", GOOD.replace("version: 1", "version: 1\nrelates-to: [estate.data]"))
        errors, _ = self.lint()
        self.assertEqual(errors, [])
        self.t.write("adr/0001.md", GOOD.replace("version: 1", "version: 1\nrelates-to: [NOPE-1]"))
        errors, _ = self.lint()
        self.assertTrue(any("neither a doc id nor an ontology term" in e for e in errors))

    def test_index_is_deterministic_and_sorted(self):
        self.t.write("adr/0002.md", GOOD.replace("ADR-0001", "ADR-0002"))
        self.t.write("adr/0001.md", GOOD)
        a = mk_docs.build_index(self.t.root, ["adr"])
        b = mk_docs.build_index(self.t.root, ["adr"])
        a["updated_at"] = b["updated_at"] = "fixed"
        self.assertEqual(a, b)
        self.assertEqual([d["id"] for d in a["data"]["docs"]], ["ADR-0001", "ADR-0002"])


class CommittedIndexTest(unittest.TestCase):
    """Golden: the committed docs/index.json equals a fresh build (data
    only; updated_at is the one nondeterministic field)."""

    # REQ-DOCS-INDEX
    def test_committed_index_matches_regeneration(self):
        repo = os.path.dirname(TOOLS)
        with open(os.path.join(repo, "docs", "index.json")) as fh:
            committed = json.load(fh)
        fresh = mk_docs.build_index(repo, ["adr", "docs", "policy"])
        self.assertEqual(committed["kind"], fresh["kind"])
        self.assertEqual(committed["data"], fresh["data"])


if __name__ == "__main__":
    unittest.main()
