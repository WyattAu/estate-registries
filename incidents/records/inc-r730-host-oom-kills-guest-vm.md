---
id: inc-r730-host-oom-kills-guest-vm
date: 2026-12-21
class: config-single-source
invariant: inv-config-single-source
status: closed
---

# inc-r730-host-oom-kills-guest-vm

**Detection.** services01 (VM 165) vanished twice while its containers were healthy: dmesg on hosting01 shows the OOM killer active (a Lean build inside lean-audit.service at MemoryMax=20G), and guest allocations summed far past the 39G of physical RAM.

**Derived rule.** Hypervisor memory must be budgeted by ACTUAL usage, not allocation: keep guest allocations honest, cap host-side heavy jobs, add zram swap, and set oom_score_adj=-500 on production qemu processes via a PVE hookscript so a guest is never the OOM victim.

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/plans/nas-services-migration.md`
