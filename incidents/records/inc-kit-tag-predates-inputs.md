---
id: inc-kit-tag-predates-inputs
date: 2026-12-17
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-kit-tag-predates-inputs

**Detection.** callers passed extra-apt/bench-ingest/wasm-targets to rust-kit.yml@kit-v1 while the kit-v1 tag predated those inputs; reusable workflows reject unknown inputs, so every such caller fails at parse time even though each input was merged to main

**Derived rule.** A kit input is released only when the tag carries it: moving kit-v<major> is a deliberate release step with a CHANGELOG entry (ADR-0031), never implicit. After adding an input, verify git show kit-v1:.github/workflows/rust-kit.yml contains it before wiring callers, or pin callers to the exact SHA.

**Evidence.**
- `~/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0031-kit-release-cadence.md`
- `~/dev/src/github.com/WyattAu/engineering-standards/.github/workflows/rust-kit.yml`
