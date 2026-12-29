#!/bin/sh
# builds all (2 minutes on 2 cores) and says what failed: sh all.sh
cd "$(dirname "$0")" && python3 -c "import originals" && W=$(python3 -c "import originals;print(originals.WORK)") && rm -f "$W"/c*.npz
python3 -W ignore build.py $(python3 -c "import recognise as r;print(*[n for n in range(0,105,2) if not r.by_hand(\"not made\",n)])") >"$W/r0.txt" 2>&1 & python3 -W ignore build.py $(python3 -c "import recognise as r;print(*[n for n in range(1,105,2) if not r.by_hand(\"not made\",n)])") >"$W/r1.txt" 2>&1 & wait
grep -hE "FAIL|Error" "$W/r0.txt" "$W/r1.txt"; echo "$(ls "$W"/c*.npz | wc -l) of 101 built"
