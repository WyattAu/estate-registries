---
doc-format: v1
kind: adr
id: ADR-0004
status: proposed
version: 1
oracle: policy/EXTRACTION-POLICY.md
relates-to: []
---
# 0004: gate integrity: findings resolve before commit, or fail-closed waivers

- **Status**: Proposed
- **Date**: 2026-12-27
- **Deciders**: Wyatt Au (ratification pending)
- **Relates to**: engineering-standards AGENTS rule 2, SM-6, EP-4, SPEC-CORE
  SC-9

## Context

First recorded violation by an agent session (estate-registries#1, filed
under SM-12): engineering-standards commit 25982ea was pushed while
`check-standards-index.py` reported 1 finding (the constitution hub lacked
the SM-2 stamp ADR-0053's new check requires). The agent read the finding
count, pushed anyway, and fixed forward in d31349b. The violated rule
already exists (AGENTS rule 2: "Never paper over a red gate"); what was
missing is the invariant registration that makes the rule earn its
incident (EP-4) and the detection path that makes recurrence measurable.

## Decision

1. Register the invariant `inv-gate-integrity` in the policy table: a
   commit lands only with its gates green; a finding is resolved before
   commit or waived fail-closed (SM-6: owner, expiry, reason at the point
   of use).
2. Add the incident class `gate-integrity` (validate.py CLASSES).
3. Record the founding incident `inc-gate-red-push` (this registration).

## Consequences

- Future violations are records, not anecdotes; the count is measurable.
- The rule graduates from prose in another repo's AGENTS to an estate
  invariant with a detection path (session logs, gate output).

## Alternatives

- Leave it as AGENTS prose. Rejected: EP-4 requires incidents to earn
  invariants, and the incident happened; refusing to register it is the
  exact "lessons die in session memory" failure SM-12 exists to stop.
