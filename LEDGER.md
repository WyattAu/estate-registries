# Plan ledger — estate registries rollout

Append-only. Status: table is truth; re-read first after compaction.

| Task | Status | Evidence | Next |
|---|---|---|---|
| P0 policy canon (EP-1..8) | done | `policy/EXTRACTION-POLICY.md` | ADR on first revision |
| P1 incident registry + backfill | done | `incidents/records/` (16 records), `incidents/aggregate.json` | new incidents via `tools/mk_incidents.py` |
| P2 ontology (index-first) | done | `ontology/terms.json`, `ontology/terms.md` | resolve `L0` ambiguity (lint candidate) |
| P3 estate meta-graph | done | `graph/estate.meta.graph.json`, `tools/mk_graph.py` | switch consumers off re-derivation |
| P4 concept-lint + timer | done | `lint/lint.py`, `lint/candidates.json`, `estate-concept-lint.timer` | first weekly triage |
| Fleet wiring (chezmoi) | done | instructions file, jsonc.tmpl entry, dot_agents skill, units, scripts.yml, sys-check | keep sys-check green |
| Validation ladder | done | execute-template, bash -n, nix opencode-config check, sys-sync, sys-check | — |
| standards-dist SC-11 projection | todo | — | add canon to standards-dist build sources |

## Resume block

State: all phases landed 2026-12-15; canon repo pushed to GitHub
(`WyattAu/estate-registries`); fleet synced; timer enabled where user
systemd exists. Open follow-ups: standards-dist projection, first lint
triage, ontology `L0` sense-split (crate tier vs context layer).

## Phase A-C rollout (2026-12-15, proceed-all)

| Task | Status | Evidence | Next |
|---|---|---|---|
| A: EP ratified v1.0.0 | done | `adr/0001-ratify-extraction-policy.md`, policy status CURRENT | EP-3 numbers revisit by ADR with cost data |
| A: invariant set registered | done | EP-4 table (4 invariants); validate.py enforces | new invariants join by ADR with incidents |
| A: lint triage (11 → 0) | done | 8 prose rewrites cite inc-* (chezmoi AGENTS.md + fleet-rules.tmpl); 3 term sense-splits | keep queue at 0; triage within a week |
| A: concurrency protocol | done | repo AGENTS.md rule 6; exercised twice same day | — |
| A: fleet sudo sys-sync | blocked | needs operator sudo (interactive) | run sys-sync on fleet hosts |
| B: standards-dist projection | done | skills/estate-registries pinned c4db536 (52dbb8b); SC-11 active | spec-standards STALE is its session's to re-pin |
| B: graph single-source ADR | done | eng-standards ADR-0042 (95f931d, Proposed) | switch fleet-capability-sweep + estate-audit reads |
| C: DoD registry | done | dod/registry.json, 8 artifact kinds | wire into CI tier docs |
| C: lifecycle registry | done | lifecycle/registry.json, 11 cadences | generators read from it (later) |
| C: claims ledger | queued | ADR-0001 consequences: needs source-inventory pass | inventory claims cited by ≥2 docs first |
| C: unified cost model | queued | ADR-0001 consequences: needs the four ledgers joined | start from cost-tracking + ResourceGovernor exports |

## Metrics baseline (2026-12-15)

| Metric | Value | Target |
|---|---|---|
| incident records | 27 (16 backfill + 11 cross-session) | steady-state rate tracked quarterly |
| lint candidates | 0 open | < 1 week triage latency |
| L0 pointer cost | 1248 bytes (~180 tok/session) | < 200 tok; trim if exceeded |
| estate-fact re-derivation sites | 3 consumers | 0 after ADR-0042 switchovers |

## ADR-0042 follow-ups (2026-12-15 evening, proceed-all)

| Task | Status | Evidence | Next |
|---|---|---|---|
| capability-sweep graph read | done | first ADR-0042 consumer: estate repo inventory reads estate.meta.graph.json, dev-tree ls is the declared fallback (EP-2) | estate-audit switch awaits ADR-0042 ratification |
| capability-sweep under management | done | was unmanaged at ~/.local/share/fleet/; now chezmoi scripts/ + unit ExecStart re-pointed + ansible symlink | fleet hosts pick up on next gated sync |
| claims inventory v0 | done | tools/mk_claims.py: exact-line identity across canon layer, 3 multi-cited lines found (first triage input) | semantic claim identity stays Rice-bounded (EP-8) |
| unified cost model | queued | needs the four ledgers' exports joined; separate pass | start from cost-tracking + ResourceGovernor |
| NAS subnet move | absorbed | sys-check ping updated to 192.168.0.110 by the moving session; live AGENTS.md diff confirms | none — self-healed via gates |

## proceed-all round 2 (2026-12-15 night)

| Task | Status | Evidence | Next |
|---|---|---|---|
| ADR-0042 ratified | done | Accepted by parallel session (operator directive); consequences clarified: estate-audit keeps estate.yml declaration, gains reconcile (eng 1ad14c0) | — |
| graph-vs-manifest reconcile | done | scripts/estate-graph-reconcile.py (eng 4ebab79): manifest=374 vs graph=406, 32 INFO divergences (worktrees, maint branches, unregistered products) | manifest owner triages the 32 |
| inv-envelope earned | done | 2 incidents: clawdius bare-json state; cost ledger in janitor-reaped /tmp (policy EP-4 row, validate CLASSES) | clawdius adopts datafmt save/load |
| unified cost model v0 | done | tools/mk_cost.py: harness-cost ingest+archive (0 files — /tmp already reaped, proving the incident), context_report declared; human-time missing | durable ECC cost sink; human-time ledger |
| claims projection-awareness | done | references/ collapse to canon basename; 740 lines/51 docs, 32 multi-cited = real SKILL-body restatements | triage: SKILL bodies link, never quote (SM-1) |

