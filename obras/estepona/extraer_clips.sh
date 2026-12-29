#!/bin/bash
# Extrae los clips de Estepona del reel antiguo (720p). Se recorta la franja de arriba (textos viejos)
# y se escala a 1080 de ancho. Uso: bash extraer_clips.sh RUTA_REEL
SRC=$1; C="$(dirname "$0")/../../clips"
x() { mkdir -p $C/$1; rm -f $C/$1/*.jpg
      ffmpeg -v error -y -ss $2 -t $3 -i "$SRC" -vf "crop=720:950:0:330,scale=1080:1425:flags=lanczos,fps=30" -q:v 2 $C/$1/%04d.jpg; }
x es_interior 0.0 3.8
x es_piscina_antes 4.6 1.6
x es_piscina_obra 7.0 2.0
x es_piscina_desp 9.0 2.8
x es_fachada_antes 12.0 2.4
x es_fachada_obra 15.6 3.4
x es_fachada_desp 19.2 4.8
