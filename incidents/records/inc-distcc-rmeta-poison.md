---
id: inc-distcc-rmeta-poison
date: 2026-12-22
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-distcc-rmeta-poison

**Detection.** cargo check fails with missing extern rmeta / can't find crate for a dependency that is present in the lock, and the same tree builds green with distcc disabled

**Derived rule.** A shared cargo target dir plus a compiler wrapper (distcc) can poison incremental artifacts: on a build failure naming a MISSING rmeta for an unrelated crate, retry with DISTCC_DISABLE=1 (or cargo clean -p <crate>) before debugging code; per-repo target shards bound the blast radius.

**Evidence.**
- `~/dev/src/forgejo.wyattau.com/QuestHive/QuestHive/QuestHive/.githooks/pre-push`
- `~/.local/share/chezmoi/private_dot_config/environment.d/rust-distcc.conf`