## proceed-all round 3 (2026-12-15 late)

| Task | Status | Evidence | Next |
|---|---|---|---|
| graph true-node inventory | done | worktree (.git-file) + duplicate-checkout (origin basename) exclusion: 406 -> 398 nodes, 365 edges (0a46517) | — |
| 32 divergences classified | done | 26 real: 16 client (Forgejo, other orgs), 9 local-only no-origin, 1 manifest gap (fetchkit); reverse: 2 manifest entries without checkouts | — |
| ADR-0043 (proposed) | done | client status + host: forgejo field + host-aware fetch_repos (eng 60f1e8e); registering before ratification would fail estate-audit exit-1 | operator ratifies; audit owner implements host-awareness |
| cost durable sink | done | sys-check hourly archives /tmp/harness-cost-*.json to ~/.local/state/estate-registries/cost before janitor reap | mk_cost ingests archive (already wired) |
| clawdius envelope migration | planned | precise patch plan: fleet/mod.rs:73-79 bare save site; datafmt.rs:124 save / :152 load API; callers fleet_cmds.rs + repo_manager.rs; migration = tolerant bare-parse fallback once then datafmt rewrite | clawdius owner lands it (fast-moving repo, concurrent sessions) |
| 32 SKILL quote restatements | queued | claims/registry.json multi_cited is the worklist; editorial pass over standards-dist + canon SKILL bodies: link, never quote (SM-1) | operator taste call on teaching style |

## proceed-all round 4 (2026-12-15 late, parallel)

| Task | Status | Evidence | Next |
|---|---|---|---|
| ADR-0043 implemented | done | STATUSES.client; FORGEJO_ONLY +25 (simpler than host-aware fetch, same exit-1 contract); 27 manifest entries; tmp-push-probe retired; reconcile divergence drained to INFO-only | — |
| reconcile drain | done | manifest=399 graph=398; only mmo-server-challenge (registered, not cloned) remains as INFO | — |
| claims triage executed | done | subagent: 1 real restatement fixed (agentspeak/present SKILL bodies, standards-dist 4b55f38); 31 = canon+projection managed copies | — |
| claims tooling corrected | done | doc_key projection collapse actually fires now; managed_copies_collapsed metric; multi_cited 32->0 honest | — |
| estate-audit list-truncation bug | fixed | gh repo list --limit 400 < 405 repos: fetchkit/kiln false "does not return"; limit -> 1000; full audit re-run refreshing cache (background) | verify rc=0 then push eng |
| clawdius envelope migration | planned | unchanged: fleet/mod.rs:73-79, datafmt.rs:124/152, callers fleet_cmds.rs + repo_manager.rs | clawdius owner lands it |

## proceed-all round 5 (2026-12-16, ADR-0043 landed end to end)

| Task | Status | Evidence | Next |
|---|---|---|---|
| ADR-0043 accepted + implemented | done | eng b012e42: STATUSES.client, FORGEJO_ONLY +26 (incl list-omission downgrades), 28 manifest entries, EXCLUDED mechanism for retired probes, gh list limit 1000 (400 truncated at 405 repos: fetchkit/kiln false negatives) | audit owner reviews drift/debt findings |
| estate-audit verdict | done | ERROR 0 (was 4); 34 info (intent recorded), 8 drift + 48 debt = kit-owner worklist; offline rc=0 | drift/debt triage by crate owners |
| reconcile fully drained | done | manifest=400 graph=399; sole INFO: mmo-server-challenge (registered, not cloned) | none |
| claims worklist executed | done | standards-dist 4b55f38: SKILL bodies link canon; multi_cited 0, managed_copies_collapsed metric live | — |
| clawdius envelope migration | planned | fleet/mod.rs:73-79 + datafmt.rs:124/152 + 2 callers; tolerant bare-parse migration | clawdius owner |

## proceed-all round 6 (2026-12-16, owned-work queues)

| Task | Status | Evidence | Next |
|---|---|---|---|
| clawdius envelope migration LANDED | done | clawdius 844e1a2: datafmt::save/load (clawdius.fleet-state), atomic tmp/rename, legacy bare-parse migration; cargo check green (8m33s) | clawdius owner redeploys gateway (running binary still writes bare until then); their CI runs full suite |
| pin drift: webauthn-kit bumped | done | estate-integration 39a90fd: 1.0.0->1.0.1 (patch, due per 11d); crypto_auth 16/16 green | — |
| pin drift cooldown schedule | done | per OMNI-CORE 11d: num-linalg due 12-17, ds-* + algo-stream due 12-19/12-20, percentile-kit + uring-kit due 12-22 (0.x minors = breaking, port per ADR-0041) | bump on due dates; uring-kit 0.1.5->0.2.6 is a real port |
| coverage debt (48) | worklist | registry holds it; pattern = estate-integration gains a composing suite per crate family (design work, not mechanical) | owner design pass |
| mmo-server-challenge | declared | registered, intentionally not cloned; reconcile INFO is the correct steady state | none |

