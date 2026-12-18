#!/usr/bin/env python3
# Loops in the Three Bases card library: python3 tools/library_loops.py <three-bases clone> <concept> <concept> ...
# 1. A link A -> B means card pairs where an effect of A sets off B, in at least MIN_GAMES library games (library/cards_db mechanics.feeds).
# 2. A loop is four different concepts each linked to the next and the last to the first; only the concepts given are used (the family's own kinds of effect).
# 3. Loops are printed strongest first with the games each link is seen in. Read the cards behind each link with ask.py before using one.
import collections, os, sqlite3, sys
MIN_GAMES, TOP = 3, 15
GAMES = ['duelyst', 'faeria', 'gwent', 'inscryption', 'into_the_breach', 'marvel_snap', 'monster_train', 'runeterra', 'stormbound', 'sts1']


def main(clone, concepts):
    db = os.path.join(clone, 'library', 'cards_db')
    sys.path.insert(0, db); os.chdir(db)
    import mechanics
    c = sqlite3.connect('cards.sqlite')
    seen = collections.defaultdict(dict)
    for a in concepts:
        for b, per in mechanics.feeds(c, GAMES, a, top=80):
            if b in concepts and b != a: seen[a][b] = len(per)
    out = {a: [b for b in seen[a] if seen[a][b] >= MIN_GAMES] for a in seen}
    loops = set()
    for a in out:
        for b in out[a]:
            for x in out.get(b, []):
                for d in out.get(x, []):
                    if len({a, b, x, d}) == 4 and a in out.get(d, []):
                        loops.add(min([(a, b, x, d), (b, x, d, a), (x, d, a, b), (d, a, b, x)]))
    weight = lambda k: [seen[k[i]][k[(i + 1) % 4]] for i in range(4)]
    for k in sorted(loops, key=lambda k: -sum(weight(k)))[:TOP]: print(' > '.join(k + (k[0],)), weight(k))
    print('%d loops' % len(loops))


if __name__ == '__main__':
    if len(sys.argv) < 6: sys.exit('python3 tools/library_loops.py <three-bases clone> <four or more concepts>')
    main(sys.argv[1], sys.argv[2:])
