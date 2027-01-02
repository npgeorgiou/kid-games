"""How alike two pieces are in shape (size taken out): symmetric Chamfer distance: 300 surface samples of each piece to the nearest of 3000 dense samples of the other (so two copies of one surface meshed differently come out near 0), both ways, averaged.
1. Frame: helmets as worn (his frame: z up, face +y; EB2 turned into it), width 1, centred, also mirrored; other pieces in their main axes (PCA, each axis pointing to its heavier side), longest side 1, centred, also mirrored.
2. Every piece against every piece of its kind, centred; then the 12 nearest EB1 and the 12 nearest EB2 of each are fitted by translation-only ICP (Besl & McKay, 6 rounds) and keep the better value.
3. Kept: pairs under 0.015 and each piece's 12 nearest, with their size ratio (pairs kept from before take the ratio of today's sizes)."""
from common import *
import gzip
import os,json,pickle,numpy as np,itertools,json,sys
from scipy.spatial import cKDTree
E2=pickle.load(open(W+'eb2_items.pkl','rb'))['items'];E1=pickle.load(open(W+'eb1_items.pkl','rb'))
def samples(P,F,n=400,seed=0):
    A=P[F];a=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)+1e-12;r=np.random.default_rng(seed)
    t=r.choice(len(F),n,p=a/a.sum());u,v=r.random(n),r.random(n);m=u+v>1;u[m],v[m]=1-u[m],1-v[m]
    return A[t,0]+u[:,None]*(A[t,1]-A[t,0])+v[:,None]*(A[t,2]-A[t,0])
items=[]
for p in E1:items.append(dict(id=p['id'],kind=p['kind'],P=np.asarray(p['P'],float),F=np.asarray(p['F'])))
for p in E2:
    P=p['P'][:,[0,2,1]].copy()                      # mod (x, y up, z front) -> his (x, y front, z up)
    items.append(dict(id=p['id'],kind=p['kind'],P=P,F=p['F']))
for it in items:
    S=samples(it['P'],it['F'],3000)
    if it['kind']=='helmet':
        lo,hi=S.min(0),S.max(0);w=hi[0]-lo[0];it['size']=w;X=(S-(lo+hi)/2)/w
    else:
        c=S.mean(0);_,_,Vt=np.linalg.svd(S-c,full_matrices=False);X=(S-c)@Vt.T;X*=np.where((X**3).sum(0)<0,-1,1);e=np.ptp(X,0).max();it['size']=e;X=X/e;X-=(X.min(0)+X.max(0))/2
    it['V']=[X,X*[-1,1,1]];it['T']=[cKDTree(v) for v in it['V']];it['q']=[v[::10] for v in it['V']]
def dist(i,j,v,s):        # piece i as it stands, piece j in its frame v, moved by s: both ways
    return (items[j]['T'][v].query(items[i]['q'][0]+s)[0].mean()+items[i]['T'][0].query(items[j]['q'][v]-s)[0].mean())/2
def coarse(i,j):return min(dist(i,j,v,0) for v in (0,1))
def fitted(i,j):           # translation-only ICP: s moves piece i onto piece j
    best=9
    for v in (0,1):
        s=np.zeros(3);A=items[i]['q'][0];B=items[j]['q'][v];TA,TB=items[i]['T'][0],items[j]['T'][v]
        for _ in range(6):
            _,k1=TB.query(A+s);_,k2=TA.query(B-s)
            s+=((TB.data[k1]-(A+s)).mean(0)+(B-s-TA.data[k2]).mean(0))/2
        best=min(best,dist(i,j,v,s))
    return best
game=[it['id'][:3] for it in items]
def one(i):
    I=[j for j in KI[items[i]['kind']] if j!=i];d=np.array([coarse(i,j) for j in I]);out={}
    for g in ('EB1','EB2'):
        for b in [b for b in np.argsort(d) if game[I[b]]==g][:12]:
            j=I[b];d[b]=min(d[b],fitted(i,j))
    for b in set(np.nonzero(d<.015)[0])|set(np.argsort(d)[:12]):
        j=I[b];out[tuple(sorted((i,j)))]=(d[b],max(items[i]['size'],items[j]['size'])/min(items[i]['size'],items[j]['size']))
    return out
KI={k:[i for i,it in enumerate(items) if it['kind']==k] for k in ['helmet','shield','torc','weapon','scabbard','quiver']}
from multiprocessing import Pool
# a piece already compared keeps its pairs (by its lasting id; EB1 ids renamed through eb1_id_map.json); only new pieces are compared
ids=[it['id'] for it in items];at={x:i for i,x in enumerate(ids)};pairs={};old=set()
if os.path.exists(EB+'/source/eb_pieces_alike.pkl.gz'):
    O=pickle.load(gzip.open(EB+'/source/eb_pieces_alike.pkl.gz'));ren=json.load(open(EB+'/source/eb1_id_map.json')) if os.path.exists(EB+'/source/eb1_id_map.json') else {}
    name=[ren.get(x,x) for x in O['ids']];old={x for x in name if x in at}
    for (i,j),v in O['pairs'].items():
        a,b=at.get(name[i]),at.get(name[j])
        if a is not None and b is not None:pairs[tuple(sorted((a,b)))]=(v[0],max(items[a]['size'],items[b]['size'])/min(items[a]['size'],items[b]['size']))      # likeness stays, the size ratio is of the sizes now
new=[i for i,x in enumerate(ids) if x not in old];print(len(new),'new pieces to compare',flush=True)
with Pool() as pool:
    for o in pool.imap_unordered(one,new,chunksize=4):
        for k,v in o.items():pairs[k]=min(pairs.get(k,v),v)
print(len(items),'pieces',len(pairs),'pairs',flush=True)
pickle.dump(dict(ids=[it['id'] for it in items],pairs=pairs),gzip.open(EB+'/source/eb_pieces_alike.pkl.gz','wb'))
