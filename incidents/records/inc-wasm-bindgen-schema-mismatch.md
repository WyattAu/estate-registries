---
id: inc-wasm-bindgen-schema-mismatch
date: 2026-12-15
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-wasm-bindgen-schema-mismatch

**Detection.** wasm-bindgen-test-runner: 'rust Wasm file schema version 0.2.130 / this binary schema version 0.2.129'

**Derived rule.** Pin wasm-bindgen-test to the wasm-bindgen version of the installed CLI (they must match exactly) and re-check when the CLI changes.

**Evidence.**
- `~/dev/src/github.com/WyattAu/executor-kit/crates/exec-core/Cargo.toml`
