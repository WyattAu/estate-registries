---
id: inc-gh-private-repo-minutes-blocked
date: 2026-12-15
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-gh-private-repo-minutes-blocked

**Detection.** all reusable-workflow jobs fail in ~2s with zero steps while the repo's public siblings keep running

**Derived rule.** Private-repo CI jobs draw paid minutes; a billing block stops them at start. For failed-payment windows, treat the private repo's GH lane as non-authoritative and route to Forgejo/self-hosted.

**Evidence.**
- `~/dev/src/github.com/WyattAu/osint-kit/.github/workflows/ci.yml`
