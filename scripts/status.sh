#!/usr/bin/env bash
set -u

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "=== 777 RTHON (@Source_R777) Status ==="
if command -v systemctl >/dev/null 2>&1 && systemctl --user is-active --quiet rthon.service 2>/dev/null; then
    echo "Mode: systemd (ACTIVE)"
elif command -v screen >/dev/null 2>&1 && screen -list | grep -q "\.rthon777\s"; then
    echo "Mode: screen session 'rthon777' (ACTIVE)"
elif pgrep -f "python.*-m rthon" >/dev/null 2>&1; then
    echo "Mode: background process (ACTIVE)"
else
    echo "State: STOPPED"
fi

echo ""
ps -eo pid,ppid,%cpu,%mem,etime,cmd | grep -E "python.*-m rthon|run_loop\.sh" | grep -v grep || echo "No active rthon process."

echo ""
if [ -f "data/rthon.db" ]; then
    echo "Database: $(du -h data/rthon.db | cut -f1) (data/rthon.db)"
else
    echo "Database: not created yet"
fi

echo ""
echo "--- Last 15 log lines (logs/rthon.log) ---"
if [ -f "logs/rthon.log" ]; then
    tail -n 15 logs/rthon.log
else
    echo "No logs yet."
fi
