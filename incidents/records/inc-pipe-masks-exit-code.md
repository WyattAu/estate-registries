---
id: inc-pipe-masks-exit-code
date: 2026-12-17
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-pipe-masks-exit-code

**Detection.** cmd | tail -1 && echo EXIT=$? reported the tail's status, so a failed workspace compile printed 'EXIT=0'; grep -c returning 1 on zero matches also broke && chains mid-sequence

**Derived rule.** Gate decisions read the compiler's own status: run without a pipe (redirect to a log) or set -o pipefail and inspect PIPESTATUS. Never echo $? after a pipeline. Zero-match greps exit 1 by definition; use || true when the count, not the match, is the output.

**Evidence.**
- `~/dev/src/github.com/WyattAu/kestrel/.github/workflows/ci.yml`
