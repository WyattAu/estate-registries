---
id: inc-services01-oom-mass-stop
date: 2026-12-24
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-services01-oom-mass-stop

**Detection.** all services01 containers exit within minutes of each other; kernel log shows Memory cgroup out of memory killing the edge proxy (traefik) inside its container memcg; tini FATAL forwarding-signal errors across containers

**Derived rule.** Memory-cgroup OOM in one container under host memory contention must not cascade: size edge-proxy memcg caps with headroom, stagger heavy CI builds on hosts that also run VMs, keep per-stack compose files so one pass of `docker compose up -d` restores the whole host (63 containers restored this way), and recreate external docker networks before compose (forgejo needed data_net/backend_net by hand).

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/ops/hosting/incidents/2026-12-24-services01-oom-mass-stop.md`
