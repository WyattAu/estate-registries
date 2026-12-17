---
id: inc-setsid-relative-cd
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-setsid-relative-cd

**Detection.** detached setsid nohup jobs with a relative cd ran in the launcher's cwd, not the intended repo: empty logs, no error, and pgrep still showed matching processes so the jobs looked alive

**Derived rule.** Detached jobs use absolute paths for every cd and log path and write a DONE marker as their last line. A detached job without its marker is not evidence: check the marker, not the process list.

**Evidence.**
- `~/.local/bin/offload-build.sh`
