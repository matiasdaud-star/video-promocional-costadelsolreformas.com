#!/bin/bash
# Renderiza los formatos del baño para un idioma y mezcla el audio. Uso: bash render_all.sh LANG [salta_9x16_main]
cd "$(dirname "$0")/.."
L=$1
for cut in main reel; do
  for f in 9x16 4x5 1x1 16x9; do
    [ "$2" = "1" ] && [ $cut = main ] && [ $f = 9x16 ] && continue
    python3 render_obra.py bano $f $L $cut > bano/logs/${cut}_${f}_${L}.log 2>&1 &
  done
  wait
  python3 mix_obra.py bano $cut $L
done
