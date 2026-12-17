---
id: inc-uring-kit-engine-core-drift
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-uring-kit-engine-core-drift

**Detection.** building any consumer against fresh registry resolution fails in uring-kit with E0046 (missing udp trait items); the same repo builds green in its own CI with its lock

**Derived rule.** A committed lock plus a path patch hides registry drift: test one fresh resolution (no lock) before releasing a dependency-chain crate, and treat required trait methods as breaking for every downstream implementor.

**Evidence.**
- `~/dev/src/github.com/WyattAu/uring-kit/Cargo.toml`
- `~/dev/src/github.com/WyattAu/engine-core/src/engine.rs`
