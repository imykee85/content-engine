#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
clang++ -O3 -std=c++17 v2/clearance.cpp -framework OpenGL -o v2/build/sweep
v2/build/sweep 1 | tee v2/clearance.log
