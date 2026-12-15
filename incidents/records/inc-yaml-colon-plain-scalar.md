---
id: inc-yaml-colon-plain-scalar
date: 2026-12-14
class: config-single-source
invariant: inv-config-single-source
status: closed
---

# inc-yaml-colon-plain-scalar

**Detection.** repeated startup_failure with no jobs; bisecting the workflow file on a scratch branch isolated the invalid step name

**Derived rule.** Re-lint after EVERY workflow edit (actionlint plus a YAML parse), never trust an earlier run; a startup_failure means the file, not the code.

**Evidence.**
- `~/dev/src/github.com/WyattAu/executor-kit/.github/workflows/ci.yml`
