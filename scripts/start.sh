#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

if [ ! -x ".venv/bin/python" ]; then
    echo "[ERROR] .venv not found. Run ./scripts/install.sh first."
    exit 1
fi

if [ ! -f ".env" ]; then
    echo "[ERROR] .env not found. Copy .env.example to .env and configure your credentials."
    exit 1
fi

# Prefer systemd user service if active/installed
if command -v systemctl >/dev/null 2>&1 && systemctl --user list-unit-files 2>/dev/null | grep -q "^rthon.service"; then
    systemctl --user start rthon.service
    echo "[OK] Started 777 RTHON via systemd user service."
    exit 0
fi

# Fallback 1: screen session (ideal for local Linux / Chromebook terminal)
if command -v screen >/dev/null 2>&1; then
    if screen -list | grep -q "\.rthon777\s"; then
        echo "[INFO] 777 RTHON is already running in screen session 'rthon777'."
        exit 0
    fi
    screen -dmS rthon777 "$PROJECT_DIR/scripts/run_loop.sh"
    sleep 1
    echo "[OK] Started 777 RTHON 24/7 in screen session 'rthon777'."
    echo "     Logs: tail -f logs/rthon.log"
    exit 0
fi

# Fallback 2: nohup background watchdog
if [ -f "data/rthon.pid" ] && kill -0 "$(cat data/rthon.pid)" 2>/dev/null; then
    echo "[INFO] 777 RTHON is already running (PID $(cat data/rthon.pid))."
    exit 0
fi
nohup "$PROJECT_DIR/scripts/run_loop.sh" >/dev/null 2>&1 &
sleep 1
echo "[OK] Started 777 RTHON 24/7 in background (PID $(cat data/rthon.pid 2>/dev/null || echo 'running'))."
