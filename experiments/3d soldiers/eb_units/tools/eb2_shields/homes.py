"""Whose shield is it: the factions and cultures of every EB2 shield, from the mod's own unit lists.
A shield belongs to a faction only if one of that people's own units carries it; a unit a faction merely hires gives its shield to the unit's own culture
(a Libyan spearman's shield is Carthage's, never Ptolemaioi's). native() says which people each unit is of: change a wrong one there.
mod_lists.json.xz: K = every painted shield (its number = its place in the list: mesh, texture, part, the units that carry it per faction); units = the kind of each unit in the mod's unit list.
twins_and_living.json: same = the other numbers of the same painted design, checked by eye; other = designs not drawn yet (their pictures and traces are here like all others; draw one = a line in review.txt and one in drawings.txt, its number out of this list);
living = the shields with an animal, a person or a face on them.
Run alone, it writes homes, units, number, texture and living into ../symbols/eb2_shields.json without drawing anything again."""
import collections,json,lzma,os,re
HERE=os.path.dirname(os.path.abspath(__file__));LIST=os.path.join(HERE,'..','symbols','eb2_shields.json')
_m=json.loads(lzma.open(os.path.join(HERE,'mod_lists.json.xz')).read());K,U=_m['K'],_m['units'];N={'Sweboz':'Swêboz','Bosporan':'Bosporos'}
_t=json.load(open(os.path.join(HERE,'twins_and_living.json')));same={int(k):v for k,v in _t['same'].items()};LIVING=set(_t['living'])
HEL={'Makedonia','Epeiros','Koinon Hellenon','Arche Seleukeia','Ptolemaioi','Pergamon','Bosporos','Pontos','Baktria'}
def native(u,mesh):
    """culture of a unit, and the factions whose own troops it is (when they carry the shield)."""
    t=U[u] if u in U else '';g=t.split()[0] if t else '';f=mesh.split('/')[2]
    fol=collections.Counter(d['mesh'].split('/')[2] for d in K for x in d['homes'].values() if u in x);off=lambda x:'officer' in x;fol=collections.Counter({x:v for x,v in fol.items() if not off(x)}) or fol;has=lambda *a:any(x in fol for x in a);most=(fol.most_common(1) or [['']])[0][0]
    if 'machimoi' in t:return 'hellenic',{'Ptolemaioi'}
    if 'dahae' in t:return 'eastern',{'Pahlava'}
    if g in('steppe','arabian','indian','peasants'):return None,set()
    if g=='hellenistic':
        if 'indohell' in t or 'baktrioi' in t:return 'hellenic',{'Baktria'}
        if 'bosporan' in t:return 'hellenic',{'Bosporos'}
        if 'pontikoi' in t:return 'hellenic',{'Pontos'}
        if 'makedones' in t:return 'hellenic',HEL-{'Pontos','Baktria','Koinon Hellenon'}
        if 'spartiatai' in t or 'lakonikoi' in t:return 'hellenic',{'Koinon Hellenon'}
        return 'hellenic',HEL
    if g in('celtic','gaelic','caledonian'):
        if 'galatian' in t:return 'galatian',set()
        if has('eb_british_core','eb_british_regionals') or 'british' in t:return 'celtic',{'Pritanoi'}
        if 'boii' in t:return 'celtic',{'Boii'}
        if re.search('belg|nervii|eburones|triveri|arras',t):return 'celtic',{'Belgai'}
        if 'galathraikes' in t:return 'thracian',{'Getai'}
        if fol and not has('eb_celtic_core','eb_celtic_elite'):return 'celtic',set()          # the peoples round Gaul: helvetii, scordisci, taurisci, armoricans ...
        return 'celtic',{'Aedui','Arverni','Boii'}
    if g=='germanic':return 'germanic',{'Swêboz'} if most in('eb_sweboz','eb_officer_sweboz') else set()
    if g=='lugian':return 'germanic',{'Lugia'}
    if g=='celtiberian':return 'iberian',{'Arevaci'}
    if g=='iberian':return 'iberian',{'Lusotannan'} if most in('eb_leusitane','eb_officer_lusotannan') or 'lusitani' in t else set()
    if g=='carthaginian' or u=='Parashim Lubiyim':return 'carthaginian',{'Carthage'}
    if g=='roman' or 'sociorum' in t:return 'italic',{'Rome'}
    if g in('italic','ligurian'):return ('illyrian' if 'venetic' in t else 'italic'),set()
    if g=='getic':return 'thracian',{'Getai'}
    if g=='thracian':return ('hellenic',HEL-{'Koinon Hellenon'}) if 'katoikoi' in t else ('thracian',{'Getai'} if 'eb_dacian' in fol else set())
    if g=='illyrian':return 'illyrian',set()
    if g=='numidian' :return 'african',{'Numidia'}
    if g=='african':return 'african',{'Numidia'} if most=='eb_numidian' else set()
    if g=='eastern':
        if 'babylonian' in t:return 'eastern',set()
        if has('eb_caucasian_regionals'):return 'caucasian',{'Hayasdan'} if re.search('armenian|hai ',t) else set()
        if has('eb_anatolian_regionals'):return 'anatolian',{'Pontos','own'}
        return 'eastern',{'Pahlava','Baktria'} if has('eb_iranian','eb_baktrian','eb_parthian') else set()
    raise SystemExit((u,t))
_c={}
def nat(u,m):
    if u not in _c:_c[u]=native(u,m)
    return _c[u]
def homes(k):
    """home -> units of one painted shield of the mod."""
    d=K[k];H=collections.defaultdict(list)
    for h,x in d['homes'].items():
        h=N.get(h,h)
        for u in x:
            c,f=nat(u,d['mesh'])
            if c is None:continue
            q=next(iter(f)) if len(f)==1 else h if h in f else {'carthaginian':'Carthage'}.get(c,c)
            if u not in H[q]:H[q].append(u)
    return dict(H)
ORDER=['Makedonia','Epeiros','Koinon Hellenon','Arche Seleukeia','Ptolemaioi','Pergamon','Bosporos','Arverni','Pritanoi','Boii','Belgai','Getai','Pontos','Hayasdan','Swêboz','Lugia','Lusotannan','Arevaci','Carthage','Numidia','Rome','Aedui','Baktria','Pahlava','hellenic','celtic','galatian','thracian','illyrian','eastern','anatolian','caucasian','germanic','iberian','italic','african']
def by(i):
    H=collections.defaultdict(list)
    for k in [i,*same.get(i,[])]:
        for h,u in homes(k).items():H[h]+=[x for x in u if x not in H[h]]
    own={u for h in H if h[0].isupper() for u in H[h]}
    for h in [h for h in H if not h[0].isupper()]:
        H[h]=[u for u in H[h] if u not in own]
        if not H[h]:del H[h]
    return {h:H[h] for h in sorted(H,key=ORDER.index)}
def about(no):
    """What eb2_shields.json says of shield no, besides its name, tags and outlines."""
    b=by(no);d=K[no];return dict(no=no,homes=list(b),by=b,units=list(dict.fromkeys(u for v in b.values() for u in v)),living=no in LIVING,mesh=d['mesh'],texture=d['tex'].split('|'),part=d['part'][1])
if __name__=='__main__':
    L=json.load(open(LIST,encoding='utf-8'))
    for s in L:s.update(about(s['no']))
    json.dump(L,open(LIST,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print(len(L),collections.Counter(h for s in L for h in s['homes']))
