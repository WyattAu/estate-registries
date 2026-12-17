---
id: inc-bare-cargo-fmt-workspace-sweep
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-bare-cargo-fmt-workspace-sweep

**Detection.** bare cargo fmt inside a large workspace reformatted 637 files (70k deleted lines) spanning unrelated and vendored crates; the intended 3-file change was buried and a concurrent session's commit landed on top of the tangle

**Derived rule.** Scope formatting: cargo fmt -p <package> or rustfmt on the exact file. Inspect git status --short after any formatter run before staging, and never git add -A a formatted tree. Recovery: stash, checkout only the intended paths, drop the rest.

**Evidence.**
- `~/dev/src/github.com/WyattAu/ferro/crates/server/src/profiler.rs`
