---
id: inc-detection-without-remediation
date: 2026-12-15
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-detection-without-remediation

**Detection.** three gates (sys-check hourly, estate-audit, CI-CORE sweep) reported the same 9-repo accessctl class for weeks; 8 repos even carried the FIX uncommitted in worktrees

**Derived rule.** Pair every alerting gate with a write-time guard (fleet pre-commit via core.hooksPath) and scheduled remediation passes; an alert is not a fix.

**Evidence.**
- `/home/wyatt/.local/share/chezmoi/scripts/sys-check:485`
- `/home/wyatt/.config/opencode/instructions/fleet-rules.md:22`
