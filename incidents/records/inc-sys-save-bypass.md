---
id: inc-sys-save-bypass
date: unrecorded
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-sys-save-bypass

**Detection.** manual git push skipped the Nix push gate

**Derived rule.** Use sys-save for config-relevant changes; bare git push bypasses gates.

**Evidence.**
- `/home/wyatt/AGENTS.md:59`
- `/home/wyatt/AGENTS.md:60`
