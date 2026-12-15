---
id: inc-gh-fork-pr-routing
date: 2026-12-15
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-gh-fork-pr-routing

**Detection.** gh pr create in the tao fork checkout opened the PR on upstream tauri-apps/tao#1481

**Derived rule.** In fork checkouts pass --repo <fork> to gh pr create explicitly.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/tao/.git/config`
