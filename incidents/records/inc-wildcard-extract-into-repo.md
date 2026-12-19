---
id: inc-wildcard-extract-into-repo
date: 2026-12-19
class: tooling-reality
invariant: inv-target-hygiene
status: closed
---

# inc-wildcard-extract-into-repo

**Detection.** git push rejected with GH001 large-file errors naming measurement tiffs under a SAFE directory at the repo root

**Derived rule.** Archive extractions ALWAYS pass an explicit -d outside any repository (or are piped); repos that touch product archives carry the SAFE/.zip patterns in .gitignore BEFORE the first extraction near the tree; git add -A on a repo that borders fetch directories needs a size review of the staged list.

**Evidence.**
- `~/dev/src/github.com/WyattAu/skygauge/.gitignore`
- `~/dev/src/github.com/WyattAu/skygauge/scripts/fetch_product.py`
