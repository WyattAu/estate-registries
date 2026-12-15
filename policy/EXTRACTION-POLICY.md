# EP: Extraction policy — when the estate deduplicates, and when it must not

> **Status: DRAFT (2026-12-15).**
> **Version: v0.1.0.** Initial codification of the fleet ideal
> "no redundancy, clear dependency" (deliberation 2026-12-15).

| Field | Value |
|---|---|
| Owner | WyattAu/estate-registries |
| Tiers | all |
| Oracle | `build.sh` (this repo) |

The ideal terminates at a fixed point, not at zero: a system where every
artifact is a generator, generated, an axiom (chosen), or an observation
(measured). Three things are not extractable: the stopping rule itself
(the regress of rules ends in judgment), semantic identity ("is this the
same concept?" is undecidable — Rice), and the live present (the map
always lags the territory). This policy governs everything short of those.

## EP-1 The fixed point

Every estate artifact is exactly one of: **generator**, **generated**,
**axiom** (chosen, single-homed), or **observation** (measured, dated,
cited). Anything else is a redundancy candidate.

## EP-2 Managed redundancy, not zero redundancy

The invariant is not "no redundancy". Every repetition is either:

1. **derived-and-verified** — one source plus a mechanical drift check
   (standards-dist projections, SC-11 pins, estate.data kind validation),
   or
2. **declared-and-justified** — a visible decision naming its reason
   (caches, backups, CI mirrors of canonical scripts).

Unmanaged repetition is a defect, not style.

## EP-3 Extraction heuristics

The numbers are axioms; revising one requires an ADR citing lint or
incident data.

| Trigger | Action |
|---|---|
| Code pattern reaches ≥3 consumers with understood variation | extract to a crate; dogfood the L0/L1 kit catalog first |
| Concept stated in ≥2 canons or standards | promote to one address (SM-1); the other links, never restates |
| Rule violated by ≥1 recorded incident | candidate invariant; ratify via ADR citing the incident record |
| The same lesson narrated twice | incident record, never prose (EP-5) |
| A dependency cycle is unavoidable | stratify it (pin, tier, gate) or declare the fixed point explicitly |
| Variation is NOT yet understood | tolerate duplication — a wrong abstraction is worse than repetition |

## EP-4 Invariants are earned, not proposed

A rule becomes an estate invariant only with a recorded incident naming
its detection path, the violated invariant class, and a derived rule with
`file:line` evidence (`incidents/records/`). Heuristics without incidents
remain heuristics; they are never promoted to canon by assertion.

## EP-5 Lessons are records, not prose

Post-task lessons land in `incidents/records/` (frontmatter + evidence
pointers). `AGENTS.md` and instruction files carry routing and contracts,
never incident narratives. The weekly concept-lint flags narrative
lessons found in prose files.

## EP-6 One term, one home

Estate terms resolve through `ontology/terms.json` (term → home → gloss).
A term defined in two homes is a lint candidate. The registry indexes;
it never restates definitions.

## EP-7 The estate map is generated, never hand-authored

`graph/estate.meta.graph.json` is harvested from repo manifests by
`tools/mk_graph.py`. Hand edits are overwritten on the next build.
Consumers read the graph instead of re-deriving estate facts.

## EP-8 The lint proposes; only the operator extracts

Concept-lint output is a candidates queue. Concept identity is
undecidable mechanically, so auto-application of extractions is
forbidden; candidates are triaged by the operator. This policy applies
to itself: lint rules cite EP ids, and the build fails on unresolvable
EP references.
