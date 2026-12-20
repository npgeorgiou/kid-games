#!/usr/bin/env python3
# Checks the unit-record rules (unit_records.py). Run by the push check (pre-push) before every push.
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unit_records as U

GAMES = ['duelyst', 'faeria', 'gwent', 'inscryption', 'runeterra']
QUERIES = U.RESEARCH_QUERIES


def record(drop=None, **over):
    rows = ''.join('| %s | Card%d | %s | does x | serves | fits |\n' % (GAMES[i % 5], i, QUERIES[i % len(QUERIES)]) for i in range(12))
    parts = {
        'Feeling': 'A wall.',
        'Research': 'Concepts: a wall that hurts to break, hits back when struck\nLinks: heal + ping, permanent_growth + protection, stat_gain + positional\nKeywords: Guard, Thorn, Armor, Taunt, Cheat death, Lifesteal\n| Game | Card | Query | What it does | Gives | Fits |\n|---|---|---|---|---|---|\n' + rows,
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
    open(os.path.join(gd, 'tiles.md'), 'w').write('# tiles\n')
    open(os.path.join(gd, 'units', 'u.md'), 'w').write(rec)
    idx = os.path.join(root, 'index.tsv')
    open(idx, 'w').write(''.join('%s\tCard%d\tmonster\n' % (GAMES[i % 5], i) for i in range(12)))
    return idx


def main():
    results = []
    def check(name, ok): print(('PASS' if ok else 'FAIL') + ' ' + name); results.append(ok)
    with tempfile.TemporaryDirectory() as d:
        def problems(rec, expect=None):
            return U.unit_records('g', d, make(d, rec))
        check('a complete record passes and a legacy unit needs none', problems(record()) == [])
        os.remove(os.path.join(d, 'games', 'g', 'units', 'u.md'))
        check('a unit with no record is refused', len(U.unit_records('g', d, os.path.join(d, 'index.tsv'))) == 1)
        for h in U.SECTIONS: check('a record without "%s" is refused' % h, problems(record(drop=h)) != [])
        check('a research card that is not in the database is refused', any('not a card' in p for p in problems(record().replace('Card3', 'Invented'))))
        check('fewer than 5 library games is refused', any('library games' in p for p in problems(record().replace('runeterra', 'gwent').replace('inscryption', 'gwent'))))
        short = record().split('## Situation')[0].rsplit('\n| ', 1)[0].replace('## Feeling\nA wall.\n', '') + '\n'
        check('fewer than 12 research rows is refused', any('rows' in p for p in problems(record(Research=short.split('## Research\n')[1]))))
        check('a research query that is not used is refused', any('"keyword_lift"' in p for p in problems(record().replace('keyword_lift', 'compare'))))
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
