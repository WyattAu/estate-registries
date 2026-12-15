---
id: inc-zone-move-ip-purge-incomplete
date: 2026-12-15
class: config-single-source
invariant: inv-config-single-source
status: closed
---

# inc-zone-move-ip-purge-incomplete

**Detection.** the 2026-12-05 zone-B retirement sweep claimed '192.168.1.3 fully purged' but missed the ssh config template (Forgejo git-SSH broken from the workstation since the move), truenas_ip data + template default, the L0 opencode AGENTS.md device map, the fleet-admin skill, and README docs; an agent re-derived 'TrueNAS down / runners offline' from the stale L0 and false-alarmed while the box at .110 was up all day

**Derived rule.** After any infra move, sweep ~/.ssh, chezmoi data/templates, L0 instruction files, and skills — repo docs alone are not the estate. Device IPs live in exactly one home (the SIS device map); L0 files link to it, never copy it (EP-6: stated-in-two-homes is a defect).

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AUDIT-2026-12-05.md:134`
- `/home/wyatt/.local/share/chezmoi/private_dot_ssh/config.tmpl`
