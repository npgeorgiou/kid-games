"""Exact EB2 copies become one piece (EB1 was done before), keeping every source.
1. Exact: the same kind (and weapon type), Chamfer distance under 0.0003 (the gap: next pairs start at 0.001) and sizes within 1%, from alike.pkl; copies of copies join too.
2. The piece with the lowest number stays; it takes all sources (meshes, variants, units, their people and homes), so its factions and cultures are all of theirs; `copies` lists the numbers it took in.
3. Pairs of a merged piece go to the one that stays. Writes W/eb2_merged.pkl (items, pairs by id)."""
from common import *
import gzip
import pickle,collections
E=pickle.load(open(W+'eb2_items.pkl','rb'));A=pickle.load(gzip.open(EB+'/source/eb_pieces_alike.pkl.gz'));ids=A['ids']
by={p['id']:p for p in E['items']};num=lambda x:int(x.split()[-1])
par={x:x for x in by}
def root(x):
    while par[x]!=x:par[x]=par[par[x]];x=par[x]
    return x
for (i,j),(d,r) in A['pairs'].items():
    a,b=ids[i],ids[j]
    if a in by and b in by and d<3e-4 and r<1.01 and by[a]['kind']==by[b]['kind'] and by[a].get('wtype')==by[b].get('wtype'):
        x,y=sorted((root(a),root(b)),key=num);par[y]=x
G=collections.defaultdict(list)
for x in by:G[root(x)].append(x)
L=[]
for k in sorted(G,key=num):
    p=dict(by[k]);p['copies']=sorted([x for x in G[k] if x!=k],key=num);p['src']=[s for x in sorted(G[k],key=num) for s in by[x]['src']]
    p['factions']=sorted({h for x in G[k] for h in by[x]['factions']});p['cultures']=[c for c in ['hellenic','celtic','thracian','eastern','germanic','iberian','carthaginian','italic'] if any(c in by[x]['cultures'] for x in G[k])]
    L.append(p)
to={x:root(x) if x in by else x for x in ids};P={}
for (i,j),v in A['pairs'].items():
    a,b=to[ids[i]],to[ids[j]]
    if a!=b:k=tuple(sorted((a,b)));P[k]=min(P.get(k,v),v)
pickle.dump(dict(items=L,pairs=P,scale=E['scale']),open(W+'eb2_merged.pkl','wb'))
print(len(E['items']),'EB2 pieces ->',len(L),collections.Counter(p['kind'] for p in L))
