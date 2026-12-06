#!/usr/bin/env bash
set -euo pipefail

# Installs a user-level systemd service (no root required!) for 24/7 uptime
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UNIT_DIR="$HOME/.config/systemd/user"
mkdir -p "$UNIT_DIR"

cat > "$UNIT_DIR/rthon.service" <<EOF
[Unit]
Description=777 RTHON (@Source_R777 Edition) Telegram Service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=$PROJECT_DIR
EnvironmentFile=$PROJECT_DIR/.env
ExecStart=$PROJECT_DIR/.venv/bin/python -m rthon
Restart=always
RestartSec=10
MemoryMax=512M
StandardOutput=append:$PROJECT_DIR/logs/rthon.log
StandardError=append:$PROJECT_DIR/logs/rthon.log

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now rthon.service
echo "[OK] Installed and started user systemd service: rthon.service"
echo "     Check status: systemctl --user status rthon.service"
