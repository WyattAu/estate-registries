---
id: inc-token-layout-mismatch
date: 2026-12-13
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-token-layout-mismatch

**Detection.** vane's engine contract audit: method sets matched (plus watch/unwatch) but the packed field widths and op discriminants did not

**Derived rule.** A shared contract means shared encodings: diff field widths and vocabularies before assuming trait parity, and route completions by registration membership, never by op discriminant.

**Evidence.**
- `~/dev/src/github.com/WyattAu/vane/crates/vane-kernel/src/token.rs`
- `~/dev/src/github.com/WyattAu/uring-kit/src/token.rs`
