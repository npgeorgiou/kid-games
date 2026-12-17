#!/usr/bin/env python3
# Checks the unit-record rule (game_checks.unit_records, rule 4). Run by the push check (pre-push) before every push.
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_checks

GOOD = "## Feeling\nx\n## Research\ncompare together feeds fed chains both cares makes keyword_lift duelyst gwent runeterra\n## Situations\nx\n## Candidates\nx\n## Test games\nx\n## Rule check\nx\n## Owner yes\nOwner yes: yes\n"

def check(name, ok):
    print(('PASS' if ok else 'FAIL') + ' ' + name)
    return ok

def main():
    with tempfile.TemporaryDirectory() as d:
        gd = os.path.join(d, 'games', 'g'); os.makedirs(os.path.join(gd, 'units'))
        open(os.path.join(gd, 'g.html'), 'w').write("const KINDS = {old: {life: 3}, fresh: {life: 3}};")
        open(os.path.join(gd, 'units', 'legacy.txt'), 'w').write("old\n")
        r = []
        r.append(check('a unit with no record is refused', len(game_checks.unit_records('g', d)) == 1))
        open(os.path.join(gd, 'units', 'fresh.md'), 'w').write(GOOD)
        r.append(check('a complete record passes and a legacy unit needs none', game_checks.unit_records('g', d) == []))
        open(os.path.join(gd, 'units', 'fresh.md'), 'w').write(GOOD.replace('Owner yes: yes', ''))
        r.append(check('a record without the owner\'s yes is refused', len(game_checks.unit_records('g', d)) >= 1))
        open(os.path.join(gd, 'units', 'fresh.md'), 'w').write(GOOD.replace('gwent', '').replace('keyword_lift', ''))
        r.append(check('thin research is refused', len(game_checks.unit_records('g', d)) == 2))
        open(os.path.join(gd, 'units', 'fresh.md'), 'w').write(GOOD.replace('x\n## Rule check', '\n## Rule check'))
        r.append(check('an empty section is refused', len(game_checks.unit_records('g', d)) >= 1))
    sys.exit(0 if all(r) else 1)

main()
