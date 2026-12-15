---
id: inc-btrfs-invisible-windows
date: unrecorded
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-btrfs-invisible-windows

**Detection.** paths in the dev tree suddenly missing; files written during an invisible window vanished

**Derived rule.** If a dev-tree path vanishes, wait 30s and retry; verify after writes; commit+push immediately when visible.

**Evidence.**
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:12`
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:14`
