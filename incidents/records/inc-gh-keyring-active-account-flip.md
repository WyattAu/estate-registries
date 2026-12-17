---
id: inc-gh-keyring-active-account-flip
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-gh-keyring-active-account-flip

**Detection.** git push fails with repository-not-found for a repo that pushed fine earlier in the same session

**Derived rule.** After a harness restart, check `gh auth status` ACTIVE account before remote git operations; the keyring holds multiple estate identities and restarts flip the active flag - `gh auth switch --user <estate>` is the fix.

**Evidence.**
- `~/.config/gh/hosts.yml`
- `~/dev/src/github.com/WyattAu/skygauge/scripts/standby_sync.sh`
