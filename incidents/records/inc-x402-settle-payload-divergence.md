---
id: inc-x402-settle-payload-divergence
date: 2026-12-21
class: security
invariant: inv-money-path
status: closed
---

# inc-x402-settle-payload-divergence

**Detection.** security review: settle sends a reconstructed snake_case payload (no signature, pay_to:'', asset:'', timeout 0) diverging from the verified requirements — correct routing depends wholly on facilitator statefulness

**Derived rule.** Settle forwards the original verified requirements and raw payment payload intact.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/facilitator_roundhouse.rs:157`
