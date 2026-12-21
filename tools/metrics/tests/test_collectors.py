"""Fixture tests for the estate metrics collectors and renderer.

Each collector is tested as a pure function: recorded upstream response
in, exact envelope out, with an injected clock. No network, no gh, no
cargo audit.
"""

from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import collect_cargo  # noqa: E402
import collect_ci  # noqa: E402
import collect_security  # noqa: E402
import estate_metrics as em  # noqa: E402
import gen_readme  # noqa: E402

FIX = Path(__file__).parent / "fixtures"
NOW = "2026-12-21T12:00:00Z"


def load(name: str):
    with open(FIX / name) as fh:
        return json.load(fh)


class CargoCollectorTest(unittest.TestCase):
    def test_envelope_is_exact(self) -> None:
        env = collect_cargo.collect(str(FIX / "repo"), load("crates_io.json"), NOW)
        self.assertEqual(
            env,
            {
                "fmt": "estate.data",
                "ver": 1,
                "kind": "estate.metrics.cargo",
                "updated_at": NOW,
                "data": {
                    "status": "ok",
                    "crate": "fixture-crate",
                    "version_local": "0.2.0",
                    "workspace_crates": 1,
                    "source": "https://crates.io/crates/fixture-crate",
                    "version_published": "0.3.1",
                    "downloads": 1234,
                    "downloads_recent": 56,
                },
            },
        )

    def test_upstream_failure_is_loud_not_zero(self) -> None:
        with mock.patch.object(collect_cargo, "fetch_crates", side_effect=OSError("boom")):
            env = collect_cargo.collect(str(FIX / "repo"), None, NOW)
        self.assertEqual(env["data"]["status"], "error")
        self.assertIn("boom", env["data"]["error"])
        self.assertNotIn("downloads", env["data"])

    def test_workspace_root_falls_back_to_dir_name(self) -> None:
        env = collect_cargo.collect(str(FIX / "repo_ws"), load("crates_io.json"), NOW)
        self.assertEqual(env["data"]["crate"], "repo_ws")
        self.assertEqual(env["data"]["version_local"], "0.2.0")
        self.assertEqual(env["data"]["status"], "ok")


class CiCollectorTest(unittest.TestCase):
    def test_window_and_pass_rate(self) -> None:
        env = collect_ci.collect("WyattAu/fixture", load("gh_runs.json"), 30, NOW)
        data = env["data"]
        # in_progress excluded, the 2026-10-01 run is outside the window
        self.assertEqual(data["runs_completed"], 4)
        self.assertEqual(data["runs_success"], 3)
        self.assertEqual(data["pass_rate"], 0.75)
        self.assertEqual(data["last_failure"]["workflow"], "ci.yml")
        self.assertEqual(data["last_failure"]["at"], "2026-12-15T09:30:00Z")

    def test_no_runs(self) -> None:
        env = collect_ci.collect("WyattAu/fixture", [], 30, NOW)
        self.assertIsNone(env["data"]["pass_rate"])
        self.assertIsNone(env["data"]["last_failure"])


class SecurityCollectorTest(unittest.TestCase):
    def test_advisory_captured(self) -> None:
        env = collect_security.collect("repo", load("audit.json"), NOW)
        self.assertEqual(env["data"]["advisories_open"], 1)
        self.assertEqual(env["data"]["advisories"][0]["id"], "RUSTSEC-2026-0001")

    def test_clean(self) -> None:
        env = collect_security.collect("repo", load("audit_clean.json"), NOW)
        self.assertEqual(env["data"]["advisories_open"], 0)


class MetricRecordTest(unittest.TestCase):
    def test_rejects_bad_label(self) -> None:
        with self.assertRaises(ValueError):
            em.metric("x", 1, "count", "guessed", "src")

    def test_rejects_missing_source(self) -> None:
        with self.assertRaises(ValueError):
            em.metric("x", 1, "count", "measured", "")


def snapshot(with_advisory: bool = False) -> dict:
    sec = collect_security.collect("repo", load("audit.json" if with_advisory else "audit_clean.json"), NOW)
    rows = [
        em.metric("cargo.version.published", "0.3.1", "text", "measured", "https://crates.io/crates/fetch-kit"),
        em.metric("ci.pass_rate.30d", 0.75, "ratio", "measured", "https://github.com/WyattAu/fetch-kit/actions"),
    ]
    if with_advisory:
        rows.append(em.metric("security.advisories.open", 1, "count", "measured", "cargo audit"))
    return {
        "fmt": "estate.data",
        "ver": 1,
        "kind": "estate.metrics.snapshot",
        "updated_at": NOW,
        "data": {
            "repo": "fetch-kit",
            "repo_slug": "WyattAu/fetch-kit",
            "commit": "abc1234",
            "collected_at": NOW,
            "families": {"security": sec},
            "metrics": rows,
        },
    }


class RendererTest(unittest.TestCase):
    def test_block_renders_table_and_markers(self) -> None:
        block = gen_readme.render_block(snapshot(), None, False)
        text = "\n".join(block)
        self.assertTrue(text.startswith(gen_readme.BEGIN))
        self.assertTrue(block[-1] == gen_readme.END)
        self.assertIn("| ci.pass_rate.30d | 75.0 % | measured |", text)
        self.assertIn("as of 2026-12-21", text)

    def test_advisory_ids_hidden_by_default_shown_when_private(self) -> None:
        snap = snapshot(with_advisory=True)
        public = "\n".join(gen_readme.render_block(snap, None, False))
        self.assertIn("1 open (details after fix)", public)
        self.assertNotIn("RUSTSEC-2026-0001", public)
        private = "\n".join(gen_readme.render_block(snap, None, True))
        self.assertIn("RUSTSEC-2026-0001", private)

    def test_splice_is_idempotent_and_replaces(self) -> None:
        base = "# fetch-kit\n\nIntro.\n\n## Usage\n\ntext\n"
        once = gen_readme.splice(base, gen_readme.render_block(snapshot(), None, False))
        twice = gen_readme.splice(once, gen_readme.render_block(snapshot(), None, False))
        self.assertEqual(once, twice)
        self.assertLess(once.index(gen_readme.BEGIN), once.index("## Usage"))

    def test_check_mode_semantics(self) -> None:
        base = "# x\n"
        rendered = gen_readme.splice(base, gen_readme.render_block(snapshot(), None, False))
        self.assertNotEqual(base, rendered)  # --check would fail here
        self.assertEqual(rendered, gen_readme.splice(rendered, gen_readme.render_block(snapshot(), None, False)))

    def test_no_em_dash_in_rendered_block(self) -> None:
        text = "\n".join(gen_readme.render_block(snapshot(with_advisory=True), "https://example.org", False))
        self.assertNotIn("\u2014", text)


class DeterminismTest(unittest.TestCase):
    def test_dumps_is_stable(self) -> None:
        env = collect_security.collect("repo", load("audit.json"), NOW)
        self.assertEqual(em.dumps(env), em.dumps(json.loads(em.dumps(env))))


if __name__ == "__main__":
    unittest.main()
