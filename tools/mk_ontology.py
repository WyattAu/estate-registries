#!/usr/bin/env python3
"""Term ontology generator (EP-6). Index-first: definitions stay in their
home document; this registry carries term -> home -> one-line gloss.

Outputs: ontology/terms.json (estate.data), ontology/terms.md (index).
A term with two real homes is recorded with status "ambiguous" — that is
a lint candidate, not a registry error.
"""
import json
import os
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

O = os.path.expanduser("~/.config/opencode/AGENTS.md")
H = os.path.expanduser("~/AGENTS.md")
F = os.path.expanduser("~/.config/opencode/instructions/fleet-rules.md")
C = os.path.expanduser("~/.config/opencode/instructions/context-economy.md")
I = os.path.expanduser("~/.config/opencode/instructions/io-lanes.md")
ES = os.path.expanduser("~/dev/src/github.com/WyattAu/engineering-standards/OMNI-CORE.md")
SM = os.path.expanduser("~/dev/src/github.com/WyattAu/engineering-standards/STANDARDS-MODEL.md")
SD = os.path.expanduser("~/.local/share/standards-dist") + "/skills/%s/SKILL.md"
ED = os.path.expanduser("~/dev/src/github.com/WyattAu/engineering-standards/docs")
EI = os.path.expanduser("~/dev/src/github.com/WyattAu/engineering-standards/STANDARDS-INDEX.md")
SIG = ED + "/SIGNAL-STANDARD.md"

