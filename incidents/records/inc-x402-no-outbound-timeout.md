---
id: inc-x402-no-outbound-timeout
date: 2026-12-21
class: security
invariant: inv-money-path
status: closed
---

# inc-x402-no-outbound-timeout

**Detection.** security review: the facilitator reqwest client has no timeout/connect-timeout — a hung facilitator hangs handlers indefinitely on the paid path (resource exhaustion)

**Derived rule.** Outbound calls on the paid path carry explicit connect+total timeouts.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/facilitator_roundhouse.rs:47`
