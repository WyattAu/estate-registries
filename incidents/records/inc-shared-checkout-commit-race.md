---
id: inc-shared-checkout-commit-race
date: 2026-12-15
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-shared-checkout-commit-race

**Detection.** `git commit` fails with 'cannot lock ref HEAD: is at X but expected Y' after long gates in a checkout other sessions commit to; check `git log -- <files>` first - the sweeps may have already committed your content

**Derived rule.** In a shared checkout, verify HEAD already contains your change before retrying a failed commit; for content that must carry its own commit message, commit on a private worktree branch and merge, never race the shared HEAD.

**Evidence.**
- `~/dev/src/forgejo.wyattau.com/KP/kp_ecom/docs/ops/2026-12-14-engine-ship-v1.114.9.md`
