"""Tests for the estate-wide layer gate (tools/check_tiers.py):
direction findings gate, coverage debt stays advisory (ADR-0058)."""

import os
import sys
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

import check_tiers  # noqa: E402

TIERS = {
    "leaf-a": "L0",
    "leaf-b": "L0",
    "substrate-a": "L1",
    "domain-a": "L2",
    "top-a": "L3",
}


def rec(kind="crate", layer=None, deps=None, crates=None):
    rec = {"kind": kind, "ci": True, "estate_deps": deps or []}
    if layer:
        rec["layer"] = layer
    if crates is not None:
        rec["crates"] = crates
    return rec


class DirectionTest(unittest.TestCase):
    def test_downward_and_same_layer_edges_pass(self):
        graph = {
            "leaf-repo": rec(layer="L0", crates=["leaf-a"]),
            "sub-repo": rec(layer="L1", deps=["leaf-a"], crates=["substrate-a"]),
            "top-repo": rec(layer="L3", deps=["substrate-a", "leaf-a"],
                            crates=["top-a"]),
        }
        fails, advis = check_tiers.evaluate(graph, TIERS)
        self.assertEqual(fails, [])
        self.assertEqual(advis, [])

    def test_upward_edge_fails(self):
        graph = {
            "leaf-repo": rec(layer="L0", deps=["domain-a"], crates=["leaf-a"]),
            "domain-repo": rec(layer="L2", crates=["domain-a"]),
        }
        fails, _ = check_tiers.evaluate(graph, TIERS)
        self.assertEqual(len(fails), 1)
        self.assertIn("layer-direction: leaf-repo (L0) depends on domain-repo (L2)",
                      fails[0])

    def test_l1_to_l2_is_the_canonical_violation(self):
        # docs/layers.md rule 1 ceiling: L1 depending on L2 (ADR-0027
        # amendment's obs-sample case).
        graph = {
            "sub-repo": rec(layer="L1", deps=["domain-a"], crates=["substrate-a"]),
            "domain-repo": rec(layer="L2", crates=["domain-a"]),
        }
        fails, _ = check_tiers.evaluate(graph, TIERS)
        self.assertEqual(len(fails), 1)

    def test_unlayered_dep_is_advisory_not_gate(self):
        graph = {
            "leaf-repo": rec(layer="L0", deps=["mystery"], crates=["leaf-a"]),
        }
        fails, advis = check_tiers.evaluate(graph, TIERS)
        self.assertEqual(fails, [])
        self.assertEqual(len(advis), 1)
        self.assertIn("edge-unresolved: leaf-repo -> mystery", advis[0])

    def test_untiered_crate_repo_is_advisory_not_gate(self):
        graph = {
            "scratch": rec(layer=None, crates=["scratch-crate"]),
            "leaf-repo": rec(layer="L0", crates=["leaf-a"]),
        }
        fails, advis = check_tiers.evaluate(graph, TIERS)
        self.assertEqual(fails, [])
        self.assertEqual(len(advis), 1)
        self.assertIn("tier-coverage: scratch", advis[0])

    def test_non_crate_repos_are_ignored(self):
        graph = {
            "docs-repo": rec(kind="docs"),
            "leaf-repo": rec(layer="L0", crates=["leaf-a"]),
        }
        fails, advis = check_tiers.evaluate(graph, TIERS)
        self.assertEqual((fails, advis), ([], []))

    def test_duplicate_package_name_is_deterministic_first_sorted_wins(self):
        # crates.io names are globally unique; a duplicate across repos is
        # a registry defect surfaced by the audit. The map stays
        # deterministic regardless: first sorted repo claims the name.
        graph = {
            "a-repo": rec(layer="L0", crates=["leaf-a"]),
            "z-repo": rec(layer="L2", crates=["leaf-a"]),
            "sub-repo": rec(layer="L1", deps=["leaf-a"], crates=["substrate-a"]),
        }
        fails, _ = check_tiers.evaluate(graph, TIERS)
        self.assertEqual(fails, [])  # leaf-a owned by a-repo (L0), edge legal


if __name__ == "__main__":
    unittest.main()
