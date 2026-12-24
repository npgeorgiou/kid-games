"""Step 4: the heads with helmets exactly as in the mod (face included), scaled evenly and set on the user's head; he cuts them himself. KEEP = models whose head is more than bare."""
import os,sys,pickle,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from comp import comps
MOD=[load(D+f) for f in FS];H=[]
for i,m in enumerate(MOD):
    k=m.w[7][1]/.659;Ps=[];Fs=[];Us=[];n=0;tris=0
    for o in m.meshes:
        if o.rigid is not None and m.names[o.rigid]!='bone_head': continue
        P=np.array(o.p)[:,[0,2,1]]/k;f=np.array(o.f)
        if o.rigid is None:
            hb=np.array([m.names[b]=='bone_head' for b in o.b]);keep=[]
            for c in comps(o):
                c=np.array(c);v=np.unique(c);z=P[v]
                if hb[v].mean()>=.8 or (z[:,2].min()>.52 and len(c)>4 and z[:,2].max()>.72): keep.append(c)          # a whole loose piece on the head
                else: keep.append(c[hb[c].all(1)])                                             # the head of a one-piece body
            f=np.concatenate(keep) if keep else f[:0]
        if len(f)==0: continue
        Ps.append(P);Fs.append(f+n);Us.append(np.array(o.uv));n+=len(P)
    P=np.concatenate(Ps);F=np.concatenate(Fs);U=np.concatenate(Us);v=np.unique(F);mp=np.full(len(P),-1);mp[v]=np.arange(len(v))
    H.append(dict(P=P[v],F=mp[F],uv=U[v],i=i,tex=(m.texs or ['eb'])[0].split('\\')[-1]))

KEEP=[7,10,11,12,13,14,16,17,18,19,20,21,23,24,26,27,28,30,31,32,33,34,36,38,39,40,43,44,45,46,48,50,53,54,56,58,59,60,61,64,65,68,70,71,72,73,77,78,79,80,81,82,83,84,85,87,92,95,96,99,100,104,105,108,109,111,112,116,118,119,121,122,123,125,126,128,129,130,131,133,134,136,137,138,139,141,142,143]
O=[]
from scipy.spatial import cKDTree
for i in KEEP+[x for x in range(len(H)) if x not in KEEP]:
    h=H[i];c=cult(i)
    if c is None: continue
    dup=next((o for o in O if abs(len(o['F'])-len(h['F']))<=6 and cKDTree(o['raw']).query(h['P'])[0].max()<.02),None)
    if dup: dup['cult']=sorted(set(dup['cult'])|{c});dup['src'].append(i);continue
    if i in KEEP: O.append(dict(cat='helmet',coll='helmets',bone='bone_head',raw=h['P'],P=h['P']*1.46+[0,.052,1.663-.735*1.46],F=h['F'],uv=h['uv'],src=[i],cult=[c],tex=h['tex']))
pickle.dump(O,open(os.environ['ACC_WORK']+'/heads.pkl','wb'));print('helmets',len(O),collections.Counter(o['cult'][0] for o in O))
