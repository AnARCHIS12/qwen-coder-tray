#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="$HOME/.local/bin"
ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
APP_DIR="$HOME/.local/share/applications"
AUTOSTART_DIR="$HOME/.config/autostart"

mkdir -p "$BIN_DIR" "$ICON_DIR" "$APP_DIR" "$AUTOSTART_DIR"

install -m 755 "$SCRIPT_DIR/qwen_coder_tray.py" "$BIN_DIR/qwen-coder-tray"
install -m 644 "$SCRIPT_DIR/icons/qwen-coder-active.svg" "$ICON_DIR/qwen-coder-active.svg"
install -m 644 "$SCRIPT_DIR/icons/qwen-coder-inactive.svg" "$ICON_DIR/qwen-coder-inactive.svg"

cat > "$APP_DIR/qwen-coder-tray.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Qwen Coder Service
Comment=Controle rapide du serveur local Qwen Coder (demarrer/arreter)
Exec=$BIN_DIR/qwen-coder-tray
Icon=qwen-coder-active
Terminal=false
Categories=Development;
StartupNotify=false
EOF

cat > "$AUTOSTART_DIR/qwen-coder-tray.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Qwen Coder Service
Comment=Controle rapide du serveur local Qwen Coder (demarrer/arreter)
Exec=$BIN_DIR/qwen-coder-tray
Icon=qwen-coder-active
Terminal=false
Categories=Development;
X-GNOME-Autostart-enabled=true
EOF

echo "Installation terminee dans $BIN_DIR/qwen-coder-tray"
