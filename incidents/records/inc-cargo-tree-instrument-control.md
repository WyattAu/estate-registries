---
id: inc-cargo-tree-instrument-control
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-cargo-tree-instrument-control

**Detection.** a batch classification tool marks nearly everything one way (all PHANTOM or all INSTRUMENT-ERR), including entries that cannot be

**Derived rule.** Before trusting a new batch classification instrument, run it against a known-positive control (a package that is certainly in the graph) and a known-negative; never discard stderr for triage tools; per-repo commands must set the working directory (or use --manifest-path). A uniform verdict is a red flag for a broken instrument, not a clean estate.

**Evidence.**
- `~/.local/state/hydrated-personal-site-ledger.md`
