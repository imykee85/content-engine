#!/usr/bin/env bash
# Frame check used after every generation: 10 frames in a 5x2 contact sheet, then a close look.
# Usage: ./video_checks.sh VIDEO.mp4 OUT_PREFIX "t1 t2 ... t10"
V=$1; P=$2; T=${3:-"0.2 1.5 3 4.5 6 7.5 9 10.5 12 15.5"}
i=0; for t in $T; do ffmpeg -loglevel error -y -ss $t -i "$V" -frames:v 1 -vf scale=216:-1 ${P}_f$i.png; i=$((i+1)); done
ffmpeg -loglevel error -y $(for j in $(seq 0 9); do echo -i ${P}_f$j.png; done) -filter_complex "[0][1][2][3][4]hstack=5[a];[5][6][7][8][9]hstack=5[b];[a][b]vstack" ${P}_sheet.png
# 4K H.264 copy that plays on more devices than 4K HEVC:
# ffmpeg -i in.mp4 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -profile:v high -level 5.1 -c:a aac -b:a 192k -movflags +faststart out_4k_h264.mp4
