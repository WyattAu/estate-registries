#!/bin/bash
# concept-lint entry point (canonical script; the systemd unit calls this)
set -euo pipefail
REPO="$HOME/dev/src/github.com/WyattAu/estate-registries"
LOG_DIR="$HOME/.local/state/estate-registries"
mkdir -p "$LOG_DIR"
if [[ ! -d "$REPO" ]]; then
    echo "$(date -Is) estate-registries not deployed on this host — skip" >> "$LOG_DIR/lint.log"
    exit 0
fi
{
    echo "$(date -Is) concept-lint start"
    python3 "$REPO/lint/lint.py"
    echo "$(date -Is) concept-lint done rc=$?"
} >> "$LOG_DIR/lint.log" 2>&1
