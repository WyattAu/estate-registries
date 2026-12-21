---
id: inc-public-tunnel-double-backend
date: 2026-12-21
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-public-tunnel-double-backend

**Detection.** public forge hostname returns inconsistent results (some repos 404) while the LAN endpoint answers consistently; two connectors attached to one tunnel flapping between backend states

**Derived rule.** One tunnel, one connector, one backend state. When a public endpoint disagrees with the LAN endpoint, suspect duplicate connectors before the application; remove stale connectors instead of debugging the app against a flapping edge.

**Evidence.**
- `~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-21-public-tunnel-double-backend.md`
