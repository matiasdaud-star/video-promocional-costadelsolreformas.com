#!/bin/bash
# Renderiza las 16 versiones (vídeo mudo); la música se mezcla después con mix_navidad.sh
cd "$(dirname "$0")"
for FIN in navidad nuevo; do for L in es en; do for F in 9x16 4x5 1x1 16x9; do echo "$F $L $FIN"; done; done; done | \
  xargs -P 4 -L 1 bash -c 'python3 render_navidad.py $0 $1 $2 > logs_$0_$1_$2.txt 2>&1'
echo DONE
