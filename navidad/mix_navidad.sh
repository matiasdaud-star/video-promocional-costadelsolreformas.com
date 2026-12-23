#!/bin/bash
# Mezcla la música en cada vídeo mudo -> out/felicitacion_*.mp4 (AAC, -14 LUFS aprox., fundido final)
cd "$(dirname "$0")/out"
for v in felicitacion_*_video.mp4; do
  o="${v%_video.mp4}.mp4"
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v")
  ffmpeg -loglevel error -y -i "$v" -i ../musica_villancico_D.mp3 -filter_complex \
    "[1:a]atrim=0:$d,afade=t=in:d=0.05,afade=t=out:st=$(echo "$d-0.8"|bc):d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$o" && echo "OK $o"
done