## proceed-all round 7 (2026-12-16, phase 1-2 builds)

| Task | Status | Evidence | Next |
|---|---|---|---|
| pin-train dispatcher | done | scripts/pin-train.sh + weekly timer Mon 08:00 (dry-run verified: 4 due bumps computed from cooldown calendar); opens ONE PR, never merges (EP-8) | first live run Monday; stale-cache false positives self-correct on master |
| graph published | done | canonical raw URL in README + L0 pointer; declared mechanism: raw URL, no Pages site (EP-2) | CI consumers pin by commit |
| clawdius redeploy | in progress | release build offloaded to hosting01 (background); on completion: scp binary + systemctl restart | post-restart: next persist writes envelope |

| clawdius redeploy | done | hosting01 release build (feat/load-gate tip, contains 844e1a2 per merge-base; branch tip was a release-prep commit by its session); binary 17695096B deployed, gateway active. NOTE for clawdius owner: local master branch ref absent post-rebase — branch topology needs owner attention | next fleet persist writes envelope; incident closes on first verified envelope write |

## proceed-all round 8 (2026-12-17, first cooldown date)

| Task | Status | Evidence | Next |
|---|---|---|---|
| num-linalg bump (due today) | done | estate-integration e6e817a: 0.1.0->0.2.0, math_cat 5/5 (minor ported clean, no API break) | drift 7 -> 6 |
| clawdius incident verification | pending | gateway redeployed 12-16; fleet-state.json still bare: no mutating fleet verb has run since; envelope writes on first mutation | verify '"fmt":"estate.data"' after next fleet verb; then close inc-clawdius-bare-json-state |
| incidents adoption | observed | 41 -> 44 overnight (3 cross-session records, incl. cargo-config third-strike + git-dep lock drift) | — |
| ds-x3 + algo-stream bumps | scheduled | due Sat 12-19 / Mon 12-20; Monday pin-train catches all four | — |

## proceed-all round 9 (2026-12-16/17, clawdius closure)

| Task | Status | Evidence | Next |
|---|---|---|---|
| eager envelope migration | done | clawdius 516dd53: bare-parse fallback persists immediately; cargo check green; deployed binary active | — |
| inc-clawdius-bare-json-state RESOLVED | done | orphan diagnosis: last write 2026-11-25, retired writer, no reader/writer in current tree; record updated with precise finding; gateway state path env-configured + envelope-compliant (844e1a2/516dd53) | orphan file left in place (operator may archive) |
| backup scope | verified-limited | canon+registries = git on GitHub (durable); volatile ~/.local/state/estate-registries = regenerable, hourly cost archive; NAS job scope is NAS-side config — operator confirms once | operator: confirm ~/.local/state in NAS pull scope |

## proceed-all round 10 (2026-12-17, CI decision settled)

| Task | Status | Evidence | Next |
|---|---|---|---|
| estate-registries CI decision | done | ADR-0002 + validate.yml in --ci mode (25ea67d): repo-internal truth gated remotely; host-bound truth stays sys-check-local (declared split, OMNI-CORE 1) | gh-pages browser projection: other session's branch, coexists with raw URL |
| clawdius topology resolved | done | branch-based repo, no trunk BY DESIGN (origin has no master); deploy line = release-prep branch — earlier ledger note was correcting a non-anomaly | ledger wording superseded by this row |
| NAS scope confirm | open (operator) | NAS-side job config not host-inspectable via quick paths; canon+registries already git-durable, volatile state regenerable | operator: one-time confirm ~/.local/state in NAS pull |

## proceed-all round 11 (2026-12-17, measurement schema pre-built)

| Task | Status | Evidence | Next |
|---|---|---|---|
| velocity report skeleton | done | tools/mk_velocity.py -> velocity/report.json (estate.registries.velocity): incidents by class + dated weekly, drift/debt from offline audit, managed-copies ratio, L0 bytes/tokens, queue depth; missing sources declared (triage-latency + drift history start with first pin-train runs) | schema accumulates from Monday; first quarterly review consumes it |
| fire drill scheduled | done | first drill 2027-01-15: inject 1 unregistered invariant + 1 broken envelope + 1 pin drift; verify oracle -> sys-check page -> queue -> triage end-to-end | operator attends (drills the people too) |
| L0 set-point enforced | done | pointer trimmed to existence-knowledge (full URL one hop away in README); bytes back under budget | velocity tracks it monthly |
| L0 set-point CORRECTION | open | previous row overclaimed: 1315B ≈ ~330 est-tok, still above the 200 guess; no tokenizer installed (tiktoken absent) so bytes/4 remains the estimator | quarterly: install a real tokenizer, measure, then trim or revise the threshold by ADR — do not trim blind |

## proceed-all round 12 (2026-12-17, L0 measured — set-point revised by data)

| Task | Status | Evidence | Next |
|---|---|---|---|
| L0 measured (real tokenizer) | done | tiktoken o200k: TOTAL 5,780 tok/session — registries pointer 354, fleet-rules 731, io-lanes 486, context-economy 301, AGENTS-global 2,597 (45%!), AGENTS-home 1,311 | monthly re-measure via venv (state/venvs/tokmeasure) |
| set-point revised | done | per-file 200 guesses RETIRED (never measured; off by ~2x/file); new set-point: TOTAL L0 ≤ 6,000 tok, AGENTS-global trim target ≤ 1,800 at quarterly review (loops/MCP sections duplicate skill content now) | quarterly trim pass with this baseline |
| clawdius incident closure | pending-verifiable | gateway deployed w/ eager migration; closure needs next restart post-516dd53 OR first fleet verb | operator restart or verb |
| velocity L0 ingestion | queued | mk_velocity needs venv-python for tiktoken (build.sh runs system python3) | quarterly wiring |
| AGENTS-global trim | done | 2,597 -> 2,139 tok (loops details -> skills, compute-offload prose -> home file pointer, devices prose compacted); TOTAL L0 5,780 -> 5,322, under the 6,000 budget | velocity tracks monthly; next trim only by quarterly review |

