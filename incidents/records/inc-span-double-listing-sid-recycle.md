---
id: inc-span-double-listing-sid-recycle
date: 2026-12-22
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-span-double-listing-sid-recycle

**Detection.** bench segfault with a wild chain head; heal counters showed 608844 span/class heals per run with 0 meta-class mismatches (dealloc clean => alloc-side cycle)

**Derived rule.** Recycle a span id only after every list occurrence is purged: retire purges ALL class lists and counts stale purges. Never list a current span in available (double listing is the seed). A self-healing allocator must count and report its heals: an unread heal counter is a silent mask.

**Evidence.**
- `~/dev/src/github.com/WyattAu/alloc-suite/crates/alloc-st/src/lib.rs`
