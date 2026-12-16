---
id: inc-observability-stub-ships
date: 2026-12-14
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-observability-stub-ships

**Detection.** the admin surface returned immutable zeros (last_sweep_unix=0, age=-1) past three sweep intervals; /admin/runtime showed the worker spawned, so the counter - not the worker - was the suspect

**Derived rule.** A scripted edit asserts EVERY replacement (a missed target must abort the write), and a counter surface is verified by observing an increment (behavior), never by grepping identifiers (presence). Ship the failure state alongside the counter so zeros are diagnostic: v1.114.10 added last_error_unix for exactly this.

**Evidence.**
- `~/dev/src/forgejo.wyattau.com/Kiln/ecom-engine/crates/ecom-worker/src/reservation_timeout_worker.rs`
- `~/dev/src/forgejo.wyattau.com/KP/kp_ecom/docs/ops/2026-12-14-engine-ship-v1.114.9.md`
