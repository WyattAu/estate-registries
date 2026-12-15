---
id: inc-scripts-are-not-templates
date: unrecorded
class: config-single-source
invariant: inv-config-single-source
status: closed
---

# inc-scripts-are-not-templates

**Detection.** Telegram alert shipped literal {{ }} text

**Derived rule.** scripts/ files execute straight from the chezmoi source dir; templating belongs in templates/.

**Evidence.**
- `/home/wyatt/AGENTS.md:15`
