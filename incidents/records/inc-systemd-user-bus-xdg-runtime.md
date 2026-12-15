---
id: inc-systemd-user-bus-xdg-runtime
date: 2026-12-15
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-systemd-user-bus-xdg-runtime

**Detection.** systemctl --user inside the sys-check system unit (User=wyatt, no XDG_RUNTIME_DIR) false-negatived active timers as 'inactive'

**Derived rule.** Export XDG_RUNTIME_DIR before user-bus calls from system-unit contexts.

**Evidence.**
- `/home/wyatt/.local/share/chezmoi/scripts/sys-check:20`
