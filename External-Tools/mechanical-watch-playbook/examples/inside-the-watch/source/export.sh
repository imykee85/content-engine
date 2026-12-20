#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
node src/prepare.mjs
clang++ -O3 -std=c++20 -framework OpenGL src/exchange.cpp -o build/exchange
build/exchange | python3 -B src/glb.py
