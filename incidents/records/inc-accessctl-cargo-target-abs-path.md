---
id: inc-accessctl-cargo-target-abs-path
date: 2026-11-16
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-accessctl-cargo-target-abs-path

**Detection.** every quality job red; CI runners cannot create /home/wyatt/.cache

**Derived rule.** Never commit per-repo .cargo/config.toml carrying an absolute CARGO_TARGET_DIR.

**Evidence.**
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:22`
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:25`
