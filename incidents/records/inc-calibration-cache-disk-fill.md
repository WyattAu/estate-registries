---
id: inc-calibration-cache-disk-fill
date: 2026-12-19
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-calibration-cache-disk-fill

**Detection.** ENOSPC failures on unit deployment; df at 100% on the VM root

**Derived rule.** Fetch-on-demand caches on small disks MUST unlink consumed artifacts in the consuming step — a cache without a pruning path is a disk-fill timer set to the fetch cadence.

**Evidence.**
- `~/dev/src/github.com/WyattAu/skygauge/scripts/calibrate_evidence.py`
- `~/dev/src/github.com/WyattAu/skygauge/scripts/calibrate_pipeline.sh`
