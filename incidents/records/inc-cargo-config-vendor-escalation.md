---
id: inc-cargo-config-vendor-escalation
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-cargo-config-vendor-escalation

**Detection.** 3 different models attempted prost-types 0.14 in the clawdius vendored workspace; vendored-source resolution only accepts the vendored 0.13.5 line

**Derived rule.** Never add/remove/bump a dependency in a vendored workspace Cargo.toml; output ESCALATION: requires dependency vendoring (human task) with the exact error, and finish.

**Evidence.**
- `/home/wyatt/.config/opencode/AGENTS.md:165`
