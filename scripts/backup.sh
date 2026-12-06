#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"
mkdir -p backups

STAMP=$(date +"%Y%m%d_%H%M%S")
OUT="backups/rthon_data_${STAMP}.tar.gz"

if [ -d "data" ]; then
    tar -czf "$OUT" data/
    chmod 600 "$OUT"
    echo "[OK] Backup created: $OUT ($(du -h "$OUT" | cut -f1))"
else
    echo "[WARN] data/ folder not found; nothing to back up."
fi
