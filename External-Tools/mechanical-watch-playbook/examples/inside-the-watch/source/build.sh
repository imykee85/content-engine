#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p build previews
node src/prepare.mjs
clang++ -O3 -ffast-math -std=c++17 -fobjc-arc -framework Metal -framework OpenGL -framework Foundation src/render.mm -o build/renderer
