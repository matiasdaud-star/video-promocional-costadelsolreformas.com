#!/bin/bash
# Clips de la cocina de Arroyo de la Miel desde el reel antiguo (480p). Se recorta la franja de arriba
# (marca de agua) y se escala a 1080 de ancho. Uso: bash extraer_clips.sh RUTA_REEL
SRC=$1; C="$(dirname "$0")/../../clips"
x() { mkdir -p $C/$1; rm -f $C/$1/*.jpg
      ffmpeg -v error -y -ss $2 -t $3 -i "$SRC" -vf "crop=480:794:0:60,scale=1080:1786:flags=lanczos,unsharp=5:5:0.6,fps=30" -q:v 2 $C/$1/%04d.jpg; }
x ck_antes1 2.8 1.3
x ck_antes2 5.5 1.0
x ck_antes3 7.0 2.0
x ck_desp1 10.8 1.8
x ck_desp2 12.6 1.6
x ck_desp3 15.5 3.5
x ck_desp4 20.8 3.7
