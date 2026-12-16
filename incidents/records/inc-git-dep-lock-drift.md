---
id: inc-git-dep-lock-drift
date: 2026-12-16
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-git-dep-lock-drift

**Detection.** a git-dependency consumer fails compiling the DEPENDENCY's own crates (not the consumer's code), cargo tree shows two majors of one crate family, and the dependency repo's CI is green

**Derived rule.** When consuming a repo as a git dependency, resolve shared transitive deps to the versions in that repo's Cargo.lock (here: rmcp-macros 3.10.0, a coherent aws SDK family); an MSRV-aware resolver can split one family across incompatible majors - declare rust-version equal to the CI toolchain instead of trusting an old MSRV.

**Evidence.**
- `~/dev/src/forgejo.wyattau.com/homebite/homebite_mono/Cargo.lock`
