"""Tests for the meta-graph manifest discovery (tools/mk_graph.py):
workspace members (crates/<name>, globs, exclude) and dependency
harvesting across member manifests (ADR-0060)."""

import os
import sys
import tempfile
import unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)

import mk_graph  # noqa: E402


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


class WorkspaceDiscoveryTest(unittest.TestCase):
    def test_crates_glob_members_are_discovered(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "Cargo.toml"),
                  '[workspace]\nmembers = ["crates/*"]\n')
            write(os.path.join(d, "crates", "alpha", "Cargo.toml"),
                  '[package]\nname = "alpha-kit"\nversion = "0.1.0"\n')
            write(os.path.join(d, "crates", "beta", "Cargo.toml"),
                  '[package]\nname = "beta-kit"\nversion = "0.1.0"\n')
            self.assertEqual(mk_graph.package_names(d),
                             ["alpha-kit", "beta-kit"])

    def test_explicit_members_and_exclude(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "Cargo.toml"),
                  '[workspace]\nmembers = ["crates/a", "crates/b"]\n'
                  'exclude = ["crates/b"]\n')
            write(os.path.join(d, "crates", "a", "Cargo.toml"),
                  '[package]\nname = "a-kit"\nversion = "0.1.0"\n')
            write(os.path.join(d, "crates", "b", "Cargo.toml"),
                  '[package]\nname = "b-kit"\nversion = "0.1.0"\n')
            self.assertEqual(mk_graph.package_names(d), ["a-kit"])

    def test_auxiliary_member_dirs_are_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "Cargo.toml"),
                  '[workspace]\nmembers = ["crates/*", "xtask"]\n')
            write(os.path.join(d, "crates", "a", "Cargo.toml"),
                  '[package]\nname = "a-kit"\nversion = "0.1.0"\n')
            write(os.path.join(d, "xtask", "Cargo.toml"),
                  '[package]\nname = "xtask"\nversion = "0.1.0"\n')
            self.assertEqual(mk_graph.package_names(d), ["a-kit"])

    def test_nested_path_crate_outside_workspace_members_is_discovered(self):
        # A single-package repo with a proc-macro companion referenced
        # by path under crates/<name> (no [workspace] section).
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "Cargo.toml"),
                  '[package]\nname = "error-classify"\nversion = "0.1.0"\n')
            write(os.path.join(d, "crates", "error-classify-derive", "Cargo.toml"),
                  '[package]\nname = "error-classify-derive"\nversion = "0.1.0"\n')
            self.assertEqual(mk_graph.package_names(d),
                             ["error-classify", "error-classify-derive"])

    def test_member_dependencies_are_harvested(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "Cargo.toml"),
                  '[workspace]\nmembers = ["crates/*"]\n')
            write(os.path.join(d, "crates", "app", "Cargo.toml"),
                  '[package]\nname = "app-kit"\nversion = "0.1.0"\n\n'
                  '[dependencies]\nleaf-a = "1"\n\n'
                  '[dev-dependencies]\ndev-only = "1"\n\n'
                  '[target.\'cfg(unix)\'.dependencies]\nplatform-b = "1"\n')
            deps = mk_graph.cargo_estate_deps(
                d, {"leaf-a", "platform-b", "dev-only", "unrelated"})
            self.assertEqual(deps, ["leaf-a", "platform-b"])

    def test_workspace_dependencies_used_by_member_are_harvested(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "Cargo.toml"),
                  '[workspace]\nmembers = ["crates/*"]\n\n'
                  '[workspace.dependencies]\nleaf-a = "1"\n')
            write(os.path.join(d, "crates", "app", "Cargo.toml"),
                  '[package]\nname = "app-kit"\nversion = "0.1.0"\n\n'
                  '[dependencies]\nleaf-a.workspace = true\n')
            deps = mk_graph.cargo_estate_deps(d, {"leaf-a"})
            self.assertEqual(deps, ["leaf-a"])

    def test_workspace_dependency_used_only_by_dev_deps_is_exempt(self):
        # The known ADR-0058 false-positive class: a workspace.dependencies
        # entry that only a member's [dev-dependencies] references is not
        # a runtime edge (docs/layers.md rule 3).
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "Cargo.toml"),
                  '[workspace]\nmembers = ["crates/*"]\n\n'
                  '[workspace.dependencies]\ndomain-a = "1"\n')
            write(os.path.join(d, "crates", "leaf", "Cargo.toml"),
                  '[package]\nname = "leaf-a"\nversion = "0.1.0"\n\n'
                  '[dev-dependencies]\ndomain-a.workspace = true\n')
            deps = mk_graph.cargo_estate_deps(d, {"domain-a"})
            self.assertEqual(deps, [])

    def test_unused_workspace_dependency_is_not_an_edge(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "Cargo.toml"),
                  '[workspace]\nmembers = ["crates/*"]\n\n'
                  '[workspace.dependencies]\nleaf-a = "1"\n')
            write(os.path.join(d, "crates", "app", "Cargo.toml"),
                  '[package]\nname = "app-kit"\nversion = "0.1.0"\n')
            deps = mk_graph.cargo_estate_deps(d, {"leaf-a"})
            self.assertEqual(deps, [])


if __name__ == "__main__":
    unittest.main()
