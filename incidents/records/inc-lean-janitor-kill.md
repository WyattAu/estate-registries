---
id: inc-lean-janitor-kill
date: 2026-12-15
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-lean-janitor-kill

**Detection.** lean processes killed on sight by the janitor on this workstation

**Derived rule.** Lean/lake work offloads to hosting01 (nix develop -c lake build) or another machine.

**Evidence.**
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:4`
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:6`