TERMS = [
    # io-lanes
    ("lane", I, "IO classification of a crate: native-only, io_uring, both, or wasm — decided in this order."),
    ("native-only lane", I, "Needs threads/processes/signals/hardware/privileged kernel interfaces; no wasm leg."),
    ("io_uring lane", I, "Kernel-IO loop cores (servers, event loops); completion-based, registered buffers, batched submission."),
    ("both lane", I, "IO pushed behind a trait so one crate carries a native and a wasm adapter."),
    ("wasm lane", I, "Pure logic/stdio/clock/fs crates; build both wasm32 targets; label build-only claims."),
    ("executor-kit", I, "Estate substrate crate; its docs/wasm-estate.md holds the full lane matrix."),
    # fleet-rules
    ("the janitor", F, "Disk janitor that kills lean processes on sight and reaps idle target dirs; treat its kills as policy, not faults."),
    ("CARGO_TARGET_DIR", F, "Shared dedup build target; export to ~/.cache/cargo-target (bind mount of /fast/cargo-target)."),
    ("/fast", F, "931G btrfs holding volatile compute state (docker root, ollama, build targets) to keep the boot drive source-only."),
    ("lean ban", F, "Lean/lake never runs on this workstation (2026-12-15); offload to hosting01."),
    ("sys-check", F, "Hourly fleet smoke gate; exits non-zero and pages Telegram on drift."),
    ("sys-save", F, "Fleet save with a Nix push gate; bare git push bypasses it — prefer sys-save."),
    ("sys-sync", F, "Applies declared state (chezmoi + ansible) across the fleet."),
    ("wyattau-* projection", F, "wyattau-* skills are projections of the standards canons at ~/.local/share/standards-dist."),
    ("SC-11", F, "Pin check: build.sh --check fails when a projection pin is behind its canon."),
    ("dev-tree flap", F, "~/dev/src/github.com/WyattAu/ btrfs windows where paths vanish; wait 30s, retry, verify writes."),
    ("mcp-doctor", F, "Per-MCP-server diagnostic."),
    ("clawdius", F, "Estate code-evolution loop (evolve/fleet work); state in estate.data envelopes."),
    ("crawlkit", F, "Estate SEO/AEO crawl/compare/report loop; 271 registered analyzers."),
    # signal plane (SIGNAL-STANDARD)
    ("signal plane", SIG, "Scrape-signal integration layer: spool+manifest on disk, one data.<source>.* event per completed batch on eventbusd (SIG-1..SIG-10); dumps stay in the silo, signals cross services."),
    ("scrape spool", SIG, "Append-only JSONL of normalized records (SIG-2); the durable truth - bus emission is best-effort and never gates the producer (SIG-5)."),
    ("batch manifest", SIG, "<spool>.manifest.json estate.data envelope carrying file, records, sha256, as_of, producer (SIG-3); written only after the spool completes; verify before ingest."),
    ("topic grammar (data.*)", SIG, "eventbusd topics data.<source>.<record-kind> (SIG-4); batch events derive <source> from the first segment of the manifest kind (reggap.raw.manifest -> data.reggap.batch)."),
    ("volume tier (signals)", SIG, "Entity-level sources may emit per-record events; high-volume sources emit batch/rollup only - per-record above ~1k/day is a defect (SIG-7)."),
    ("PII gate (signals)", SIG, "Sources carrying personal data do not emit record payloads to the bus until the repo's data-protection review names the bus (SIG-10); homebite leads are the named hold."),
    ("eventbusd", SIG, "Durable estate event bus on eventbus-kit: HTTP publish, SQLite persistence, wildcard replay, EVENTS_TTL_DAYS retention (SIG-9); carries ops events plus the data.* signal plane."),
    ("gitleaks", F, "Secret scanner (native binary)."),
    ("trivy", F, "Vulnerability scanner (native binary)."),
    ("lean-lsp", F, "LSP server used for clawdius Lean proofs; lake build remains the final gate."),
    # context-economy
    ("context economy", C, "Always-on discipline: locate before read, cap outputs, batch calls, delegate noise, answer in deltas."),
    ("locate before read", C, "grep -n the symbol, read ±40 lines; whole-file reads only for new files under ~400 lines."),
    ("delegate noise", C, "Send broad searches/huge logs to a subagent; require ≤15 lines + file:line pointers back."),
    ("delta answer", C, "Answers are deltas: verdict first, changed lines + 2 context lines, no re-pasting."),
    ("plan ledger", O, "task|status|evidence|next ledger, append-only; defined once in global AGENTS.md — context-economy references it."),
    # opencode/AGENTS.md
    ("dogfood", O, "Search the WyattAu estate (gh search code, dev tree, kit catalog) before writing new code."),
    ("estate-first", O, "The full dogfood workflow skill; one implementation, many consumers."),
    ("kit catalog", O, "L0/L1 crates.io kit index (see skygauge docs/estate-kit-mapping.md) consulted before new crates."),
    ("L0 (crate tier)", O, "Kit tiers in the crates.io catalog: L0 always-consumed substrate, L1 shared kits. Distinct from the context-layer L0 (CX budget)."),
    ("L0 (context layer)", O, "In the CX budget model: the always-on AGENTS.md layer fed to every session. Distinct from kit-tier L0/L1 (crates.io catalog tiers)."),
    ("estate loop", O, "Standard recurring pipelines: clawdius (code) and crawlkit (SEO/AEO); dispatch, don't hand-roll scripts."),
    ("blast radius", O, "Triage before choosing rigor: T1 tooling → light gates, T2 control-plane → full suite + dirty-machine, T3 hot-path → asm/sanitizers/constraint tests."),
    ("DONE criteria", O, "Every task states its concrete finished artifact; turns end on DONE or BLOCKED, never on status reports."),
    ("BLOCKED", O, "Terminal state naming the exact unblock condition; alternative to DONE."),
    ("time gate", O, "Any wait on CI/restart/cache limits; waits are work time, never sleep-polling."),
    ("watchdog", O, "Services that must stay up get a systemd timer restarting on missing health signals; intention is not a mechanism."),
    ("estate.data", O, "The mandatory envelope for durable runtime state files."),
    ("estate.data envelope", O, '{"fmt":"estate.data","ver":N,"kind":"<crate>.<purpose>","updated_at":RFC3339,"data":{…}} with atomic writes and kind validation.'),
    ("kind (estate.data)", O, "Namespaced payload identifier; loaders reject a file of one kind loaded as another."),
    ("ver (schema version)", O, "estate.data payload schema version; bump on breaking changes; loaders reject newer versions."),
    ("atomic write", O, "tmp + rename so readers never see partial state."),
    ("loud state loss", O, "Corrupt/unknown state files start empty but log loudly — state loss is never silent."),
    ("deterministic serialization", O, "Maps as BTreeMap: equal state equals equal bytes."),
    ("datafmt", O, "clawdius-core module (save/load) — the reference estate.data implementation; do not hand-roll serde state files."),
    ("offload-build", O, "~/.local/bin/offload-build.sh pushes + runs builds detached on hosting01; EXIT=n lands in offload.log."),
    ("hosting01", O, "R730 offload host (32 threads, 39G RAM, 3.1T scratch); check free -g before >8G builds."),
    ("fleet-capability-sweep", O, "Weekly timer writing ~/.local/share/fleet/discovery/latest.md, deduped against installed capabilities."),
    # ~/AGENTS.md
    ("validation ladder", H, "ansible syntax-check → chezmoi execute-template → bash -n → nix opencode-config check → sys-sync dry-run → real → sys-check green."),
    ("host_vars", H, "Package/state layering files (common → arch_native → arch_only/cachyos → hostname); never put packages in the playbook."),
    ("chezmoi source", H, "~/.local/share/chezmoi — edit the source, never rendered files."),
    ("chezmoi apply --force", H, "Required when KDE rewrote a managed file (plasmanotifyrc)."),
    ("package layering", H, "Official repos (extra) > chaotic-aur > AUR."),
    # standards-dist skill projections
    ("canon", SD % "engineering-standards", "Repo owning truth for a concern; projections package it and carry no patterns of their own."),
    ("projection", SD % "engineering-standards", "Derived packaging of a canon (skills, references); hand-editing one is a defect."),
    ("invariant", SD % "engineering-standards", "Numbered, always-on rule in OMNI-CORE; earned by incidents (EP-4)."),
    ("twelve invariants", SD % "engineering-standards", "The OMNI-CORE contract every Omni-template repo ships."),
    ("REQ anchor", SD % "spec-standards", "SPEC-CORE requirement traceability anchor (REQ ids cited by tests/docs)."),
    ("executable oracle", SD % "spec-standards", "A spec line's machine-checkable counterpart; specs that cannot rot (OMNI-CORE 11f)."),
    ("status stamp", SD % "spec-standards", "Header block marking a spec DRAFT/PROPOSED/CURRENT/FROZEN/SUPERSEDED with version."),
    ("truth table", SD % "spec-standards", "Normative SPEC-CORE form for enumerable behavior."),
    ("SPEC-CORE", SD % "spec-standards", "Specification authoring canon (numbered sections, REQ anchors, oracles, llms.txt projections)."),
    ("PRESENT", SD % "present", "Document presentation canon: front-load conclusions, tables for facts, prose for causes, no fillers."),
    ("verdict-first", SD % "present", "Open with the decision/result, then evidence, then next action."),
    ("front-load", SD % "present", "Put the conclusion before its justification in any estate document."),
    ("AGENTSPEAK", SD % "agentspeak", "Agent speech canon: verdict, evidence, next action; lossless compression; pointers over restatement."),
    ("state marker", SD % "present", "Explicit uncertainty labels instead of hedging prose."),
    ("CX rules", SD % "context-standards", "The 14 rules governing information fed to LLMs."),
    ("routing contract", SD % "context-standards", "The contract every canon router implements to move work to the right surface."),
    ("standards-map", SD % "context-standards", "CONTEXT-CORE §4 map of concerns to standards addresses."),
    ("L0-L4 budget", SD % "context-standards", "Context layers: L0 always-on AGENTS.md through L4 computed script output."),
    ("never-feed list", SD % "context-standards", "CX list of artifacts that must not be fed to models."),
    ("SM-1", SM, "One concern, one document, one address; restating a rule elsewhere is a defect, not redundancy."),
    ("evidence class", SM, "STANDARDS-MODEL classification of what evidence a standard must carry."),
    ("STANDARDS-INDEX", SM, "Published record of which concerns are standardized and adoption width."),
    ("construct (pattern)", SD % "pattern-standards", "Named entry in the 176-construct pattern canon."),
    ("refusal (pattern)", SD % "pattern-standards", "One of the 12 canon refusals: patterns the estate rejects."),
    ("baseline tier", SD % "pattern-standards", "One of the 25 baseline-tier defaults in the pattern canon."),
    ("task graph", SD % "pattern-standards", "The 31-node graph that routes a described task to patterns."),
    ("growth log", SD % "engineering-standards", "Post-task extraction of reusable patterns (root cause, transferable rule, signal)."),
    ("verification ladder", SD % "engineering-standards", "Rigor-loop ladder from cheapest falsifying test to full proof, with labelled confidence."),
    ("estate review", SD % "engineering-standards", "Portfolio audit of repo health, activity, publishing, cross-repo deps."),
    ("format standard", ED + "/FORMAT-STANDARD.md", "FM-1..FM-12: format chosen by artifact role (state envelope, Markdown, TOML, JSON), field representation, placement pointer."),
    ("constraints manifest", ED + "/CONSTRAINTS-STANDARD.md", "CONSTRAINTS.md: adopted canons with pins, numbered invariants, forbidden operations, every line checked."),
    ("delivery cycle", ED + "/DELIVERY-STANDARD.md", "DL-1..DL-12: the default intent-to-commit cycle and the scale variants routing to orch-*, blueprint, plan-ledger."),
    ("enforcement state", EI, "Standards-index states: gated (a gate blocks), advisory (a gate reports), declared (no machine check), none (named gap)."),
]

