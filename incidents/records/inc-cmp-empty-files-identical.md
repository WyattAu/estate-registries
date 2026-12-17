---
id: inc-cmp-empty-files-identical
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-cmp-empty-files-identical

**Detection.** cmp a b && echo BYTE-IDENTICAL succeeded on two EMPTY files: both rustc invocations had failed and written nothing, so the byte-identity proof compared emptiness

**Derived rule.** Assert both artifacts are non-empty ([ -s a ] && [ -s b ]) before cmp. A comparator over zero bytes is the empty-evidence failure mode: the tool is right, the evidence is absent.

**Evidence.**
- `~/dev/src/github.com/WyattAu/sat-kit/tests/drat_perf.rs`
