#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# 777 RTHON (@Source_R777 Edition) — Local Linux / VPS Installer
# Repo: https://github.com/raiis1/777-RTHON | Dev: @QQCQQC | Channel: @Source_R777
# ==============================================================================

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "=================================================="
echo "  777 RTHON (TRalls) — Linux Installer"
echo "=================================================="

# 1. Check Python 3.10+
if ! command -v python3 >/dev/null 2>&1; then
    echo "[ERROR] python3 is not installed. Run: sudo apt update && sudo apt install -y python3 python3-venv python3-pip git screen"
    exit 1
fi

PY_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "[OK] Python $PY_VER detected"

# 2. Check optional system packages
for bin in git screen; do
    if ! command -v "$bin" >/dev/null 2>&1; then
        echo "[WARN] '$bin' not found. Recommended: sudo apt install -y $bin"
    fi
done

# 3. Create runtime directories (gitignored)
mkdir -p data/downloads data/temp data/cache logs backups
chmod 700 data backups

# 4. Create isolated virtual environment
if [ ! -d ".venv" ]; then
    echo "[*] Creating virtual environment (.venv)..."
    python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate
echo "[*] Upgrading pip and installing dependencies..."
pip install --upgrade pip wheel
pip install -r requirements.txt

# 5. Prepare .env safely (NEVER overwrite existing .env)
if [ ! -f ".env" ]; then
    cp .env.example .env
    chmod 600 .env
    echo "[OK] Created .env from .env.example (permissions 600)."
else
    chmod 600 .env
    echo "[OK] Existing .env preserved (permissions 600)."
fi

# 6. Make scripts executable
chmod +x scripts/*.sh

# 7. Run verification tests
echo "[*] Running repository health tests..."
python3 -m pytest -v tests/test_rthon_repo.py

echo ""
echo "=================================================="
echo "  Installation Complete!"
echo "  Next steps:"
echo "  1) Edit your secrets:  nano .env"
echo "  2) Generate session:   .venv/bin/python stringsetup.py"
echo "  3) Start 24/7:         ./scripts/start.sh"
echo "  4) Check status:       ./scripts/status.sh"
echo "=================================================="
