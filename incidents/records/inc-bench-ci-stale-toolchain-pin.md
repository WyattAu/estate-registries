---
id: inc-bench-ci-stale-toolchain-pin
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-bench-ci-stale-toolchain-pin

**Detection.** a freshly added workflow fails with E0658 let-chain errors in code that builds green on the workstation

**Derived rule.** New GitHub workflows MUST copy action pins from rust-kit.yml (the CI-CORE canon), not from other repos' workflow files: the same action appears with different SHAs across repos, and a stale pin silently downgrades the language version. Verify a new workflow with a workflow_dispatch run before trusting its schedule.

**Evidence.**
- `~/dev/src/github.com/WyattAu/fetch-kit/.github/workflows/bench-metrics.yml`
- `~/dev/src/github.com/WyattAu/engineering-standards/.github/workflows/rust-kit.yml`
