---
id: inc-exec-lifo-ready-queue-starvation
date: 2026-12-22
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-exec-lifo-ready-queue-starvation

**Detection.** a yield-spinning consumer task monopolized the executor (4.5M polls) while a ready producer task was never polled once: exec-core's ready queue is a Treiber stack (LIFO), so a task that re-queues itself sits on top and starves everything below

**Derived rule.** Yielding tasks must not assume fairness on exec-core; backpressure/spin patterns need a fair wait primitive or a batch limit in drive(). Composition tests should assert multisets, not scheduler order.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/executor-kit/crates/exec-core/src/task.rs:4`
- `/home/wyatt/dev/src/github.com/WyattAu/executor-kit/crates/exec-core/src/lib.rs:311`
