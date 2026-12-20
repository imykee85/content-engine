#!/bin/bash
set -eu
mkdir -p work/cache
clang++ -O3 -std=c++20 -fobjc-arc -fmodules-cache-path="$PWD/work/cache" src/render.mm -o work/render -framework Foundation -framework Metal
