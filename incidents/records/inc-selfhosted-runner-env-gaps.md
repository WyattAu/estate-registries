---
id: inc-selfhosted-runner-env-gaps
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-selfhosted-runner-env-gaps

**Detection.** a private-repo gate matrix that is green on GH-hosted fails on a self-hosted runner in three distinct ways across five pushes: empty ESTATE_TOKEN, fatal: $HOME not set, destination path already exists

**Derived rule.** A reusable workflow's secrets resolve ONLY from the caller's secrets: inherit (set it on every kit call that clones private siblings). Self-hosted runner steps must set HOME themselves (export HOME="${HOME:-$GITHUB_WORKSPACE}") and rm -rf stale sibling checkouts before cloning. Reruns pin the original workflow SHA - fresh pushes re-resolve kit-v1.

**Evidence.**
- `~/dev/src/github.com/WyattAu/engineering-standards/.github/workflows/rust-kit.yml`
- `~/dev/src/github.com/WyattAu/osint-kit/.github/workflows/ci.yml`
