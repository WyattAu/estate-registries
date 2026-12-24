---
doc-format: v1
kind: design
id: DESIGN-METRICS-11
status: proposed
version: 1
relates-to: [ADR-0003]
owner: Wyatt Au
---

# Site ingestion: a landing page and docs site per repo

**Status**: Proposed. Substrate already exists in `WyattAu/web-estate`
(apps: directory, directory-api, docs, ledger, flags-edge) and
`WyattAu/estate-site` (Rust index page). This doc specifies how estate
data feeds them; it does not create new sites.

## Goal

Every estate repo gets two generated surfaces, from data:

1. **Landing page**: `directory` app route `/site/<repo>` with identity,
   status metrics, docs table, dependency neighborhood, history.
2. **Docs site**: `docs` app route `/docs/<repo>/` rendering the repo's
   registered docs (doc-format v1) with their status, version and
   relationships.

No hand-written per-repo pages. The meta-graph decides the repo list;
the docs index decides the docs list; the snapshot decides the numbers.

## Data sources (already exist)

| Source | Producer | Consumer |
|---|---|---|
| meta-graph (402 repos, kinds, estate deps) | `estate-registries` `mk_graph.py` | directory page list + dependency neighborhood |
| docs index (id, kind, status, path) | `estate-registries` `mk_docs.py` | docs site + landing docs table |
| metrics snapshot per repo | `estate-metrics` collectors | landing status block |
| warehouse API | `estate-metrics` worker (Phase 1) | replaces static reads |

Phase order by dependency: the first two are committed JSON today, so
the pages can ship before the warehouse exists.

## Landing page anatomy (`/site/<repo>`)

| Section | Data |
|---|---|
| Header | repo name, kind, visibility, GitHub/crates links |
| Status block | the managed metrics block (same renderer as README: one renderer, many surfaces) |
| Documentation | table from the docs index: id, kind, status, link |
| Dependency neighborhood | meta-graph edges: estate deps and dependents |
| History | sparklines from the warehouse (Phase 2; absent until then) |

## Docs site anatomy (`/docs/<repo>/`)

| Section | Data |
|---|---|
| Index | docs grouped by kind, status badges, version |
| Doc page | the Markdown as-is, plus a header: status, version, supersedes/superseded-by, relates-to |
| Graph | supersedes chain rendered as Mermaid |

The docs site only renders registered docs. Unregistered Markdown is
listed as "unregistered" so the gap is visible, never silently ignored.

## Ingestion path

```
estate-registries (committed JSON)  -->  web-estate build  -->  static pages
estate-metrics warehouse (Phase 2)  -->  directory-api worker --> dynamic reads
```

Build-time reads are the default (static, cacheable). Dynamic reads come
from `directory-api` when history and freshness matter. Public/private
split: private repos render on the private surface only (Cloudflare
Access), same publication policy as README blocks.

## Phases

1. **Directory from the meta-graph**: replace the demo corpus
   (`sites.json` scrape) with the 402-repo graph. Acceptance: every repo
   has a page; counts match `mk_graph.py`.
2. **Docs site from the docs index**: per-repo doc pages with status and
   relationship headers. Acceptance: every registered doc renders; an
   unregistered one is flagged.
3. **Status block**: the metrics renderer output on each landing page
   (reads committed snapshots until the warehouse exists).
4. **Warehouse swap**: `directory-api` serves history (implemented
   2026-12-22: `/api/estate/history?repo=X[&metric=Y]` over D1, verified
   live); landing pages may read it dynamically instead of static
   snapshots.

## Automation

All four phases run in web-estate CI: a scheduled build regenerates from
the latest committed JSON; a drift gate fails when a rendered page is
stale versus its source index (the same `--check` contract as READMEs).
No manual page authoring at any phase.

REQ-SITE-SYNC: the committed snapshots (meta-graph, docs index, pilot
metrics) must equal the canon sources; enforced by
`packages/directory-data/scripts/sync-estate.mjs --check`, wired into
the web-estate build. REQ-SITE-SPARK: landing pages render trend
sparklines from the warehouse history API at build time
(`src/lib/history.ts`, verified on fetch-kit's page).


## Live status (2026-12-22)

Phases 1 and 2 are deployed and verified. Live pages (generated from the
committed meta-graph and docs index):

| Surface | URL |
|---|---|
| Estate index (all repos) | https://web-estate-directory.pages.dev/estate/ |
| Repo landing (example) | https://web-estate-directory.pages.dev/estate/fetch-kit/ |
| Registry docs (all) | https://web-estate-docs.pages.dev/estate/ |
| Doc page (example) | https://web-estate-docs.pages.dev/estate/adr-0003/ |

Phase 3 (status blocks on landing pages) and the warehouse-backed history
(phase 4) are implemented in code; history is served by
`web-estate-directory-api` `/api/estate/history`. The directory build was
blocked by a pre-existing `@est/errcode` linkage issue, resolved by a frozen
`bun install`.
