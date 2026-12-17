---
id: inc-background-lane-death-undetected
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-background-lane-death-undetected

**Detection.** subagent lanes died silently (provider rate limit, server restarts) while the orchestrator kept waiting; only a stalled repo mtime and absent processes revealed it, with half-edited dirty trees left behind

**Derived rule.** Track background work by artifacts, not by having launched it: a lane is alive only while its repo mtime advances or its process exists. After restart or rate-limit events, reconcile every in-flight lane's tree (git status) before relaunching, and never write in a repo whose lane may still be alive.

**Evidence.**
- `~/dev/src/github.com/WyattAu/ds-kit/crates/ds-mpmc/src/lib.rs`
