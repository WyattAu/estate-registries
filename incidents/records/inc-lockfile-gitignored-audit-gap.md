---
id: inc-lockfile-gitignored-audit-gap
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-lockfile-gitignored-audit-gap

**Detection.** cargo audit reports N vulnerabilities for a repo but `git ls-files Cargo.lock` is empty - the counted state is not reviewable or shippable

**Derived rule.** Every repo whose advisories are tracked MUST commit Cargo.lock (workspace apps and any audited crate). Repos that deliberately omit it must be excluded from estate advisory counts or flagged as reduced-guarantee in the report, never silently averaged in.

**Evidence.**
- `~/dev/src/github.com/WyattAu/blobkit/.gitignore`
