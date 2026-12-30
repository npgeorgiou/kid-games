#!/bin/sh
# builds all helmets (two minutes), runs the checks and his notes as tests (note_tests.py) and makes the page; prints only what is wrong
cd "$(dirname "$0")"
N=$(python3 -c "from extrude import *;print(*sorted({*FOUND,*HAND,105}))")
P=$(nproc); export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
echo $N | tr ' ' '\n' | xargs -P $P -n 7 python3 -W ignore extrude.py | tr ';' '\n' | grep FAIL
echo $N | tr ' ' '\n' | xargs -P $P -n 7 python3 -W ignore test_extrude.py | grep FAIL
echo $N | tr ' ' '\n' | xargs -P $P -n 5 python3 -W ignore note_tests.py
python3 page.py $N
