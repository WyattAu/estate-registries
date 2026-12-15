---
id: inc-toml-tables-swallow-scalars
date: unrecorded
class: config-single-source
invariant: inv-config-single-source
status: closed
---

# inc-toml-tables-swallow-scalars

**Detection.** kde_* templates silently lost every scalar after a mid-file table

**Derived rule.** In .chezmoidata/*.toml, tables go last; after any edit verify an untouched scalar still resolves (chezmoi data).

**Evidence.**
- `/home/wyatt/AGENTS.md:9`
