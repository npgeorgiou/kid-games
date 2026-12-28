#!/bin/sh
# builds all 105 (4 minutes on 2 cores) and says what failed: sh all.sh
cd "$(dirname "$0")" && python3 -c "import originals" && W=$(python3 -c "import originals;print(originals.WORK)") && rm -f "$W"/c*.npz
python3 -W ignore build.py $(seq 0 2 104) >"$W/r0.txt" 2>&1 & python3 -W ignore build.py $(seq 1 2 104) >"$W/r1.txt" 2>&1 & wait
grep -hE "FAIL|Error" "$W/r0.txt" "$W/r1.txt"; echo "$(ls "$W"/c*.npz | wc -l) of 105 built"
