"""Three Bases cards for tools/design.py: does a card do this effect, and are the cards of one character really played together (3 real decks or more)?"""
import contextlib, io, itertools, os, re, sys
import check_sources
DB = os.path.join(os.environ.get('THREE_BASES', os.path.join(check_sources.GAME, '..', '..', '..', 'three-bases')), 'library', 'cards_db')
# effect: (the library's own concept, what the card's text says)
MEANS = dict(hit=('damage', r'\b(deal|damage)\b'), heal=('heal', r'\bheal|restore|regain'), burn=('damage_over_time', r'poison\b|\bburn|\bbleed'), regen=('regeneration', r'regenerat|(turn|round)[^.]{0,30}(heal|restore)|vitality'),
 strong=('attack_gain', r'\+\d+[|/ ]|\bboost|gain \d+ strength'), next=('temporary_buff', r'next attack|this turn[^.]{0,30}(\+|boost|strength)|double[^.]{0,20}(attack|damage)'), weak=('stat_loss', r' -\d+[|/]|-\d+ (attack|power|strength)|\bweak|frostbite'),
 hard=('damage_reduction', r'less damage|give[^.]{0,30}(armor|tough)|\+0[|/]\+\d'), soft=('debuff', r'vulnerable|remove[^.]{0,20}armor|additional damage|-0[|/]-'), mark=('mark_target', r'\bmark(ed|s)?\b|vulnerable|bounty'), stun=('disable', r'\bstun|freeze|frozen|\block an|can.t attack|cannot attack'),
 guard=('taunt', r'provoke|taunt|defender|protect|redirect'), taunt=('taunt', r'provoke|taunt|challenger|must attack|defender'), answer=('counterattack', r'thorns|strikes? back|(attacked|damaged|hit)[^.]{0,30}(deal|damage)|counterattack'), root=('immobilize', r'(can.t|cannot) move|\broot|immobili|\bweb|entangl'),
 hide=('stealth', r'elusive|stealth|\bhid|(can.t|cannot) be (blocked|targeted|attacked)|ambush|phantom'), block=('player_block_armor', r'\bblock\b|\barmor|shield|barrier'), late=('exhaust', r'slow|delay|exhausted|next turn'), soon=('first_strike', r'quick|first strike|rush|celerity|haste'),
 save=('cheat_death', r'(can.t|cannot) die|survive|would (die|be destroyed)|immortal|rebirth|tough'), cure=('silence', r'purify|cleanse|dispel|(remove|cure)[^.]{0,30}(negative|debuff|poison|bleed|status)'), strip=('silence', r'silence|dispel|purify|(remove|destroy|lose)[^.]{0,30}(shield|armor|effects|abilit|boost)|reset'),
 steal=('steal', r'steal|seize|drain|(gain|take) control'), push=('forced_movement', r'\bpush|(move|teleport|return|knock|throw)[^.]{0,15}(an?|the|target|all|any)[^.]{0,12}(enemy|unit|minion|creature)'), pull=('forced_movement', r'\bpull|(move|teleport)[^.]{0,15}(an?|the|target|all|any)[^.]{0,12}(enemy|unit|minion|creature)|vice|lure'),
 forward=('movement', r'\bcharge\b|move (self|this|me)|\bjump|\bdash|leap|moves? forward|fly to'), back=('movement', r'move self|recall me|return (me|this|self)|retreat|move (this|me)|\bjump|\bdash'), trade=('swap', r'swap|switch|exchange'), summon=('summon', r'summon|spawn'), eat=('sacrifice', r'sacrifice|consume|devour|(destroy|kill) an? (other )?(friendly|ally|allied)'),
 pay=('friendly_fire', r'(damage|lose)[^.]{0,12}(self|yourself|this|me\b|your general|your nexus|hp)|damage an? all'), pierce=('piercing', r'ignor|pierc|overwhelm'), doom=('delayed', r'next turn|after \d+ turn|countdown|in \d+ turn|timer|bomb'), infight=('fight_enemy', r'strike each other|\bfight|enemies strike|\bduel|confus'), ward=('shield', r'\bshield|barrier|artifact|prevent|spellshield|negate'))
_P = None
def library():
    global _P
    if _P: return _P
    if not os.path.exists(os.path.join(DB, 'cards.sqlite')): sys.exit('the Three Bases library is not here: run python3 tools/library.py proven once, it fetches it')
    import sqlite3
    here, argv, path = os.getcwd(), sys.argv, sys.path[:]; own = sys.modules.pop('ask', None)
    try:
        os.chdir(DB); sys.path.insert(0, DB); sys.argv = ['ask.py', 'all', 'proven', '--generic', '--enemies']
        with contextlib.redirect_stdout(io.StringIO()): import ask, faction_asks, proven_asks
        c = sqlite3.connect('cards.sqlite'); p = proven_asks.Proven(faction_asks.Ctx(c, [r[0] for r in c.execute('select distinct game from card')], ask.short_text, ask.SUB), True, True)
        text = {i: re.sub(r'\s+', ' ', p.show(i).split(': ', 1)[-1]) for i in p.game}
    finally: os.chdir(here); sys.argv = argv; sys.path[:] = path; sys.modules.pop('ask', None); own and sys.modules.__setitem__('ask', own)
    _P = (p, text, {(p.name(i).lower(), p.game[i]): i for i in p.game}); return _P
def fits(i, verbs):
    """How well a card does what an ability does: the share of its effects the card has too; a plain hit counts little beside others."""
    p, text, _ = library(); w = [(1 if v != 'hit' or len(verbs) == 1 else .25) for v in verbs]
    got = [x * (1.2 if MEANS[v][0] in p.does[i] else 1 if re.search(MEANS[v][1], text[i], re.I) else 0) for v, x in zip(verbs, w)]
    return sum(got) / sum(w)
def together(a, b): return len(library()[0].holds[a] & library()[0].holds[b])
def group(abilities, used=()):
    """The best cards, one for each ability, each played with another of them in at least 3 real decks; None when real players never play such things together."""
    p, text, _ = library(); lists = []
    for v in abilities:
        l = sorted(((fits(i, v) - len(text[i]) / 400 - .3 * (i in used), i) for i in p.game if fits(i, v) >= .6), reverse=True)[:500]; lists.append(l)
    if len(lists) == 1: return [lists[0][0][1]] if lists[0] else None
    best = (-9, None)
    for g in sorted(set(p.game.values())):
        L = [[x for x in l if p.game[x[1]] == g][:90] for l in lists]
        for s, a in L[0]:
            for r, b in L[1]:
                if a == b: continue
                ab = together(a, b) >= 3
                if len(L) == 2:
                    if ab and s + r > best[0]: best = (s + r, [a, b])
                    continue
                for q, c in L[2]:
                    if s + r + q <= best[0]: break
                    if c in (a, b): continue
                    ac, bc = together(a, c) >= 3, together(b, c) >= 3
                    if (ab or ac) and (ab or bc) and (ac or bc): best = (s + r + q, [a, b, c])
    return best[1]
