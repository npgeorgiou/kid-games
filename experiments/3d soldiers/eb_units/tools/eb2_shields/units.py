from mod_files import *
import collections
T=open(D+'unit_models/battle_models.modeldb',encoding='latin-1').read().split('\n')
S=re.compile(r'^(\d+) (.*?) ?$')
def st(l):
    m=S.match(l);return m[2] if m and m[2] and not re.match(r'^[\d. -]+$',m[2]) and int(m[1])==len(m[2]) else None
M={}
cur=None
for i,l in enumerate(T):
    e=re.match(r'^\d+ (unit_models.*\.mesh)',l,re.I)
    if e and cur is not None:cur['mesh'].append(e[1]);continue
    s=st(l)
    if not s:continue
    n=st(T[i+1]) if i+1<len(T) else None
    if '/' not in s and not (n and n.lower().endswith('.texture')) and any(re.match(r'^\d+ unit_models.*\.mesh',x,re.I) for x in T[i+1:i+4]):
        cur=M[s.lower()]=dict(mesh=[],tex=collections.defaultdict(list));continue
    if cur is None:continue
    if s.lower().endswith('.mesh'):cur['mesh'].append(s)
    elif n and n.lower().endswith('.texture') and '/' not in s:cur['tex'][s.lower()].append(n)
def units():
    raw=open(D+'export_descr_unit.txt',encoding='latin-1').read()
    txt=open(D+'text/export_units.txt',encoding='utf-16').read()
    N={k.lower():v.strip() for k,v in re.findall(r'(?m)^\{([^}]+)\}(.*)$',txt)}
    rec=collections.defaultdict(set);cul=collections.defaultdict(set)
    sm=open(D+'descr_sm_factions.txt',encoding='latin-1').read()
    for f,c in re.findall(r'(?m)^faction\s+(\w+).*\n(?:[^\n]*\n)*?culture\s+(\w+)',sm):cul[c].add(f)
    for u,fs in re.findall(r'recruit_pool\s+"([^"]+)".*?factions\s*\{([^}]*)\}',open(D+'export_descr_buildings.txt',encoding='latin-1').read()):
        for f in filter(None,map(str.strip,fs.split(','))):rec[u.lower()]|=cul.get(f,{f})
    out=[]
    for b in re.split(r'(?m)^type\s+',raw)[1:]:
        t=b.split('\n')[0].split(';')[0].strip().lower();g=lambda k:[x.split(';')[0].strip() for x in re.findall(r'(?m)^'+k+r'\s+(.*)$',b)]
        if not re.match('infantry|cavalry',(g('category') or [''])[0]):continue
        era=set()
        for e in re.findall(r'(?m)^;?\s*era \d\s+(.*)$',b):era|={x.strip() for x in e.split(';')[0].split(',') if x.strip()}
        ms=[x.split(',')[0].strip().lower() for x in g('soldier')]+[y.strip().lower() for x in g('armour_ug_models') for y in x.split(',')]
        d=g('dictionary')[0].split()[0].lower()
        out.append(dict(type=t,name=N.get(d,d),models=list(dict.fromkeys(ms)),off=[x.lower() for x in g('officer')],era=era-{'slave'},rec=rec[t]-{'slave'},merc='mercenary_unit' in b,own={x.strip() for x in g('ownership')[0].split(',')}))
    return out
