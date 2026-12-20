#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
PYTHON="${PYTHON:-python3}"
mkdir -p work/review output
mode="${1:-all}"
case "$mode" in
  all|preview|prepare)
    shasum -a 256 -c assets/checksums.sha256
    bash src/build.sh
    "$PYTHON" src/atlas.py
    "$PYTHON" src/brain.py
    "$PYTHON" src/portrait.py
    "$PYTHON" src/micro.py
    "$PYTHON" src/sound.py
    ;;
  finish|titles|check) ;;
  *) echo 'render.sh [all | preview | prepare | finish | titles | check]' >&2; exit 1;;
esac
if [ "$mode" = prepare ]; then exit; fi
if [ "$mode" = preview ]; then
    "$PYTHON" src/movie.py preview
    "$PYTHON" src/titles.py preview
    exit
fi
if [ "$mode" = all ] || [ "$mode" = finish ]; then "$PYTHON" src/movie.py; fi
if [ "$mode" != check ]; then "$PYTHON" src/titles.py; fi
"$PYTHON" src/check.py
"$PYTHON" src/verify.py
