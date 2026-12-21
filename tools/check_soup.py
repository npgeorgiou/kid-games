#!/usr/bin/env python3
# Run on a family's soup before building any unit from it: python3 tools/check_soup.py games/<game>/units/<family>-soup.md
# Checks step 2 of games/dungeon-solo/unit-design.md (the rules are in .githooks/soup_format.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.githooks'))
import soup_format
bad = soup_format.problems(open(sys.argv[1], encoding='utf-8').read())
print('\n'.join(bad) if bad else 'soup ok')
sys.exit(1 if bad else 0)
