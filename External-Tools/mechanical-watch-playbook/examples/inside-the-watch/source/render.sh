#!/bin/bash
# Invoke ./build.sh before the first run or after changing motion or geometry.
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-preview}" in
 preview) W=432; S=1; OUT=previews/preview; CRF=15; PRESET=fast ;;
 final) W=1080; S=8; OUT=final; CRF=14; PRESET=slow ;;
 *) echo "Usage: ./render.sh [preview|final]" >&2; exit 1 ;;
esac
H=$((W*16/9))
python3 -B src/tick.py
date '+%FT%T %s %z' | tee "${OUT}.log"
build/renderer "$W" 1 0 288 1 "$S" 2> >(tee -a "${OUT}.log" >&2) | \
ffmpeg -loglevel error -y -xerror -f rawvideo -pixel_format rgba -video_size "${W}x${H}" -framerate 30 -i pipe:0 \
 -i build/tick.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" \
 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:v libx264 -preset "$PRESET" -crf "$CRF" \
 -profile:v high -g 288 -keyint_min 288 -sc_threshold 0 -c:a aac -b:a 192k -movflags +faststart "build/${1:-preview}.mp4"
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "build/${1:-preview}.mp4")" = 288
mv "build/${1:-preview}.mp4" "${OUT}.mp4"
date '+%FT%T %s %z' | tee -a "${OUT}.log"
