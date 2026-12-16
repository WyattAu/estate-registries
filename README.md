# estate-registries

Canon for the estate registry layer: the extraction policy, the incident
registry, the term ontology, the estate meta-graph, and the concept-lint.
One home each — see `policy/EXTRACTION-POLICY.md` (EP-1..EP-8).

Adopts the estate contract (`WyattAu/engineering-standards`, OMNI-CORE +
STANDARDS-MODEL). The estate.data envelope in `ontology/`, `graph/`,
`incidents/aggregate.json`, `lint/candidates.json` follows OMNI-CORE
"Persisted state".

## Layout

| Path | Role | Source of truth |
|---|---|---|
| `policy/EXTRACTION-POLICY.md` | EP rules (canon) | hand-maintained |
| `incidents/records/*.md` | incident records | `tools/mk_incidents.py` (embedded data) |
| `incidents/aggregate.json` | estate.data aggregate | generated |
| `ontology/terms.json` | term → home → gloss (estate.data) | `tools/mk_ontology.py` |
| `ontology/terms.md` | human index | generated |
| `graph/estate.meta.graph.json` | machine-readable estate map | `tools/mk_graph.py` harvest |
| `lint/candidates.json` | weekly dedup candidates | `lint/lint.py` |
| `skills/estate-registries/SKILL.md` | agent-facing skill | hand-maintained; fleet copy must hash-match |

## Published map

The estate map is consumable without this repo checked out:

```
https://raw.githubusercontent.com/WyattAu/estate-registries/master/graph/estate.meta.graph.json
```

Pin by commit (`/<sha>/graph/...`) for CI consumers; `master` tracks the
latest validated build. Declared publication mechanism: the raw URL is
the address — no Pages site (EP-2: no new surface for an existing one).

## Commands

```sh
./build.sh          # regenerate aggregates + validate
./build.sh --check  # validate only (fast; hourly sys-check gate)
./lint.sh           # weekly concept-lint → lint/candidates.json
```

## Consumers

- `~/.config/opencode/instructions/estate-registries.md` — L0 pointer for
  every OpenCode session (fleet-wide via chezmoi).
- `~/.agents/skills/estate-registries` — fleet skill copy (chezmoi
  `dot_agents/skills`); `build.sh --check` fails on hash drift.
- `scripts/sys-check` — hourly gate runs `build.sh --check`.
- `estate-concept-lint.timer` — weekly systemd user timer.

## Integration notes

- standards-dist projection (SC-11 pin) is a follow-up; until then this
  repo is canon and the dot_agents copy is the derived-and-verified
  projection.
- Dev-tree hosts only: `graph/` and `lint.sh` need
  `~/dev/src/github.com/WyattAu/`. Everything else is host-independent.
