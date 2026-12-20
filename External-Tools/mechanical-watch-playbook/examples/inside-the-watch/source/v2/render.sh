#!/bin/bash
# Invoke ./v2/build.sh before the first run or after changing motion or geometry.
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-preview}" in
 preview) W=360; S=1; OUT=v2/previews/preview; CRF=15; PRESET=fast ;;
 final) W=1080; S=8; OUT=final_v2; CRF=14; PRESET=medium ;;
 *) echo "Usage: ./v2/render.sh [preview|final]" >&2; exit 1 ;;
esac
H=$((W*16/9))
python3 -B v2/audio.py
date '+%FT%T %s %z' | tee "${OUT}.log"
v2/build/renderer "$W" 1 0 420 1 "$S" 2> >(tee -a "${OUT}.log" >&2) | \
ffmpeg -loglevel error -y -xerror -f rawvideo -pixel_format rgba -video_size "${W}x${H}" -framerate 30 -i pipe:0 \
 -i v2/build/sound.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" \
 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:v libx264 -preset "$PRESET" -crf "$CRF" \
 -profile:v high -g 420 -keyint_min 420 -sc_threshold 0 -c:a aac -b:a 192k -movflags +faststart "v2/build/${1:-preview}.mp4"
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "v2/build/${1:-preview}.mp4")" = 420
mv "v2/build/${1:-preview}.mp4" "${OUT}.mp4"
date '+%FT%T %s %z' | tee -a "${OUT}.log"
