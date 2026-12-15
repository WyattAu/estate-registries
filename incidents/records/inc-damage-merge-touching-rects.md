---
id: inc-damage-merge-touching-rects
date: 2026-12-14
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-damage-merge-touching-rects

**Detection.** the tick-only damage plan returned Full while the composited render stayed byte-exact

**Derived rule.** Rect merges require actual overlap (clipped area > 0); touching edges are not overlap - tiled layouts cascade otherwise.

**Evidence.**
- `~/dev/src/github.com/WyattAu/fresco/crates/scene-kit/src/damage.rs`
