---
id: inc-gate-claim-cited-unread-log
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-gate-claim-cited-unread-log

**Detection.** the follow-up commit's clippy surfaced the same E0308s the earlier claim said were absent; grepping the cited log file showed the errors the claim denied

**Derived rule.** A gate claim in a commit message must cite a log path written AFTER the code it verifies, and the claimant must have read the error count from that log. Intent to run a gate is not a gate result; --no-verify commits double the duty (verify locally, cite the log) because no hook will catch them.

**Evidence.**
- `/home/wyatt/dev/src/github.com/WyattAu/crawlkit/crates/crawlkit/src/cli/crawl.rs:652`
- `/home/wyatt/dev/src/github.com/WyattAu/estate-registries/incidents/evidence/inc-gate-claim-cited-unread-log-ck-det.excerpt.txt`
