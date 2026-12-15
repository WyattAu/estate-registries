---
id: inc-docker-ghost-endpoint-nas
date: 2026-12-15
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-docker-ghost-endpoint-nas

**Detection.** operations-postgres-forgejo exited 1 (container networking: endpoint already exists) while forgejo 500-ed every DB-backed call for ~3h; disconnect -f said not connected, connect said already exists

**Derived rule.** Docker daemon endpoint-store corruption shows as endpoint-already-exists + not-connected simultaneously; a daemon restart rebuilds the store, disconnect/connect cycles cannot. Restart docker, then start the stopped container.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AGENTS.md`
- `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0023-forgejo-standby-or-nothing.md`
