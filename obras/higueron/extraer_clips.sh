#!/bin/bash
# Fotos de El Higuerón desde el vídeo antiguo (480p): se recorta la parte de abajo (rótulos y logo viejos)
# y se escala a 1080 de ancho. Uso: bash extraer_clips.sh RUTA_VIDEO
SRC=$1; A="$(dirname "$0")/assets"
x() { ffmpeg -v error -y -ss $2 -i "$SRC" -frames:v 1 -vf "crop=480:680:0:0,scale=1080:1530:flags=lanczos,unsharp=5:5:0.7" -q:v 2 $A/$1.jpg; }
x cocina 3.2
x cocina2 2.3
x cocina3 8.4
x bano 4.4
x dorm 5.6
x dorm2 9.4
x armario 6.6
x salon 7.5
