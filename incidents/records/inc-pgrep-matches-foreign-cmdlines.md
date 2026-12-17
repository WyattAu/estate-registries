---
id: inc-pgrep-matches-foreign-cmdlines
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-pgrep-matches-foreign-cmdlines

**Detection.** pgrep -fc '<name>' reported 16 live jobs for a lane whose processes did not exist: -f matches any argument, including unrelated cargo invocations that merely mention the path

**Derived rule.** Liveness checks match a distinctive anchored pattern and confirm with pgrep -fa (the listed command lines), or check the artifact/log marker instead. A bare count is not evidence of a running job.

**Evidence.**
- `~/.local/share/chezmoi/scripts/sys-check`
