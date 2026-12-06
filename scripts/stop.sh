#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

if command -v systemctl >/dev/null 2>&1 && systemctl --user is-active --quiet rthon.service 2>/dev/null; then
    systemctl --user stop rthon.service
    echo "[OK] Stopped systemd user service rthon.service."
fi

if command -v screen >/dev/null 2>&1 && screen -list | grep -q "\.rthon777\s"; then
    screen -S rthon777 -X quit || true
    echo "[OK] Stopped screen session 'rthon777'."
fi

if [ -f "data/rthon.pid" ]; then
    PID=$(cat data/rthon.pid)
    if kill -0 "$PID" 2>/dev/null; then
        kill "$PID" 2>/dev/null || true
    fi
    rm -f data/rthon.pid
fi

pkill -f "python.*-m rthon" 2>/dev/null || true
echo "[OK] 777 RTHON stopped cleanly."
