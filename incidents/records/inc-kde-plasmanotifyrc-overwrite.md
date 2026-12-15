---
id: inc-kde-plasmanotifyrc-overwrite
date: unrecorded
class: config-single-source
invariant: inv-config-single-source
status: closed
---

# inc-kde-plasmanotifyrc-overwrite

**Detection.** chezmoi apply refused: KDE rewrote a managed file

**Derived rule.** chezmoi apply --force may be needed after KDE writes a managed file (plasmanotifyrc).

**Evidence.**
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:10`
