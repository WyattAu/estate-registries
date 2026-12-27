---
id: inc-nvme-volatile-cache-ghost-verify
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-nvme-volatile-cache-ghost-verify

**Detection.** a write-then-read-back verify passes but an offline whole-device search finds none of the written magic bytes; metadata sectors unchanged after runs that 'verified' writes to them

**Derived rule.** A block driver's read-back verify is only as durable as the flush behind it: consumer NVMe drives answer reads from a volatile write cache, so write->read->compare passes while nothing reaches NAND, and a reset discards it all. Every persist path must issue FLUSH (opcode 0x00) BEFORE its verify (making the read-back a media check, not a cache check); smoke tests must never target metadata sectors (LBA 1 = the GPT header) that any later flush would commit garbage over.

**Evidence.**
- `~/dev/src/github.com/WyattAu/os-core/kernels/omniosk-kernel/src/nvme.rs`
- `~/dev/src/github.com/WyattAu/os-core/docs/goals/roadmap-5y-sprints.md`
- `~/dev/src/github.com/WyattAu/os-core/kernels/omniosk-kernel/src/main.rs`
