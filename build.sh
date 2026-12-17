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
    python3 tools/mk_graph.py
    python3 tools/mk_dod.py
    python3 tools/mk_lifecycle.py
    python3 tools/mk_claims.py
    python3 tools/mk_cost.py
    python3 tools/mk_velocity.py
    python3 tools/mk_debt.py
fi
exec python3 tools/validate.py
