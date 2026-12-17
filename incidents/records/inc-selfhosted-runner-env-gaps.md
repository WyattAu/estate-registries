---
id: inc-selfhosted-runner-env-gaps
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-selfhosted-runner-env-gaps

**Detection.** a private-repo gate matrix that is green on GH-hosted fails on a self-hosted runner in six distinct ways across eight pushes: empty ESTATE_TOKEN, fatal: $HOME not set, destination path already exists, sudo: command not found, Duplicate header Authorization 400, no library targets found

**Derived rule.** A reusable workflow's secrets resolve ONLY from the caller's secrets: inherit (set it on every kit call that clones private siblings). Self-hosted runner steps must set HOME themselves, rm -rf stale sibling checkouts before cloning, and NEVER write a global git extraheader (per-command git -c headers only); the runner service needs the GH-hosted image baseline (cargo on PATH) and the kit must tolerate zero-test and bin-only packages. Reruns pin the original workflow SHA - fresh pushes re-resolve kit-v1.

**Evidence.**
- `~/dev/src/github.com/WyattAu/engineering-standards/.github/workflows/rust-kit.yml`
- `~/dev/src/github.com/WyattAu/osint-kit/.github/workflows/ci.yml`
