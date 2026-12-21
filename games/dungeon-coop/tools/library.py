#!/usr/bin/env python3
# Asks the Three Bases card library which real cards work together, for making abilities here. How to use it: ../corpus/how-to-make-abilities.md
#   python3 library.py ideas [word]                  the reasons two cards work together, most widely proven first
#   python3 library.py pairs <concept> <concept>     real pairs: the first card does one thing and sets off the second, which does the other
#   python3 library.py threes [concept|faction ...]  three cards in a chain: a character's 3 abilities
#   python3 library.py around "<card>"               what a card sets off and what sets it off
#   python3 library.py same_decks "<card>" "<card>" [...]     whether these cards are played together, and what ties each two
#   python3 library.py cards <concept> [concept ...]          the cards that do it, played together or not (for pushing, front and back)
#   python3 library.py proven                                 the words to ask with
#   --all shows every answer, not only the best; --game gwent asks one game (or several: gwent,stormbound)
# Any other question of the library's own ask.py works too. The answers are made there (library/cards_db/proven_asks.py), and so are the
# plain words (push, pull, stun, poison, guard, shield, grow ...). Here only two choices are made: all games with their enemies, and
# nothing about hands, decks, costs or resources (--generic), since this game has none.
# The library is the three-bases folder beside kid-games, or the folder in THREE_BASES; it is fetched when it is not there.
import os, subprocess, sys

HOME = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'three-bases'))
TB = os.environ.get('THREE_BASES', HOME)
DB = os.path.join(TB, 'library', 'cards_db')
if not os.path.isdir(TB): subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/npgeorgiou/three-bases', TB], check=True)
elif not os.path.exists(os.path.join(DB, 'proven_asks.py')) or 'same_decks' not in open(os.path.join(DB, 'proven_asks.py'), encoding='utf-8').read(): sys.exit(f'{TB} is an older copy or lacks the library folder: run git pull there, and git sparse-checkout disable')
args, games = sys.argv[1:], 'all'
if '--game' in args: k = args.index('--game'); games = args[k + 1]; del args[k:k + 2]
sys.exit(subprocess.run([sys.executable, 'ask.py', games] + args + ['--generic', '--enemies'], cwd=DB).returncode)
