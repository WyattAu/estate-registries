---
id: inc-docker-netns-dns-dead-veth
date: 2026-12-21
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-docker-netns-dns-dead-veth

**Detection.** containers 'Up' and healthy on localhost but unreachable on their network: embedded DNS fails inside single netns (vmalert could not resolve monitoring-victoriametrics while another container resolved it fine), endpoints vanish (invalid IP), publishes silently disappear after daemon churn.

**Derived rule.** Docker's per-container network state is not trustworthy: verify connectivity from a second container, prefer deterministic addresses (host-published ports) for critical links, declare every publish in compose (manual publishes are lost), and keep the documented recovery ladder (restart traefik -> recreate container -> network connect -> kv-wipe cycle + recreate external networks).

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/ops/migration/DOCKER-NETWORK-RECOVERY.md`
