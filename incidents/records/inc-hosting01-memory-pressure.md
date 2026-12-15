---
id: inc-hosting01-memory-pressure
date: unrecorded
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-hosting01-memory-pressure

**Detection.** >8G builds on the R730 starved docker01 tenant-prod

**Derived rule.** Check free -g on hosting01 before memory-heavy offloads.

**Evidence.**
- `/home/wyatt/AGENTS.md:71`
