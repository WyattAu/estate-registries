---
id: inc-semver-baseline-ecosystem-rot
date: 2026-12-15
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-semver-baseline-ecosystem-rot

**Detection.** semver job fails building rustdoc for a PUBLISHED baseline crate with errors about methods that changed in a dependency after the tag, while the current tree is green

**Derived rule.** A semver baseline must build against the dependency set of its own lock; when the ecosystem moves, lock the baseline build or advance the baseline deliberately - never chase it by moving a released tag.

**Evidence.**
- `~/dev/src/github.com/WyattAu/executor-kit/Cargo.toml`
- `~/dev/src/github.com/WyattAu/engine-core/src/engine.rs`
