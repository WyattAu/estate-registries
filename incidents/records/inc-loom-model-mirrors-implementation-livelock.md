---
id: inc-loom-model-mirrors-implementation-livelock
date: 2026-12-19
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-loom-model-mirrors-implementation-livelock

**Detection.** single-threaded probe into a cap-1024 ring hung forever while the cap-2 loom model passed exhaustively; the live defect was a full-ring diff check that only holds at cap == 2

**Derived rule.** A loom model mirrors its implementation: exhaustive proof of a mirrored-wrong protocol succeeds. Every boundary claim (full/empty/lap wrap) needs a deterministic single-threaded test at cap >= 4 alongside the model; the cheap probe (single thread, trivially over capacity) would have found in seconds what the exhaustive model structurally could not.

**Evidence.**
- `~/dev/src/github.com/WyattAu/alloc-suite/crates/alloc-mt/src/remote.rs`
- `~/dev/src/github.com/WyattAu/alloc-suite/crates/alloc-mt/tests/remote_boundaries.rs`
