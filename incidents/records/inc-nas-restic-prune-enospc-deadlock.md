---
id: inc-nas-restic-prune-enospc-deadlock
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-nas-restic-prune-enospc-deadlock

**Detection.** restic forget --prune failed on the 100% full pool: prune needs scratch on the repo filesystem; 460 policy-stale snapshots accumulated because prune never succeeded

**Derived rule.** Free vzdump scratch first (trim archives to newest-2 per VM), then run forget --prune; guard the pool with per-dataset refquota so the backup mirror cannot starve prune scratch again.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/cachyos_sys_dotfiles/scripts/nas-backup.sh`
- `/home/wyatt/dev/src/github.com/WyattAu/estate-registries/docs/opencode-issue-serve-takeover.md`
