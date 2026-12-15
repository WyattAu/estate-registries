---
id: inc-writeall-double-submit
date: 2026-12-12
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-writeall-double-submit

**Detection.** TLS echo over io_uring failed with 'cannot decrypt peer's message'; CQE tracing showed two completions for one token

**Derived rule.** A submitted SQE has exactly one owner: guard resubmission with an explicit in-flight flag and take each completion exactly once (never call take_result twice in one pass).

**Evidence.**
- `~/dev/src/github.com/WyattAu/executor-kit/crates/exec-driver/src/native.rs`
