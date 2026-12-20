#!/usr/bin/env python3
# Checks the unit-record rules (unit_records.py). Run by the push check (pre-push) before every push.
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unit_records as U

SOUP = '# f soup\n\nConcepts: a, b, c, d, e, f\nThree Bases: abc123\nCards: 10 cards of the library carry these concepts.\n\n' + ''.join(
    '## A does: eff%d\n\n**B reacts%d** | lift 2.0 | 3 games, 40 lines\n- Card%d (gwent): "does a"\n  -> Other%d: "does b"\n\n' % (i, i, i, i) for i in range(5))


def record(drop=None, **over):
    parts = {
        'Feeling': 'A wall.',
        'Research': 'Soup: games/g/units/f-soup.md\n| Effect | Reaction | Example |\n|---|---|---|\n| eff0 | reacts0 | Card0 |\n| eff1 | reacts1 | Card1 |\n| eff2 | reacts2 | Other2 |\n',
        'Situation': 'A full line of monsters is far stronger than the same monsters apart.',
        'Candidates': '| Unit | Candidate | Source | Makes hard | Chosen |\n|---|---|---|---|---|\n| u | one | R1 | joins a line | yes |\n| u | two | R2 | joins a line | no |\n| u | three | R3 | joins a line | no |\n',
        'Test games': 'With: hearts lost 16.1, won 49%\nWithout: hearts lost 20.2, won 81%\nPick differs: 39%\nSituation: 30%\n',
        'Rule check': '| Rule | Verdict |\n|---|---|\n| W1 | ok |\n| W2 | ok |\n| F1 | ok |\n',
        'Owner yes': 'Owner yes: yes build it',
    }
    parts.update(over)
    return ''.join('## %s\n%s\n' % (h, b) for h, b in parts.items() if h != drop)


def make(root, rec):
    gd = os.path.join(root, 'games', 'g'); os.makedirs(os.path.join(gd, 'units'), exist_ok=True)
    open(os.path.join(gd, 'g.html'), 'w').write('const KINDS = {old: {life: 3}, u: {life: 3}};')
    open(os.path.join(gd, 'units', 'legacy.txt'), 'w').write('old\n')
    open(os.path.join(gd, 'WARNINGS.md'), 'w').write('# W\n- one\n- two\n')
    open(os.path.join(gd, 'enemy-item-options.md'), 'w').write('## Rules for families\n\n1. a\n\n## Next\n\n9. not a rule\n')
    open(os.path.join(gd, 'units', 'f-soup.md'), 'w').write(SOUP)
    open(os.path.join(gd, 'units', 'u.md'), 'w').write(rec)


def main():
    results = []
    def check(name, ok): print(('PASS' if ok else 'FAIL') + ' ' + name); results.append(ok)
    with tempfile.TemporaryDirectory() as d:
        def problems(rec, soup=None):
            make(d, rec)
            if soup: open(os.path.join(d, 'games', 'g', 'units', 'f-soup.md'), 'w').write(soup)
            return U.unit_records('g', d)
        check('a complete record passes and a legacy unit needs none', problems(record()) == [])
        os.remove(os.path.join(d, 'games', 'g', 'units', 'u.md'))
        check('a unit with no record is refused', len(U.unit_records('g', d)) == 1)
        for h in U.SECTIONS: check('a record without "%s" is refused' % h, problems(record(drop=h)) != [])
        check('a research row that is no group of the soup is refused', any('not a group' in p for p in problems(record().replace('reacts1', 'invented'))))
        check('a research example that is not a card of the group is refused', any('example card' in p for p in problems(record().replace('| Card1 |', '| Invented |'))))
        check('no soup line is refused', any('Soup:' in p for p in problems(record().replace('Soup: games/g/units/f-soup.md\n', ''))))
        check('a soup that fails its checks is refused', any('the soup' in p for p in problems(record(), SOUP.replace('Three Bases: abc123\n', ''))))
        check('fewer than 3 research rows is refused', any('rows' in p for p in problems(record().replace('| eff2 | reacts2 | Other2 |\n', ''))))
        check('a candidate whose source is no research row is refused', any('source' in p for p in problems(record().replace('| R1 |', '| R99 |'))))
        check('a unit with two candidates is refused', any('exactly 3' in p for p in problems(record().replace('| u | three | R3 | joins a line | no |\n', ''))))
        check('a candidate that does not say what it makes hard is refused', any('makes hard' in p for p in problems(record().replace('| joins a line | yes |', '|  | yes |'))))
        check('a situation that never appears is refused', any('never appears' in p for p in problems(record().replace('Situation: 30%', 'Situation: 0%'))))
        check('a rule not checked is refused', any('W2' in p for p in problems(record().replace('| W2 | ok |\n', ''))))
        check('a broken rule is refused', any('F1' in p for p in problems(record().replace('| F1 | ok |', '| F1 | broken |'))))
        check('a yes without his words is refused', any('Owner yes' in p for p in problems(record().replace('Owner yes: yes build it', 'Owner yes: yes'))))
    with tempfile.TemporaryDirectory() as d:  # rule 6: his yes before the unit joins the page
        def git(*a): subprocess.run(['git', '-C', d, *a], check=True, capture_output=True)
        git('init', '-q', '-b', 'main'); git('config', 'user.email', 't@t'); git('config', 'user.name', 't')
        make(d, record().replace('Owner yes: yes build it', 'Owner yes: draft'))
        os.remove(os.path.join(d, 'games', 'g', 'g.html')); open(os.path.join(d, 'games', 'g', 'g.html'), 'w').write('const KINDS = {old: {life: 3}};')
        git('add', '-A'); git('commit', '-qm', 'record with yes'); 
        open(os.path.join(d, 'games', 'g', 'g.html'), 'w').write('const KINDS = {old: {life: 3}, u: {life: 3}};'); git('commit', '-qam', 'unit added')
        check('a unit added after his yes passes', U.record_order('g', d) == [])
    with tempfile.TemporaryDirectory() as d:
        def git(*a): subprocess.run(['git', '-C', d, *a], check=True, capture_output=True)
        git('init', '-q', '-b', 'main'); git('config', 'user.email', 't@t'); git('config', 'user.name', 't')
        make(d, record())
        git('add', '-A'); git('commit', '-qm', 'all at once')
        check('a unit added in the same commit as his yes is refused', len(U.record_order('g', d)) == 1)
    with tempfile.TemporaryDirectory() as d:  # rule 5b: the record's numbers are the simulator's
        make(d, record())
        sim = os.path.join(d, 'games', 'g', 'tools'); os.makedirs(sim)
        out = '\n'.join(l for l in record().split('## Test games\n')[1].split('## Rule check')[0].splitlines())
        open(os.path.join(sim, 'simulate.py'), 'w').write('print(%r)\n' % out)
        check('a record with the simulator\'s numbers passes', U.simulation('g', d) == [])
        open(os.path.join(sim, 'simulate.py'), 'w').write('print(%r)\n' % out.replace('won 49%', 'won 12%'))
        check('a record with invented numbers is refused', len(U.simulation('g', d)) == 1)
        open(os.path.join(sim, 'simulate.py'), 'w').write('import sys; sys.exit("broken")\n')
        check('a simulator that fails is refused', any('did not run' in p for p in U.simulation('g', d)))
    sys.exit(0 if all(results) else 1)

main()
