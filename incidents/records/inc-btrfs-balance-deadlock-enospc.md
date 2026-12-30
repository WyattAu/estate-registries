---
id: inc-btrfs-balance-deadlock-enospc
date: 2026-12-20
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-btrfs-balance-deadlock-enospc

**Detection.** every filtered balance (usage 5/10/30/50/75) ENOSPCed on a 97% full fs: balance needs scratch to relocate chunks, and the concurrent dev batch consumed it mid-run; usage=0 relocated 0 of 905 chunks (no empty chunks exist)

**Derived rule.** On a nearly-full btrfs, pause the write-heavy batch, attach loop-file scratch from a different filesystem (truncate + losetup + device add), then run the ladder: usage=0 passes first (free empty chunks, no scratch), then ascending dlimit-capped passes (-dusage=20 -dlimit=5), full pass last. Documented as docs/SWITCHOVER and the balance ladder recipe.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/cachyos_sys_dotfiles/docs/SWITCHOVER-agents-slice.md`
- `/home/wyatt/.local/share/chezmoi/scripts/fleet-watch.sh`
