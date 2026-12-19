---
id: inc-reggap-untracked-canonical-catalog
date: 2026-12-19
class: tooling-reality
invariant: inv-config-single-source
status: closed
---

# inc-reggap-untracked-canonical-catalog

**Detection.** reggap's 171-model business catalog and all approved rubric scores were gone after a DB rebuild: business_model/model_score tables empty, and no models.yaml existed anywhere - it had only ever been passed to models-import from an untracked file in a flapping dev tree

**Derived rule.** The canonical version of any DB-derived artifact is a committed file, never the DB row set alone. Before considering a pipeline's state durable, confirm git status shows the source-of-truth files tracked and clean; a models-import whose input file is untracked is one rebuild or one tree flap from total loss. Recover via committed report artifacts (RANKED.json rows carry slug+scores) and per-model rubric files.

**Evidence.**
- `~/dev/src/forgejo.wyattau.com/WyattAu/reggap/crates/reggap-cli/src/main.rs`
- `~/dev/src/forgejo.wyattau.com/WyattAu/reggap/rubric/pending/aluminum-profile-extrusion.yaml`
