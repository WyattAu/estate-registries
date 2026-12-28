---
id: inc-warploom-wrong-pr-merge
date: 2026-12-28
class: gate-integrity
invariant: inv-gate-integrity
status: closed
---

# inc-warploom-wrong-pr-merge

**Detection.** campaign merge-pass agent (batch 15a) retried a failed merge with a stale PR number and merged warploom's unrelated dependabot PR #1 (action-gh-release 2->3, CI failing on main); CI went red within minutes

**Derived rule.** Merge-pass agents must re-resolve the PR number from the repo's open-PR list immediately before every merge attempt (never reuse a parsed number across repos); an erroneous merge is reverted first (UO-5), then recorded.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/UPDATE-OPS-STANDARD.md`
- `/home/wyatt/dev/src/github.com/WyattAu/warploom/.github/workflows/release.yml`
