---
id: inc-piped-build-hides-exit
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-piped-build-hides-exit

**Detection.** a deploy succeeds and the artifact is older than the source changes; the build step's failure only shows up in the piped tail output

**Derived rule.** Never chain a deploy (or any downstream step) onto a piped build command: `cmd 2>&1 | tail` returns tail's exit code. Use PIPESTATUS[0], capture to a file and check $?, or run the build unpiped. A successful deploy of a stale artifact is worse than a failed deploy.

**Evidence.**
- `~/dev/src/github.com/WyattAu/web-estate/apps/directory/package.json`
