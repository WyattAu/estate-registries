---
id: inc-mass-sigstop-desktop-freeze
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-mass-sigstop-desktop-freeze

**Detection.** SIGSTOP-ing processes by nice class froze the entire desktop session twice: on this box the legacy -4 population is the whole desktop (terminals, apps, portals), not batch compute

**Derived rule.** Batch work is identified by worker binary (rustc/miri/lake), never by nice value; low-impact ops use ionice -c3 (idle IO class) instead of freezing.

**Evidence.**
- `/home/wyatt/.config/opencode/AGENTS.md:168`
