#!/bin/sh
# cuts and scales all helmets, runs his notes as tests (note_tests.py) and makes the page; prints only what is wrong
cd "$(dirname "$0")"
N="$(seq 1 28) $(seq 30 47) $(seq 50 84) $(seq 86 103) 105"
P=$(nproc); export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
echo $N | tr ' ' '\n' | xargs -P $P -n 7 python3 -W ignore cut.py | tr ';' '\n' | grep FAIL
echo $N | tr ' ' '\n' | xargs -P $P -n 5 python3 -W ignore note_tests.py
python3 page.py $N
