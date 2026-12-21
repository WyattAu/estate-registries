---
id: inc-diagnostic-stale-binary
date: 2026-12-21
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-diagnostic-stale-binary

**Detection.** wire captures decoded frames the current source cannot produce (op 0x87 where the code pushes 0x82); md5 of the rig binary differed from the fresh build

**Derived rule.** A diagnostic that runs a copied binary must verify freshness FIRST (mtime or md5 vs the build, or an embedded marker string) before any result is interpreted; stale-binary output is evidence about the old code, not the new one, and debugging it wastes whole sessions.

**Evidence.**
- `~/dev/src/arjaythedev/LEDGER.md (MMO CAMPAIGN DAY 7 CONT)`
- `~/dev/src/arjaythedev/mmo-server-challenge/submissions/tidepool-uring-WyattAu/crates/server/src/udp.rs`
