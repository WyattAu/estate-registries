---
id: inc-shared-target-reap-kills-detached-job
date: 2026-12-15
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-shared-target-reap-kills-detached-job

**Detection.** a detached driver re-executing a built binary dies mid-run with ENOENT on the binary path after early successes

**Derived rule.** Long-lived detached jobs that re-execute build artifacts must self-heal (rebuild-if-missing pre-flight) or own a private target dir; the shared cargo-target's idle reaping is health behavior - dependents adapt.

**Evidence.**
- `~/dev/src/github.com/WyattAu/skygauge/scripts/vh_season_backtest.py`
