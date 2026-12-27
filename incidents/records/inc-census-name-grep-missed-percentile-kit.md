---
id: inc-census-name-grep-missed-percentile-kit
date: 2026-12-27
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-census-name-grep-missed-percentile-kit

**Detection.** first-consumer integration reached for the percentile surface and the estate home was found by accident (crawlkit-budget-check's percentile-kit link), not by the census that justified the new crate

**Derived rule.** Estate census searches must span FUNCTION vocabulary (rg for the API surface: percentile|quantile|nearest_rank|estimator names), not just repo-name substrings, and must diff the new artifact against every search hit before declaring a gap. Name greps miss live crates whose names differ from their domain (percentile-kit has no 'stat' in its name).

**Evidence.**
- `https://crates.io/api/v1/crates/percentile-kit`
- `crawlkit/crates/crawlkit-budget-check/src/main.rs:12`
- `https://github.com/WyattAu/stats-kit stats-kit/crates/stats-kit/src/lib.rs`
