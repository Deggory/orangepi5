#!/usr/bin/env bash
set -euo pipefail

# Install a root-owned systemd service that applies RK3588 performance policy at boot.
# Run this on the Orange Pi 5, from the sunnypilot checkout, with sudo/root.

if [[ "$(id -u)" -ne 0 ]]; then
  echo "Run as root, for example: sudo $0" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
PERF_SCRIPT="$REPO_ROOT/system/hardware/rk3588/rk3588_performance.sh"
SERVICE_PATH="/etc/systemd/system/sunnypilot-rk3588-performance.service"

if [[ ! -x "$PERF_SCRIPT" ]]; then
  chmod +x "$PERF_SCRIPT"
fi

cat > "$SERVICE_PATH" <<EOF
[Unit]
Description=sunnypilot RK3588 performance policy
Documentation=file://$REPO_ROOT/AI/Omniscient_Orange_Pi_5.md
DefaultDependencies=no
After=local-fs.target sysinit.target
Before=multi-user.target

[Service]
Type=oneshot
ExecStart=$PERF_SCRIPT --apply --report
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable sunnypilot-rk3588-performance.service
systemctl restart sunnypilot-rk3588-performance.service
systemctl --no-pager status sunnypilot-rk3588-performance.service

echo
echo "Installed $SERVICE_PATH"
echo "View boot/apply logs with:"
echo "  journalctl -u sunnypilot-rk3588-performance.service -b --no-pager"
