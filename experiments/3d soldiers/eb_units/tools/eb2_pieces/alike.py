"""How alike two pieces are: symmetric Chamfer distance (mean nearest-point distance both ways) between 400 surface samples.
1. Frame: helmets stand as worn (his frame: z up, face +y; EB2 turned into it), scaled to width 1, centred; other pieces in their PCA axes, longest side 1, all 8 axis flips tried.
2. Fit: translation-only ICP (Besl & McKay), 6 rounds, from the centred start.
3. Candidates: the 40 nearest by a box-proportion descriptor per piece, then Chamfer on those."""
from common import *
import pickle,numpy as np,itertools,json,sys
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
FL=[np.diag(s) for s in itertools.product([1,-1],repeat=3)]
for it in items:
    S=samples(it['P'],it['F'])
    if it['kind']=='helmet':
        lo,hi=S.min(0),S.max(0);w=hi[0]-lo[0];it['size']=w;it['V']=[(S-(lo+hi)/2)/w]
    else:
        c=S.mean(0);_,_,Vt=np.linalg.svd(S-c,full_matrices=False);X=(S-c)@Vt.T;e=np.ptp(X,0).max();it['size']=e;it['V']=[X@f/e for f in FL]
    X=it['V'][0];it['desc']=np.sort(np.ptp(X,0)) if it['kind']!='helmet' else np.ptp(X,0)
def chamfer(A,B,rounds=6):
    tb=cKDTree(B);s=np.zeros(3)
    for _ in range(rounds):
        d1,i1=tb.query(A+s);ta=cKDTree(A+s);d2,i2=ta.query(B)
        s+=((B[i1]-(A+s)).mean(0)+(B-(A+s)[i2]).mean(0))/2
    d1,_=tb.query(A+s);d2,_=cKDTree(A+s).query(B);return (d1.mean()+d2.mean())/2
def one(i):
    k=items[i]['kind'];I=KI[k];D=DE[k];a=I.index(i);out={}
    for b in np.argsort(np.abs(D-D[a]).sum(1))[:41]:
        j=I[b]
        if j==i:continue
        A=items[i]['V'][0];B=min(items[j]['V'],key=lambda B:chamfer(A,B,0))         # the best flip without fitting, then fitted
        out[tuple(sorted((i,j)))]=(chamfer(A,B),max(items[i]['size'],items[j]['size'])/min(items[i]['size'],items[j]['size']))
    return out
KI={k:[i for i,it in enumerate(items) if it['kind']==k] for k in ['helmet','shield','torc','weapon']};DE={k:np.array([items[i]['desc'] for i in I]) for k,I in KI.items()}
from multiprocessing import Pool
pairs={}
with Pool() as pool:
    for o in pool.imap_unordered(one,range(len(items)),chunksize=8):pairs.update(o)
print(len(items),'pieces',len(pairs),'pairs',flush=True)
pickle.dump(dict(ids=[it['id'] for it in items],pairs=pairs),open(W+'alike.pkl','wb'))
