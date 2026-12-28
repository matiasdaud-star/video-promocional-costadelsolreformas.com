#!/bin/bash
# Renderiza todos los cortes de la caseta (4 formatos × 2 idiomas × 2 cortes), 4 en paralelo.
cd "$(dirname "$0")"
mkdir -p out logs
jobs_list=()
for CUT in main reel; do for L in es en; do for F in 9x16 4x5 1x1 16x9; do jobs_list+=("$F $L $CUT"); done; done; done
printf '%s\n' "${jobs_list[@]}" | xargs -P 4 -L 1 sh -c 'python3 render_caseta.py $0 $1 $2 > logs/render_$0_$1_$2.txt 2>&1 && echo "OK $0 $1 $2" || echo "FAIL $0 $1 $2"'
