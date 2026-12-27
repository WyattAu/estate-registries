---
id: inc-x402-payer-spoof-budget
date: 2026-12-21
class: security
invariant: inv-money-path
status: closed
---

# inc-x402-payer-spoof-budget

**Detection.** security review: payer falls back to buyer-controlled payment.parsed.payer (only non-empty checked) — fresh payer per request resets the 30/min+500/day budget, and the limiter BTreeMap never evicts (unbounded memory)

**Derived rule.** Payer identity must be facilitator-attested (fail closed on absent attestation); rate-limiter keys are capped/evicted.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/facilitator_roundhouse.rs:130`
- `/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/ratelimit.rs:109`
