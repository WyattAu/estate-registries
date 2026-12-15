---
id: inc-ghidra-version-casing
date: unrecorded
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-ghidra-version-casing

**Detection.** Ghidra 12.x lowercased application.version, breaking version parsing

**Derived rule.** Parse tool versions defensively; casing is not an API contract.

**Evidence.**
- `/home/wyatt/AGENTS.md:39`
