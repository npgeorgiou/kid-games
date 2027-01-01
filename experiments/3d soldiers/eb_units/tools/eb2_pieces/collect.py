"""1. Every helmet, shield, torc and wielded weapon variant of the EB2 foot units (no slingers); its cultures are its units' own people, or the culture of the faction whose people have none (Armenians: Eastern). A faction of two peoples takes both cultures in the unit maker (ALSO there); pieces never spread to another culture.
2. One scale for all: EB1 shoulder height / EB2 shoulder height of the mods' T-posed bodies, about the sole (scale.py).
3. Pieces: a weapon or shield variant is split into its connected parts (points in one place joined); a part touching a longer one (under 3 cm) joins it when it is under half as long (a hilt, a guard, an axe head) or lies on its long axis (under 1.5 cm off it, parallel): javelins side by side in a bundle, crossed pila, a bow and its arrow stay apart. A shield's touching parts are one; it keeps its boards (parts of at least 30% of the biggest one's area); weapons under 30 cm long (hilts of sheathed swords, loose fletchings) and those over 7 cm thick in their middle third (quivers, bow cases) go. Identical copies in several meshes are one piece with all their sources."""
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
def parts(X,F,along):
    n=len(X);_,same=np.unique(np.round(X,4),axis=0,return_inverse=True);same=same.ravel()
    a,b=np.r_[F[:,0],F[:,1],np.arange(n)],np.r_[F[:,1],F[:,2],n+same]
    k,g=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(2*n,2*n)),directed=False);g=g[:n]          # triangles sharing a point, and points in one place
    C=[]
    for c in np.unique(g):
        f=F[g[F[:,0]]==c];A=X[f];v=np.unique(f);Y=X[v];m=Y.mean(0);ax=np.linalg.svd(Y-m,full_matrices=False)[2][0]
        C.append(dict(P=Y,F=np.searchsorted(v,f),area=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1).sum()/2,mid=m,ax=ax,len=np.ptp((Y-m)@ax),tree=cKDTree(Y)))
    C.sort(key=lambda c:-c['len'])
    out=[]
    for c in C:                                                     # longest first: a part joins a longer one it touches when it is under half as long (hilt, guard, axe head) or continues it on its axis
        host=next((o for o in out if o['tree'].query(c['P'],distance_upper_bound=.03)[0].min()<.03 and (not along or c['len']<.5*o['len'] or abs(c['ax']@o['ax'])>.95 and np.linalg.norm(np.cross(c['mid']-o['mid'],o['ax']))<.015)),None)
        if host:host['F']=np.r_[host['F'],c['F']+len(host['P'])];host['P']=np.r_[host['P'],c['P']];host['area']+=c['area']
        else:out.append(c)
    return out
def middle_thickness(Y):              # the thickness of a part's middle third along its length: a quiver or bow case is thick there, a weapon is not
    m=Y.mean(0);V=np.linalg.svd(Y-m,full_matrices=False)[2];Z=(Y-m)@V.T;t=(Z[:,0]-Z[:,0].min())/max(np.ptp(Z[:,0]),1e-9);M=Z[(t>1/3)&(t<2/3)]
    return np.ptp(M[:,2]) if len(M)>2 else 0
def pieces(kind,X,F):
    if kind=='weapon':return [(c['P'],c['F']) for c in parts(X,F,True) if np.ptp(c['P'],0).max()>=.3 and middle_thickness(c['P'])<=.07]
    if kind=='shield':
        p=parts(X,F,False);m=max(c['area'] for c in p);return [(c['P'],c['F']) for c in p if c['area']>=.3*m]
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
    cul={u['people'] or FAC.get(h,OTH.get(h,h)) for s in p['src'] for u in s['units'] for h in u['homes']}
    p['cultures']=[c for c in CUL if c in cul]
pickle.dump(dict(items=L,scale=S,sole=(SOLE2,SOLE1)),open(W+'eb2_items.pkl','wb'))
print(len(L),collections.Counter(p['kind'] for p in L))
print(collections.Counter(c for p in L for c in p['cultures']))
