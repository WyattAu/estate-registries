---
id: inc-sys-check-overbroad-artifact-check
date: 2026-12-15
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-sys-check-overbroad-artifact-check

**Detection.** sys-check flagged aliases-only .cargo/config.toml (existence test) while the rule bans content; the message claimed 'absolute target-dir'

**Derived rule.** Hygiene checks must test content (git grep walks tracked files, catching uncommitted clobbers too), never mere existence.

**Evidence.**
- `/home/wyatt/.local/share/chezmoi/scripts/sys-check:480`
- `/home/wyatt/.local/share/chezmoi/scripts/sys-check:485`
