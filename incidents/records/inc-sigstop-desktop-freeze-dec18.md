---
id: inc-sigstop-desktop-freeze-dec18
date: 2026-12-18
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-sigstop-desktop-freeze-dec18

**Detection.** the whole desktop session froze twice after SIGSTOP-ing processes by nice class: on this workstation the legacy -4 population IS the desktop, not batch compute

**Derived rule.** Never freeze processes by nice value. Identify batch work by worker binary (rustc, miri, lake); for low-impact background work use ionice -c3 instead of stopping anything. A stopped process cannot log or finish, so prefer every reversible lever over SIGSTOP.

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-18-mass-sigstop-desktop-freeze.md`
