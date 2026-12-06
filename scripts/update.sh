#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "[*] Creating backup before update..."
./scripts/backup.sh || true

echo "[*] Stopping service..."
./scripts/stop.sh || true

echo "[*] Pulling latest code from GitHub (preserving .env and data/)..."
git pull --ff-only origin main

echo "[*] Updating Python packages..."
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -r requirements.txt

chmod +x scripts/*.sh

echo "[*] Running tests..."
python3 -m pytest -v tests/test_rthon_repo.py

echo "[*] Restarting 777 RTHON..."
./scripts/start.sh
echo "[OK] Update finished cleanly!"
