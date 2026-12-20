#!/usr/bin/env python3
# Which games a change touches, so the push check (pre-push) runs only their tests (owner 24 Nov: a push in one game runs only that game's tests).
# 1. Text files (.md, .txt), everything in tools/ except the code games load (tools/physics, tools/cues, tools/icons) and the checks themselves (.githooks/, .github/) touch no game (owner 6 Dec).
# 2. Whole top-level folders no game loads (experiments/, mechanics_exploration/, library/) and the library page index.html at the top touch no game, whatever the file type (owner 15 Dec; 16 Dec: the library page has its own check, library/tools/test_library.py).
# 3. A game's design files (games/<game>/units/, games/<game>/units-network.html) are read by no game: they touch no game (owner 20 Dec).
# 4. Any other changed file in games/<game>/ touches that game; anywhere else (shared code) it touches every game.
# 5. A games/ folder without its built page is not a game yet and is never checked.
# 6. An unknown starting commit (a new branch, a first push) touches every game.
import os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


SHARED_TOOLS = ('physics', 'cues', 'icons')  # the only tools/ folders the games load
NON_GAME_DIRS = ('experiments', 'mechanics_exploration', 'library')  # top-level folders no game loads


def all_games():
    # A game is a games/<game>/ folder holding its built page (<game>.html); a folder with only a design doc is not a game yet.
    return sorted(g for g in os.listdir(os.path.join(ROOT, 'games')) if os.path.exists(os.path.join(ROOT, 'games', g, g + '.html')))


def start_commit(base):
    # Where this branch's change starts: the last commit it shares with <base>; None when <base> is unknown.
    # A new branch's first push has no commit before it (all zeros): its change starts where it left main (owner 24 Nov: not every game's tests).
    if not base or set(base) == {'0'}: base = 'origin/main'
    if subprocess.run(['git', 'cat-file', '-e', base + '^{commit}'], cwd=ROOT, capture_output=True).returncode:
        return None
    return subprocess.run(['git', 'merge-base', base, 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip() or base


def changed_files(base):
    start = start_commit(base)
    if start is None: return None
    return subprocess.run(['git', 'diff', '--name-only', '-z', start, 'HEAD'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\0')[:-1]  # -z: names with spaces stay whole


def touched_games(base):
    files = changed_files(base)
    games = all_games()
    if files is None: return games
    touched = set()
    for f in files:
        parts = f.split('/')
        if f.endswith(('.md', '.txt')) or f == 'index.html' or parts[0] in ('.githooks', '.github') + NON_GAME_DIRS or (parts[0] == 'tools' and parts[1:2] and parts[1] not in SHARED_TOOLS): continue
        if parts[0] == 'games' and len(parts) > 2 and (parts[2] == 'units' or parts[2] == 'units-network.html'): continue
        if parts[0] == 'games' and len(parts) > 2: touched.add(parts[1])
        else: return games
    return [g for g in games if g in touched]
