---
id: inc-x402-health-never-written
date: 2026-12-21
class: security
invariant: inv-money-path
status: closed
---

# inc-x402-health-never-written

**Detection.** security review: the health snapshot initializes Unknown/Unknown and is never written (health RwLock has only a reader) — /healthz returns permanent 503 and the watchdog restart-loops the stack, wiping in-memory rate-limit buckets every cycle

**Derived rule.** Paid-path services wire a real periodic health probe (or make the watchdog check match reality); restart loops must not reset security-relevant in-memory state.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate/src/main.rs:223`
