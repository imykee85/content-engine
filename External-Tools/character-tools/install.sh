#!/bin/bash
# Brings back the three character tools at the exact versions checked on 2026-12-29.
# Nothing here runs a package's own install script except Electron's official download.
set -e
K=${1:-/root/kits}; mkdir -p "$K"; cd "$K"
get() { [ -d "$2" ] || git clone -q "https://github.com/$1.git" "$2"; git -C "$2" checkout -q "$3"; }
get EL4CTEO/blender-skills blender-skills d26a1324ab74b5e1b952b1f7d5e776231d3aae8e
get kevintngo/handcraft handcraft af2c578e6489afe88bf5dcc092a5da5cac11be68
get neko-legends/neko-animator neko-animator 2bce3323fcafb0ef260ae5345f31aaee27e0be5a
bash blender-skills/install/install.sh --agent claude --scope user --copy
(cd handcraft && npm ci --ignore-scripts --no-audit --no-fund)
(cd neko-animator && npm ci --ignore-scripts --no-audit --no-fund && node node_modules/electron/install.js && npm run build)
