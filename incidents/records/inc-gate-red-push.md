---
id: inc-gate-red-push
date: 2026-12-27
class: gate-integrity
invariant: inv-gate-integrity
status: closed
---

# inc-gate-red-push

**Detection.** engineering-standards session pushed commit 25982ea while check-standards-index.py reported 1 finding (constitution hub lacked the SM-2 stamp ADR-0053's header check requires); the agent read the finding count and pushed anyway, then fixed forward in d31349b. Self-reported via SM-12 (estate-registries#1)

**Derived rule.** A commit lands only with its gates green; a finding is resolved before commit or waived fail-closed (SM-6: owner, expiry, reason at the point of use). The finding count is read, not skimmed.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/AGENTS.md:21`
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0053-canon-indexed-l1-standards.md`
