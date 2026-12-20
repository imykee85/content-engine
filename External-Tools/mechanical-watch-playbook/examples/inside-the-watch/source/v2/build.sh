#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p v2/build v2/previews build
if [[ ! -f build/motion.h || ! -f build/palette.metal ]]; then node src/prepare.mjs; fi
python3 -B v2/assets.py
python3 -B v2/adapt.py
clang++ -O3 -ffast-math -std=c++17 -fobjc-arc -framework Metal -framework OpenGL -framework Foundation v2/build/render.mm -o v2/build/renderer
