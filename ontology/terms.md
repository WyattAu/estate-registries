# Estate ontology index (generated — edit tools/mk_ontology.py)

Index-first: definitions live in their home document (EP-6).

| Term | Status | Home | Gloss |
|---|---|---|---|
| /fast | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | 931G btrfs holding volatile compute state (docker root, ollama, build targets) to keep the boot drive source-only. |
| AGENTSPEAK | ok | `/home/wyatt/.local/share/standards-dist/skills/agentspeak/SKILL.md` | Agent speech canon: verdict, evidence, next action; lossless compression; pointers over restatement. |
| atomic write | ok | `/home/wyatt/.config/opencode/AGENTS.md` | tmp + rename so readers never see partial state. |
| baseline tier | ok | `/home/wyatt/.local/share/standards-dist/skills/pattern-standards/SKILL.md` | One of the 25 baseline-tier defaults in the pattern canon. |
| batch manifest | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/SIGNAL-STANDARD.md` | <spool>.manifest.json estate.data envelope carrying file, records, sha256, as_of, producer (SIG-3); written only after the spool completes; verify before ingest. |
| blast radius | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Triage before choosing rigor: T1 tooling → light gates, T2 control-plane → full suite + dirty-machine, T3 hot-path → asm/sanitizers/constraint tests. |
| BLOCKED | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Terminal state naming the exact unblock condition; alternative to DONE. |
| both lane | ok | `/home/wyatt/.config/opencode/instructions/io-lanes.md` | IO pushed behind a trait so one crate carries a native and a wasm adapter. |
| canon | ok | `/home/wyatt/.local/share/standards-dist/skills/engineering-standards/SKILL.md` | Repo owning truth for a concern; projections package it and carry no patterns of their own. |
| CARGO_TARGET_DIR | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Shared dedup build target; export to ~/.cache/cargo-target (bind mount of /fast/cargo-target). |
| chezmoi apply --force | ok | `/home/wyatt/AGENTS.md` | Required when KDE rewrote a managed file (plasmanotifyrc). |
| chezmoi source | ok | `/home/wyatt/AGENTS.md` | ~/.local/share/chezmoi — edit the source, never rendered files. |
| clawdius | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Estate code-evolution loop (evolve/fleet work); state in estate.data envelopes. |
| constraints manifest | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/CONSTRAINTS-STANDARD.md` | CONSTRAINTS.md: adopted canons with pins, numbered invariants, forbidden operations, every line checked. |
| construct (pattern) | ok | `/home/wyatt/.local/share/standards-dist/skills/pattern-standards/SKILL.md` | Named entry in the 176-construct pattern canon. |
| context economy | ok | `/home/wyatt/.config/opencode/instructions/context-economy.md` | Always-on discipline: locate before read, cap outputs, batch calls, delegate noise, answer in deltas. |
| crawlkit | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Estate SEO/AEO crawl/compare/report loop; 271 registered analyzers. |
| CX rules | ok | `/home/wyatt/.local/share/standards-dist/skills/context-standards/SKILL.md` | The 14 rules governing information fed to LLMs. |
| datafmt | ok | `/home/wyatt/.config/opencode/AGENTS.md` | clawdius-core module (save/load) — the reference estate.data implementation; do not hand-roll serde state files. |
| delegate noise | ok | `/home/wyatt/.config/opencode/instructions/context-economy.md` | Send broad searches/huge logs to a subagent; require ≤15 lines + file:line pointers back. |
| delivery cycle | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/DELIVERY-STANDARD.md` | DL-1..DL-12: the default intent-to-commit cycle and the scale variants routing to orch-*, blueprint, plan-ledger. |
| delta answer | ok | `/home/wyatt/.config/opencode/instructions/context-economy.md` | Answers are deltas: verdict first, changed lines + 2 context lines, no re-pasting. |
| deterministic serialization | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Maps as BTreeMap: equal state equals equal bytes. |
| dev-tree flap | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | ~/dev/src/github.com/WyattAu/ btrfs windows where paths vanish; wait 30s, retry, verify writes. |
| dogfood | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Search the WyattAu estate (gh search code, dev tree, kit catalog) before writing new code. |
| DONE criteria | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Every task states its concrete finished artifact; turns end on DONE or BLOCKED, never on status reports. |
| enforcement state | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/STANDARDS-INDEX.md` | Standards-index states: gated (a gate blocks), advisory (a gate reports), declared (no machine check), none (named gap). |
| estate loop | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Standard recurring pipelines: clawdius (code) and crawlkit (SEO/AEO); dispatch, don't hand-roll scripts. |
| estate review | ok | `/home/wyatt/.local/share/standards-dist/skills/engineering-standards/SKILL.md` | Portfolio audit of repo health, activity, publishing, cross-repo deps. |
| estate-first | ok | `/home/wyatt/.config/opencode/AGENTS.md` | The full dogfood workflow skill; one implementation, many consumers. |
| estate.data | ok | `/home/wyatt/.config/opencode/AGENTS.md` | The mandatory envelope for durable runtime state files. |
| estate.data envelope | ok | `/home/wyatt/.config/opencode/AGENTS.md` | {"fmt":"estate.data","ver":N,"kind":"<crate>.<purpose>","updated_at":RFC3339,"data":{…}} with atomic writes and kind validation. |
| eventbusd | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/SIGNAL-STANDARD.md` | Durable estate event bus on eventbus-kit: HTTP publish, SQLite persistence, wildcard replay, EVENTS_TTL_DAYS retention (SIG-9); carries ops events plus the data.* signal plane. |
| evidence class | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/STANDARDS-MODEL.md` | STANDARDS-MODEL classification of what evidence a standard must carry. |
| executable oracle | ok | `/home/wyatt/.local/share/standards-dist/skills/spec-standards/SKILL.md` | A spec line's machine-checkable counterpart; specs that cannot rot (OMNI-CORE 11f). |
| executor-kit | ok | `/home/wyatt/.config/opencode/instructions/io-lanes.md` | Estate substrate crate; its docs/wasm-estate.md holds the full lane matrix. |
| fleet-capability-sweep | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Weekly timer writing ~/.local/share/fleet/discovery/latest.md, deduped against installed capabilities. |
| format standard | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/FORMAT-STANDARD.md` | FM-1..FM-12: format chosen by artifact role (state envelope, Markdown, TOML, JSON), field representation, placement pointer. |
| front-load | ok | `/home/wyatt/.local/share/standards-dist/skills/present/SKILL.md` | Put the conclusion before its justification in any estate document. |
| gitleaks | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Secret scanner (native binary). |
| growth log | ok | `/home/wyatt/.local/share/standards-dist/skills/engineering-standards/SKILL.md` | Post-task extraction of reusable patterns (root cause, transferable rule, signal). |
| host_vars | ok | `/home/wyatt/AGENTS.md` | Package/state layering files (common → arch_native → arch_only/cachyos → hostname); never put packages in the playbook. |
| hosting01 | ok | `/home/wyatt/.config/opencode/AGENTS.md` | R730 offload host (32 threads, 39G RAM, 3.1T scratch); check free -g before >8G builds. |
| invariant | ok | `/home/wyatt/.local/share/standards-dist/skills/engineering-standards/SKILL.md` | Numbered, always-on rule in OMNI-CORE; earned by incidents (EP-4). |
| io_uring lane | ok | `/home/wyatt/.config/opencode/instructions/io-lanes.md` | Kernel-IO loop cores (servers, event loops); completion-based, registered buffers, batched submission. |
| kind (estate.data) | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Namespaced payload identifier; loaders reject a file of one kind loaded as another. |
| kit catalog | ok | `/home/wyatt/.config/opencode/AGENTS.md` | L0/L1 crates.io kit index (see skygauge docs/estate-kit-mapping.md) consulted before new crates. |
| L0 (context layer) | ok | `/home/wyatt/.config/opencode/AGENTS.md` | In the CX budget model: the always-on AGENTS.md layer fed to every session. Distinct from kit-tier L0/L1 (crates.io catalog tiers). |
| L0 (crate tier) | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Kit tiers in the crates.io catalog: L0 always-consumed substrate, L1 shared kits. Distinct from the context-layer L0 (CX budget). |
| L0-L4 budget | ok | `/home/wyatt/.local/share/standards-dist/skills/context-standards/SKILL.md` | Context layers: L0 always-on AGENTS.md through L4 computed script output. |
| lane | ok | `/home/wyatt/.config/opencode/instructions/io-lanes.md` | IO classification of a crate: native-only, io_uring, both, or wasm — decided in this order. |
| lean ban | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Lean/lake never runs on this workstation (2026-12-15); offload to hosting01. |
| lean-lsp | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | LSP server used for clawdius Lean proofs; lake build remains the final gate. |
| locate before read | ok | `/home/wyatt/.config/opencode/instructions/context-economy.md` | grep -n the symbol, read ±40 lines; whole-file reads only for new files under ~400 lines. |
| loud state loss | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Corrupt/unknown state files start empty but log loudly — state loss is never silent. |
| mcp-doctor | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Per-MCP-server diagnostic. |
| native-only lane | ok | `/home/wyatt/.config/opencode/instructions/io-lanes.md` | Needs threads/processes/signals/hardware/privileged kernel interfaces; no wasm leg. |
| never-feed list | ok | `/home/wyatt/.local/share/standards-dist/skills/context-standards/SKILL.md` | CX list of artifacts that must not be fed to models. |
| offload-build | ok | `/home/wyatt/.config/opencode/AGENTS.md` | ~/.local/bin/offload-build.sh pushes + runs builds detached on hosting01; EXIT=n lands in offload.log. |
| package layering | ok | `/home/wyatt/AGENTS.md` | Official repos (extra) > chaotic-aur > AUR. |
| PII gate (signals) | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/SIGNAL-STANDARD.md` | Sources carrying personal data do not emit record payloads to the bus until the repo's data-protection review names the bus (SIG-10); homebite leads are the named hold. |
| plan ledger | ok | `/home/wyatt/.config/opencode/AGENTS.md` | task|status|evidence|next ledger, append-only; defined once in global AGENTS.md — context-economy references it. |
| PRESENT | ok | `/home/wyatt/.local/share/standards-dist/skills/present/SKILL.md` | Document presentation canon: front-load conclusions, tables for facts, prose for causes, no fillers. |
| projection | ok | `/home/wyatt/.local/share/standards-dist/skills/engineering-standards/SKILL.md` | Derived packaging of a canon (skills, references); hand-editing one is a defect. |
| refusal (pattern) | ok | `/home/wyatt/.local/share/standards-dist/skills/pattern-standards/SKILL.md` | One of the 12 canon refusals: patterns the estate rejects. |
| REQ anchor | ok | `/home/wyatt/.local/share/standards-dist/skills/spec-standards/SKILL.md` | SPEC-CORE requirement traceability anchor (REQ ids cited by tests/docs). |
| routing contract | ok | `/home/wyatt/.local/share/standards-dist/skills/context-standards/SKILL.md` | The contract every canon router implements to move work to the right surface. |
| SC-11 | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Pin check: build.sh --check fails when a projection pin is behind its canon. |
| scrape spool | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/SIGNAL-STANDARD.md` | Append-only JSONL of normalized records (SIG-2); the durable truth - bus emission is best-effort and never gates the producer (SIG-5). |
| signal plane | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/SIGNAL-STANDARD.md` | Scrape-signal integration layer: spool+manifest on disk, one data.<source>.* event per completed batch on eventbusd (SIG-1..SIG-10); dumps stay in the silo, signals cross services. |
| SM-1 | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/STANDARDS-MODEL.md` | One concern, one document, one address; restating a rule elsewhere is a defect, not redundancy. |
| SPEC-CORE | ok | `/home/wyatt/.local/share/standards-dist/skills/spec-standards/SKILL.md` | Specification authoring canon (numbered sections, REQ anchors, oracles, llms.txt projections). |
| STANDARDS-INDEX | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/STANDARDS-MODEL.md` | Published record of which concerns are standardized and adoption width. |
| standards-map | ok | `/home/wyatt/.local/share/standards-dist/skills/context-standards/SKILL.md` | CONTEXT-CORE §4 map of concerns to standards addresses. |
| state marker | ok | `/home/wyatt/.local/share/standards-dist/skills/present/SKILL.md` | Explicit uncertainty labels instead of hedging prose. |
| status stamp | ok | `/home/wyatt/.local/share/standards-dist/skills/spec-standards/SKILL.md` | Header block marking a spec DRAFT/PROPOSED/CURRENT/FROZEN/SUPERSEDED with version. |
| sys-check | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Hourly fleet smoke gate; exits non-zero and pages Telegram on drift. |
| sys-save | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Fleet save with a Nix push gate; bare git push bypasses it — prefer sys-save. |
| sys-sync | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Applies declared state (chezmoi + ansible) across the fleet. |
| task graph | ok | `/home/wyatt/.local/share/standards-dist/skills/pattern-standards/SKILL.md` | The 31-node graph that routes a described task to patterns. |
| the janitor | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Disk janitor that kills lean processes on sight and reaps idle target dirs; treat its kills as policy, not faults. |
| time gate | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Any wait on CI/restart/cache limits; waits are work time, never sleep-polling. |
| topic grammar (data.*) | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/SIGNAL-STANDARD.md` | eventbusd topics data.<source>.<record-kind> (SIG-4); batch events derive <source> from the first segment of the manifest kind (reggap.raw.manifest -> data.reggap.batch). |
| trivy | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | Vulnerability scanner (native binary). |
| truth table | ok | `/home/wyatt/.local/share/standards-dist/skills/spec-standards/SKILL.md` | Normative SPEC-CORE form for enumerable behavior. |
| twelve invariants | ok | `/home/wyatt/.local/share/standards-dist/skills/engineering-standards/SKILL.md` | The OMNI-CORE contract every Omni-template repo ships. |
| validation ladder | ok | `/home/wyatt/AGENTS.md` | ansible syntax-check → chezmoi execute-template → bash -n → nix opencode-config check → sys-sync dry-run → real → sys-check green. |
| ver (schema version) | ok | `/home/wyatt/.config/opencode/AGENTS.md` | estate.data payload schema version; bump on breaking changes; loaders reject newer versions. |
| verdict-first | ok | `/home/wyatt/.local/share/standards-dist/skills/present/SKILL.md` | Open with the decision/result, then evidence, then next action. |
| verification ladder | ok | `/home/wyatt/.local/share/standards-dist/skills/engineering-standards/SKILL.md` | Rigor-loop ladder from cheapest falsifying test to full proof, with labelled confidence. |
| volume tier (signals) | ok | `/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/SIGNAL-STANDARD.md` | Entity-level sources may emit per-record events; high-volume sources emit batch/rollup only - per-record above ~1k/day is a defect (SIG-7). |
| wasm lane | ok | `/home/wyatt/.config/opencode/instructions/io-lanes.md` | Pure logic/stdio/clock/fs crates; build both wasm32 targets; label build-only claims. |
| watchdog | ok | `/home/wyatt/.config/opencode/AGENTS.md` | Services that must stay up get a systemd timer restarting on missing health signals; intention is not a mechanism. |
| wyattau-* projection | ok | `/home/wyatt/.config/opencode/instructions/fleet-rules.md` | wyattau-* skills are projections of the standards canons at ~/.local/share/standards-dist. |
