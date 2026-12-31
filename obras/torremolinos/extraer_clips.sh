#!/bin/bash
# Clips del piso de Torremolinos desde el reel antiguo (720p). Se recorta la franja de arriba (marca de agua)
# y se escala a 1080 de ancho. Uso: bash extraer_clips.sh RUTA_REEL
SRC=$1; C="$(dirname "$0")/../../clips"
x() { mkdir -p $C/$1; rm -f $C/$1/*.jpg
      ffmpeg -v error -y -ss $2 -t $3 -i "$SRC" -vf "crop=720:1180:0:100,scale=1080:1770:flags=lanczos,fps=30" -q:v 2 $C/$1/%04d.jpg; }
x tm_cocina 2.75 1.5
x tm_cocina2 5.3 1.3
x tm_estante 7.8 1.6
x tm_dorm 10.3 1.7
x tm_armario 12.5 1.75
x tm_bano 15.3 1.3
x tm_armario2 17.5 1.6
x tm_salon 20.3 2.1
