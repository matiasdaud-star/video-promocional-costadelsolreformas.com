#!/bin/bash
# Fragmentos del reel antiguo de la obra (1080×1920), recortados a 1080×1530 para quitar la marca de agua vieja.
# Uso: bash extraer_clips.sh ORIGEN.mp4   → clips/ao_* (fotogramas a 30 fps)
SRC="$1"; CL="$(dirname "$0")/../../clips"
seg(){ mkdir -p "$CL/$1"; ffmpeg -v error -y -ss $2 -i "$SRC" -t $3 -vf "crop=1080:1530:0:0,fps=30" -q:v 2 "$CL/$1/%04d.jpg"; }
seg ao_dorm 8.6 3.4; seg ao_pasillo 12.4 2.4; seg ao_nivel 20.6 3.8
seg ao_ventana 24.6 5.2; seg ao_cocina_antes 29.8 2.8; seg ao_suelo 32.8 6.8
