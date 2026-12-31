---
id: inc-vm-route-empty-env-middleware
date: 2026-12-31
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-vm-route-empty-env-middleware

**Detection.** an auth-gated hostname 404s every request while its tunnel, traefik and backend container are all healthy; traefik logs 'no users found in ' for the docker-label middleware

**Derived rule.** Compose labels that template security middleware from env vars must have the var asserted at deploy time (non-empty check in the deploy script, or a release smoke request expecting 401): an empty env var renders the middleware with zero users and 404s every request silently. {SHA} hash form in env values survives compose interpolation; $-forms do not.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/SimpleInfrastructureStack/stacks/monitoring/docker-compose.yml:59`
- `~/.local/share/chezmoi/scripts/sys-check:786`
