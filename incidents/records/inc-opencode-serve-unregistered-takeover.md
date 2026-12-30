---
id: inc-opencode-serve-unregistered-takeover
date: 2026-12-22
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-opencode-serve-unregistered-takeover

**Detection.** five TUIs in one minute each logged 'Background service is unresponsive; recovery cannot preserve persistent terminals' then 'background service starting reason=missing previousVersion=undefined'; the supervised serve died status=9/KILL and all sessions ECONNRESET

**Derived rule.** TUIs attach only to a serve registered in ~/.local/state/opencode/service.json; a serve started by systemd without that registration is invisible and gets replaced. Register it in ExecStartPost (register-service.sh), deregister pid-checked in ExecStopPost.

**Evidence.**
- `/home/wyatt/.local/share/chezmoi/scripts/register-service.sh`
- `/home/wyatt/.local/share/chezmoi/private_dot_config/systemd/user/opencode-serve.service`
