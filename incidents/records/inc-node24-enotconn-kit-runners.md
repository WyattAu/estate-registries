---
id: inc-node24-enotconn-kit-runners
date: 2026-12-15
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-node24-enotconn-kit-runners

**Detection.** actions/checkout@v4 died in ~3s: node24 child spawn failed with read ENOTCONN (-107) inside act_runner job containers on docker.io 26.1.5; plain run: steps (echo) passed

**Derived rule.** Forgejo kit runners require docker-ce >=29 (node24 JS actions under docker <=26 break on exec stdio); forgejo-runner v13 verified, v12 shares the bug. Probe JS actions with a real checkout job, never an echo job.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0023-forgejo-standby-or-nothing.md`
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0035-forgejo-is-ci-origin-github-is-mirror.md`
