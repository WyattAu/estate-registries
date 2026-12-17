---
id: inc-rustfmt-edition-mismatch
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-rustfmt-edition-mismatch

**Detection.** rustfmt --edition 2021 run on an edition-2024 crate rewrote let-chains (if let ... && ...) into syntax the compiler then rejected: 'let chains are only allowed in Rust 2024 or later'

**Derived rule.** Format through the toolchain that knows the crate's edition: cargo fmt (workspace or -p scope). Never pass a hand-written --edition to rustfmt on a crate whose Cargo.toml declares another edition, and when a green file stops parsing right after formatting, suspect the formatter before the code.

**Evidence.**
- `~/dev/src/github.com/WyattAu/ferro/crates/server/src/profiler.rs`
- `~/dev/src/github.com/WyattAu/ferro/Cargo.toml`
