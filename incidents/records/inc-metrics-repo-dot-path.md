---
id: inc-metrics-repo-dot-path
date: 2026-12-27
class: tooling-reality
invariant: inv-envelope
status: closed
---

# inc-metrics-repo-dot-path

**Detection.** a metrics report or API call 404s on a repo whose name is punctuation ('.') while the warehouse lists it in /repos

**Derived rule.** Metric collectors MUST derive repo identity from --slug or an absolute path: Path::file_name('.') returns None, so passing '.' (or any trailing-slash-relative path) silently writes a bogus repo row into durable state. Validate at the CLI boundary; prefer the slug argument everywhere.

**Evidence.**
- `~/dev/src/github.com/WyattAu/estate-metrics/crates/metrics-cli/src/collectors/all.rs`
- `~/dev/src/github.com/WyattAu/estate-metrics/crates/metrics-cli/src/report.rs`
