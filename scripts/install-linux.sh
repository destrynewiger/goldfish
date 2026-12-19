#!/usr/bin/env bash
set -euo pipefail

# Works on Omarchy (Arch/Rust-based Linux) and Linux Mint (Ubuntu/Debian-based).

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN_DIR="${HOME}/.local/bin"
CONFIG_DIR="${HOME}/.config/goldfish"
SYSTEMD_DIR="${HOME}/.config/systemd/user"

mkdir -p "$BIN_DIR" "$CONFIG_DIR" "$SYSTEMD_DIR"
chmod +x "$REPO_DIR/bin/goldfish"
ln -sf "$REPO_DIR/bin/goldfish" "$BIN_DIR/goldfish"

if [ ! -f "$CONFIG_DIR/config.json" ]; then
  cp "$REPO_DIR/config.example.json" "$CONFIG_DIR/config.json"
fi

cat > "$SYSTEMD_DIR/goldfish-scan.service" <<EOF
[Unit]
Description=Goldfish repo scanner

[Service]
Type=oneshot
ExecStart=/usr/bin/env python3 ${REPO_DIR}/bin/goldfish scan
EOF

cat > "$SYSTEMD_DIR/goldfish-scan.timer" <<EOF
[Unit]
Description=Run Goldfish scanner every 15 minutes

[Timer]
OnBootSec=1min
OnUnitActiveSec=15min
Persistent=true

[Install]
WantedBy=timers.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now goldfish-scan.timer

HOOK_LINE="source \"${REPO_DIR}/scripts/shell-hook.sh\""
for rc in "${HOME}/.bashrc" "${HOME}/.zshrc"; do
  if [ -f "$rc" ] && ! grep -q "goldfish/scripts/shell-hook.sh" "$rc"; then
    printf "
# Goldfish terminal prompt hook
%s
" "$HOOK_LINE" >> "$rc"
  fi
done

echo "Goldfish Linux systemd user timer installed."
echo "Ensure ${BIN_DIR} is in your PATH, then open a new terminal."
