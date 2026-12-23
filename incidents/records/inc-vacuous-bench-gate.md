---
id: inc-vacuous-bench-gate
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-vacuous-bench-gate

**Detection.** iai-callgrind targets silently ran ZERO benchmarks across the estate: the shared runner was installed unpinned (version mismatch aborts the run) and several benches lacked [[bench]] harness=false, so libtest exited green on 0 tests; the counter gate had been passing without measuring anything

**Derived rule.** A bench is a gate only when a run PRINTS instruction counts. Pin runner and library to the same version, set harness=false on every iai target, and treat 'running 0 tests' as a failure. Prove a new gate can fail (halve the budget) before trusting it.

**Evidence.**
- `~/dev/src/github.com/WyattAu/percentile-kit/benches/percentile_bench.rs`
- `~/dev/src/github.com/WyattAu/ds-kit/crates/ds-mpmc/tests/loom_mpmc.rs`
