# ESCALATION PACKAGE: vendor units-kit into the clawdius workspace

Status: HUMAN TASK (per clawdius AGENTS.md rule — dependency changes
require vendor regeneration; three agent attempts at dependency edits
all failed on vendored-source resolution).

## Why

The const-dup census counts **353 unit-literal sites** across the
clawdius workspace family (clawdius 257, clawdius-maint 96,
clawdius-driver 48 — src only, lint run 2026-12-28). The estate home
for those constants is `units-kit` 0.2.0 (published, law-checked by
const assertions). Sixteen non-clawdius repos have already adopted it
with zero regressions. The clawdius family cannot adopt until
units-kit is vendored.

## The human task (estimated ~30 minutes)

1. `cd ~/dev/src/github.com/WyattAu/clawdius`
2. `cargo vendor` is NOT the right incantation here (the vendor/ tree
   is hand-maintained, nonstandard layout). Instead:
   a. Download the crate:
      `cargo +stable download units-kit 0.2.0` — or fetch the .crate
      from https://crates.io/crates/units-kit/0.2.0/download and
      unpack it as `vendor/units-kit-0.2.0/` (matching the existing
      `<name>-<version>/` layout, e.g. `aes-0.8.4/`).
   b. Strip the crate's own vendor-unrelated metadata if the layout
      requires (compare against `vendor/aes-0.8.4/Cargo.toml.toml`
      for the house style — vendored crates carry a `.toml` checksum
      sidecar: create `vendor/units-kit-0.2.0/Cargo.toml.toml` with
      the crates.io checksum line:
      `1fd09977...` (take the exact `checksum` value from
      `~/.cargo/registry/cache/*/units-kit-0.2.0.crate`'s associated
      `.json`, or from `cargo metadata` after a dry resolve).
3. Add to the workspace `[workspace.dependencies]`:
   `units-kit = "0.2"` — vendored-source resolution now accepts it.
4. `cargo check -p clawdius-core --locked` — confirm resolution.
5. Commit the vendor tree + the workspace.dependencies line:
   `chore(vendor): units-kit 0.2.0 (const-dup adoption enabler)`.

## After vendoring (agent-mechanical, queue-ready)

The 353 sites adopt exactly like the 16 landed repos (transform rules
proven; see estate-registries ideas idea-units-kit-adoption-sweep):
densest-crate-first, `limits::` for usize, `bytes::` for u64,
module-qualified when mixed. Note: clawdius's own AGENTS.md requires
`cargo fmt` on touched files and forbids dependency EDITS — the
vendoring above is the sanctioned exception; post-vendor, sweep
commits change no Cargo.toml dependency versions, only call sites.

## Evidence

- Census: estate-registries lint/candidates.json (const-dup class;
  clawdius 257, clawdius-maint 96, clawdius-driver 48).
- Adopted precedent: 16 repos, ~180 sites, zero regressions
  (ferro/a3359..., quinn a3035168, kestrel 5d660f2, kiln 8dd7f17,
  CivitForge 15cec1f, et al. — ledger rounds 2-8).
- The kit: units-kit 0.2.0 (crates.io; six-law const-assertion spec).