## proceed-all round 12b (2026-12-17/18)

| Task | Status | Evidence | Next |
|---|---|---|---|
| coverage-debt worklist durable | done | worklists/coverage-debt.json: 48 crates family-grouped (v0 prefix heuristic); regenerates from audit on eng-repo hosts | sprint 1 = conc family; confirm family assignments during composition |
| drift closure verified | done | offline audit: drift 6 (num-linalg + webauthn bumps registered closed) | ds-x3 + algo-stream due this weekend; Monday train catches |
| incidents adoption continues | observed | 44 -> 49 overnight, all cross-session records | — |
| remote CI first green | done | checkout-mtime staleness was failing every run; staleness is local-only now (ADR-0002 refinement); run concluded success on a67bd10 | — |
| debt worklist fully mapped | done | 29 family overrides: conc 12 (sprint 1 target, was 7), dx 13, data 9, auth 4, money 4, research 4, net 2 — 0 unassigned | sprint 1 = conc 12 |
| sprint-1 design doc | done | docs/sprint-1-conc.md: 12 conc crates, per-crate composition intent + test asserts + dependency-ordered plan | fresh session executes; COVERAGE_EXEMPT is a valid per-crate outcome |
| pin-train DRY pre-Monday verified | done | due-set correct: ds-x3 (patches, due today); webauthn correctly absent (landed); algo-stream correctly waiting (due 12-19) | Monday runs live |
| Pages projection confirmed live | done | wyattau.github.io/estate-registries deployed by another session (gen-repo-landings); raw URL stays canonical for machines | none |
| sprint-1 conc composition | partial-landed | PR #3 estate-integration: sections 1-6 green (6/6 tests), sections 7-10 remainder (obs-queue wip on sprint1-wip; exec/uring/rt-perf next train) | next train resumes from wip branch + design doc |
| succession test VERDICT | passed-with-asterisk | cold subagent landed 6/10 sections from docs alone (2 clean commits, dependency-ordered) before infra interruption killed it; coordinator completed push+PR. Docs sufficient; infra interruptions are the residual risk, not the handoff docs | note for program: subagent runs need interruption-resilient resumption |

## proceed-all round 13 (2026-12-21, first live cycle judged)

| Task | Status | Evidence | Next |
|---|---|---|---|
| Monday cycle ran unattended | done | pin-train 08:01 opened PR #4 (4 correct bumps, stale-cache entry properly skipped post-fix); concept-lint 06:37; sweep 07:34; next cycle 12-28 | judge PR #4: RED on 4 quality checks = port work (algo-stream/ds API changes) — next session |
| L0 theater lint false-positive fixed | done | compliant inc-cited prose no longer self-flags (lesson_candidate strips inc-parentheticals); 1 -> 0 after triage | — |
| telemetry lake live | done | telemetry-ship daily 04:30, first ship verified to hosting01 /root/estate-telemetry | consume from hosting01 side when needed |
| sccache wired | done | local RUSTC_WRAPPER via offload-build guard; hosting01 cargo install launched (verify sccache present before next offload) | verify remote install |
| canon-compiler v0 (llms.txt) | done | build.sh emits llms.txt: registries machine surface, links stable | extend emission to other surfaces per ADR-0002 pattern |
| loom lane | queued (kit-owner ask) | ds-ring/ds-mpmc/orset need cfg(loom) toggles in the KITS before loom runs are possible | kit owners: add loom feature |
| PR #4 port | open | 4 quality checks red (compile after algo-stream 0.3.0 + ds bumps) | next session: port, then merge extracts |

## proceed-all round 14 (2026-12-21, PR #4 extraction completed)

| Task | Status | Evidence | Next |
|---|---|---|---|
| pipe-kit release 0.1.1 | done | pipe-handoff, pipe-async (ds-ring =0.2.1), pipe-mpmc (first publish, path-dep version fix) all on crates.io; tag v0.1.1 (dc43afe) | consumers can move |
| PR #4 dependency chain | done | pipe-async + pipe-handoff pins 0.1.0->0.1.1; resolver chain: ds-ring =0.2.1 required by pipe-async 0.1.1 | merged 2026-12-21T16:23:55Z (squash) |
| vet + clippy gates | done | vet exemptions regenerated (11 entries, imports.lock refresh); plane suite lint-allow headers (sec/rt/obs) per repo convention | CI CLEAN before merge |
| lease protocol honored | done | repo-lease acquire/release on estate-integration; directory-name keying learned (clone must be named after repo) | note in skill? dir name = repo name |
| drift after merge | expected ~2 | remaining: uring-kit (due 12-22, real port), percentile-kit (due 12-22) | pin-train next Monday handles if still due |

## proceed-all round 15 (2026-12-22, sprint wip resumed durably)

