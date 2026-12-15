---
id: inc-standby-sync-dead-path
date: 2026-12-15
class: fleet-sync
invariant: inv-fleet-sync
status: closed
---

# inc-standby-sync-dead-path

**Detection.** a sync that reports success nightly while a downstream spot-check (count of new dirs on the target, or grep for the newest lane) shows nothing landed

**Derived rule.** Dir-content copies use trailing slashes (contents->contents); a mirror's exit code is not evidence - verify the target gained the newest lane; --delete and --update are wrong for append-only live data (union + --checksum).

**Evidence.**
- `~/dev/src/github.com/WyattAu/skygauge/scripts/standby_sync.sh`
