---
id: inc-cargo-config-clobber-recurrence
date: 2026-12-16
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-cargo-config-clobber-recurrence

**Detection.** the accessctl clobber recurred overnight: 8 repos' clean alias-configs re-overwritten with workstation-absolute target-dir by agent sessions (instructions say don't COMMIT; agents write locally anyway); sys-check content check caught all 8, manual revert + one-off pre-commit hook were insufficient alone

**Derived rule.** Recurring write-pattern classes get a three-layer loop, not one gate: detect (sys-check content check) + prevent-commit (fleet pre-commit via core.hooksPath) + auto-repair (cargo-config-janitor.timer reverts the exact signature hourly: HEAD clean + worktree gains /home/ path). Legitimate edits without /home/ paths are untouched.

**Evidence.**
- `/home/wyatt/.local/share/chezmoi/scripts/sys-check:480`
- `/home/wyatt/.local/share/chezmoi/scripts/cargo-config-janitor.sh`