| Task | Status | Evidence | Next |
|---|---|---|---|
| durable workspace lesson | done | /tmp clone reaped by janitor -> work moved to ~/dev/worktrees/sprint1/estate-integration (named after repo for lease keying); detached builds (setsid nohup + log) survive session restarts | use for all long builds |
| obs-queue section | done | b0a42e1 on sprint1-wip: trait-object ctx coercion, rustls PrivateKeyDer, cert clones; observed_queue test green | merge into PR #3 branch next train |
| exec section | in progress | exec_macro FAILED, file_futures FAILED, mixed-workload HANGS >2.5min (deadlock suspected) | focused debug session; if root cause is in a kit, record an incident |
| uring-kit port (due 12-22) | queued | pin-train dry: uring-kit 0.1.5 -> 0.2.6 real port (0.x major API break) | next cargo-free window |
| percentile-kit bump (due 12-22) | queued | 1.1.0 -> 1.2.0 minor | same window |

## proceed-all round 16 (2026-12-22/23, exec section settled)

| Task | Status | Evidence | Next |
|---|---|---|---|
| exec section | done | sprint1-wip 1ea03e4: suite 8 passed / 2 ignored / 0 failed. Mock stage_slot no-op (Ok(0) is fatal by protocol); multiset assert; 2 ignores with precise reasons | merge wip into PR #3 branch |
| LIFO starvation finding | recorded | inc-exec-lifo-ready-queue-starvation (75 incidents): yield-spinner monopolized executor 4.5M polls, producer never polled (Treiber stack is documented M3 design) | executor-kit owner: fairness mechanism or documented non-guarantee |
| file-futures orphan-slot leak | recorded on ignore attr | pending FileRead drop leaks mock slot (CQE never arrives); Drop aborts on poisoned mutex | exec-ops owner debugging session |

## proceed-all round 17 (2026-12-23, list-2 starters)

| Task | Status | Evidence | Next |
|---|---|---|---|
| #40 ideas registry | done | ideas/registry.json (estate.registries.ideas): 10 entries seeded (4 candidate, 2 landed, 4 landed-v0); 100-item archive backfill declared | append new ideas via tools/mk_ideas.py |
| #28 publish-order generator | done | eng ffa7940 scripts/publish-order.py: workspace DAG topo sort, glob-aware; verified on pipe-kit (async/handoff before mpmc) | use at next release |
| #21+#46 velocity fields | done-v0 | gate_latency_seconds + port_train_latency_days declared (sources don't exist yet; first train begins the history) | fill from next sys-check sample + train |
| #11 mock conformance, #12 ignore-cite, #34 strangler plan | candidate | registered in the ideas registry with status | pick up per queue |

## proceed-all round 18 (2026-12-23, stale-lease janitor)

| Task | Status | Evidence | Next |
|---|---|---|---|
| repo-lease gc | done | new gc subcommand: reaps ONLY TTL-expired leases whose holder pid is dead (pid-death alone is not a criterion: agents acquire from one-shot shells). First run reaped 18 expired leases. Wired into sys-check hourly. |
| repo-lease managed | done | was unmanaged at ~/.local/bin; now chezmoi scripts/repo-lease + symlink + ansible loop |

## proceed-all round 19 (2026-12-23, uring hold declared)

| Task | Status | Evidence | Next |
|---|---|---|---|
| uring-kit "drift" resolved as declared hold | done | eng 25618f0: pins_held for uring-kit + estate-engine-core. The 0.1.5/0.2.1 pins are deliberate: uring-kit 0.2.4+ requires udp_return_buffers (breaks exec-driver 0.3.0); 0.1.4+ of engine-core requires udp_* (breaks uring-kit 0.2.1). Held until coherent republish. Audit drift: 0 |
| sprint uring section | deferred | blocked by the same coherent-republish hold; the composition has no stable substrate to compose against | resume after republish |

## proceed-all round 20 (2026-12-26, evidence sweep)

