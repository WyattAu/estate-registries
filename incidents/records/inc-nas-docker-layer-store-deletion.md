---
id: inc-nas-docker-layer-store-deletion
date: 2026-12-19
class: target-hygiene
invariant: inv-target-hygiene
status: closed
---

# inc-nas-docker-layer-store-deletion

**Detection.** docker on the NAS (data-root /mnt/.ix-apps/docker) fails new container creation with 'failed to register layer: invalid output path ... no such file or directory' while already-running containers keep serving; dependent containers (headscale-postgres, its data volume, iam-keycloak) are gone or crash-looping, discovered only when an unrelated integration test needed a new container

**Derived rule.** Disk-pressure cleanup must never delete inside a container runtime's layer store: overlay2 contents are the runtime's source of truth for existing images and containers - running containers mask the damage while new creation and stopped-container restarts fail. Space-reclaim on an apps pool must use the runtime's own GC (docker system prune with volume flags as intended) or exclude runtime state dirs entirely.

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-14-apps-pool-full.md`
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AGENTS.md`
