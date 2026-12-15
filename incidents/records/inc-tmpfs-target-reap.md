---
id: inc-tmpfs-target-reap
date: unrecorded
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-tmpfs-target-reap

**Detection.** 16G tmpfs filled; janitor reaped /tmp/opencode/*-target after 1h idle

**Derived rule.** Never point CARGO_TARGET_DIR into /tmp or /tmp/opencode.

**Evidence.**
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:25`
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:26`
