#!/bin/sh
# Style skills and 3D effect libraries (owner 2026-12-25). Clones the two style skills outside the repo and installs the
# effect libraries into fx/node_modules. All MIT / zlib / CC0. Safe to run again.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
EV="$HOME/.cache/doorlessai/explainer-video"                     # the path its SKILL.md looks for
[ -f "$EV/core/runtime/stage.js" ] || { rm -rf "$EV"; git clone -q --depth 1 https://github.com/doorlessai/explainer-video "$EV"; }
[ -d "$EV/node_modules/three" ] || (cd "$EV" && npm install --silent --no-audit --no-fund >/dev/null 2>&1 || true)
CA=/tmp/code-animation
[ -f "$CA/SKILL.md" ] || git clone -q --depth 1 https://github.com/krisuuu2/code-animation-skill "$CA"
[ -d "$CA/kit/node_modules" ] || (cd "$CA/kit" && npm install --silent --no-audit --no-fund >/dev/null 2>&1 || true)
CP=/tmp/cpp-3d-styles                                             # 630 C++ film styles (petergpt/cpp-3d-styles, MIT)
[ -f "$CP/styles.py" ] || git clone -q --depth 1 https://github.com/petergpt/cpp-3d-styles "$CP"
NZ=/tmp/webgl-noise
[ -d "$NZ" ] || git clone -q --depth 1 https://github.com/stegu/webgl-noise "$NZ"
(cd "$ROOT/fx" && [ -d node_modules/three ] || npm install --silent --no-audit --no-fund >/dev/null 2>&1)
echo "style skills: explainer-video -> $EV | code-animation -> $CA | cpp-3d-styles -> $CP | noise -> $NZ | effects -> fx/node_modules"