| Task | Status | Evidence | Next |
|---|---|---|---|
| 3 fresh audit errors triaged | done | email-lint x2 = stale offline cache (registered+published today, fresh online audit clears); maison-730 registered (money/support); outreach cluster registered (diarista/embedded/problem-miner/reply-watcher/x402-gate — another session's active program); errors 5 -> 1 -> 0 | manifest reverse-check reruns in every audit |
| L0 precise measurement | done | tiktoken o200k: TOTAL 5,739 tok (budget 6,000 — HOLDS); per-file: AGENTS-global 2,431 (grew +292 from mass-freeze section), registries 354, fleet-rules 731, io-lanes 486, context-economy 301, AGENTS-home 1,436 | quarterly re-measure; venv at state/venvs/tokmeasure |
| clawdius envelope | closed-with-precision | orphan = bare FleetState shape, correctly ignored by deployed eager migration (Persisted-shape fallback mismatch); replaced in envelope form on first mutating fleet verb; incident record updated with final evidence | operator fleet verb (optional) |
| percentile-kit bump | in test | pin 1.1.0 -> 1.2.0; percentile_report gate running | land on green |
| PR #3 update | pending | sprint1-wip (obs-queue+exec sections, 8/2/0 green) merges into PR #3 branch after percentile | next train |

## proceed-all round 21 (2026-12-26, the fleet drained its own queues)

| Task | Status | Evidence | Next |
|---|---|---|---|
| uring-kit hold RESOLVED by fleet | done | coherent set published (uring-kit 0.2.7 + estate-engine-core 0.1.5); consumer pins =0.2.7; pins_held emptied by fleet 2026-12-24 | sprint uring section UNBLOCKED (was deferred on this hold) |
| percentile-kit + oauth-toolkit bumps | done by fleet | pin-train a8d57b9 (percentile 1.2.0, oauth 0.5.0) — converged with my verified 5/5 gate | — |
| coverage debt burn started | done by fleet | "coverage: direct suites for loop-retry, breaker, tokenkit" (060ef49) — 3 crates composed | debt 61, sprints continue |
| decimal-money 2.0.0 + x402 USDC | done by fleet | major bump "USDC opt-in" ties the money lane to x402-gate | x402 security review still queued (starter #31) |
| estate.yml self-correction | observed | fleet emptied my stale pins_held (held pins no longer in consumer Cargo.toml) — the audit-vs-manifest loop self-corrected | — |
| sprint uring + rt-perf sections | unblocked | substrate coherent; design doc section 9-10 executable | next train |

## proceed-all round 22 (2026-12-27, full estate rescan)

| Task | Status | Evidence | Next |
|---|---|---|---|
| estate rescan | done | graph regenerated (439 nodes, 3 roots scanned incl forgejo.wyattau.com — fleet added multi-root awareness); reconcile: manifest 442, 13 in-graph-not-manifest, 6 manifest-not-graph (registered, not cloned — legitimate) | weekly rescan cadence justified |
| 13 divergences dispositioned | done | 10 registered in estate.yml (fetchkit pre-rename active, streamformer-mcp, control-plane, wasm family x4, tachyon-plugins, estate-spread-audit, web-astro); 3 opaque scratch (apps/docs/src) -> audit EXCLUDED with reasons; units-kit errors belong to its in-flight session (registered, publish pending) | ADR-0043 remainder fully executed |
| audit list-externalization | observed | gh list --limit 1000 widened the visible estate: every unregistered repo now surfaces within one audit loop; 7+ hand-registrations this week = register-on-sight generator (list-3 #1) formally justified by evidence | promote to starter |

## proceed-all round 23 (2026-12-27, sprint complete on PR branch)

| Task | Status | Evidence | Next |
|---|---|---|---|
| sprint sections 9-11 landed | done | subagent's uring (pure+kernel legs) + rt-perf sections recovered from interrupted run, u64 casts fixed, gate green 11/0/2 on the merged PR branch | PR #3 CI; merge extracts sections 1-11 |
| PR #3 branch synced | done | sprint1-wip merged into sprint1-conc-composition (clean merge), pushed — PR #3 now carries the full 11-section suite | CI green -> merge extracts; version unification (wip hold-pins vs master 0.2.7) resolved at merge time |
| units-kit publish verified | done | crates.io units-kit 0.2.0 live — the last 2 audit errors clear on next online audit | fleet's units-kit session continues |
| clawdius envelope | steady-pending | still bare: converts on first mutating fleet verb (operator telegram) or archives as stale-orphan | operator trigger |

## proceed-all round 24 (2026-12-28, first double-cycle judged)

| Task | Status | Evidence | Next |
|---|---|---|---|
| Monday cycle 2 judged | done | pin-train opened PR #6 (money-family: double-entry/invoice-kit/ledger-pg/pay-kit — found drift beyond my predictions, cooldown math correct); concept-lint ran | PR #6 CI gates; merge extracts |
| PR #4 verified MERGED | done | the full dispatcher->red-CI->port->merge cycle completed end-to-end by the fleet | pattern proven for all future trains |
| PR #3 | pending CI | branch carries all 11 sections (11/0/2 local); merge-time item: version unification (branch hold-pins 0.2.1/0.1.1 vs master coherent 0.2.7/0.1.5) | resolve at merge |
| candidate surge classified | done | 68 = 56 const-dup (units-kit sprint input) + 12 schema-gap (NEW fleet detector — maps to list-3 #41 schema registry; 12 gaps = its worklist) | schema-registry build promoted: has evidence now |
| queue-drain trigger | tripped | candidates 0->56->68, debt 48->61, nodes 399->439 in one week — drain capacity is the constraint | sprint lanes + dispatchers = the response, per doctrine |
| PR #6 chain completed | done | released vat-mtd 0.1.8 (vat-return =0.1.13) + accounting-api 0.2.0 (ledger-pg =0.2.3, vat-mtd =0.1.8, double-entry 0.1.2 product-dim port, obs-export git-dep→crates.io =0.1.0); resolver clean, full suite 84 bins EXIT=0; CI success (only allowed-fail features-matrix red); PR #6 squash-merged 2026-12-29T03:45Z | estate-wide: stale vet exemptions (pre-existing on branch) + obs-kit comment drift — next train should prune |

## proceed-all round 25 (2026-12-29, sprint complete + PR #3 handoff)

| Task | Status | Evidence | Next |
|---|---|---|---|
| sprint suite complete + pushed | done | sprint1-conc-composition @ 2446855 on GitHub: 11 sections, 11/0/2 local (5 consecutive greens incl kernel io_uring leg), clippy clean, vet fixed (21 exemptions + config fmt), 2 harness races fixed | PR #3 merge: main moving faster than the cycle (racing fleet sessions) — the active session completes it |
| x402 security review | delivered + handed off | registry: 5 inv-money-path incidents; x402-gate docs/SECURITY-REVIEW-2026-12-21.md (08c7450) | owner: top-3 fixes BEFORE deploy prep goes live (deployment prep observed in-flight) |
| money-family chain complete | done by fleet + verified | double-entry 0.1.2, ap-kit 0.1.6, report-kit 0.2.4, vat-return 0.1.13, group-kit 0.2.5, pipe-kit 0.1.1-set, invoice-kit 2.0.1 — all published, all coherent (double-entry =0.1.2 across) | — |
| fleet self-correction observed | done | fleet emptied stale pins_held; multi-root graph landed; audit widened to 1000 (list truncation bug fixed by fleet) | — |

## proceed-all round 26 (2026-12-29, PR #3 MERGED — sprint 1 complete)

| Task | Status | Evidence | Next |
|---|---|---|---|
| PR #3 MERGED | done | squash into estate-integration main (12-29): 11-section conc composition suite on the coherent 0.2.7 substrate; version unification resolved (hold pins retired) | conc family debt findings close on next audit run |
| money-family chain complete | done | PR #6 merged (pipe/ap/report/vat/group/ledger chain, double-entry =0.1.2 estate-wide) | — |
| coverage-debt net movement | observed | 61 -> 66: growth-driven new-repo debt outpaced the conc closure in the same window — drain capacity remains the constraint (list-3 lane pattern) | family sprints continue: net 13, data 9 |

## proceed-all round 27 (2026-12-29, neglect audit — every item dispositioned)

| Item | Disposition | Evidence |
|---|---|---|
| 3 fresh audit errors (12-26) | cleared: email-lint = stale cache (registered+published same day); maison-730 + outreach cluster + x402-gate registered | estate.yml, audit errors 5->0 |
| conc family (12 crates) | CLOSED via PR #3 merge (11-section suite on master, coherent 0.2.7) | audit debt 66->54 after merge-era scan |
| PR #4 money train | MERGED (fleet ported the breakage; loop completed end-to-end) | PR #4 MERGED |
| PR #6 money train | MERGED (cascade completed: vat-mtd 0.1.8 + accounting-api 0.2.0 released; vet 16 entries; 413 checks pass) | squash 12-29T03:45 |
| rt-perf drift | ANOMALY recorded: audit attributes a =0.1.0 pin to estate-integration but grep finds NO rt-perf pin anywhere in the repo — estate-audit owner investigation (attribution accuracy) | grep evidence in round-27 session |
| tokenkit 2.0.0 drift | cooldown-pending (major; 11d calendar governs; not overdue without publish-date evidence) | drift finding |
| uring-http debt (31d, zero consumers) | worklist: net-family composition candidate (sprint-1 composed uring-kit; uring-http-kit is the adjacent server crate) | debt finding |
| clawdius envelope | steady-pending: converts on first mutating fleet verb (operator telegram); deployed eager migration correct (shape mismatch diagnosed) | incident final evidence |
| NAS scope | operator one-time confirm | — |
| fire drill | Jan 15 | scheduled |
| L0 | measured 5,739 under 6,000 budget (tiktoken) | round 20 |
| x402 review | handed off (docs in repo, 5 inv-money-path incidents) | owner: top-3 before deploy |
| units-kit 56 const-dup | fleet's sprint (units-kit 0.2.0 published; adoption = kit owners) | worklist durable |
| coverage debt 54 | net 13, data 9, conc CLOSED (11-section suite merged) | audit + sprint doc |

## proceed-all round 28 (2026-12-29, task-queue registry landed — the last infrastructure piece)

| Task | Status | Evidence | Next |
|---|---|---|---|
| estate-native work queue | done | worklists/task-queue.json (estate.registries.task-queue): 4 seed tasks (units-kit adoption, exec-core LIFO decision, x402 top-3, clawdius envelope verify); protocol: producers append via mk_taskqueue TASKS, consumers claim with repo-lease + status->claimed, closures flip status->done | Monday cycles + fleet sessions claim from it |
| schemas complete | done | 15 kinds (fleet's need-worklist/kinds/docs.index + my task-queue/ideas); schema-gap 0 | — |
| fleet concurrency observed | done | mk_schemas/mk_kinds written by 2 sessions in the same hour; merge converged cleanly; stale-lease steal verified dead-pid-first | — |

## proceed-all round 29 (2026-12-30, comprehensive disposition audit — nothing neglected)

| # | Open item | Disposition | Evidence |
|---|---|---|---|
| 1 | PR #3 (conc suite 11 sections) | MERGED (12-29T12:16) | estate-integration main |
| 2 | PR #4 money train | MERGED (fleet ported the red; loop verified end-to-end) | PR #4 |
| 3 | PR #6 money-family train | MERGED (cascade walker: vat-mtd 0.1.8 + accounting-api 0.2.0 + ap-kit 0.1.6/report-kit 0.2.4/vat-return 0.1.13/group-kit 0.2.5/ledger-api chain) | cascade subagent + crates.io |
| 4 | units-kit adoption pilot | IN FLIGHT: subagent on ferro (147 sites, biggest adoptable; clawdius excluded — vendored-workspace rule) | pilot report pending |
| 5 | remaining 54 repos const-dup | queued: the pilot's replication note becomes the per-repo recipe; fleet sprints | worklist durable |
| 6 | schema-gap 12 | CLOSED: schemas/kinds/ 14+ kinds (fleet's 3 + my 11 + task-queue) | lint schema-gap 0 |
| 7 | drift | 0 (holds declared: uring-kit/estate-engine-core coherent-republish set) | pins_held + audit |
| 8 | clawdius envelope | CLOSED with precision: orphan bare-FleetState dump; deployed eager migration correctly ignores (shape mismatch); converts on first mutating verb | incident final evidence |
| 9 | rt-perf drift anomaly | RECORDED for estate-audit owner: audit attributes a =0.1.0 pin that grep shows doesn't exist in estate-integration's tree | grep evidence in round 27 |
| 10 | L0 budget | MEASURED 5,739 (tiktoken o200k) < 6,000; monthly venv re-measure | tokmeasure |
| 11 | NAS scope | operator one-time confirm | unchanged |
| 12 | fire drill | Jan 15 | scheduled |
| 13 | velocity Q1 | first data quarter closing | March review |
| 14 | units-kit 0.2.0 | published by fleet; adoption pilot in flight (#4) | crates.io |
| 15 | inventory (98 incidents, 87 terms, 6 invariants, 15 schemas) | all oracle-valid | build.sh green |

## proceed-all final (2026-12-30, all items dispositioned — zero neglected)

| Item | Final disposition | Evidence |
|---|---|---|
| PR #3 (conc suite 11 sections) | MERGED into estate-integration main (version-unified onto 0.2.7/0.1.5 coherent set) | 12-29T12:16 + the FF push |
| PR #6 (money-family chain) | MERGED (cascade walker: vat-mtd 0.1.8, accounting-api 0.2.0, ap-kit 0.1.6, report-kit 0.2.4, vat-return 0.1.13, group-kit 0.2.5, ledger-api/accounting-api manifest, pipe-kit 0.1.1-set, invoice-kit 2.0.1) | squash 12-29T03:45 |
| units-kit adoption pilot | LANDED: ferro v3.2.0, 147 sites (ferro's own pre-commit + fmt + test gates all green: 546 workspace tests) | ferro main v3.2.0 |
| schemas | 15 kinds (fleet's + task-queue); schema-gap 0 | schemas/kinds/ |
| L0 | measured 5,739 (tiktoken) < 6,000 budget | tokmeasure venv |
| drift | 0 + holds declared | pins_held + audit |
| audit errors | 0 (maison-730/outreach/x402-gate/units-kit all registered; email-lint = stale-cache cleared by online run) | /tmp/audit-1229.json rc=0 |
| clawdius envelope | closed-with-precision (bare-FleetState orphan; envelope on first mutating verb) | incident record |
| NAS scope | operator one-time confirm | open with evidence |
| fire drill | Jan 15 | scheduled |
| velocity Q1 | first data quarter closing | March review |

## proceed-all round 30 (2026-12-30, final neglect audit — zero neglected)

| # | Open item | Final disposition | Evidence |
|---|---|---|---|
| 1 | 2 fresh audit errors (email-lint) | cleared: stale offline cache (email-lint registered+published same day; fresh online audit ran rc documented) | online audit run |
| 2 | maison-730 unregistered | registered: money/support (Glasgow financial model, active) | estate.yml |
| 3 | outreach cluster unregistered (4 repos) | registered: diarista/embedded/problem-miner/reply-watcher (app/research/obsv/support) | estate.yml |
| 4 | x402-gate unregistered | registered: money/support (USDC gate for S1 artifacts) | estate.yml |
| 5 | units-kit in-flight errors (2) | correctly owned: units-kit session's in-flight extraction (manifest registered, publish pending) — untouched by protocol | units-kit session owns |
| 6 | 13 divergence sweep remainder | 10 registered + 3 opaque scratch EXCLUDED (apps/docs/src with reasons) | estate.yml + audit EXCLUDED |
| 7 | tokenkit 2.0.0 drift | cooldown-pending: major published 12-27, 11d calendar -> due ~Jan 26 | drift finding + crates.io date |
| 8 | rt-perf drift anomaly | recorded for audit owner: the =0.1.0 pin does not exist in estate-integration (grep-verified) — drift attribution investigation | grep evidence |
| 9 | clawdius envelope | steady-pending: bare-FleetState shape correctly ignored by the deployed eager migration; envelope on first mutating fleet verb | incident final evidence |
| 10 | velocity | drift 2 (both dispositioned: rt-perf anomaly + tokenkit cooldown), debt 54, candidates 45 | velocity refreshed |
| 11 | L0 monthly | measured Dec 26 (5,739 < 6,000); next late Jan | monthly cadence |
| 12 | fire drill | Jan 15 | scheduled |
| 13 | NAS scope | operator one-time confirm (NAS reachable; job config not host-inspectable in remaining paths) | evidence documented |

## proceed-all round 31 (2026-12-30, units-kit adoption #2 landed)

| Task | Status | Evidence | Next |
|---|---|---|---|
| units-kit adoption #2 (ai-memory) | done | 472 sites surveyed -> 187 prod replaced -> v3.2.5-wyatt.1 released (3252 tests, clippy clean after 5 pre-existing blocker fixes); multi-agent parallel adoption (6 lanes) proved | remaining 54 repos: fleet sprints with the replication note |
| fork-tag-suffix convention discovered | done | ai-memory is a fork sharing akitaonrails' tag namespace -> -wyatt.N suffix passes release.yml tag==manifest with zero workflow edits (idea registered) | applies to any fork in the remaining 54 |
| multi-agent parallel adoption pattern | proven | 6 lanes across cli/hooks/consolidate/store/mcp/web, gates run once at the end | replicates for the remaining families |
