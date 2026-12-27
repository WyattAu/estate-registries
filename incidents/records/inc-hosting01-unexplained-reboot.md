---
id: inc-hosting01-unexplained-reboot
date: 2026-12-27
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-hosting01-unexplained-reboot

**Detection.** a fleet host stops answering entirely (100% packet loss, 'no route to host') while same-zone neighbors still ping; on recovery the host reports a fresh uptime matching the outage window

**Derived rule.** When a fleet host flaps, check uptime FIRST before diagnosing the workload: a fresh boot explains every downstream symptom at once. Work running on that host (builds, deploys) must be assumed dead and re-run only after the boot storm settles (load falling); staged on-disk state survives, in-flight processes do not.

**Evidence.**
- `~/dev/src/github.com/WyattAu/need-radar/notes/monetization-pipeline/LEDGER.md`
- `~/.config/opencode/AGENTS.md`
