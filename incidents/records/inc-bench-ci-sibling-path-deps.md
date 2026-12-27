---
id: inc-bench-ci-sibling-path-deps
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-bench-ci-sibling-path-deps

**Detection.** a cargo command fails on CI with 'failed to load manifest for workspace member' or 'patch location ... does not contain packages matching', naming a path outside the checkout

**Derived rule.** Any repo with path dependencies or [patch] entries pointing OUTSIDE the repo root (the estate sibling-checkout pattern) needs explicit git clone steps for those siblings in every CI job that runs cargo. Locate the siblings by scanning crate manifests for path dependencies that resolve outside the repo root.

**Evidence.**
- `~/dev/src/github.com/WyattAu/uring-kit/Cargo.toml`
- `~/dev/src/github.com/WyattAu/aperture-vault/crates/probe/Cargo.toml`
- `~/dev/src/github.com/WyattAu/uring-kit/.github/workflows/bench-metrics.yml`
