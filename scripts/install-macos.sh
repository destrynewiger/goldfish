#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN_DIR="${HOME}/.local/bin"
CONFIG_DIR="${HOME}/.config/goldfish"
LAUNCH_AGENTS_DIR="${HOME}/Library/LaunchAgents"
PLIST_PATH="${LAUNCH_AGENTS_DIR}/com.goldfish.agent.plist"

mkdir -p "$BIN_DIR" "$CONFIG_DIR" "$LAUNCH_AGENTS_DIR"
chmod +x "$REPO_DIR/bin/goldfish"
ln -sf "$REPO_DIR/bin/goldfish" "$BIN_DIR/goldfish"

if [ ! -f "$CONFIG_DIR/config.json" ]; then
  cp "$REPO_DIR/config.example.json" "$CONFIG_DIR/config.json"
fi

cat > "$PLIST_PATH" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.goldfish.agent</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/env</string>
    <string>python3</string>
    <string>${REPO_DIR}/bin/goldfish</string>
    <string>scan</string>
  </array>
  <key>StartInterval</key>
  <integer>900</integer>
  <key>RunAtLoad</key>
  <true/>
  <key>StandardOutPath</key>
  <string>${CONFIG_DIR}/goldfish.log</string>
  <key>StandardErrorPath</key>
  <string>${CONFIG_DIR}/goldfish.err.log</string>
</dict>
</plist>
EOF

launchctl unload "$PLIST_PATH" >/dev/null 2>&1 || true
launchctl load "$PLIST_PATH"

HOOK_LINE="source \"${REPO_DIR}/scripts/shell-hook.sh\""
for rc in "${HOME}/.zshrc" "${HOME}/.bashrc"; do
  if [ -f "$rc" ] && ! grep -q "goldfish/scripts/shell-hook.sh" "$rc"; then
    printf "
# Goldfish terminal prompt hook
%s
" "$HOOK_LINE" >> "$rc"
  fi
done

echo "Goldfish macOS LaunchAgent installed."
echo "Ensure ${BIN_DIR} is in your PATH, then open a new terminal."
