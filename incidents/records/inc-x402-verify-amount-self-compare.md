---
id: inc-x402-verify-amount-self-compare
date: 2026-12-21
class: security
invariant: inv-money-path
status: closed
---

# inc-x402-verify-amount-self-compare

**Detection.** security review: the REQ-2 price check compares catalog price to the gate's own quote (amount_minor copied from requirements) — the control is vacuous; a lax facilitator lets buyers underpay

**Derived rule.** VerifiedPayment must carry a facilitator-ATTESTED amount (or parsed signed payload); price comparisons reference attested value, never self-derived values.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/flow.rs:45`
- `/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/flow.rs:151`
