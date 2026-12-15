"""Which keywords the cards of a concept also carry, compared with the average of their game (lift).
Run from three-bases/library/cards_db:  python3 keyword_lift.py <faction letter or name> [concept ...]
Writes markdown to stdout. Lift = share of the concept's cards that carry the keyword / share of the game's cards that carry it."""
import sqlite3, sys, csv, math, collections

DB = 'cards.sqlite'
KERNEL = '../../factions/roster/work/kernel_factions.tsv'
MIN_CARDS = 8      # cards with the concept in a game
MIN_BOTH = 3       # cards with both concept and keyword in a game
MIN_LIFT = 2.0

def load():
    c = sqlite3.connect(DB)
    kw = {r[0]: r[1] for r in c.execute("select id,name from card where is_keyword=1")}
    games = {r[0]: r[1] for r in c.execute("select id,game from card where is_keyword=0")}
    gsize = collections.Counter(games.values())
    ckw = collections.defaultdict(set)
    for card, k in c.execute("select card,keyword from card_keyword"):
        if card in games and k in kw: ckw[card].add(k)
    gk = collections.Counter()
    for card, ks in ckw.items():
        for k in ks: gk[(games[card], k)] += 1
    concept_cards = collections.defaultdict(set)
    for card, con in c.execute("select distinct card,concept from flat_concept"):
        if card in games: concept_cards[con].add(card)
    return kw, games, gsize, ckw, gk, concept_cards

def lifts(concept, kw, games, gsize, ckw, gk, concept_cards):
    per_game = collections.defaultdict(list)
    cards_by_game = collections.defaultdict(list)
    for card in concept_cards.get(concept, ()): cards_by_game[games[card]].append(card)
    rows = collections.defaultdict(list)   # keyword name -> [(game, lift, both, n)]
    for g, cards in cards_by_game.items():
        if len(cards) < MIN_CARDS: continue
        both = collections.Counter(k for card in cards for k in ckw.get(card, ()))
        for k, n in both.items():
            if n < MIN_BOTH: continue
            base = gk[(g, k)] / gsize[g]
            lift = (n / len(cards)) / base
            if lift >= MIN_LIFT: rows[kw[k]].append((g, lift, n, len(cards)))
    out = []
    for name, lst in rows.items():
        support = sum(x[2] for x in lst)
        mean = sum(x[1] for x in lst) / len(lst)
        out.append((mean * math.log2(1 + support), name, lst, mean, support))
    out.sort(reverse=True)
    return out

def main():
    who = sys.argv[1]
    kw, games, gsize, ckw, gk, cc = load()
    fac = {r['letter']: r for r in csv.DictReader(open(KERNEL), delimiter='\t')}
    row = fac.get(who) or next(r for r in fac.values() if r['name'].lower() == who.lower())
    concepts = sys.argv[2:] or row['kernel'].split(',')
    print(f"## {row['name']}: {row['does']}\n")
    for con in concepts:
        res = lifts(con, kw, games, gsize, ckw, gk, cc)
        n = len(cc.get(con, ()))
        print(f"**{con}** ({n} cards)")
        for _, name, lst, mean, support in res[:6]:
            gs = ', '.join(f"{g} x{lift:.0f} ({n}/{m})" for g, lift, n, m in sorted(lst, key=lambda x: -x[1])[:3])
            print(f"- {name}: mean lift {mean:.1f}, {support} cards; {gs}")
        if not res: print("- none above the filter")
        print()
main()
