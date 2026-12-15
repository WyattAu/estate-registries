---
id: inc-wasi-temp-dir-panic
date: 2026-12-15
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-wasi-temp-dir-panic

**Detection.** WASI test aborted (exit 134) with a backtrace ending in std::env::temp_dir

**Derived rule.** wasm tests never assume a host temp dir: use a preopened path and pass the matching --dir/TMPDIR to the runtime.

**Evidence.**
- `~/dev/src/github.com/WyattAu/executor-kit/crates/exec-driver/tests/file_engine.rs`
