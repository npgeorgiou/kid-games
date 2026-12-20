#!/usr/bin/env python3
# Checks the rule that picks which games' tests run (changed_games.py). Run by the push check (pre-push) before every push.
# Owner 24 Nov 22:14: a new branch's first push ("nothing came before") ran every game's tests; it must run only the games it changes.
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import changed_games

def git(d, *a): subprocess.run(['git', '-C', d, *a], check=True, capture_output=True)

def main():
    with tempfile.TemporaryDirectory() as d:
        git(d, 'init', '-q', '-b', 'main'); git(d, 'config', 'user.email', 't@t'); git(d, 'config', 'user.name', 't')
        for g in ('a', 'b'):
            os.makedirs(os.path.join(d, 'games', g)); open(os.path.join(d, 'games', g, 'x.js'), 'w').write('1'); open(os.path.join(d, 'games', g, g + '.html'), 'w').write('')
        git(d, 'add', '-A'); git(d, 'commit', '-qm', 'start'); git(d, 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        git(d, 'checkout', '-qb', 'work'); open(os.path.join(d, 'games', 'a', 'x.js'), 'w').write('2'); git(d, 'commit', '-qam', 'a')
        changed_games.ROOT = d
        got = changed_games.touched_games('0' * 40)
        ok = got == ['a']
        print(('PASS' if ok else 'FAIL') + ' a new branch\'s first push runs only the games it changes: %s' % got)
        git(d, 'checkout', '-q', 'main'); git(d, 'checkout', '-qb', 'exp')
        os.makedirs(os.path.join(d, 'experiments', 'x y')); open(os.path.join(d, 'experiments', 'x y', 'page.html'), 'w').write('1'); open(os.path.join(d, 'experiments', 'x y', 'model.glb'), 'w').write('1')
        git(d, 'add', '-A'); git(d, 'commit', '-qm', 'exp')
        got2 = changed_games.touched_games('0' * 40)
        ok2 = got2 == []
        print(('PASS' if ok2 else 'FAIL') + ' a push that only adds files under experiments/ runs no game\'s tests: %s' % got2)
        git(d, 'checkout', '-q', 'main'); git(d, 'checkout', '-qb', 'lib')
        os.makedirs(os.path.join(d, 'library', 'icons')); open(os.path.join(d, 'library', 'icons', 'a.webp'), 'w').write('1'); open(os.path.join(d, 'index.html'), 'w').write('1')
        git(d, 'add', '-A'); git(d, 'commit', '-qm', 'lib')
        got3 = changed_games.touched_games('0' * 40)
        ok3 = got3 == []
        print(('PASS' if ok3 else 'FAIL') + ' a push that only changes the library page runs no game\'s tests: %s' % got3)
        git(d, 'checkout', '-q', 'main'); git(d, 'checkout', '-qb', 'lab')
        os.makedirs(os.path.join(d, 'games', 'a', 'tools', 'lab')); os.makedirs(os.path.join(d, 'games', 'a', 'units'))
        open(os.path.join(d, 'games', 'a', 'tools', 'lab', 'u.js'), 'w').write('1'); open(os.path.join(d, 'games', 'a', 'units', 's.py'), 'w').write('1')
        git(d, 'add', '-A'); git(d, 'commit', '-qm', 'lab')
        got4 = changed_games.touched_games('0' * 40)
        ok4 = got4 == []
        print(('PASS' if ok4 else 'FAIL') + ' a push that only changes a game\'s lab and units folders runs no game\'s tests: %s' % got4)
        return ok and ok2 and ok3 and ok4

if __name__ == '__main__': sys.exit(0 if main() else 1)
