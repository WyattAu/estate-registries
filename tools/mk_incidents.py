#!/usr/bin/env python3
"""Incident registry generator (EP-4, EP-5).

The embedded INCIDENTS list is the single source of truth. Outputs:
  incidents/records/<id>.md   human-readable record (generated)
  incidents/aggregate.json    estate.data v1 aggregate (generated)
Edit the list, never the outputs. Evidence must be `path:line` (or bare
path) that exists at validation time (tools/validate.py).
"""
import json
import os
import sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

AGENTS_GLOBAL = os.path.expanduser("~/.config/opencode/AGENTS.md")
AGENTS_HOME = os.path.expanduser("~/AGENTS.md")
FLEET_RULES = os.path.expanduser("~/.config/opencode/instructions/fleet-rules.md")
SYS_CHECK = os.path.expanduser("~/.local/share/chezmoi/scripts/sys-check")

# invariant vocabulary (EP-4, registered in policy/EXTRACTION-POLICY.md):
# config-single-source | tooling-reality | fleet-sync | target-hygiene |
# envelope | money-path
INCIDENTS = [
    # 2026-12-27, crawlkit run-trace landing (modularity push round 3):
    # the run-trace emission commit (22addf7d) was pushed with a message
    # claiming "clippy lib+bins 0 errors" while the verification log
    # (/tmp/opencode/ck-det.log) contained 2 E0308 errors in the same
    # bin — the scan accumulator assigned a DateTime into an Instant.
    # The claim was asserted from the intent to run the gate, not from
    # reading the gate's output; main's cli bin was uncompilable for
    # one commit. Caught one commit later when the detectors commit's
    # own clippy surfaced the same errors.
    dict(id="inc-gate-claim-cited-unread-log", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="the follow-up commit's clippy surfaced the same E0308s the earlier claim said were absent; grepping the cited log file showed the errors the claim denied",
         rule="A gate claim in a commit message must cite a log path written AFTER the code it verifies, and the claimant must have read the error count from that log. Intent to run a gate is not a gate result; --no-verify commits double the duty (verify locally, cite the log) because no hook will catch them.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/crawlkit/crates/crawlkit/src/cli/crawl.rs:652", "/home/wyatt/dev/src/github.com/WyattAu/estate-registries/incidents/evidence/inc-gate-claim-cited-unread-log-ck-det.excerpt.txt"]),
    # 2026-12-27, fundamentals census (modularity push): the census
    # grepped repo NAMES for layer vocabulary ("unit|stat|prob|uncert")
    # and concluded "percentile duplication in four repos, no home
    # crate" — then stats-kit shipped a type-7 quantile module. Hours
    # later the first consumer integration surfaced percentile-kit
    # (published 2026-12-15, consumed by crawlkit-budget-check, active
    # through 2026-12-24): a live estate home for nearest-rank
    # percentile work that the census never saw. stats-kit's quantile
    # turned out to be a DIFFERENT definition (type-7 interpolation)
    # rather than a duplicate, so the repair was boundary documentation,
    # not retraction — but the miss was real: census by name-grep alone
    # undercounts the estate's own surfaces.
    dict(id="inc-census-name-grep-missed-percentile-kit", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="first-consumer integration reached for the percentile surface and the estate home was found by accident (crawlkit-budget-check's percentile-kit link), not by the census that justified the new crate",
         rule="Estate census searches must span FUNCTION vocabulary (rg for the API surface: percentile|quantile|nearest_rank|estimator names), not just repo-name substrings, and must diff the new artifact against every search hit before declaring a gap. Name greps miss live crates whose names differ from their domain (percentile-kit has no 'stat' in its name).",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/crawlkit/crates/crawlkit-budget-check/src/main.rs:12", "/home/wyatt/dev/src/github.com/WyattAu/percentile-kit/src/lib.rs:51", "/home/wyatt/dev/src/github.com/WyattAu/stats-kit/crates/stats-kit/src/quantile.rs:12"]),
    # 2026-12-27, omniosk B2 gate: every persist cycle reported diag 0xB8
    # ("all sectors written AND verified") and a tick count, yet a
    # boundary-safe whole-disk search of the 256 GB SN720 found ZERO
    # OMPERSIST/OMTICK/OMNVMEOK magics, and LBA 1 still held "EFI PART"
    # although the init smoke test wrote a pattern to LBA 1 on every run.
    # Root cause: the driver never issued NVMe FLUSH — the drive's volatile
    # write cache accepted every write, answered the read-back verify from
    # cache (honest-pass, media-never), and the post-run reboot discarded
    # everything. The scan/parse evidence that DID look real was cache-
    # consistent, which made the failure invisible from inside the kernel.
    dict(id="inc-nvme-volatile-cache-ghost-verify", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="a write-then-read-back verify passes but an offline whole-device search finds none of the written magic bytes; metadata sectors unchanged after runs that 'verified' writes to them",
         rule="A block driver's read-back verify is only as durable as the flush behind it: consumer NVMe drives answer reads from a volatile write cache, so write->read->compare passes while nothing reaches NAND, and a reset discards it all. Every persist path must issue FLUSH (opcode 0x00) BEFORE its verify (making the read-back a media check, not a cache check); smoke tests must never target metadata sectors (LBA 1 = the GPT header) that any later flush would commit garbage over.",
         evidence=["~/dev/src/github.com/WyattAu/os-core/kernels/omniosk-kernel/src/nvme.rs",
                   "~/dev/src/github.com/WyattAu/os-core/docs/goals/roadmap-5y-sprints.md",
                   "~/dev/src/github.com/WyattAu/os-core/kernels/omniosk-kernel/src/main.rs"]),
    # 2026-12-27 ~05:18, hosting01 (R730 PVE) rebooted unexplained: found at
    # "up 2 min, load 6.94" while investigating why the x402-gate docker
    # build died mid-run. services01 (VM 165) and docker01/tenant VMs were
    # unreachable (100% packet loss) during the reboot; forgejo + traefik +
    # monitoring + the whole /opt/stacks estate went down with the host.
    # VMs autostarted with the boot storm; staged deploy state (keys,
    # gate.toml, repo rsync) survived on the VM disk. Cause of the reboot
    # was not determined from this workstation (host was already back up;
    # no console/journal access taken).
    dict(id="inc-hosting01-unexplained-reboot", date="2026-12-27",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="a fleet host stops answering entirely (100% packet loss, 'no route to host') while same-zone neighbors still ping; on recovery the host reports a fresh uptime matching the outage window",
         rule="When a fleet host flaps, check uptime FIRST before diagnosing the workload: a fresh boot explains every downstream symptom at once. Work running on that host (builds, deploys) must be assumed dead and re-run only after the boot storm settles (load falling); staged on-disk state survives, in-flight processes do not.",
         evidence=["~/dev/src/github.com/WyattAu/need-radar/notes/monetization-pipeline/LEDGER.md",
                   "~/.config/opencode/AGENTS.md"],
         # 2026-12-27 follow-up: the reboot is RECURRING (last -x: crashes
         # Dec 22, Dec 25, Dec 27 00:39 + 05:18 — ~48h cadence) and the
         # trade-tester fleet already treats it as expected: its Dec-26
         # 'reboot-storm migration' (gen_recorder_units.py) compiled the
         # supervisor while-loops into boot-enabled units specifically
         # because reboots happen. Root-cause ownership sits with the
         # trade-tester domain, not this pipeline; the pipeline's own
         # exposure is only deploy-time (re-run after boot storm settles).
         ),
    # 2026-12-21/22, QuestHive gates: RUSTC_WRAPPER=distcc on the workstation
    # poisoned the shared cargo target dir twice - builds failed with
    # "extern location for tungstenite does not exist ... /build/.../out/
    # libtungstenite-*.rmeta" and "can't find crate" for hkdf/hmac, while the
    # same source built green elsewhere. Rebuilding with DISTCC_DISABLE=1 (or
    # a per-repo target shard) was clean; the artifacts were stale/missing,
    # not the code.
    dict(id="inc-distcc-rmeta-poison", date="2026-12-22",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="cargo check fails with missing extern rmeta / can't find crate for a dependency that is present in the lock, and the same tree builds green with distcc disabled",
         rule="A shared cargo target dir plus a compiler wrapper (distcc) can poison incremental artifacts: on a build failure naming a MISSING rmeta for an unrelated crate, retry with DISTCC_DISABLE=1 (or cargo clean -p <crate>) before debugging code; per-repo target shards bound the blast radius.",
         evidence=["~/dev/src/forgejo.wyattau.com/QuestHive/QuestHive/QuestHive/.githooks/pre-push",
                   "~/.local/share/chezmoi/private_dot_config/environment.d/rust-distcc.conf"]),
    # 2026-12-21, mmo-server-challenge spans debug: three sessions were spent
    # debugging a diagnostic rig whose binary predated the fix under test.
    # The count-field fix had shipped and CI was green, but the rig's copied
    # binary (mtime 11:31) predated the fix build (11:38) - every capture,
    # conformance run, and "frame walk breaks" conclusion analyzed the OLD
    # code's output. The documented marker check existed and was not run.
    dict(id="inc-diagnostic-stale-binary", date="2026-12-21",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="wire captures decoded frames the current source cannot produce (op 0x87 where the code pushes 0x82); md5 of the rig binary differed from the fresh build",
         rule="A diagnostic that runs a copied binary must verify freshness FIRST (mtime or md5 vs the build, or an embedded marker string) before any result is interpreted; stale-binary output is evidence about the old code, not the new one, and debugging it wastes whole sessions.",
         evidence=["~/dev/src/arjaythedev/LEDGER.md",
                   "~/dev/src/arjaythedev/mmo-server-challenge/submissions/tidepool-uring-WyattAu/crates/server/src/udp.rs"]),
    # 2026-12-17: a fresh resolution of the published uring-kit 0.2.x fails.
    # Its Cargo.toml says estate-engine-core = "0.1.2" (caret), so a new
    # lock picks 0.1.4, whose Engine trait REQUIRES udp_bind/udp_send_to/
    # udp_return_buffers - which uring-kit's engines do not implement
    # (E0046). uring-kit's own CI stays green because its committed lock
    # pins 0.1.2 and a [patch.crates-io] path overrides it locally.
    dict(id="inc-uring-kit-engine-core-drift", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="building any consumer against fresh registry resolution fails in uring-kit with E0046 (missing udp trait items); the same repo builds green in its own CI with its lock",
         rule="A committed lock plus a path patch hides registry drift: test one fresh resolution (no lock) before releasing a dependency-chain crate, and treat required trait methods as breaking for every downstream implementor.",
         evidence=["~/dev/src/github.com/WyattAu/uring-kit/Cargo.toml",
                   "~/dev/src/github.com/WyattAu/engine-core/src/engine.rs"]),
    # 2026-12-14, EvergeenShims/aether-core: three link/build failures in one
    # day from several crypto implementations coexisting in one graph.
    dict(id="inc-mixed-crypto-providers-shadow-libcrypto", date="2026-12-14",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="rust-lld undefined symbol PEM_write_bio_ECPrivateKey (also EC_KEY_get0_public_key) while linking an openssl-using crate in a workspace that also carried aws-lc-rs via rustls",
         rule="One crypto provider per workspace: rustls uses ring by default; feature-gate openssl-using deps out of the default graph. aws-lc-sys ships a static libcrypto.a that shadows the system one; nm shows the system lib exports the symbol and aws-lc's does not. Link-order flags are a workaround, not a fix.",
         evidence=["~/dev/src/github.com/WyattAu/engineering-standards/PITFALLS.md",
                   "~/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0033-one-crypto-provider-ring-default.md"]),
    # 2026-12-14, workstation: Arch upgraded to OpenSSL 4 on 2026-12-01 and
    # openssl-sys releases that predate 4.x abort at build time.
    dict(id="inc-openssl4-breaks-openssl-sys", date="2026-12-14",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="openssl-sys build script aborts: only compatible with OpenSSL 1.0.2..1.1.1 or 3, but version 4_1_1 was found; /usr/lib/libcrypto.so -> libcrypto.so.4",
         rule="Workstation-only mismatch (runners have OpenSSL 3). Keep openssl out of default graphs; for unavoidable deps use the pinned OpenSSL 3 devshell (nix develop ~/.local/share/chezmoi#openssl3) or an ossl400-aware openssl-sys. Never downgrade the system OpenSSL.",
         evidence=["~/dev/src/github.com/WyattAu/engineering-standards/PITFALLS.md",
                   "/usr/lib/pkgconfig/openssl.pc"]),
    # 2026-12-16, homebite engine bump v1.62.7 -> v1.114.10: two lockfile
    # drifts only visible when building the engine FROM A GIT DEP. First,
    # cargo's MSRV-aware resolver (workspace rust-version 1.85) held the
    # AWS SDK family at an incoherent half-old set: aws-config compiled
    # against aws-smithy-schema 0.2.1 while aws-smithy-runtime needed
    # 1.2.0 - an E0308 inside aws-config, not in homebite's code. Second,
    # after aligning that family, rmcp-macros resolved to 3.15.0 while the
    # engine exact-pins rmcp =3.9.0: the newer macro emits a reject_cursor
    # call the 3.9.0 core does not have. The engine's own CI is green in
    # both cases because its Cargo.lock carries the matching versions.
    dict(id="inc-git-dep-lock-drift", date="2026-12-16",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="a git-dependency consumer fails compiling the DEPENDENCY's own crates (not the consumer's code), cargo tree shows two majors of one crate family, and the dependency repo's CI is green",
         rule="When consuming a repo as a git dependency, resolve shared transitive deps to the versions in that repo's Cargo.lock (here: rmcp-macros 3.10.0, a coherent aws SDK family); an MSRV-aware resolver can split one family across incompatible majors - declare rust-version equal to the CI toolchain instead of trusting an old MSRV.",
         evidence=["~/dev/src/forgejo.wyattau.com/homebite/homebite_mono/Cargo.lock"]),
    # 2026-12-17, skygauge: after a harness restart the gh keyring's
    # ACTIVE account flipped from WyattAu (the estate identity) to
    # pepwiki (the personal identity). git push then failed with
    # "repository not found" - GitHub's masked 404 for a private repo
    # the active account cannot see - while the local commit and the
    # whole session looked healthy. gh auth status showed both accounts
    # present; only the active flag had flipped.
    dict(id="inc-gh-keyring-active-account-flip", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="git push fails with repository-not-found for a repo that pushed fine earlier in the same session",
         rule="After a harness restart, check `gh auth status` ACTIVE account before remote git operations; the keyring holds multiple estate identities and restarts flip the active flag - `gh auth switch --user <estate>` is the fix.",
         evidence=["~/.config/gh/hosts.yml",
                   "~/dev/src/github.com/WyattAu/skygauge/scripts/standby_sync.sh"]),
    # 2026-12-19, skygauge calib-vm: the calibration pipeline's
    # fetch-on-demand SAFE zip cache (~/skygauge/data/p2-cache) grew
    # unboundedly — 13 lane-frame calibration fetches (~1.4GB each)
    # filled the 30G VM disk to 100%, failing the Ras Tanura unit
    # deployment with ENOSPC mid-command. The cache had no pruning.
    # Fixed: the calibration unlinks each zip after consuming it (the
    # calibrated twin makes the stem never re-fetch); 15GB reclaimed.
    dict(id="inc-calibration-cache-disk-fill", date="2026-12-19",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="ENOSPC failures on unit deployment; df at 100% on the VM root",
         rule="Fetch-on-demand caches on small disks MUST unlink consumed artifacts in the consuming step — a cache without a pruning path is a disk-fill timer set to the fetch cadence.",
         evidence=["~/dev/src/github.com/WyattAu/skygauge/scripts/calibrate_evidence.py",
                   "~/dev/src/github.com/WyattAu/skygauge/scripts/calibrate_pipeline.sh"]),
    # 2026-12-19, skygauge: a wildcard unzip test ran without -d from
    # the repo root and unpacked a 1.2GB SAFE measurement dir INSIDE the
    # repository; the next `git add -A` swept the tiffs into a commit
    # and GitHub's 100MB pre-receive hook rejected the push. The
    # recovery: amend the unpushed commit minus the dir, gitignore the
    # SAFE pattern, prune the loose blobs. The tiffs never reached the
    # remote - but one more restart-race and they would have.
    dict(id="inc-wildcard-extract-into-repo", date="2026-12-19",
         klass="tooling-reality", invariant="inv-target-hygiene",
         detection="git push rejected with GH001 large-file errors naming measurement tiffs under a SAFE directory at the repo root",
         rule="Archive extractions ALWAYS pass an explicit -d outside any repository (or are piped); repos that touch product archives carry the SAFE/.zip patterns in .gitignore BEFORE the first extraction near the tree; git add -A on a repo that borders fetch directories needs a size review of the staged list.",
         evidence=["~/dev/src/github.com/WyattAu/skygauge/.gitignore",
                   "~/dev/src/github.com/WyattAu/skygauge/scripts/fetch_product.py"]),
    # 2026-12-15, skygauge standby sync: the nightly ws->VM rsync listed
    # "$REPO/data/series" among several sources with no trailing slash,
    # so rsync copied the DIRECTORY to $DEST/series - a store nothing on
    # the VM reads. Every run exited 0 ("standby sync done") while the
    # live store missed every ws-built lane (FARMIDX, JODI, NASS) for
    # weeks. Found only because a new lane had no other explanation for
    # being absent. Second layer: --delete on live data would have
    # erased VM production lanes ws hadn't pulled, and --update silently
    # skipped real appends because the VM's 04:00 backup git-dance
    # touches mtimes.
    dict(id="inc-standby-sync-dead-path", date="2026-12-15",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="a sync that reports success nightly while a downstream spot-check (count of new dirs on the target, or grep for the newest lane) shows nothing landed",
         rule="Dir-content copies use trailing slashes (contents->contents); a mirror's exit code is not evidence - verify the target gained the newest lane; --delete and --update are wrong for append-only live data (union + --checksum).",
         evidence=["~/dev/src/github.com/WyattAu/skygauge/scripts/standby_sync.sh"]),
    # 2026-12-15, skygauge VH backtest driver: a detached multi-hour
    # python driver spawned the built example binary
    # ~/.cache/cargo-target/debug/examples/crop_profile per frame; the
    # shared target dir's idle reaping removed the binary mid-run and
    # the driver died at 9/20 frames with posix_spawn ENOENT after nine
    # successful extractions. Same hygiene family as inc-tmpfs-target-reap,
    # but the victim was a long-lived job re-executing a build artifact,
    # not the target dir itself.
    dict(id="inc-shared-target-reap-kills-detached-job", date="2026-12-15",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="a detached driver re-executing a built binary dies mid-run with ENOENT on the binary path after early successes",
         rule="Long-lived detached jobs that re-execute build artifacts must self-heal (rebuild-if-missing pre-flight) or own a private target dir; the shared cargo-target's idle reaping is health behavior - dependents adapt.",
         evidence=["~/dev/src/github.com/WyattAu/skygauge/scripts/vh_season_backtest.py"]),
    # 2026-12-15, executor-kit semver gate: the baseline is a released tag
    # built by cargo-semver-checks with a FRESH dependency resolution, so
    # it compiles against whatever the ecosystem is today, not what it was
    # at the tag. estate-engine-core moved 0.1.1 -> 0.1.4 (udp_attach_ring
    # removed) and v0.3.0's baseline stopped building (E0407/E0053/E0046).
    # Same class hit v0.2.0 earlier against uring-kit 0.1.x.
    dict(id="inc-semver-baseline-ecosystem-rot", date="2026-12-15",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="semver job fails building rustdoc for a PUBLISHED baseline crate with errors about methods that changed in a dependency after the tag, while the current tree is green",
         rule="A semver baseline must build against the dependency set of its own lock; when the ecosystem moves, lock the baseline build or advance the baseline deliberately - never chase it by moving a released tag.",
         evidence=["~/dev/src/github.com/WyattAu/executor-kit/Cargo.toml",
                   "~/dev/src/github.com/WyattAu/engine-core/src/engine.rs"]),
    # 2026-12-14, executor-kit ci: a step name containing ": " made the
    # whole workflow invalid YAML - GitHub failed it at startup
    # (unnamed run, "workflow file issue", no job logs), while an
    # earlier actionlint run (on the pre-edit file) said clean. Every
    # later diagnosis chased the wrong job until the file was bisected.
    dict(id="inc-yaml-colon-plain-scalar", date="2026-12-14",
         klass="config-single-source", invariant="inv-config-single-source",
         detection="repeated startup_failure with no jobs; bisecting the workflow file on a scratch branch isolated the invalid step name",
         rule="Re-lint after EVERY workflow edit (actionlint plus a YAML parse), never trust an earlier run; a startup_failure means the file, not the code.",
         evidence=["~/dev/src/github.com/WyattAu/executor-kit/.github/workflows/ci.yml"]),
    # 2026-12-13, vane vs uring-kit: the Engine traits were thought
    # interchangeable, but Token layouts differed (24-bit slot + 16-bit
    # gen vs 20-bit slot + 24-bit gen) and the Op vocabularies did not
    # match at all. Engine unification stopped at a design decision.
    dict(id="inc-token-layout-mismatch", date="2026-12-13",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="vane's engine contract audit: method sets matched (plus watch/unwatch) but the packed field widths and op discriminants did not",
         rule="A shared contract means shared encodings: diff field widths and vocabularies before assuming trait parity, and route completions by registration membership, never by op discriminant.",
         evidence=["~/dev/src/github.com/WyattAu/vane/crates/vane-kernel/src/token.rs",
                   "~/dev/src/github.com/WyattAu/uring-kit/src/token.rs"]),
    # 2026-12-12, executor-kit exec-driver: WriteAll resubmitted an
    # in-flight SQE (no submitted flag) and a guard called take_result
    # twice, silently consuming the CQE - the TLS ClientHello went on
    # the wire twice and the peer failed to decrypt.
    dict(id="inc-writeall-double-submit", date="2026-12-12",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="TLS echo over io_uring failed with 'cannot decrypt peer's message'; CQE tracing showed two completions for one token",
         rule="A submitted SQE has exactly one owner: guard resubmission with an explicit in-flight flag and take each completion exactly once (never call take_result twice in one pass).",
         evidence=["~/dev/src/github.com/WyattAu/executor-kit/crates/exec-driver/src/native.rs"]),
    # 2026-12-15, executor-kit wasm tests: std::env::temp_dir panicked
    # under wasmtime (no TMPDIR, no preopened fs),
    # which made the WASI file-engine test abort with no message.
    dict(id="inc-wasi-temp-dir-panic", date="2026-12-15",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="WASI test aborted (exit 134) with a backtrace ending in std::env::temp_dir",
         rule="wasm tests never assume a host temp dir: use a preopened path and pass the matching --dir/TMPDIR to the runtime.",
         evidence=["~/dev/src/github.com/WyattAu/executor-kit/crates/exec-driver/tests/file_engine.rs"]),
    # 2026-12-15, executor-kit wasm tests: wasm-bindgen's CLI and the
    # macro schema must match exactly; a CLI installed by another
    # session (0.2.129) broke the 0.2.130 pin with an opaque bindgen
    # error before any test ran.
    dict(id="inc-wasm-bindgen-schema-mismatch", date="2026-12-15",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="wasm-bindgen-test-runner: 'rust Wasm file schema version 0.2.130 / this binary schema version 0.2.129'",
         rule="Pin wasm-bindgen-test to the wasm-bindgen version of the installed CLI (they must match exactly) and re-check when the CLI changes.",
         evidence=["~/dev/src/github.com/WyattAu/executor-kit/crates/exec-core/Cargo.toml"]),
    # 2026-12-14, fresco (S2 charts scene-path): the sparkline scene
    # render differed mean 13.69 across the area fill - Solid::new
    # stores PREMULTIPLIED bytes and GpuPainter::brush fed them to
    # peniko's from_rgba8 (straight alpha), so vello premultiplied a
    # second time. Opaque colors (premul == straight at 255) masked it
    # through every earlier parity gate. Fix: un-premultiply in brush.
    dict(id="inc-gpu-brush-double-premultiply", date="2026-12-14",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="charts_parity sparkline failed mean 13.69 while bar passed 0.31 - only the semi-transparent fill differed",
         rule="Peniko brushes are straight alpha; fresco Solid stores premultiplied - un-premultiply at every brush conversion, and put one semi-transparent fill in every GPU parity corpus (opaque-only corpora mask premul drift).",
         evidence=["~/dev/src/github.com/WyattAu/fresco/crates/paint-gpu-kit/src/lib.rs"]),
    # 2026-12-14, fresco (S3 damage plan): the positional panel-slot ->
    # component-slot pairing scrambled three of six panels (ladder rode
    # ticks, blotter rode sessions, heat rode the ticket) - the plan
    # stayed deterministic and the byte-exactness oracle held anyway,
    # but the semantic pairing (which panel damages on which component)
    # was wrong. Fix: the explicit PANEL_COMPONENT table.
    dict(id="inc-positional-panel-slot-mapping", date="2026-12-14",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="the tick-only damage plan included the replay panel and omitted the heat while the composited render stayed byte-exact",
         rule="Map panel slots to components with an explicit semantic table (PANEL_COMPONENT-style); a positional index into two differently-ordered arrays is a review finding.",
         evidence=["~/dev/src/github.com/WyattAu/fresco/crates/fleet-dash/src/workshop.rs"]),
    # 2026-12-14, scene-kit: merge_overlapping treated TOUCHING rects
    # (zero-area intersection) as overlapping - the tiled workshop's
    # panels touch, and the cascade collapsed every damage plan to
    # Full. Fix: merge requires clipped.area() > 0.
    dict(id="inc-damage-merge-touching-rects", date="2026-12-14",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="the tick-only damage plan returned Full while the composited render stayed byte-exact",
         rule="Rect merges require actual overlap (clipped area > 0); touching edges are not overlap - tiled layouts cascade otherwise.",
         evidence=["~/dev/src/github.com/WyattAu/fresco/crates/scene-kit/src/damage.rs"]),
    # 2026-12-15, osint-kit: every gate failed in ~2s with zero steps -
    # the jobs never started. Root cause (the check-run annotation):
    # "recent account payments have failed or your spending limit needs
    # to be increased" - PRIVATE repo minutes draw from the paid quota,
    # and the failed payment blocks job starts. Public repos (fresco)
    # kept running on free minutes throughout. Owner call: Forgejo
    # (sis-rust) is the main lane; the GH lane stays red for private
    # repos until billing or visibility changes.
    dict(id="inc-gh-private-repo-minutes-blocked", date="2026-12-15",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="all reusable-workflow jobs fail in ~2s with zero steps while the repo's public siblings keep running",
         rule="Private-repo CI jobs draw paid minutes; a billing block stops them at start. For failed-payment windows, treat the private repo's GH lane as non-authoritative and route to Forgejo/self-hosted.",
         evidence=["~/dev/src/github.com/WyattAu/osint-kit/.github/workflows/ci.yml"]),
    dict(id="inc-toml-tables-swallow-scalars", date="unrecorded",
         klass="config-single-source", invariant="inv-config-single-source",
         detection="kde_* templates silently lost every scalar after a mid-file table",
         rule="In .chezmoidata/*.toml, tables go last; after any edit verify an untouched scalar still resolves (chezmoi data).",
         evidence=[AGENTS_HOME + ":9"]),
    dict(id="inc-scripts-are-not-templates", date="unrecorded",
         klass="config-single-source", invariant="inv-config-single-source",
         detection="Telegram alert shipped literal {{ }} text",
         rule="scripts/ files execute straight from the chezmoi source dir; templating belongs in templates/.",
         evidence=[AGENTS_HOME + ":15"]),
    dict(id="inc-opencode-json-merge-precedence", date="unrecorded",
         klass="config-single-source", invariant="inv-config-single-source",
         detection="stray hand-rolled opencode.json beside opencode.jsonc; merge precedence undocumented",
         rule="opencode.jsonc is the only global config; a sibling .json is fleet-forbidden (sys-check flags it).",
         evidence=[AGENTS_HOME + ":20", AGENTS_HOME + ":27"]),
    dict(id="inc-r2mcp-flag-docs-drift", date="unrecorded",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="colon lists / repeated -s flags failed to open the target dir",
         rule="Test flags against the real binary, not the docs (r2mcp -s takes ONE dir).",
         evidence=[AGENTS_HOME + ":36"]),
    dict(id="inc-ghidramcp-packaging-drift", date="unrecorded",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="bridge-script expectation vs shipped nested extension zip + wheel",
         rule="Test flags against the real artifact layout, not release notes.",
         evidence=[AGENTS_HOME + ":37"]),
    dict(id="inc-ghidra-version-casing", date="unrecorded",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="Ghidra 12.x lowercased application.version, breaking version parsing",
         rule="Parse tool versions defensively; casing is not an API contract.",
         evidence=[AGENTS_HOME + ":39"]),
    dict(id="inc-gh-api-rate-limit-role-failure", date="unrecorded",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="opencode role release auto-detection down; GitHub API rate-limited",
         rule="Prefer redirect + expanded-assets scraping over the GitHub API for release discovery.",
         evidence=[AGENTS_HOME + ":57", AGENTS_HOME + ":58"]),
    dict(id="inc-sys-save-bypass", date="unrecorded",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="manual git push skipped the Nix push gate",
         rule="Use sys-save for config-relevant changes; bare git push bypasses gates.",
         evidence=[AGENTS_HOME + ":59", AGENTS_HOME + ":60"]),
    dict(id="inc-accessctl-cargo-target-abs-path", date="2026-11-16",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="every quality job red; CI runners cannot create /home/wyatt/.cache",
         rule="Never commit per-repo .cargo/config.toml carrying an absolute CARGO_TARGET_DIR.",
         evidence=[FLEET_RULES + ":22", FLEET_RULES + ":25"]),
    dict(id="inc-tmpfs-target-reap", date="unrecorded",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="16G tmpfs filled; janitor reaped /tmp/opencode/*-target after 1h idle",
         rule="Never point CARGO_TARGET_DIR into /tmp or /tmp/opencode.",
         evidence=[FLEET_RULES + ":25", FLEET_RULES + ":26"]),
    dict(id="inc-lean-janitor-kill", date="2026-12-15",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="lean processes killed on sight by the janitor on this workstation",
         rule="Lean/lake work offloads to hosting01 (nix develop -c lake build) or another machine.",
         evidence=[FLEET_RULES + ":4", FLEET_RULES + ":6"]),
    dict(id="inc-cargo-target-real-dir-regression", date="2026-12-14",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="a real dir reappeared at ~/.cache/cargo-target",
         rule="~/.cache/cargo-target must stay a bind mount of /fast/cargo-target; treat reappearance as a regression.",
         evidence=[FLEET_RULES + ":35", FLEET_RULES + ":36"]),
    dict(id="inc-btrfs-invisible-windows", date="unrecorded",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="paths in the dev tree suddenly missing; files written during an invisible window vanished",
         rule="If a dev-tree path vanishes, wait 30s and retry; verify after writes; commit+push immediately when visible.",
         evidence=[FLEET_RULES + ":12", FLEET_RULES + ":14"]),
    dict(id="inc-hosting01-memory-pressure", date="unrecorded",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection=">8G builds on the R730 starved docker01 tenant-prod",
         rule="Check free -g on hosting01 before memory-heavy offloads.",
         evidence=[AGENTS_HOME + ":71"]),
    dict(id="inc-kde-plasmanotifyrc-overwrite", date="unrecorded",
         klass="config-single-source", invariant="inv-config-single-source",
         detection="chezmoi apply refused: KDE rewrote a managed file",
         rule="chezmoi apply --force may be needed after KDE writes a managed file (plasmanotifyrc).",
         evidence=[FLEET_RULES + ":10"]),
    dict(id="inc-clawdius-bare-json-state", date="2026-12-15",
         klass="state-envelope", invariant="inv-envelope",
         detection="~/.local/share/clawdius/fleet-state.json is bare JSON (FINAL 2026-12-26: orphan dump, last write 2026-11-25, retired writer; shape = bare FleetState {gate_policy,registry,router}, NOT the gateway Persisted{state,review} — so the deployed eager migration correctly ignores it; file is replaced in envelope form on the first mutating fleet verb, or archives as stale November data",
         rule="Durable component state carries the estate.data envelope; the gateway's own state path is env-configured and envelope-compliant since clawdius 844e1a2/516dd53 (datafmt save/load, atomic, eager legacy migration).",
         evidence=["/home/wyatt/.local/share/clawdius/fleet-state.json",
                   "/home/wyatt/dev/src/github.com/WyattAu/clawdius/crates/clawdius-core/src/fleet/mod.rs:78"]),
    dict(id="inc-cost-ledger-in-tmp", date="2026-12-15",
         klass="state-envelope", invariant="inv-envelope",
         detection="ECC cost-tracker Stop hook writes per-session {ts, cost_usd} to /tmp/harness-cost-<session>.json, janitor-reaped after 1h idle",
         rule="Cost ledgers archive to a durable location; registries mk_cost.py ingests and archives harness-cost files.",
         evidence=["/home/wyatt/.local/share/ecc-skills/ecc/scripts/hooks/cost-tracker.js:63"]),
    dict(id="inc-exec-lifo-ready-queue-starvation", date="2026-12-22",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="a yield-spinning consumer task monopolized the executor (4.5M polls) while a ready producer task was never polled once: exec-core's ready queue is a Treiber stack (LIFO), so a task that re-queues itself sits on top and starves everything below",
         rule="Yielding tasks must not assume fairness on exec-core; backpressure/spin patterns need a fair wait primitive or a batch limit in drive(). Composition tests should assert multisets, not scheduler order.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/executor-kit/crates/exec-core/src/task.rs:4",
                   "/home/wyatt/dev/src/github.com/WyattAu/executor-kit/crates/exec-core/src/lib.rs:311"]),
    dict(id="inc-x402-verify-amount-self-compare", date="2026-12-21",
         klass="security", invariant="inv-money-path",
         detection="security review: the REQ-2 price check compares catalog price to the gate's own quote (amount_minor copied from requirements) — the control is vacuous; a lax facilitator lets buyers underpay",
         rule="VerifiedPayment must carry a facilitator-ATTESTED amount (or parsed signed payload); price comparisons reference attested value, never self-derived values.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/flow.rs:45",
                   "/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/flow.rs:151"]),
    dict(id="inc-x402-settle-payload-divergence", date="2026-12-21",
         klass="security", invariant="inv-money-path",
         detection="security review: settle sends a reconstructed snake_case payload (no signature, pay_to:'', asset:'', timeout 0) diverging from the verified requirements — correct routing depends wholly on facilitator statefulness",
         rule="Settle forwards the original verified requirements and raw payment payload intact.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/facilitator_roundhouse.rs:157"]),
    dict(id="inc-x402-payer-spoof-budget", date="2026-12-21",
         klass="security", invariant="inv-money-path",
         detection="security review: payer falls back to buyer-controlled payment.parsed.payer (only non-empty checked) — fresh payer per request resets the 30/min+500/day budget, and the limiter BTreeMap never evicts (unbounded memory)",
         rule="Payer identity must be facilitator-attested (fail closed on absent attestation); rate-limiter keys are capped/evicted.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/facilitator_roundhouse.rs:130",
                   "/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/ratelimit.rs:109"]),
    dict(id="inc-x402-health-never-written", date="2026-12-21",
         klass="security", invariant="inv-money-path",
         detection="security review: the health snapshot initializes Unknown/Unknown and is never written (health RwLock has only a reader) — /healthz returns permanent 503 and the watchdog restart-loops the stack, wiping in-memory rate-limit buckets every cycle",
         rule="Paid-path services wire a real periodic health probe (or make the watchdog check match reality); restart loops must not reset security-relevant in-memory state.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate/src/main.rs:223"]),
    dict(id="inc-x402-no-outbound-timeout", date="2026-12-21",
         klass="security", invariant="inv-money-path",
         detection="security review: the facilitator reqwest client has no timeout/connect-timeout — a hung facilitator hangs handlers indefinitely on the paid path (resource exhaustion)",
         rule="Outbound calls on the paid path carry explicit connect+total timeouts.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/x402-gate/crates/x402-gate-core/src/facilitator_roundhouse.rs:47"]),
    dict(id="inc-cargo-config-vendor-escalation", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="3 different models attempted prost-types 0.14 in the clawdius vendored workspace; vendored-source resolution only accepts the vendored 0.13.5 line",
         rule="Never add/remove/bump a dependency in a vendored workspace Cargo.toml; output ESCALATION: requires dependency vendoring (human task) with the exact error, and finish.",
         evidence=["/home/wyatt/.config/opencode/AGENTS.md:165"]),
    dict(id="inc-mass-sigstop-desktop-freeze", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="SIGSTOP-ing processes by nice class froze the entire desktop session twice: on this box the legacy -4 population is the whole desktop (terminals, apps, portals), not batch compute",
         rule="Batch work is identified by worker binary (rustc/miri/lake), never by nice value; low-impact ops use ionice -c3 (idle IO class) instead of freezing.",
         evidence=["/home/wyatt/.config/opencode/AGENTS.md:168"]),
    dict(id="inc-orphan-flock-runaway", date="unrecorded",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="15-process orphan flock starved agent builds (>24h old, >=50% CPU)",
         rule="sys-check Part 8 O-3 runaway signature watches for this class; inspect before assuming infra faults.",
         evidence=[SYS_CHECK + ":505", SYS_CHECK + ":509"]),
    dict(id="inc-detection-without-remediation", date="2026-12-15",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="three gates (sys-check hourly, estate-audit, CI-CORE sweep) reported the same 9-repo accessctl class for weeks; 8 repos even carried the FIX uncommitted in worktrees",
         rule="Pair every alerting gate with a write-time guard (fleet pre-commit via core.hooksPath) and scheduled remediation passes; an alert is not a fix.",
         evidence=[SYS_CHECK + ":485", FLEET_RULES + ":22"]),
    dict(id="inc-sys-check-overbroad-artifact-check", date="2026-12-15",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="sys-check flagged aliases-only .cargo/config.toml (existence test) while the rule bans content; the message claimed 'absolute target-dir'",
         rule="Hygiene checks must test content (git grep walks tracked files, catching uncommitted clobbers too), never mere existence.",
         evidence=[SYS_CHECK + ":480", SYS_CHECK + ":485"]),
    dict(id="inc-systemd-user-bus-xdg-runtime", date="2026-12-15",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="systemctl --user inside the sys-check system unit (User=wyatt, no XDG_RUNTIME_DIR) false-negatived active timers as 'inactive'",
         rule="Export XDG_RUNTIME_DIR before user-bus calls from system-unit contexts.",
         evidence=[SYS_CHECK + ":20"]),
    dict(id="inc-gh-fork-pr-routing", date="2026-12-15",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="gh pr create in the tao fork checkout opened the PR on upstream tauri-apps/tao#1481",
         rule="In fork checkouts pass --repo <fork> to gh pr create explicitly.",
         evidence=[os.path.expanduser("~/dev/src/github.com/WyattAu/tao/.git/config")]),
    dict(id="inc-docker-ghost-endpoint-nas", date="2026-12-15",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="operations-postgres-forgejo exited 1 (container networking: endpoint already exists) while forgejo 500-ed every DB-backed call for ~3h; disconnect -f said not connected, connect said already exists",
         rule="Docker daemon endpoint-store corruption shows as endpoint-already-exists + not-connected simultaneously; a daemon restart rebuilds the store, disconnect/connect cycles cannot. Restart docker, then start the stopped container.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AGENTS.md",
                   "/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0023-forgejo-standby-or-nothing.md"]),
    dict(id="inc-node24-enotconn-kit-runners", date="2026-12-15",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="actions/checkout@v4 died in ~3s: node24 child spawn failed with read ENOTCONN (-107) inside act_runner job containers on docker.io 26.1.5; plain run: steps (echo) passed",
         rule="Forgejo kit runners require docker-ce >=29 (node24 JS actions under docker <=26 break on exec stdio); forgejo-runner v13 verified, v12 shares the bug. Probe JS actions with a real checkout job, never an echo job.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0023-forgejo-standby-or-nothing.md",
                   "/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0035-forgejo-is-ci-origin-github-is-mirror.md"]),
    dict(id="inc-pool-hdd-full-ci-outage", date="2026-12-15",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="forgejo pushes 500 (unable to migrate objects to permanent storage) and postgres WAL writes failed; df showed pool_HDD_x2 at 100% with 413M free while du reported 582G logical",
         rule="pool_HDD_x2 is ZFS-compressed (582G logical in ~45G physical): df is the signal, du lies; incompressible data (vzdump dumps, phone backups) drives physical fill. Keep vzdump pruned and confirm >5G free before large CI waves.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AGENTS.md",
                   "/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0035-forgejo-is-ci-origin-github-is-mirror.md"]),
    dict(id="inc-manifest-parallel-registration-collision", date="2026-12-15",
         klass="config-single-source", invariant="inv-config-single-source",
         detection="estate-yaml-lint FAIL duplicate mapping key 'alloc-suite' (lines 301 and 7894) - two same-day sessions fixed the same audit missing-repo errors and both registered alloc-suite, the second without re-pulling",
         rule="Before registering a repo in estate.yml: git pull --ff-only, grep the manifest for the name, and commit+push immediately - parallel sessions close audit errors concurrently (alloc-suite was registered twice within one hour; the strict loader built for sat-kit/keymoat is the only thing that caught it).",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/scripts/estate-yaml-lint.py",
                   "/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/estate.yml"]),
    dict(id="inc-zone-move-ip-purge-incomplete", date="2026-12-15",
         klass="config-single-source", invariant="inv-config-single-source",
         detection="the 2026-12-05 zone-B retirement sweep claimed '192.168.1.3 fully purged' but missed the ssh config template (Forgejo git-SSH broken from the workstation since the move), truenas_ip data + template default, the L0 opencode AGENTS.md device map, the fleet-admin skill, and README docs; an agent re-derived 'TrueNAS down / runners offline' from the stale L0 and false-alarmed while the box at .110 was up all day",
         rule="After any infra move, sweep ~/.ssh, chezmoi data/templates, L0 instruction files, and skills — repo docs alone are not the estate. Device IPs live in exactly one home (the SIS device map); L0 files link to it, never copy it (EP-6: stated-in-two-homes is a defect).",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AUDIT-2026-12-05.md:134",
                   "/home/wyatt/.local/share/chezmoi/private_dot_ssh/config.tmpl"]),
    dict(id="inc-cargo-config-clobber-recurrence", date="2026-12-16",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="the accessctl clobber recurred overnight: 8 repos' clean alias-configs re-overwritten with workstation-absolute target-dir by agent sessions (instructions say don't COMMIT; agents write locally anyway); sys-check content check caught all 8, manual revert + one-off pre-commit hook were insufficient alone",
         rule="Recurring write-pattern classes get a three-layer loop, not one gate: detect (sys-check content check) + prevent-commit (fleet pre-commit via core.hooksPath) + auto-repair (cargo-config-janitor.timer reverts the exact signature hourly: HEAD clean + worktree gains /home/ path). Legitimate edits without /home/ paths are untouched.",
         evidence=["/home/wyatt/.local/share/chezmoi/scripts/sys-check:480",
                   "/home/wyatt/.local/share/chezmoi/scripts/cargo-config-janitor.sh"]),
    # 2026-12-14, truenas forge outage: pool_HDD_x2 reached 96% cap and
    # ZFS reserved the slop margin, so every ix-apps container wrote
    # against ENOSPC while the pool still reported 28G "free". The
    # chain: forge postgres died (exit 1, refused to restart - overlay
    # mkdir ENOSPC), forgejo's git/API hung, CI runners crash-looped 22x
    # dialing the dead forge and stayed stuck after recovery, docker's
    # network bookkeeping corrupted (endpoints in metadata, no kernel
    # veth), and a half-failed builder prune desynced metadata from
    # deleted layers. Restored via reversible levers: spa_slop_shift=6
    # via sysfs (13G released), runner restarts, a daemon restart
    # (rebuilds network state), then a full prune.
    dict(id="inc-forge-apps-pool-slop-enospc", date="2026-12-14",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="forge git/API hang while LAN web returns 200; docker ps shows containers Restarting for an hour; df on the APPS dataset shows avail 0 at 96% pool cap - treat 95%+ as the alarm line, never wait for 100%",
         rule="Monitor the apps pool at the ZFS slop threshold (95%), not 100%; the emergency lever is `echo 6 > /sys/module/zfs/parameters/spa_slop_shift` (revert after cleanup); docker network corruption after a wedged daemon is fixed only by a daemon restart (live-restore is off - all containers bounce); the forge runners need a watchdog - a forge restart crash-loops them until manual restart.",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-14-apps-pool-full.md",
                   "~/dev/src/ssh.wyattau.com/janus/janus_docs/docs/adr/0013-ci-runner-resilience.md"]),
    # 2026-12-14/15, kp_ecom shared checkout: the automation commits
    # every few minutes while a commit's pre-commit gates take 5-9 min
    # (clippy + vitest + tsc), so `git commit` failed twice with
    # "cannot lock ref 'HEAD': is at X but expected Y" - and the sweeps
    # had meanwhile committed the staged content anyway.
    dict(id="inc-shared-checkout-commit-race", date="2026-12-15",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="`git commit` fails with 'cannot lock ref HEAD: is at X but expected Y' after long gates in a checkout other sessions commit to; check `git log -- <files>` first - the sweeps may have already committed your content",
         rule="In a shared checkout, verify HEAD already contains your change before retrying a failed commit; for content that must carry its own commit message, commit on a private worktree branch and merge, never race the shared HEAD.",
         evidence=["~/dev/src/forgejo.wyattau.com/KP/kp_ecom/docs/ops/2026-12-14-engine-ship-v1.114.9.md"]),
    # 2026-12-14, engine v1.114.8 sweep-liveness: the statics shipped as
    # declarations + a reader without the store call - the scripted edit
    # that added the store silently missed its target text and the grep
    # verification counted the DECLARATION matches, not a store call.
    # The admin surface read zeros for a full cycle while the sweep ran
    # fine, and an interim 'workers are dead' diagnosis chased the ghost.
    dict(id="inc-observability-stub-ships", date="2026-12-14",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="the admin surface returned immutable zeros (last_sweep_unix=0, age=-1) past three sweep intervals; /admin/runtime showed the worker spawned, so the counter - not the worker - was the suspect",
         rule="A scripted edit asserts EVERY replacement (a missed target must abort the write), and a counter surface is verified by observing an increment (behavior), never by grepping identifiers (presence). Ship the failure state alongside the counter so zeros are diagnostic: v1.114.10 added last_error_unix for exactly this.",
         evidence=["~/dev/src/forgejo.wyattau.com/Kiln/ecom-engine/crates/ecom-worker/src/reservation_timeout_worker.rs",
                   "~/dev/src/forgejo.wyattau.com/KP/kp_ecom/docs/ops/2026-12-14-engine-ship-v1.114.9.md"]),
    # 2026-12-17, WyattAu/osint-kit on the sis-rust self-hosted runner
    # (hosting01): bringing one private-sibling repo onto a self-hosted
    # GitHub runner surfaced six environment gaps the GH-hosted lane
    # never exposes. (1) The reusable rust-kit workflow reads
    # secrets.ESTATE_TOKEN, which is empty unless the CALLER passes
    # `secrets: inherit` - the repo secret alone does nothing. (2) A
    # systemd-launched runner service carries no HOME, so the
    # provisioning step's `git config --global` dies with
    # "fatal: $HOME not set" (fixed at the service level with a
    # HOME=/root drop-in AND per-step fallbacks). (3) Self-hosted
    # workspaces persist between runs, so a sibling checkout left by a
    # failed job makes the next clone fail with "destination path
    # already exists". (4) A root-launched runner has no sudo - the apt
    # provisioning must be root-aware. (5) A persisted global
    # http.https://github.com/.extraheader from the provisioning step
    # DUPLICATES actions/checkout's own job-token header and GitHub
    # rejects every fetch with "Duplicate header: Authorization" 400 -
    # per-command `git -c` headers are the only safe form. (6) Bare
    # runner images lack what GH-hosted images preinstall (sudo, rust):
    # the service PATH needs /root/.cargo/bin, nextest needs
    # --no-tests=warn for zero-test repos, and cargo test --doc exits
    # 101 on bin-only packages.
    dict(id="inc-selfhosted-runner-env-gaps", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="a private-repo gate matrix that is green on GH-hosted fails on a self-hosted runner in six distinct ways across eight pushes: empty ESTATE_TOKEN, fatal: $HOME not set, destination path already exists, sudo: command not found, Duplicate header Authorization 400, no library targets found",
         rule="A reusable workflow's secrets resolve ONLY from the caller's secrets: inherit (set it on every kit call that clones private siblings). Self-hosted runner steps must set HOME themselves, rm -rf stale sibling checkouts before cloning, and NEVER write a global git extraheader (per-command git -c headers only); the runner service needs the GH-hosted image baseline (cargo on PATH) and the kit must tolerate zero-test and bin-only packages. Reruns pin the original workflow SHA - fresh pushes re-resolve kit-v1.",
         evidence=["~/dev/src/github.com/WyattAu/engineering-standards/.github/workflows/rust-kit.yml",
                   "~/dev/src/github.com/WyattAu/osint-kit/.github/workflows/ci.yml"]),
    dict(id="inc-forgejo-origin-outage-recurrence", date="2026-12-17",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="forgejo origin 502 again within 24h of the pool-full fix: docker daemon wedged in activating (systemctl restart canceled mid-stop), pool_HDD_x2 refilled 51%->100% in under a day (~40G/day incompressible influx), then the NAS dropped no-route entirely during SSH remediation",
         rule="The 90% watermark is too late for a ~40G/day influx: prune must be daily-and-automatic (NAS timer or cap the producer at source), and the watcher KPI is pool-percentage-trend, not absolute free space. A daemon wedged in 'activating' means containerd/state recovery, not another restart - that path needs console.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/estate-registries/incidents/aggregate.json",
                   "/home/wyatt/.local/share/chezmoi/scripts/sys-check"]),

    dict(id="inc-rustfmt-edition-mismatch", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="rustfmt --edition 2021 run on an edition-2024 crate rewrote let-chains (if let ... && ...) into syntax the compiler then rejected: 'let chains are only allowed in Rust 2024 or later'",
         rule="Format through the toolchain that knows the crate's edition: cargo fmt (workspace or -p scope). Never pass a hand-written --edition to rustfmt on a crate whose Cargo.toml declares another edition, and when a green file stops parsing right after formatting, suspect the formatter before the code.",
         evidence=["~/dev/src/github.com/WyattAu/ferro/crates/server/src/profiler.rs",
                   "~/dev/src/github.com/WyattAu/ferro/Cargo.toml"]),
    dict(id="inc-bare-cargo-fmt-workspace-sweep", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="bare cargo fmt inside a large workspace reformatted 637 files (70k deleted lines) spanning unrelated and vendored crates; the intended 3-file change was buried and a concurrent session's commit landed on top of the tangle",
         rule="Scope formatting: cargo fmt -p <package> or rustfmt on the exact file. Inspect git status --short after any formatter run before staging, and never git add -A a formatted tree. Recovery: stash, checkout only the intended paths, drop the rest.",
         evidence=["~/dev/src/github.com/WyattAu/ferro/crates/server/src/profiler.rs"]),
    dict(id="inc-pipe-masks-exit-code", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="cmd | tail -1 && echo EXIT=$? reported the tail's status, so a failed workspace compile printed 'EXIT=0'; grep -c returning 1 on zero matches also broke && chains mid-sequence",
         rule="Gate decisions read the compiler's own status: run without a pipe (redirect to a log) or set -o pipefail and inspect PIPESTATUS. Never echo $? after a pipeline. Zero-match greps exit 1 by definition; use || true when the count, not the match, is the output.",
         evidence=["~/dev/src/github.com/WyattAu/kestrel/.github/workflows/ci.yml"]),
    dict(id="inc-cmp-empty-files-identical", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="cmp a b && echo BYTE-IDENTICAL succeeded on two EMPTY files: both rustc invocations had failed and written nothing, so the byte-identity proof compared emptiness",
         rule="Assert both artifacts are non-empty ([ -s a ] && [ -s b ]) before cmp. A comparator over zero bytes is the empty-evidence failure mode: the tool is right, the evidence is absent.",
         evidence=["~/dev/src/github.com/WyattAu/sat-kit/tests/drat_perf.rs"]),
    dict(id="inc-vacuous-bench-gate", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="iai-callgrind targets silently ran ZERO benchmarks across the estate: the shared runner was installed unpinned (version mismatch aborts the run) and several benches lacked [[bench]] harness=false, so libtest exited green on 0 tests; the counter gate had been passing without measuring anything",
         rule="A bench is a gate only when a run PRINTS instruction counts. Pin runner and library to the same version, set harness=false on every iai target, and treat 'running 0 tests' as a failure. Prove a new gate can fail (halve the budget) before trusting it.",
         evidence=["~/dev/src/github.com/WyattAu/percentile-kit/benches/percentile_bench.rs",
                   "~/dev/src/github.com/WyattAu/ds-kit/crates/ds-mpmc/tests/loom_mpmc.rs"]),
    dict(id="inc-kit-tag-predates-inputs", date="2026-12-17",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="callers passed extra-apt/bench-ingest/wasm-targets to rust-kit.yml@kit-v1 while the kit-v1 tag predated those inputs; reusable workflows reject unknown inputs, so every such caller fails at parse time even though each input was merged to main",
         rule="A kit input is released only when the tag carries it: moving kit-v<major> is a deliberate release step with a CHANGELOG entry (ADR-0031), never implicit. After adding an input, verify git show kit-v1:.github/workflows/rust-kit.yml contains it before wiring callers, or pin callers to the exact SHA.",
         evidence=["~/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0031-kit-release-cadence.md",
                   "~/dev/src/github.com/WyattAu/engineering-standards/.github/workflows/rust-kit.yml"]),
    dict(id="inc-setsid-relative-cd", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="detached setsid nohup jobs with a relative cd ran in the launcher's cwd, not the intended repo: empty logs, no error, and pgrep still showed matching processes so the jobs looked alive",
         rule="Detached jobs use absolute paths for every cd and log path and write a DONE marker as their last line. A detached job without its marker is not evidence: check the marker, not the process list.",
         evidence=["~/.local/bin/offload-build.sh"]),
    dict(id="inc-background-lane-death-undetected", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="subagent lanes died silently (provider rate limit, server restarts) while the orchestrator kept waiting; only a stalled repo mtime and absent processes revealed it, with half-edited dirty trees left behind",
         rule="Track background work by artifacts, not by having launched it: a lane is alive only while its repo mtime advances or its process exists. After restart or rate-limit events, reconcile every in-flight lane's tree (git status) before relaunching, and never write in a repo whose lane may still be alive.",
         evidence=["~/dev/src/github.com/WyattAu/ds-kit/crates/ds-mpmc/src/lib.rs"]),
    dict(id="inc-pgrep-matches-foreign-cmdlines", date="2026-12-17",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="pgrep -fc '<name>' reported 16 live jobs for a lane whose processes did not exist: -f matches any argument, including unrelated cargo invocations that merely mention the path",
         rule="Liveness checks match a distinctive anchored pattern and confirm with pgrep -fa (the listed command lines), or check the artifact/log marker instead. A bare count is not evidence of a running job.",
         evidence=["~/.local/share/chezmoi/scripts/sys-check"]),
    dict(id="inc-reggap-untracked-canonical-catalog", date="2026-12-19",
         klass="tooling-reality", invariant="inv-config-single-source",
         detection="reggap's 171-model business catalog and all approved rubric scores were gone after a DB rebuild: business_model/model_score tables empty, and no models.yaml existed anywhere - it had only ever been passed to models-import from an untracked file in a flapping dev tree",
         rule="The canonical version of any DB-derived artifact is a committed file, never the DB row set alone. Before considering a pipeline's state durable, confirm git status shows the source-of-truth files tracked and clean; a models-import whose input file is untracked is one rebuild or one tree flap from total loss. Recover via committed report artifacts (RANKED.json rows carry slug+scores) and per-model rubric files.",
         evidence=["~/dev/src/forgejo.wyattau.com/WyattAu/reggap/crates/reggap-cli/src/main.rs",
                   "~/dev/src/forgejo.wyattau.com/WyattAu/reggap/rubric/pending/aluminum-profile-extrusion.yaml"]),
    # 2026-12-19, alloc-suite: MessageQueue (bounded Vyukov MPMC ring)
    # livelocked when full for every capacity > 2 while its loom model
    # passed 3/3. The model mirrored the implementation's `== -1` full
    # check, and at cap 2 the explored state space only ever produces
    # exactly that diff (full diff is `1 - m*cap` for lap m >= 1). A
    # single-threaded probe (2000 pushes into a 1024-cell ring) hung in
    # microseconds, which no MT test had reached.
    dict(id="inc-loom-model-mirrors-implementation-livelock", date="2026-12-19",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="single-threaded probe into a cap-1024 ring hung forever while the cap-2 loom model passed exhaustively; the live defect was a full-ring diff check that only holds at cap == 2",
         rule="A loom model mirrors its implementation: exhaustive proof of a mirrored-wrong protocol succeeds. Every boundary claim (full/empty/lap wrap) needs a deterministic single-threaded test at cap >= 4 alongside the model; the cheap probe (single thread, trivially over capacity) would have found in seconds what the exhaustive model structurally could not.",
         evidence=["~/dev/src/github.com/WyattAu/alloc-suite/crates/alloc-mt/src/remote.rs",
                   "~/dev/src/github.com/WyattAu/alloc-suite/crates/alloc-mt/tests/remote_boundaries.rs"]),
    # 2026-12-19, NAS (TrueNAS host): docker's layer store on the apps
    # data-root (/mnt/.ix-apps/docker) references overlay2 directories that
    # no longer exist - new container creation fails with "failed to
    # register layer: invalid output path ... no such file or directory"
    # while already-running containers keep serving. Casualties: a
    # headscale-postgres container AND its data volume gone, iam-keycloak
    # and headscale-server crash-looping for hours. The damage pattern
    # follows the 2026-12-14 apps-pool-full cleanup (see
    # SimpleInfrastructureStack incident doc).
    dict(id="inc-nas-docker-layer-store-deletion", date="2026-12-19",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="docker on the NAS (data-root /mnt/.ix-apps/docker) fails new container creation with 'failed to register layer: invalid output path ... no such file or directory' while already-running containers keep serving; dependent containers (headscale-postgres, its data volume, iam-keycloak) are gone or crash-looping, discovered only when an unrelated integration test needed a new container",
         rule="Disk-pressure cleanup must never delete inside a container runtime's layer store: overlay2 contents are the runtime's source of truth for existing images and containers - running containers mask the damage while new creation and stopped-container restarts fail. Space-reclaim on an apps pool must use the runtime's own GC (docker system prune with volume flags as intended) or exclude runtime state dirs entirely.",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-14-apps-pool-full.md",
                   "~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AGENTS.md"]),
    # 2026-12-19, NAS (TrueNAS host): pool_HDD_x2 mirror-0 member DEGRADED
    # with "too many errors" (663 read errors) - redundancy gone on the
    # estate's main data pool - discovered only by an interactive ssh
    # session's zpool status during unrelated diagnostics. No fleet
    # monitoring had flagged it; the headscale/iam container churn on the
    # same host went unexplained for days.
    dict(id="inc-zfs-mirror-degraded-unmonitored", date="2026-12-19",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="zpool status shows pool_HDD_x2 mirror-0 DEGRADED (one member with 663 read errors) - the estate's main data pool running without redundancy - found by ssh during unrelated work; no monitor, cron, or sys-check had surfaced it",
         rule="Fleet storage health must be inside the standing monitor: a DEGRADED mirror means redundancy is gone and a second member failure loses the pool. sys-check should assert zpool state ONLINE (and no DEGRADED/FAULTED strings) on every remote host it touches, alerting on any deviation.",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/AGENTS.md"]),
    dict(id="inc-forgejo-repo-archive-pool-full", date="2026-12-21",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="forgejo/docker services dying while the NAS pool reads 100%: /data/gitea/repo-archive at 204.7G of regenerable per-push snapshots; LAN endpoint inconsistent or down",
         rule="Regenerable caches must be bounded: enable forgejo's archive_cleanup cron (30d retention), alert at 80% pool usage, and quarantine forge data in its own dataset with a quota. A cache that can fill the disk is a bug even when every byte is regenerable.",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-21-forgejo-repo-archive-pool-full.md"]),
    dict(id="inc-public-tunnel-double-backend", date="2026-12-21",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="public forge hostname returns inconsistent results (some repos 404) while the LAN endpoint answers consistently; two connectors attached to one tunnel flapping between backend states",
         rule="One tunnel, one connector, one backend state. When a public endpoint disagrees with the LAN endpoint, suspect duplicate connectors before the application; remove stale connectors instead of debugging the app against a flapping edge.",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-21-public-tunnel-double-backend.md"]),
    dict(id="inc-r730-host-oom-kills-guest-vm", date="2026-12-21",
         klass="config-single-source", invariant="inv-config-single-source",
         detection="services01 (VM 165) vanished twice while its containers were healthy: dmesg on hosting01 shows the OOM killer active (a Lean build inside lean-audit.service at MemoryMax=20G), and guest allocations summed far past the 39G of physical RAM.",
         rule="Hypervisor memory must be budgeted by ACTUAL usage, not allocation: keep guest allocations honest, cap host-side heavy jobs, add zram swap, and set oom_score_adj=-500 on production qemu processes via a PVE hookscript so a guest is never the OOM victim.",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/plans/nas-services-migration.md"]),
    dict(id="inc-docker-netns-dns-dead-veth", date="2026-12-21",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="containers 'Up' and healthy on localhost but unreachable on their network: embedded DNS fails inside single netns (vmalert could not resolve monitoring-victoriametrics while another container resolved it fine), endpoints vanish (invalid IP), publishes silently disappear after daemon churn.",
         rule="Docker's per-container network state is not trustworthy: verify connectivity from a second container, prefer deterministic addresses (host-published ports) for critical links, declare every publish in compose (manual publishes are lost), and keep the documented recovery ladder (restart traefik -> recreate container -> network connect -> kv-wipe cycle + recreate external networks).",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/ops/migration/DOCKER-NETWORK-RECOVERY.md"]),
    dict(id="inc-vzdump-auto-snapshot-pins", date="2026-12-17",
         klass="state-envelope", invariant="inv-envelope",
         detection="NAS pool full twice within 24h although archives had been pruned: zfs list -t snapshot showed vzdump@auto-* snapshots pinning 68G and 28.7G of already-deleted archive blocks; the nightly recursive snapshot task captured pool_HDD_x2/vzdump.",
         rule="A prune frees nothing while a snapshot pins the deleted blocks: exclude backup-target datasets from the recursive snapshot task and destroy stale @auto-* snapshots after every prune; alert on any snapshot holding >5G.",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/plans/nas-services-migration.md"]),
    dict(id="inc-sigstop-desktop-freeze-dec18", date="2026-12-18",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="the whole desktop session froze twice after SIGSTOP-ing processes by nice class: on this workstation the legacy -4 population IS the desktop, not batch compute",
         rule="Never freeze processes by nice value. Identify batch work by worker binary (rustc, miri, lake); for low-impact background work use ionice -c3 instead of stopping anything. A stopped process cannot log or finish, so prefer every reversible lever over SIGSTOP.",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/docs/incident-2026-12-18-mass-sigstop-desktop-freeze.md"]),
    # 2026-12-22, alloc-suite: defect #8 (global-st bench segfault). A span
    # listed both as current and in available retired via one list; its sid
    # was recycled while the stale entry lived; the stale entry resolved to
    # the NEW span under the WRONG class. The coherence heal masked it:
    # 608,844 heals per run. Splitting heal from meta-mismatch counters
    # proved dealloc was clean and the cycle alloc-side.
    dict(id="inc-span-double-listing-sid-recycle", date="2026-12-22",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="bench segfault with a wild chain head; heal counters showed 608844 span/class heals per run with 0 meta-class mismatches (dealloc clean => alloc-side cycle)",
         rule="Recycle a span id only after every list occurrence is purged: retire purges ALL class lists and counts stale purges. Never list a current span in available (double listing is the seed). A self-healing allocator must count and report its heals: an unread heal counter is a silent mask.",
         evidence=["~/dev/src/github.com/WyattAu/alloc-suite/crates/alloc-st/src/lib.rs"]),
    dict(id="inc-quinn-2992-agent-authored-pr-rejected", date="2026-11-07",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="quinn-rs/quinn#2992 (warn-once diagnostic + docs for the #2991 accept-gated handshake diagnosis) was authored and pushed end to end by an agent on WyattAu/quinn; maintainer djc closed it the same day: 'we don't accept changes that don't seem to have had human oversight. It's also not obvious to me that we should add runtime overhead for a single user whose agent didn't understand the API.' The R0 diagnosis comment on #2991 itself was accepted without pushback.",
         rule="Upstream reputation is account-scoped: Tier-1 repositories (3k+ stars or governance-sensitive) get the human-oversight gate - the agent prepares, the operator reads and sends the exact final text; oversight is recorded per engagement in the contribution-standards ledger. Read the upstream CONTRIBUTING.md before writing anything (quinn's already said this). Rejections are recorded, never argued.",
         evidence=["~/dev/src/github.com/WyattAu/contribution-standards/CONTRIBUTION-CORE.md",
                   "~/dev/src/github.com/WyattAu/contribution-standards/docs/adr/0001-founding-incident-quinn-2992-agent-authored-pr-rejected.md",
                   "~/dev/src/github.com/WyattAu/contribution-standards/docs/UPSTREAM-LEDGER.md"]),
    # 2026-12-24, services01 (VM 165 on hosting01): traefik hit its
    # container memcg cap under hosting01 memory contention (3 parallel
    # kit-rust cargo builds on the same physical host) — kernel OOM
    # killed traefik at 05:53:47 UTC and a mass stop followed (~05:56):
    # all user docker networks stale + 76 containers exited
    # estate-wide. Recovery: per-stack `docker compose up -d` restored
    # 63 containers; forgejo needed external networks (data_net,
    # backend_net) recreated by hand first.
    dict(id="inc-services01-oom-mass-stop", date="2026-12-24",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="all services01 containers exit within minutes of each other; kernel log shows Memory cgroup out of memory killing the edge proxy (traefik) inside its container memcg; tini FATAL forwarding-signal errors across containers",
         rule="Memory-cgroup OOM in one container under host memory contention must not cascade: size edge-proxy memcg caps with headroom, stagger heavy CI builds on hosts that also run VMs, keep per-stack compose files so one pass of `docker compose up -d` restores the whole host (63 containers restored this way), and recreate external docker networks before compose (forgejo needed data_net/backend_net by hand).",
         evidence=["~/dev/src/github.com/WyattAu/SimpleInfrastructureStack/ops/hosting/incidents/2026-12-24-services01-oom-mass-stop.md"]),
    # 2026-12-26, TrueNAS pool_HDD_x2: scrub (2026-12-21) repaired 415M
    # with 1 unrepairable block in snapshot @auto-2026-12-20_01-00 of
    # wyattdesk-backups; mirror ONLINE, sdb showed 1 READ + 6.05K CKSUM
    # errors while SMART overall PASSED (0 reallocated, 0 pending,
    # CRC count 2, normalized scores aged to 100). Live file already
    # rotated away and snapshot held no holds, so the snapshot was
    # destroyed and the pool cleared to 'No known data errors'.
    dict(id="inc-nas-pool-snapshot-block-loss", date="2026-12-26",
         klass="fleet-sync", invariant="inv-fleet-sync",
         detection="zpool status pool_HDD_x2 reports a permanent data error (ZFS-8000-8A) confined to one auto-snapshot block; mirror stays ONLINE and SMART passes on both members while one member accumulates READ/CKSUM errors",
         rule="Snapshot-only unrepairable blocks on a healthy mirrored pool: confirm the live file is gone and the snapshot has no holds, destroy that single snapshot, then zpool clear; treat rising CKSUM counts plus falling SMART normalized scores on an aging mirror member as a replace-at-next-window signal even while overall-health passes.",
         evidence=["~/.local/share/chezmoi/scripts/sys-check:664"]),
    # 2026-12-31, services01 traefik: vm.wyattau.com returned 404 for every
    # request since the monitoring stack was deployed. Cause: compose label
    # `basicauth.users=${VM_REMOTE_WRITE_AUTH}` with the var never set in
    # the deployed .env - traefik logged "no users found in " and rendered
    # the middleware with zero users, failing every request through router
    # vm@docker. Repair: set the var ({SHA} hash form, dollar-free),
    # recreate the container; edge now 401 unauth / 200 authed. The 404
    # was twice misattributed (missing traefik router; tunnel) until
    # tunnel + edge logs were cross-checked against the container labels.
    dict(id="inc-vm-route-empty-env-middleware", date="2026-12-31",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="an auth-gated hostname 404s every request while its tunnel, traefik and backend container are all healthy; traefik logs 'no users found in ' for the docker-label middleware",
         rule="Compose labels that template security middleware from env vars must have the var asserted at deploy time (non-empty check in the deploy script, or a release smoke request expecting 401): an empty env var renders the middleware with zero users and 404s every request silently. {SHA} hash form in env values survives compose interpolation; $-forms do not.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/SimpleInfrastructureStack/stacks/monitoring/docker-compose.yml:59", "~/.local/share/chezmoi/scripts/sys-check:786"]),
    # 2026-12-27, bench-metrics CI: a new workflow copied its dtolnay
    # rust-toolchain pin (with a "1.85.0" version comment) from an older
    # repo workflow instead of the rust-kit canon; estate code now uses
    # let-chains, so every bench job died with E0658 ("let expressions
    # in this position are unstable") before running a single bench.
    # The pin SHA itself was valid - it pinned a Rust version too old
    # for the code. Fix: copy pins from rust-kit.yml (the canon), whose
    # SHA tracks stable; version comments on action SHAs rot silently.
    dict(id="inc-bench-ci-stale-toolchain-pin", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="a freshly added workflow fails with E0658 let-chain errors in code that builds green on the workstation",
         rule="New GitHub workflows MUST copy action pins from rust-kit.yml (the CI-CORE canon), not from other repos' workflow files: the same action appears with different SHAs across repos, and a stale pin silently downgrades the language version. Verify a new workflow with a workflow_dispatch run before trusting its schedule.",
         evidence=["~/dev/src/github.com/WyattAu/fetch-kit/.github/workflows/bench-metrics.yml",
                   "~/dev/src/github.com/WyattAu/engineering-standards/.github/workflows/rust-kit.yml"]),
    # 2026-12-27, bench-metrics CI: uring-kit and aperture-vault bench
    # jobs failed on the runner because their crates reference sibling
    # estate repos via [patch.crates-io] path = "../engine-core" and
    # path = "../../../mp4-core" - actions/checkout only fetches the
    # triggering repo, so the patched crates' manifests could not load.
    # Fix: explicit sibling clone steps before cargo bench.
    dict(id="inc-bench-ci-sibling-path-deps", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="a cargo command fails on CI with 'failed to load manifest for workspace member' or 'patch location ... does not contain packages matching', naming a path outside the checkout",
         rule="Any repo with path dependencies or [patch] entries pointing OUTSIDE the repo root (the estate sibling-checkout pattern) needs explicit git clone steps for those siblings in every CI job that runs cargo. Locate the siblings by scanning crate manifests for path dependencies that resolve outside the repo root.",
         evidence=["~/dev/src/github.com/WyattAu/uring-kit/Cargo.toml",
                   "~/dev/src/github.com/WyattAu/aperture-vault/crates/probe/Cargo.toml",
                   "~/dev/src/github.com/WyattAu/uring-kit/.github/workflows/bench-metrics.yml"]),
    # 2026-12-27, estate-metrics: `estate-metrics collect all --repo .`
    # recorded snapshots under the repo name "." - Path::new(".").file_name()
    # is None, so the fallback used the raw path. The bogus row made
    # /repos/./ resolve 404 and crashed report generation. Purged from D1;
    # report fetch hardened; the CLI should reject relative-dot repo paths.
    dict(id="inc-metrics-repo-dot-path", date="2026-12-27",
         klass="tooling-reality", invariant="inv-envelope",
         detection="a metrics report or API call 404s on a repo whose name is punctuation ('.') while the warehouse lists it in /repos",
         rule="Metric collectors MUST derive repo identity from --slug or an absolute path: Path::file_name('.') returns None, so passing '.' (or any trailing-slash-relative path) silently writes a bogus repo row into durable state. Validate at the CLI boundary; prefer the slug argument everywhere.",
         evidence=["~/dev/src/github.com/WyattAu/estate-metrics/crates/metrics-cli/src/collectors/all.rs",
                   "~/dev/src/github.com/WyattAu/estate-metrics/crates/metrics-cli/src/report.rs"]),
    # 2026-12-27, advisory triage: three successive sweeps of
    # `cargo tree -i <pkg>` produced wrong PHANTOM verdicts before a
    # control test caught the instrument. Failure modes: (1) the
    # --workspace variant errors on single-package crates while plain
    # -i succeeds; (2) stderr was discarded, hiding both the real error
    # and the live-resolution noise; (3) the loop never cd'd into the
    # repo, so cargo ran in the estate root. A control case (serde_json
    # in a repo that certainly uses it) exposed all three.
    dict(id="inc-cargo-tree-instrument-control", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="a batch classification tool marks nearly everything one way (all PHANTOM or all INSTRUMENT-ERR), including entries that cannot be",
         rule="Before trusting a new batch classification instrument, run it against a known-positive control (a package that is certainly in the graph) and a known-negative; never discard stderr for triage tools; per-repo commands must set the working directory (or use --manifest-path). A uniform verdict is a red flag for a broken instrument, not a clean estate.",
         evidence=["~/.local/state/hydrated-personal-site-ledger.md"]),
    # 2026-12-27, advisory tooling: blobkit gitignores Cargo.lock, so
    # cargo audit reads whatever lock happens to exist locally and
    # advisory fixes cannot be shipped or verified per-commit (the
    # quinn bump has no commit to land in). Advisory coverage for the
    # repo is advisory-only until the lock is committed.
    dict(id="inc-lockfile-gitignored-audit-gap", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="cargo audit reports N vulnerabilities for a repo but `git ls-files Cargo.lock` is empty - the counted state is not reviewable or shippable",
         rule="Every repo whose advisories are tracked MUST commit Cargo.lock (workspace apps and any audited crate). Repos that deliberately omit it must be excluded from estate advisory counts or flagged as reduced-guarantee in the report, never silently averaged in.",
         evidence=["~/dev/src/github.com/WyattAu/blobkit/.gitignore"]),
    # 2026-12-27, web-estate deploys: `bun run build 2>&1 | tail -2 &&
    # wrangler pages deploy` shipped stale dist twice (docs site, then
    # directory) because the pipeline's exit status is tail's 0 - the
    # build failure was invisible and the deploy proceeded. Fix: check
    # PIPESTATUS or run the build without a pipe before deploying.
    dict(id="inc-piped-build-hides-exit", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="a deploy succeeds and the artifact is older than the source changes; the build step's failure only shows up in the piped tail output",
         rule="Never chain a deploy (or any downstream step) onto a piped build command: `cmd 2>&1 | tail` returns tail's exit code. Use PIPESTATUS[0], capture to a file and check $?, or run the build unpiped. A successful deploy of a stale artifact is worse than a failed deploy.",
         evidence=["~/dev/src/github.com/WyattAu/web-estate/apps/directory/package.json"]),
    # 2026-12-27, advisory triage: cargo audit counts every package in
    # Cargo.lock, including optional-dep packages behind features no
    # default build enables (accessctl's rsa chain sits behind the
    # non-default `tokenkit` feature; 5 of auditlog's 6 are
    # feature-gated). The lockfile-wide count is the conservative upper
    # bound; the default-graph count (cargo tree --locked -i) is what
    # default builds actually carry. Both are real; only the
    # classification makes the queue prioritizable.
    dict(id="inc-advisory-reachability-two-tier", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="an estate-wide advisory total does not match the sum of packages reachable in default builds; triage by count alone over- or under-prioritizes repos",
         rule="Advisory triage MUST classify reachability before prioritizing: `cargo audit --json` for the list, then `cargo tree --locked -i <pkg>` per package for default-graph reachability. Record the audit count as the upper bound; a future warehouse refinement records both. Remediation priority follows the default-graph tier.",
         evidence=["~/dev/src/github.com/WyattAu/estate-metrics/reports/advisory-remediation.md"]),
    dict(id="inc-gate-red-push", date="2026-12-27",
         klass="gate-integrity", invariant="inv-gate-integrity",
         detection="engineering-standards session pushed commit 25982ea while check-standards-index.py reported 1 finding (constitution hub lacked the SM-2 stamp ADR-0053's header check requires); the agent read the finding count and pushed anyway, then fixed forward in d31349b. Self-reported via SM-12 (estate-registries#1)",
         rule="A commit lands only with its gates green; a finding is resolved before commit or waived fail-closed (SM-6: owner, expiry, reason at the point of use). The finding count is read, not skimmed.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/AGENTS.md:21",
                   "/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/adr/0053-canon-indexed-l1-standards.md"]),
    dict(id="inc-qh-simd-avx512f-sigill", date="2026-12-27",
         klass="target-hygiene", invariant="inv-target-hygiene",
         detection="21 qh_matching SIGILL coredumps in one minute; kernel traps: invalid opcode in qh-matching, triggered by the simd_avx2_probe_target test child",
         rule="SIMD kernels using 256-bit qword intrinsics (_mm256_max_epi64 family) are AVX-512F, not AVX2: gate on avx512f too, declare it in target_feature, and set target-cpu=x86-64-v3 instead of native on distcc-shared repos (native inherits builder AVX-512).",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/QuestHive/QuestHive/crates/qh-matching/src/simd.rs:96", "/home/wyatt/dev/src/github.com/WyattAu/QuestHive/QuestHive/.cargo/config.toml:12"]),
    dict(id="inc-opencode-serve-unregistered-takeover", date="2026-12-22",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="five TUIs in one minute each logged 'Background service is unresponsive; recovery cannot preserve persistent terminals' then 'background service starting reason=missing previousVersion=undefined'; the supervised serve died status=9/KILL and all sessions ECONNRESET",
         rule="TUIs attach only to a serve registered in ~/.local/state/opencode/service.json; a serve started by systemd without that registration is invisible and gets replaced. Register it in ExecStartPost (register-service.sh), deregister pid-checked in ExecStopPost.",
         evidence=["/home/wyatt/.local/share/chezmoi/scripts/register-service.sh", "/home/wyatt/.local/share/chezmoi/private_dot_config/systemd/user/opencode-serve.service"]),
    dict(id="inc-btrfs-balance-deadlock-enospc", date="2026-12-20",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="every filtered balance (usage 5/10/30/50/75) ENOSPCed on a 97% full fs: balance needs scratch to relocate chunks, and the concurrent dev batch consumed it mid-run; usage=0 relocated 0 of 905 chunks (no empty chunks exist)",
         rule="On a nearly-full btrfs, pause the write-heavy batch, attach loop-file scratch from a different filesystem (truncate + losetup + device add), then run the ladder: usage=0 passes first (free empty chunks, no scratch), then ascending dlimit-capped passes (-dusage=20 -dlimit=5), full pass last. Documented as docs/SWITCHOVER and the balance ladder recipe.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/cachyos_sys_dotfiles/docs/SWITCHOVER-agents-slice.md", "/home/wyatt/.local/share/chezmoi/scripts/fleet-watch.sh"]),
    dict(id="inc-nas-restic-prune-enospc-deadlock", date="2026-12-27",
         klass="tooling-reality", invariant="inv-tooling-reality",
         detection="restic forget --prune failed on the 100% full pool: prune needs scratch on the repo filesystem; 460 policy-stale snapshots accumulated because prune never succeeded",
         rule="Free vzdump scratch first (trim archives to newest-2 per VM), then run forget --prune; guard the pool with per-dataset refquota so the backup mirror cannot starve prune scratch again.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/cachyos_sys_dotfiles/scripts/nas-backup.sh", "/home/wyatt/dev/src/github.com/WyattAu/standards-mcp/docs/opencode-issue-serve-takeover.md"]),
    dict(id="inc-warploom-wrong-pr-merge", date="2026-12-28",
         klass="gate-integrity", invariant="inv-gate-integrity",
         detection="campaign merge-pass agent (batch 15a) retried a failed merge with a stale PR number and merged warploom's unrelated dependabot PR #1 (action-gh-release 2->3, CI failing on main); CI went red within minutes",
         rule="Merge-pass agents must re-resolve the PR number from the repo's open-PR list immediately before every merge attempt (never reuse a parsed number across repos); an erroneous merge is reverted first (UO-5), then recorded.",
         evidence=["/home/wyatt/dev/src/github.com/WyattAu/engineering-standards/docs/UPDATE-OPS-STANDARD.md",
                   "/home/wyatt/dev/src/github.com/WyattAu/warploom/.github/workflows/release.yml"]),
]

RECORD_TMPL = """---
id: {id}
date: {date}
class: {klass}
invariant: {invariant}
status: closed
---

# {id}

**Detection.** {detection}

**Derived rule.** {rule}

**Evidence.**
{evidence}
"""


def record_body(inc):
    ev = "\n".join("- `%s`" % e for e in inc["evidence"])
    return RECORD_TMPL.format(id=inc["id"], date=inc["date"], klass=inc["klass"],
                              invariant=inc["invariant"], detection=inc["detection"],
                              rule=inc["rule"], evidence=ev)


def envelope(kind, data):
    return {"fmt": "estate.data", "ver": 1, "kind": kind,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": data}


def main():
    recs_dir = os.path.join(REPO, "incidents", "records")
    os.makedirs(recs_dir, exist_ok=True)
    kept = set()
    for inc in sorted(INCIDENTS, key=lambda i: i["id"]):
        with open(os.path.join(recs_dir, inc["id"] + ".md"), "w") as f:
            f.write(record_body(inc))
        kept.add(inc["id"] + ".md")
    for stale in os.listdir(recs_dir):
        if stale.endswith(".md") and stale not in kept:
            os.remove(os.path.join(recs_dir, stale))  # renamed records leave no orphans

    inv_counts = {}
    for inc in INCIDENTS:
        inv_counts[inc["invariant"]] = inv_counts.get(inc["invariant"], 0) + 1
    agg = envelope("estate.registries.incidents", {
        "count": len(INCIDENTS),
        "invariants": dict(sorted(inv_counts.items())),
        "records": sorted(INCIDENTS, key=lambda i: i["id"]),
    })
    path = os.path.join(REPO, "incidents", "aggregate.json")
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(agg, f, sort_keys=True, separators=(",", ":"))
    os.replace(tmp, path)  # atomic
    print("incidents: %d records, invariants: %s" % (
        len(INCIDENTS), json.dumps(inv_counts, sort_keys=True)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
