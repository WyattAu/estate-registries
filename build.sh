#!/bin/bash
# Regenerate registry aggregates, then validate everything.
#   ./build.sh          regenerate (incidents, ontology, graph when the dev
#                       tree exists) + validate
#   ./build.sh --check  validate only — fast enough for the hourly sys-check
set -euo pipefail
cd "$(dirname "$0")"
MODE="build"
[[ "${1:-}" == "--check" ]] && MODE="check"

if [[ "$MODE" == "build" ]]; then
    python3 tools/mk_incidents.py
    python3 tools/mk_ontology.py
    python3 tools/mk_docs.py
    python3 tools/mk_kinds.py
    python3 tools/mk_graph.py
    python3 tools/mk_dod.py
    python3 tools/mk_lifecycle.py
    python3 tools/mk_claims.py
    python3 tools/mk_cost.py
    python3 tools/mk_velocity.py
    python3 tools/mk_debt.py
    python3 tools/mk_ideas.py
    python3 tools/mk_schemas.py
    python3 tools/mk_taskqueue.py
fi
# Documentation mechanism tests (tools/tests): offline and fast.
python3 -m unittest discover -s tools/tests -q
# Front matter lint (doc-format v1): always, both modes.
python3 tools/lint_docs.py --strict
# REQ traceability: in-repo evidence + cross-repo enforcement sites when
# present (e.g. web-estate enforces REQ-SITE-*).
REQ_EV_ARGS=""
for ev in "$HOME/dev/src/github.com/WyattAu/web-estate/apps/directory" \
          "$HOME/dev/src/github.com/WyattAu/web-estate/packages/directory-data" \
          "$HOME/dev/src/github.com/WyattAu/estate-metrics"; do
  [ -d "$ev" ] && REQ_EV_ARGS="$REQ_EV_ARGS --evidence $ev"
done
# Dev-tree flap tolerance: a single failure may be a transient file-
# visibility loss (inc-btrfs-flap); retry once. A real gate failure fails
# both runs.
if ! python3 tools/check_req_anchors.py $REQ_EV_ARGS; then
  sleep 5
  python3 tools/check_req_anchors.py $REQ_EV_ARGS
fi

# Estate-wide layer gate (ADR-0058): meta-graph edges vs the authoritative
# estate-tiers.json — direction is a gate, coverage debt is advisory.
python3 tools/check_tiers.py

# Published machine surface (EP-2): stable llms.txt for the registries
# canon — regenerated every build so links never go stale.
cat > llms.txt <<'EOF'
# WyattAu estate-registries

The estate registry canon: extraction policy (EP-1..EP-8), incident
registry, term ontology, estate meta-graph, DoD and lifecycle
registries, claims inventory, cost model, velocity report, and the
coverage-debt worklist.

- Policy: https://raw.githubusercontent.com/WyattAu/estate-registries/master/policy/EXTRACTION-POLICY.md
- Published map: https://raw.githubusercontent.com/WyattAu/estate-registries/master/graph/estate.meta.graph.json
- Incidents: https://raw.githubusercontent.com/WyattAu/estate-registries/master/incidents/aggregate.json
- Velocity: https://raw.githubusercontent.com/WyattAu/estate-registries/master/velocity/report.json
- Debt worklist: https://raw.githubusercontent.com/WyattAu/estate-registries/master/worklists/coverage-debt.json

Machine address (pin by commit): https://raw.githubusercontent.com/WyattAu/estate-registries/<sha>/graph/estate.meta.graph.json
EOF
echo "llms.txt: emitted"
exec python3 tools/validate.py
