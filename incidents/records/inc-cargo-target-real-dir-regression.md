---
id: inc-cargo-target-real-dir-regression
date: 2026-12-14
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-cargo-target-real-dir-regression

**Detection.** a real dir reappeared at ~/.cache/cargo-target

**Derived rule.** ~/.cache/cargo-target must stay a bind mount of /fast/cargo-target; treat reappearance as a regression.

**Evidence.**
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:35`
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:36`
