---
id: inc-gpu-brush-double-premultiply
date: 2026-12-14
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-gpu-brush-double-premultiply

**Detection.** charts_parity sparkline failed mean 13.69 while bar passed 0.31 - only the semi-transparent fill differed

**Derived rule.** Peniko brushes are straight alpha; fresco Solid stores premultiplied - un-premultiply at every brush conversion, and put one semi-transparent fill in every GPU parity corpus (opaque-only corpora mask premul drift).

**Evidence.**
- `~/dev/src/github.com/WyattAu/fresco/crates/paint-gpu-kit/src/lib.rs`
