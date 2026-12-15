---
id: inc-opencode-json-merge-precedence
date: unrecorded
class: config-single-source
invariant: inv-config-single-source
status: closed
---

# inc-opencode-json-merge-precedence

**Detection.** stray hand-rolled opencode.json beside opencode.jsonc; merge precedence undocumented

**Derived rule.** opencode.jsonc is the only global config; a sibling .json is fleet-forbidden (sys-check flags it).

**Evidence.**
- `/home/wyatt/AGENTS.md:20`
- `/home/wyatt/AGENTS.md:27`
