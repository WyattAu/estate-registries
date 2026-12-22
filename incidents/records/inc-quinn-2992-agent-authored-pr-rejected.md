---
id: inc-quinn-2992-agent-authored-pr-rejected
date: 2026-11-07
class: tooling-reality
invariant: inv-tooling-reality
status: closed
---

# inc-quinn-2992-agent-authored-pr-rejected

**Detection.** quinn-rs/quinn#2992 (warn-once diagnostic + docs for the #2991 accept-gated handshake diagnosis) was authored and pushed end to end by an agent on WyattAu/quinn; maintainer djc closed it the same day: 'we don't accept changes that don't seem to have had human oversight. It's also not obvious to me that we should add runtime overhead for a single user whose agent didn't understand the API.' The R0 diagnosis comment on #2991 itself was accepted without pushback.

**Derived rule.** Upstream reputation is account-scoped: Tier-1 repositories (3k+ stars or governance-sensitive) get the human-oversight gate - the agent prepares, the operator reads and sends the exact final text; oversight is recorded per engagement in the contribution-standards ledger. Read the upstream CONTRIBUTING.md before writing anything (quinn's already said this). Rejections are recorded, never argued.

**Evidence.**
- `~/dev/src/github.com/WyattAu/contribution-standards/CONTRIBUTION-CORE.md`
- `~/dev/src/github.com/WyattAu/contribution-standards/docs/adr/0001-founding-incident-quinn-2992-agent-authored-pr-rejected.md`
- `~/dev/src/github.com/WyattAu/contribution-standards/docs/UPSTREAM-LEDGER.md`
