"""1. Every helmet, shield, torc and wielded weapon variant of the EB2 foot units (no slingers) with its homes.
2. One scale for all: EB1 shoulder height / EB2 shoulder height of the mods' T-posed bodies, about the sole (scale.py).
3. Weapons and shields: a variant made of parts lying apart (a javelin in the hand and spare ones in the other, a bow and its arrow) gives one piece per part: connected parts (points in one place joined) closer than 3 cm are one. A shield keeps only its boards (parts of at least 30% of the biggest part's area: straps and javelins behind it go); weapon scraps under 6 triangles go.
4. Identical copies in several meshes are one piece with all their sources."""
from common import *
import sys,pickle,json,hashlib,collections,numpy as np
from homes_eb2 import *
S=1.524/1.505;SOLE1,SOLE2=-0.976,-0.958
d=pickle.load(open(W+'eb2_all.pkl','rb'))['out'];low={k.lower():k for k in d}
by=collections.defaultdict(list)                # mesh -> (unit, its culture, homes)
for u in US:
    if u['sling']:continue
    for m in dict.fromkeys(x.lower() for x in u['meshes']):
        c,h=unit_homes(u,m)
        if h:by[m].append((u['name'],c,h))
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
def parts(X,F):
    n=len(X);_,same=np.unique(np.round(X,4),axis=0,return_inverse=True);same=same.ravel()
    lab=lambda a,b,k:connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(k,k)),directed=False)
    k,g=lab(np.r_[F[:,0],F[:,1],np.arange(n)],np.r_[F[:,1],F[:,2],n+same],2*n);g=g[:n]          # triangles sharing a point, and points in one place
    pr=cKDTree(X).query_pairs(.03,output_type='ndarray')
    if len(pr):g=lab(g[pr[:,0]],g[pr[:,1]],k)[1][g]                                              # parts closer than 3 cm
    out=[]
    for c in np.unique(g):
        f=F[g[F[:,0]]==c];A=X[f];v=np.unique(f)
        out.append((X[v],np.searchsorted(v,f),np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1).sum()/2))
    return out
def pieces(kind,X,F):
    if kind=='weapon':return [(x,f) for x,f,a in parts(X,F) if len(f)>=6]
    if kind=='shield':
        p=parts(X,F);m=max(a for *_,a in p);return [(x,f) for x,f,a in p if a>=.3*m]
    return [(X,F)]
P={}
for m,us in by.items():
    if m not in low:print('missing',m);continue
    for it in d[low[m]]['items']:
        homes=sorted({h for _,_,h in us for h in h})
        if it['kind']=='shield':homes=[h for h in homes if h not in OTH]        # no work on the Other factions' shields
        if not homes:continue
        X=it['P'].astype(float).copy();X[:,1]=(X[:,1]-SOLE2)*S+SOLE1;X[:,0]*=S;X[:,2]*=S
        ps=pieces(it['kind'],X,it['F'])
        for j,(Y,G) in enumerate(ps):
            key=hashlib.md5(it['kind'].encode()+np.round(Y,4).tobytes()+G.tobytes()).hexdigest()
            p=P.setdefault(key,dict(kind=it['kind'],P=Y,F=G,src=[]))
            src=dict(mesh=low[m],group=it['group'],variant=it['variant'],part='%d of %d'%(j+1,len(ps)),units=[])
            for n,c,h in us:
                hh=[x for x in h if x in homes]
                if hh:src['units'].append(dict(unit=n,people=c,homes=hh))
            if src['units']:p['src'].append(src)
L=[p for p in P.values() if p['src']];L.sort(key=lambda p:(['helmet','shield','torc','weapon'].index(p['kind']),p['src'][0]['mesh'],p['src'][0]['variant']))
for i,p in enumerate(L):
    p['id']='EB2 %s %d'%(p['kind'],i+1)
    hs=sorted({h for s in p['src'] for u in s['units'] for h in u['homes']})
    p['factions']=[h for h in hs if h[0].isupper()];p['home_cultures']=[h for h in hs if h.islower()]
    cul={FAC.get(h,OTH.get(h)) for h in p['factions']}|set(p['home_cultures'])|{u['people'] for s in p['src'] for u in s['units'] if u['people']}
    p['cultures']=[c for c in CUL if c in cul]
pickle.dump(dict(items=L,scale=S,sole=(SOLE2,SOLE1)),open(W+'eb2_items.pkl','wb'))
print(len(L),collections.Counter(p['kind'] for p in L))
print(collections.Counter(c for p in L for c in p['cultures']))