VALID_STATUS = ("ok", "ambiguous")


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    seen = {}
    for t in TERMS:
        term = t[0]
        seen[term] = seen.get(term, 0) + 1
    dups = sorted(k for k, v in seen.items() if v > 1)
    if dups:
        print("ontology generator: duplicate terms in source list: %s" % dups, file=sys.stderr)
        return 1

    records = []
    for t in TERMS:
        term, home, gloss = t[0], t[1], t[2]
        status = t[3] if len(t) > 3 else "ok"
        records.append({"term": term, "home": home, "gloss": gloss, "status": status})
    records.sort(key=lambda r: r["term"].lower())

    agg = envelope("estate.registries.ontology", {
        "count": len(records),
        "ambiguous": sorted(r["term"] for r in records if r["status"] == "ambiguous"),
        "terms": records,
    })
    path = os.path.join(REPO, "ontology", "terms.json")
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, path)

    lines = ["# Estate ontology index (generated — edit tools/mk_ontology.py)",
             "",
             "Index-first: definitions live in their home document (EP-6).",
             "",
             "| Term | Status | Home | Gloss |",
             "|---|---|---|---|"]
    for r in records:
        lines.append("| %s | %s | `%s` | %s |" % (r["term"], r["status"], r["home"], r["gloss"]))
    lines.append("")
    with open(os.path.join(REPO, "ontology", "terms.md"), "w") as f:
        f.write("\n".join(lines))

    amb = [r["term"] for r in records if r["status"] == "ambiguous"]
    print("ontology: %d terms, %d ambiguous (%s)" % (len(records), len(amb), ", ".join(amb)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
