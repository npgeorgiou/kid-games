from common import *
import pickle,numpy as np,glob,sys,re
import cas
def meas(P):   # T-pose body: arm span, shoulder height (top of the arm at |x|>0.6 of the span) above the foot sole, head top
    P=np.asarray(P);s=np.abs(P[:,0]).max();arm=P[np.abs(P[:,0])>.6*s]
    return 2*s,arm[:,1].max()-P[:,1].min(),P[:,1].min()
A=[]
for f in sorted(glob.glob(W+'eb1src/*.cas')):
    m=cas.load(f);B=[o for o in m.meshes if re.match('body',o.name,re.I)]
    if B:A.append(meas(np.concatenate([o.p for o in B])))
A=np.array(A);print('EB1',len(A),'span',np.median(A[:,0]).round(3),'shoulder',np.median(A[:,1]).round(3),'sole',np.median(A[:,2]).round(3))
d=pickle.load(open(W+'eb2_all.pkl','rb'))['out'];E=[]
for k,v in d.items():
    g={a.lower():P for a,c,P in v['body']}
    arms=[P for a,P in g.items() if a in('arms','pants&arms','limbs')] or [P for a,P in g.items() if a in('body','bodies','torso')]
    legs=[P for a,P in g.items() if a in('legs','feet','foot','calves','pants&arms','limbs')]
    if arms and legs:
        P=np.concatenate(arms);L=np.concatenate(legs);s=np.abs(P[:,0]).max();arm=P[np.abs(P[:,0])>.6*s]
        E.append((2*s,arm[:,1].max()-L[:,1].min(),L[:,1].min()))
E=np.array(E);print('EB2',len(E),'span',np.median(E[:,0]).round(3),'shoulder',np.median(E[:,1]).round(3),'sole',np.median(E[:,2]).round(3))
print('scale span',np.median(A[:,0])/np.median(E[:,0]),'shoulder',np.median(A[:,1])/np.median(E[:,1]))
# 2. Per kind, how much bigger the unit maker made each EB1 piece than the mod's (source/eb2_kind_scale.json): an EB2 piece, at EB1 scale after 1., is made as much bigger, so it is worn or held as the EB1 one is.
#    Exact: an EB1 piece of the unit maker against the mod's mesh of the same shape (Chamfer under 0.01 at length 1): their length ratio, median per kind (weapons per soldier type).
#    Helmets, shields and quivers are not the mod's meshes there (his helmets each have a scale of their own, shields are rebuilt, quivers are moulded to the body): the median size ratio of every EB2 piece to its nearest EB1 twin (eb_pieces_alike, under 0.05), EB2 at EB1 scale.
import json,gzip
from scipy.spatial import cKDTree
def frame(P):
    c=P-P.mean(0);V=np.linalg.svd(c,full_matrices=False)[2];X=c@V.T;X*=np.where((X**3).sum(0)<0,-1,1);e=np.ptp(X,0).max();return X/e,e
KIND={'primary weapon':'weapon','secondary weapon':'weapon','shield':'shield','scabbard':'scabbard','sheath':'scabbard','torc':'torc','quiver':'quiver'}
MOD={k:[] for k in set(KIND.values())}
for f in sorted(glob.glob(W+'eb1src/*.cas')):
    for o in cas.load(f).meshes:
        k=next((v for n,v in KIND.items() if o.name.lower().startswith(n)),None)
        if k and len(o.p)>8:X,e=frame(np.array(o.p,float));MOD[k].append((X,e,cKDTree(X),cKDTree(X*[-1,1,1])))
E1=pickle.load(open(W+'eb1_items.pkl','rb'));R={}
for p in E1:
    if p['kind'] not in MOD:continue
    X,e=frame(np.asarray(p['P'],float));TX=cKDTree(X);best=(9,0)
    for Y,ey,T,Tm in MOD[p['kind']]:
        d=min((T.query(X[::2])[0].mean()+TX.query(Y[::2])[0].mean())/2,(Tm.query(X[::2])[0].mean()+TX.query((Y*[-1,1,1])[::2])[0].mean())/2)
        if d<best[0]:best=(d,e/ey)
    if best[0]<.01:R.setdefault(p['kind']+(' '+p['wtype'] if p['kind']=='weapon' else ''),[]).append(best[1])
OUT={k:round(float(np.median(v)),4) for k,v in R.items()}
I2=pickle.load(open(W+'eb2_items.pkl','rb'))['items'];O=pickle.load(gzip.open(EB+'/source/eb_pieces_alike.pkl.gz'));ren=json.load(open(EB+'/source/eb1_id_map.json'))
size=lambda k,P:np.ptp(np.asarray(P,float)[:,0]) if k=='helmet' else frame(np.asarray(P,float))[1]
S2={p['id']:(p['kind'],size(p['kind'],p['P'])/p.get('kind_scale',1)) for p in I2};S1={p['id']:(p['kind'],size(p['kind'],p['P'])) for p in E1};ids=[ren.get(x,x) for x in O['ids']];near={}
for (i,j),(d,r) in O['pairs'].items():
    a,b=ids[i],ids[j]
    if a in S2:a,b=b,a
    if a in S1 and b in S2 and S1[a][0]==S2[b][0] in('helmet','shield','quiver') and d<.05 and (b not in near or d<near[b][0]):near[b]=(d,S1[a][1]/S2[b][1],S2[b][0])
for k in('helmet','shield','quiver'):OUT[k]=round(float(np.median([r for d,r,kk in near.values() if kk==k])),4)
json.dump(OUT,open(EB+'/source/eb2_kind_scale.json','w'),indent=0);print(OUT)
