#!/usr/bin/env bash
set -u

# Internal 24/7 auto-restart watchdog for 777 RTHON (@Source_R777 Edition)
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"
mkdir -p logs data

LOG_FILE="$PROJECT_DIR/logs/rthon.log"
PID_FILE="$PROJECT_DIR/data/rthon.pid"
echo $$ > "$PID_FILE"

cleanup() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Stopping 777 RTHON watchdog..." >> "$LOG_FILE"
    rm -f "$PID_FILE"
    exit 0
}
trap cleanup SIGINT SIGTERM

while true; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Starting 777 RTHON (@Source_R777)..." >> "$LOG_FILE"
    "$PROJECT_DIR/.venv/bin/python" -m rthon >> "$LOG_FILE" 2>&1
    EXIT_CODE=$?
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Process exited with code $EXIT_CODE. Restarting in 8s..." >> "$LOG_FILE"
    sleep 8
done
