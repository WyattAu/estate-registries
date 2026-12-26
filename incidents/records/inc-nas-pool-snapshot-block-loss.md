---
id: inc-nas-pool-snapshot-block-loss
date: 2026-12-26
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-nas-pool-snapshot-block-loss

**Detection.** zpool status pool_HDD_x2 reports a permanent data error (ZFS-8000-8A) confined to one auto-snapshot block; mirror stays ONLINE and SMART passes on both members while one member accumulates READ/CKSUM errors

**Derived rule.** Snapshot-only unrepairable blocks on a healthy mirrored pool: confirm the live file is gone and the snapshot has no holds, destroy that single snapshot, then zpool clear; treat rising CKSUM counts plus falling SMART normalized scores on an aging mirror member as a replace-at-next-window signal even while overall-health passes.

**Evidence.**
- `~/.local/share/chezmoi/scripts/sys-check:664`
