#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
W=$1
TAG=$2
shift 2
v2/build/renderer "$W" "$@" | ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt rgba -s "${W}x$((W*16/9))" -i - -start_number 0 "v2/previews/${TAG}%d.png"
