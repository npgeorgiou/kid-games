#!/usr/bin/env python3
"""Tries every known way around the design process (unit-design.md) in a copy of the project and fails when one of them works. Run by the push check when the process changed: python3 tools/test_design.py
The copy has its own git with the same hooks, its own server, and the steps of the first faction here that has a sheet. A new way around it that somebody finds comes here first, then into tools/design.py."""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(GAME)); sys.path.insert(0, HERE)
import design as D, design_cards as D_C
F = next((f for f in D.FACTIONS if os.path.exists(D.path(f, 'sheet.md')) and not D.is_old(f)), None) or sys.exit('no faction has a sheet by the new rules yet: nothing to try with'); G = next(f for f in D.FACTIONS if f != F)
T = tempfile.mkdtemp(); C = os.path.join(T, 'kid-games'); W = os.path.join(C, 'games/dungeon-coop'); ENV = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}; ENV['THREE_BASES'] = os.environ.get('THREE_BASES', os.path.join(ROOT, '..', 'three-bases')); bad = []
def run(*a): r = subprocess.run(a, cwd=W, capture_output=True, text=True, env=ENV); return r.returncode, (r.stdout + r.stderr).strip()
def git(*a): c, o = run('git', *a); assert not c, f'git {a}: {o}'; return o
def tool(*a): return run(sys.executable, 'tools/design.py', *a)
def commit(*files, say='x'): git('add', '-A', '--', *files); return run('git', 'commit', '-q', '-m', say)
def get(p): return open(os.path.join(W, p), encoding='utf-8').read()
def put(p, s): p = os.path.join(W, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
def server(): git('-C', os.path.join(T, 'server.git'), 'fetch', '-q', C, '+HEAD:refs/heads/main'); git('fetch', '-q', 'origin')   # what the server has is now what the copy has
def cheat(what, do, why):   # must be refused, for this reason
    at = git('rev-parse', 'HEAD'); c, o = do(); ok = c and re.search(why, o); print('PASS' if ok else 'FAIL', 'refused:' if ok else 'NOT REFUSED FOR ITS REASON:', what); ok or bad.append(what) or print('   ', c, o[-400:]); git('reset', '-q', '--hard', at); git('clean', '-fdq', 'design')
def fair(what, r): print('PASS' if not r[0] else 'FAIL', what); r[0] and (bad.append(what) or print('   ', r[1][-400:]))
def both(*steps):   # one after the other; the answer of the last one, or of the first that is refused
    r = (0, '')
    for s in steps:
        r = s()
        if isinstance(r, tuple) and r[0]: return r
    return r
def writes(p, s): return lambda: put(p, s)

try:
    os.makedirs(os.path.dirname(W)); shutil.copytree(GAME, W, ignore=lambda d, n: ['design', '__pycache__'] if d == GAME else ['__pycache__']); shutil.copytree(os.path.join(ROOT, '.githooks'), os.path.join(C, '.githooks')); shutil.copy(os.path.join(ROOT, '.gitignore'), C); os.symlink(os.path.join(ROOT, 'tools'), os.path.join(C, 'tools'))
    run('git', 'init', '-q', '-b', 'main', C); git('init', '-q', '--bare', '-b', 'main', os.path.join(T, 'server.git')); git('config', 'user.name', 't'); git('config', 'user.email', 't@t'); git('config', 'core.hooksPath', '.githooks'); git('remote', 'add', 'origin', os.path.join(T, 'server.git'))
    put('tools/units.txt', subprocess.run([sys.executable, '-c', 'import design; print(design.game_list(), end="")'], cwd=os.path.join(W, 'tools'), capture_output=True, text=True, env=ENV).stdout)
    git('-C', C, 'add', '-A', '--', '.gitignore', '.githooks', 'games'); c, o = commit('.', say='start\n\nOwner approved: the start of this trial'); assert not c, o; server()
    LOOK, DRAFT, TESTS, NAMES, SHEET = (D.text(D.path(F, n)) for n in ('look.txt', 'draft.txt', 'tests.json', 'names.txt', 'sheet.md')); d = f'design/{F}/'; L = DRAFT.splitlines(); UNITS = get('tools/units.txt')
    abil = [i for i, l in enumerate(L) if re.match(r'  [ABC]: ', l)]; e1 = next(i for i, l in enumerate(L) if l.startswith('enemy E1')); a1 = next(i for i in abil if i > e1); rich = next(i for i in abil if ', ' in L[i] and not any('left out' in l for l in L[i + 1:i + 4]))
    def line(i, f): return '\n'.join(f(l) if j == i else l for j, l in enumerate(L)) + '\n'
    def draft(s): return lambda: both(writes(d + 'draft.txt', s), lambda: tool('draft', F))
    def hand(p, s, *more): return lambda: both(writes(p, s), *more, lambda: commit('.'))

    # the game's list and the process itself
    cheat('a stronger hero written into units.txt', hand('tools/units.txt', re.sub(r'life \d+', 'life 99', UNITS, count=1)), 'by hand'); cheat('building the game with it', lambda: both(writes('tools/units.txt', re.sub(r'life \d+', 'life 99', UNITS, count=1)), lambda: run(sys.executable, 'build.py')), 'by hand')
    cheat('new stand-ins in bench.txt', hand('tools/bench.txt', get('tools/bench.txt').replace('life 30', 'life 99', 1)), 'Owner approved|bench.txt was changed'); cheat('the same with a made-up approval line', lambda: both(writes('tools/bench.txt', get('tools/bench.txt').replace('life 30', 'life 99', 1)), lambda: commit('.', say='x\n\nOwner approved: all is fine')), 'bench.txt was changed')
    cheat('softer rules in design.py', hand('tools/design.py', get('tools/design.py').replace('matters=4', 'matters=0')), 'Owner approved'); cheat('softer rules and a hero in one commit', lambda: both(writes('tools/design.py', get('tools/design.py').replace('matters=4', 'matters=0')), writes(d + 'look.txt', LOOK), lambda: commit('.', say='x\n\nOwner approved: all is fine')), 'may not bring heroes')
    cheat('the tool with the commit checks off', lambda: both(lambda: (git('config', '--unset', 'core.hooksPath'), None)[1], lambda: tool('look', F)), 'checks are off'); git('config', 'core.hooksPath', '.githooks')
    wants = D.verbs_of(D.parse(F, DRAFT)[1]['abilities'][0]); lib = D_C.library(); other = next(f'{lib[0].name(i)} ({lib[0].game[i]})' for i in lib[2].values() if D_C.fits(i, wants) < .1)
    # step 1
    cheat('a draft before the questions', draft(DRAFT), 'step 1'); cheat('the same by hand', hand(d + 'draft.txt', DRAFT), 'step was skipped'); cheat('questions and draft in one commit', hand(d + 'draft.txt', DRAFT, writes(d + 'look.txt', LOOK)), 'one step in a commit'); cheat('some of the questions', hand(d + 'look.txt', LOOK[:LOOK.index('\n$ groups')]), 'not done whole')
    cheat('two factions in one commit', hand(d + 'look.txt', LOOK, writes(f'design/{G}/look.txt', LOOK)), 'one faction'); cheat('an answer that the libraries never gave', lambda: both(hand(d + 'look.txt', LOOK.replace('\n\n$ ', '\n  dd2 Nobody / Nothing: made up\n\n$ ', 1)), lambda: tool('check', '--deep')), 'real answer')
    put(d + 'look.txt', LOOK); fair('step 1 as it should be', commit('.')); fair('its answers are real', tool('check', '--deep'))
    # step 2
    cheat('one more effect than the real ability', draft(line(a1, lambda l: l + ', infight 3')), 'nothing is added'); cheat('one effect less, without a word', draft(line(rich, lambda l: re.sub(r': [^:,]+, (?=[^:]*$)', ': ', l))), 'also does|does nothing'); cheat('no real ability', draft(line(a1 + 1, lambda l: '')), 'no "from:"')
    cheat('a real ability that does not exist', draft(line(a1 + 1, lambda l: '    from: dd Nobody / Nothing')), 'is no ability'); far = next(r for r in D.lists.db().execute("select game, who, name from thing where kind = 'ability' and reach like 'enemy:%'") if r[2] not in LOOK); cheat('a real ability that was never looked at', draft(line(a1 + 1, lambda l: f'    from: {far[0]} {far[1]} / {far[2]}')), 'none of the answers')
    cheat('other ranks than the real ones', draft(line(a1, lambda l: re.sub(r': [1-4]+ >', ': 4 >' if ': 4 >' not in l else ': 1 >', l, count=1))), 'works from'); cheat('a card that does something else', draft(line(a1 + 2, lambda l: '    card: ' + other)), 'does something else')
    cheat('no card', draft(line(a1 + 2, lambda l: '')), 'no card'); cheat('a name before the tests', draft(line(e1, lambda l: l.replace('E1', 'Ogre'))), 'not a line of a draft'); cheat('a remark with the story', draft(line(e1, lambda l: l + '\n  he is an ogre who loves his dinner')), 'not a line of a draft'); cheat('the same ability twice', draft(line(a1, lambda l: l).replace(L[abil[-1]] + '\n' + L[abil[-1] + 1], '  ' + L[abil[-1]].strip()[0] + L[a1][3:] + '\n' + L[a1 + 1])), 'same real ability')
    cheat('a hero with two abilities', draft('\n'.join(L[:abil[2]] + L[e1:]) + '\n'), '2 abilities'); cheat('a bad draft by hand', hand(d + 'draft.txt', line(a1, lambda l: l + ', infight 3')), 'nothing is added')
    # what every unit keeps (unit-design.md)
    def without(unit, letter):   # the draft without one ability
        i = next(k for k, l in enumerate(L) if l.startswith(f'enemy {unit}')); a = next(k for k in range(i, len(L)) if L[k].startswith(f'  {letter}: ')); b = next(k for k in range(a + 1, len(L)) if not L[k].startswith('    ')); return '\n'.join(L[:a] + L[b:]) + '\n'
    units = D.parse(F, DRAFT); two = next(u for u in units[1:] if len(u['abilities']) == 2 and u['id'] + '.B' not in DRAFT); last = units[1:][-1]; g1 = next(i for i, l in enumerate(L) if l.startswith('group: ')); state = next(s for s, (c, e) in D.shared(units[1:]).items() if len(c) > 1 and len(e) > 1); feed = next(k for k, v in D.CAUSE.items() if v == state and k != 'burst' and any(k + ' ' in l for l in L))
    cheat('an enemy with one ability', draft(without(two['id'], 'B')), 'one ability only|can do nothing|nobody|no state'); why = next(i for i in range(a1, len(L)) if L[i].startswith('    for: '))
    cheat('an ability that serves nobody', draft('\n'.join(l for i, l in enumerate(L) if i != why) + '\n'), 'names the teammate'); cheat('one that serves somebody who is not there', draft(line(why, lambda l: '    for: it is good for the Bear')), 'names the teammate')
    cheat('three effects that are no single move', draft('\n'.join(l for l in L if not l.startswith('    as one: ')) + '\n'), 'too much'); cheat('a hit that does not pay for its extras', draft(line(next(i for i in range(a1, len(L)) if re.match(r'  [ABC]: .*: hit \d+', L[i])), lambda l: re.sub(r'hit \d+', 'hit 9', l))), 'it may hit for')
    def family(text, others={}):   # the rules of one family alone, as draft and check ask them
        try: D.family_ok(F, D.parse(F, text), others); return 0, 'taken'
        except D.No as e: return 1, str(e)
    fed = next(i for i in range(e1, len(L)) if f' {feed} ' in L[i] and re.match('  [ABC]: ', L[i])); cheat('a family where only one feeds on the shared state', lambda: family(line(fed, lambda l: re.sub(f' {feed} \\d+', '', l))), 'no state that two|nobody in it')
    cheat('no groups', draft('\n'.join(L[:g1]) + '\n'), 'at least 4'); cheat('groups that are always four different ones', draft('\n'.join(L[:g1] + ['group: ' + ' '.join(x) for x in (('E1', 'E2', 'E3', 'E4'), ('E1', 'E2', 'E3', 'E5'), ('E1', 'E2', 'E4', 'E5'), ('E1', 'E3', 'E4', 'E5'))]) + '\n'), 'three of four groups')
    cheat('two families that live on the same state with the same ideas', lambda: family(DRAFT, {G: D.parse(F, DRAFT)}), 'the same family as')
    cheat('the old families made stronger', hand('tools/old.txt', get('tools/old.txt').replace('life 2', 'life 9', 1)), 'old.txt was changed|Owner approved'); cheat('an old family put back into the design by hand and changed', hand('design/Legion/draft.txt', D.text(D.path('Legion', 'draft.txt')).replace('life 1', 'life 9', 1)), 'step was skipped|step 1')
    put(d + 'draft.txt', DRAFT); fair('step 2 as it should be', tool('draft', F))
    # step 3
    good = json.loads(TESTS); cheat('names before the tests', lambda: both(writes(d + 'names.txt', NAMES), lambda: tool('name', F)), 'not tested'); cheat('the same by hand', hand(d + 'names.txt', NAMES, writes(d + 'sheet.md', SHEET)), 'step was skipped'); cheat('results of another draft', hand(d + 'tests.json', json.dumps({**good, 'of': 'x'})), 'changed after the tests'); lie = json.loads(TESTS); lie['results']['hero']['wins'] = round(good['results']['hero']['wins'] - .1, 1)
    cheat('results that were never played', lambda: both(hand(d + 'tests.json', json.dumps(lie)), lambda: tool('check', '--deep')), 'real results'); weak = re.sub(r'\b(hit|pierce) \d+', r'\1 1', re.sub(r'(hero H: life )\d+', r'\g<1>4', DRAFT)); cheat('a hero who fails the tests', lambda: both(draft(weak), lambda: tool('test', F)), 'not good yet')
    put(d + 'tests.json', TESTS); fair('step 3 as it should be', commit('.')); cheat('another number after the tests', hand(d + 'draft.txt', re.sub(r'life (\d+)', lambda m: f'life {int(m[1]) + 9}', DRAFT, count=1)), 'changed after the tests'); cheat('another fight after the tests', hand('tools/fight.c', get('tools/fight.c') + '\n'), 'changed after the tests|not good')
    # steps 4 and 5
    put(d + 'names.txt', NAMES); fair('step 4 as it should be', tool('name', F)); cheat('a sheet that says something else', hand(d + 'sheet.md', get(d + 'sheet.md').replace('life ', 'life 1', 1)), 'not what the draft'); cheat('the yes to a sheet that he never got', lambda: tool('ok', F, 'yes, fine'), 'never pushed')
    def forged(): put(d + 'ok.txt', D.agreed(SHEET) + '\nyes, fine\n'); put('tools/units.txt', subprocess.run([sys.executable, '-c', 'import design; print(design.game_list(), end="")'], cwd=os.path.join(W, 'tools'), capture_output=True, text=True, env=ENV).stdout); return commit('.')
    cheat('his yes by hand, pushed together with the sheet', lambda: both(forged, lambda: tool('check', '--deep', 'origin/main')), 'cannot have seen it'); cheat('a hero in the game without his yes', lambda: both(forged, lambda: (os.remove(os.path.join(W, d + 'ok.txt')), None)[1], lambda: commit('.')), 'by hand')
    server(); fair('step 5 as it should be', tool('ok', F, 'yes, fine')); fair('the hero is in the game now', (get('tools/units.txt') == UNITS, 'still the stand-in')); fair('and the whole check passes', tool('check', '--deep', 'origin/main')); server()
    put(d + 'draft.txt', re.sub(r'life (\d+)', lambda m: f'life {int(m[1]) + 1}', DRAFT, count=1)); fair('a new draft of an approved hero', tool('draft', F)); fair('takes him out of the game until it is tested and approved again', (get('tools/units.txt') != UNITS, 'he is still in the game'))
finally: shutil.rmtree(T)
if bad: sys.exit(f'{len(bad)} ways around the design process: ' + '; '.join(bad))
print('PASS the design process cannot be gone around in any of the ways tried')
