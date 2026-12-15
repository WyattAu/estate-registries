---
id: inc-manifest-parallel-registration-collision
date: 2026-12-15
class: config-single-source
invariant: inv-config-single-source
status: closed
---

# inc-manifest-parallel-registration-collision

**Detection.** estate-yaml-lint FAIL duplicate mapping key 'alloc-suite' (lines 301 and 7894) - two same-day sessions fixed the same audit missing-repo errors and both registered alloc-suite, the second without re-pulling

**Derived rule.** Before registering a repo in estate.yml: git pull --ff-only, grep the manifest for the name, and commit+push immediately - parallel sessions close audit errors concurrently (alloc-suite was registered twice within one hour; the strict loader built for sat-kit/keymoat is the only thing that caught it).

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/scripts/estate-yaml-lint.py`
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/estate.yml`
