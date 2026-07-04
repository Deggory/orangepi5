#!/usr/bin/env bash
set -euo pipefail

# Configure an Orange Pi HDMI session for bench/appliance use:
# no local password prompt, no screen blanking, and a persistent bare X display.

USER_NAME="${1:-d}"
DISPLAY_NUM="${ORANGEPI_DISPLAY_NUM:-0}"
TTY_NUM="${ORANGEPI_DISPLAY_TTY:-1}"
XORG_BIN="${XORG_BIN:-/usr/lib/xorg/Xorg}"

if [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
  echo "run with sudo: sudo $0 ${USER_NAME}" >&2
  exit 1
fi

id "$USER_NAME" >/dev/null
install -d -m 755 /etc/systemd/system/getty@tty${TTY_NUM}.service.d
install -d -m 755 /etc/X11/xorg.conf.d

cat >/etc/systemd/system/getty@tty${TTY_NUM}.service.d/autologin.conf <<EOF
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin ${USER_NAME} --noclear %I \$TERM
EOF

cat >/etc/X11/xorg.conf.d/10-monitor-rk3588.conf <<'EOF'
Section "ServerFlags"
    Option "BlankTime" "0"
    Option "StandbyTime" "0"
    Option "SuspendTime" "0"
    Option "OffTime" "0"
EndSection

Section "Monitor"
    Identifier "HDMI-A-1"
    Option "DPMS" "false"
EndSection
EOF

cat >/etc/systemd/system/hdmi-keepawake.service <<'EOF'
[Unit]
Description=Disable console HDMI blanking
After=multi-user.target

[Service]
Type=oneshot
ExecStart=/bin/sh -c "TERM=linux /usr/bin/timeout 3 /usr/bin/setterm --blank 0 --powerdown 0 --powersave off < /dev/tty1 || true"
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

cat >/etc/systemd/system/orangepi-hdmi-xorg.service <<EOF
[Unit]
Description=Persistent Orange Pi HDMI Xorg display
After=systemd-user-sessions.service getty@tty${TTY_NUM}.service hdmi-keepawake.service
Conflicts=display-manager.service gdm3.service

[Service]
Type=simple
ExecStartPre=/usr/bin/chvt ${TTY_NUM}
ExecStart=${XORG_BIN} :${DISPLAY_NUM} vt${TTY_NUM} -ac -nolisten tcp -noreset -s 0 -dpms
ExecStartPost=/bin/sh -c 'for _ in 1 2 3 4 5; do DISPLAY=:${DISPLAY_NUM} /usr/bin/xset s off s noblank -dpms >/dev/null 2>&1 && exit 0; sleep 1; done; exit 0'
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
EOF

user_home="$(getent passwd "$USER_NAME" | cut -d: -f6)"
install -d -m 755 -o "$USER_NAME" -g "$USER_NAME" "$user_home/.config/autostart"
cat >"$user_home/.config/autostart/keep-hdmi-awake.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Keep HDMI Awake
Exec=/bin/sh -c "xset s off; xset s noblank; xset -dpms"
X-GNOME-Autostart-enabled=true
NoDisplay=true
EOF
chown "$USER_NAME:$USER_NAME" "$user_home/.config/autostart/keep-hdmi-awake.desktop"
chmod 644 "$user_home/.config/autostart/keep-hdmi-awake.desktop"

# Keep GDM configured for autologin as a fallback, but do not let it own HDMI.
if [[ -f /etc/gdm3/custom.conf ]]; then
  cp -a /etc/gdm3/custom.conf "/etc/gdm3/custom.conf.bak-$(date +%Y%m%d-%H%M%S)"
  python3 - "$USER_NAME" <<'PY'
from pathlib import Path
import sys

user = sys.argv[1]
p = Path("/etc/gdm3/custom.conf")
lines = p.read_text().splitlines()
out = []
in_daemon = False
seen = {"AutomaticLoginEnable": False, "AutomaticLogin": False, "WaylandEnable": False}
values = {"AutomaticLoginEnable": "true", "AutomaticLogin": user, "WaylandEnable": "false"}
for line in lines:
  stripped = line.strip()
  if stripped.startswith("[") and stripped.endswith("]"):
    if in_daemon:
      for key, val in values.items():
        if not seen[key]:
          out.append(f"{key}={val}")
          seen[key] = True
    in_daemon = stripped == "[daemon]"
    out.append(line)
    continue
  key = stripped.split("=", 1)[0].strip()
  if in_daemon and key in seen and not stripped.startswith("#"):
    out.append(f"{key}={values[key]}")
    seen[key] = True
  else:
    out.append(line)
if not any(line.strip() == "[daemon]" for line in out):
  out = ["[daemon]", f"AutomaticLoginEnable=true", f"AutomaticLogin={user}", "WaylandEnable=false", ""] + out
elif in_daemon:
  for key, val in values.items():
    if not seen[key]:
      out.append(f"{key}={val}")
p.write_text("\n".join(out) + "\n")
PY
fi

systemctl daemon-reload
systemctl disable --now gdm3.service display-manager.service >/dev/null 2>&1 || true
systemctl enable --now "getty@tty${TTY_NUM}.service"
systemctl enable --now hdmi-keepawake.service
systemctl enable --now orangepi-hdmi-xorg.service

loginctl enable-linger "$USER_NAME" >/dev/null 2>&1 || true

echo "Orange Pi HDMI appliance mode enabled:"
echo "  user=${USER_NAME}"
echo "  display=:${DISPLAY_NUM}"
echo "  tty=tty${TTY_NUM}"
echo "  gdm3 disabled; bare Xorg owns HDMI"
