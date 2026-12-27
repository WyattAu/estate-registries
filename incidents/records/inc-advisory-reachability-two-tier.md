---
id: inc-advisory-reachability-two-tier
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-advisory-reachability-two-tier

**Detection.** an estate-wide advisory total does not match the sum of packages reachable in default builds; triage by count alone over- or under-prioritizes repos

**Derived rule.** Advisory triage MUST classify reachability before prioritizing: `cargo audit --json` for the list, then `cargo tree --locked -i <pkg>` per package for default-graph reachability. Record the audit count as the upper bound; a future warehouse refinement records both. Remediation priority follows the default-graph tier.

**Evidence.**
- `~/dev/src/github.com/WyattAu/estate-metrics/reports/advisory-remediation.md`
