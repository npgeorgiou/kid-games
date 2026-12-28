"""Step 2: scabbards, quivers, shoulder armour, standards, torcs, chest pieces and belt straps, refitted from the EB body to the user's base body and moved out of its skin by fit.py.
A quiver loses the mod's arrows and gets four flat strips instead (rearm); they are marked 'second' (the faction's second colour)."""
import cv2,os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from comp import comps;from paint import shown,cut,tables;from shape import same
import json,re,pickle
from scipy.sparse import coo_matrix,csgraph
R=json.load(open(os.environ['ACC_WORK']+'/ref.json'))
LHAND=np.array([-.9635,-.0113,1.1806])
MOD=[load(D+f) for f in FS]
OWNER=dict(macedon='Makedonia',thrace='Epeiros',greek='Koinon Hellenon',julii='Arche Seleukeia',numidia='Ptolemaioi',brutii='Baktria',carthage='Pontos',slave='rebels',britons='Pritanoi',gauls='Aedui',scythia='Arverni',germans='Sweboz',dacia='Getai',armenia='Sauromatae',parthia='Pahlava',pontus='Saka Rauka')
OUT=[]   # dict(cat,coll,bone,P,F,uv,src,tex)
def tex(i): 
    t=MOD[i].texs; return (t[0].split('\\')[-1] if t else 'eb')
def add(cat,coll,bone,P,F,uv,i,srcs=None):
    vi=np.unique(F);mp=np.full(len(P),-1);mp[vi]=np.arange(len(vi))
    OUT.append(dict(cat=cat,coll=coll,bone='bone_'+bone,P=np.asarray(P)[vi],F=mp[np.asarray(F)],uv=np.asarray(uv)[vi],src=sorted(set(srcs or [i])),tex=tex(i)))
for h in dedupe(held()):
    if 'standard' in h['name'].lower() or h['name'].lower()=='draco':
        kept={}
        for units,pic in tables()[FS[h['i']].lower()]:                            # one pole model carries every faction's sign; the paint shows only its own
            P,F,uv=cut(h['P'],h['F'],h['uv'],pic);key=(round(len(F)/40),*np.ptp(P,0).round(1)) if len(F) else None;of=next((n for k,n in OWNER.items() if k in os.path.basename(pic).lower()),None)
            if key is None: continue
            if key not in kept: add('standard','standards','Lhand',P*1.3+LHAND,F,uv,h['i'],h['src']);OUT[-1].update(units=list(units),tex=pic);kept[key]=(OUT[-1],[])
            kept[key][1].append(of)
        for o,of in kept.values(): of=[n for n in dict.fromkeys(of) if n];o['what']='standard'+(f" ({' and '.join(of)})" if 0<len(of)<3 else '')
# ---------------- worn: EB body -> base body, slice by slice
ZE=[-.95,-.46,-.05,.13,.30,.43,.51,.60,.659,.9];ZB=[-.03,.30,.62,.80,1.02,1.20,1.33,1.42,1.47,1.79]
SX=[1.35,1.38,1.38,1.66,1.85,1.93,1.95,1.5,1.46,1.46];YB=[1.,1.,1.28,1.05,1.32,1.32,1.3,1.3,1.2,1.2];YF=[.9,.9,.95,1.16,1.25,1.25,1.3,1.4,1.5,1.5]
def warp(P):
    z=P[:,2];f=lambda t:np.interp(z,ZE,t)
    return np.stack([P[:,0]*f(SX),np.where(P[:,1]<0,P[:,1]*f(YB),P[:,1]*f(YF)),f(ZB)],1)
EDGE=.245;SHOULDER=1.33      # where upper-arm guards start
RING=.35;NECK=np.array([0,.03,1.342])      # width and place of a torc on the base body
def stiff(P,k=1.3,mid=False):
    """Rigid things (scabbards, quivers): one scale, hung where their top meets the warped body."""
    t=P[P[:,2]>P[:,2].max()-(.12 if not mid else 9)].mean(0,keepdims=True);return (P-t)*k+warp(t)
def arm(P):
    """Upper-arm guards: the base body has no arms, so each one hangs from the edge of its shoulder."""
    Q=warp(P);s=np.sign(P[:,0:1]);near=abs(P[:,0]).min();Q[:,:1]=(P[:,:1]-s*near)*1.3+s*EDGE;Q[:,2]+=SHOULDER-Q[:,2].max();return Q
def neck(P,F):
    """Torcs: the whole ring, evenly scaled, lying on the shoulders around the base body's neck."""
    Q=P[np.unique(F)];lo,hi=Q.min(0),Q.max(0);return (P-(lo+hi)/2)*(RING/(hi-lo)[0])+NECK
def get(i,j,q=None):
    o=MOD[i].meshes[j];k=MOD[i].w[7][1]/.659;P=np.array(o.p)[:,[0,2,1]]/k;cs=sorted(comps(o),key=len,reverse=True)
    if q is not None: cs=[cs[x] for x in q if x<len(cs)]
    return P,np.array([t for c in cs for t in c]),np.array(o.uv),o
ARROWS,ARROW_W,ARROW_OUT,ARROW_IN=4,.035,.45,.15   # arrows per quiver; each a flat strip this wide (m), its tip this share of the case's length above the mouth, its foot this share below it
def section(P,F,a,t):
    """The case cut across at height t along a: the cut's middle, its long and short half axes (as vectors)."""
    T=P[F];h=T@a-t;cut=[]
    for i,j in((0,1),(1,2),(2,0)):
        k=h[:,i]*h[:,j]<0;w=h[k,i]/(h[k,i]-h[k,j]);cut.append(T[k,i]+(T[k,j]-T[k,i])*w[:,None])
    q=np.concatenate(cut)
    if len(q)<4: return None
    e=np.linalg.svd(q-q.mean(0),full_matrices=False)[2][0];e=e-a*(e@a);e/=np.linalg.norm(e);f=np.cross(a,e);x,y=q@e,q@f
    e,f=e*np.ptp(x)/2,f*np.ptp(y)/2;return a*t+e/np.linalg.norm(e)*(x.max()+x.min())/2+f/np.linalg.norm(f)*(y.max()+y.min())/2,e,f
HIP=.86,.28                                         # a quiver at the hip hangs with its mouth and its bottom at least this high (m), as the round ones do (0.85 to 0.93, 0.27 to 0.37)
def across(v,a):
    """The way out of the mouth: square to its rim, the longest straight side of the case's outline within 45 degrees of its upper end (a: roughly up the case)."""
    _,_,ax=np.linalg.svd(v-v.mean(0),full_matrices=False);q=(v-v.mean(0))@ax[:2].T;h=cv2.convexHull(q.astype(np.float32))[:,0].astype(float);up=ax[:2]@a;best=(0,a)
    for p,r in zip(h,np.roll(h,-1,0)):
        e=r-p;l=np.linalg.norm(e);n=np.array([e[1],-e[0]])/max(l,1e-9);n=n*(np.sign(n@(p+r)) or 1)
        if n@up>.707*np.linalg.norm(up) and l>best[0]: best=(l,n@ax[:2])
    return best[1]
def closed(P,F,a):
    """The case with a bottom: every round of open edges in its lower half is filled from its middle."""
    first=np.unique(P.round(3),axis=0,return_index=True,return_inverse=True);to=first[1][first[2].ravel()];E=to[F][:,[0,1,1,2,2,0]].reshape(-1,2);E=E[E[:,0]!=E[:,1]]
    _,inv,n=np.unique(np.sort(E,1),axis=0,return_inverse=True,return_counts=True);E=E[n[inv.ravel()]==1];_,ring=csgraph.connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(P),)*2),directed=False);t=P@a;v=np.unique(F);half=(t[v].min()+t[v].max())/2
    for r in np.unique(ring[E[:,0]]):
        e=E[ring[E[:,0]]==r];m=P[np.unique(e)].mean(0)
        if len(e)>2 and m@a<half: F=np.concatenate([F,np.stack([e[:,1],e[:,0],np.full(len(e),len(P))],1)]);P=np.concatenate([P,m[None]])
    return P,F
def rearm(P,F,uv):
    """The case is the quiver's largest piece, its line from the middle of its bottom to the middle of its mouth (the end that is up).
    Its own arrows are the other pieces that lie (four fifths of them) within one and a half times the case's width of that line, or above
    its mouth and shorter than three quarters of the case (feathers; a strap is longer): they go.
    Four strips stand in its mouth, square to its rim (across), and open out a little: side by side in a flat case, as a bunch turned 45 degrees from each other in a round one. The mouth is the highest cut
    across the case that is as wide as the case is; every strip's corners lie inside the cut there and inside the cut at its foot, so it cannot come out of the side."""
    cs=[np.array(c) for c in comps(type('o',(),dict(p=[tuple(x) for x in P],f=[tuple(x) for x in F])))]
    area=lambda c:np.linalg.norm(np.cross(P[c][:,1]-P[c][:,0],P[c][:,2]-P[c][:,0]),axis=1).sum()
    case=max(cs,key=area);v=P[np.unique(case)];a=np.linalg.svd(v-v.mean(0))[2][0];a=a*np.sign(a[2] or 1);t=v@a;lo,hi=t.min(),t.max();L=hi-lo
    bottom=v[t<lo+.15*L].mean(0);mouth=v[t>hi-.15*L].mean(0);a=(mouth-bottom)/np.linalg.norm(mouth-bottom)
    off=lambda q,c:np.linalg.norm((q-c)-np.outer((q-c)@a,a),axis=1);r=np.median(off(v[t>hi-.15*L],mouth))      # the mouth's half width
    arrow=lambda q:np.mean(off(q,mouth)<1.5*r)>=.8 or np.mean((q-mouth)@a>-.1*L)>=.8 and np.ptp(q,0).max()<.75*L
    F=np.concatenate([c for c in cs if c is case or not arrow(P[np.unique(c)])])
    P,F=closed(P,F,a);uv=np.concatenate([uv,np.zeros((len(P)-len(uv),2))]);a=across(v,a);cuts=[(x,section(P,case,a,x)) for x in np.linspace((v@a).max()-.01*L,(v@a).min()+.3*L,60)];cuts=[(x,c) for x,c in cuts if c];long=np.median([np.linalg.norm(c[1]) for _,c in cuts])
    top,(m1,e1,f1)=next((x,c) for x,c in cuts if np.linalg.norm(c[1])>.85*long);m0,e0,f0=section(P,case,a,top-ARROW_IN*L);flat=np.linalg.norm(e1)>2.2*np.linalg.norm(f1)
    NP,NF,n=[P],[F],len(P)
    for k in range(ARROWS):
        th=k*np.pi/ARROWS;turn=th+np.pi/2+k*np.pi/2;x,y=((k-1.5)/2.2,0) if flat else (.45*np.cos(turn),.45*np.sin(turn))      # where in the mouth, in half axes
        w=e1/np.linalg.norm(e1) if flat else np.cos(th)*e1/np.linalg.norm(e1)+np.sin(th)*f1/np.linalg.norm(f1);W=ARROW_W/2
        inside=lambda p,m,e,f:((p-m)@e/(e@e))**2+((p-m)@f/(f@f))**2<.7
        while True:
            at,foot=m1+x*e1+y*f1,m1-a*ARROW_IN*L+.85*(x*e1+y*f1)
            if W<.004 or all(inside(p,m1,e1,f1) for p in(at-w*W,at+w*W)) and all(inside(p,m0,e0,f0) for p in(foot-w*W,foot+w*W)): break
            W*=.9;x*=.95;y*=.95
        d=(at-foot)/np.linalg.norm(at-foot);tip=at+d*ARROW_OUT*L*(1,.9,1.05,.95)[k%4]
        NP.append(np.array([foot-w*W,foot+w*W,tip+w*W,tip-w*W]));NF.append(np.array([[n,n+1,n+2],[n,n+2,n+3]]));n+=4
    NF=np.concatenate(NF);return np.concatenate(NP),NF,np.concatenate([uv,np.zeros((4*ARROWS,2))]),np.arange(len(NF))>=len(F)
def byname(i,rx): return [j for j,o in enumerate(MOD[i].meshes) if re.search(rx,o.name,re.I)]
WORN=collections.defaultdict(list)
def w(cat,coll,bone,i,j,q=None,mode='warp'):
    P,F,uv,o=get(i,j,q);units,pic=shown(i,uv,F)
    if not pic: return                                                            # no unit's paint shows it: the mod hides it everywhere
    P,F,uv=cut(P,F,uv,pic,lines=cat=='quiver')
    if len(F): WORN[cat].append(dict(coll=coll,bone=bone,i=i,P=P,F=F,uv=uv,mode=mode,units=units,tex=pic))
a=None
for i,j,q in [(2,5,[0,1,3]),(3,3,a),(4,3,a),(6,5,[1,2,3,4]),(7,4,a),(10,8,a),(11,5,a),(12,6,a),(13,5,a),(14,4,a),(16,7,a),(17,4,a),(18,4,[0]),(19,4,a),(20,6,a),(23,0,a),(24,4,[5]),(24,4,[6]),(26,4,a),(28,5,a),(29,5,a),(31,4,[1]),(31,4,[2,3]),(32,6,a),(33,5,a),(34,8,a),(36,5,[4]),(37,5,[5,3]),(40,5,a),(41,3,a),(42,3,[5]),(42,3,[7]),(43,5,a),(46,4,[0]),(47,3,[1,2]),(51,5,a),(52,4,a),(52,5,[0]),(53,5,[0]),(55,3,[1,2]),(56,5,a),(57,4,a),(58,3,a),(59,5,a),(61,0,a),(62,6,a),(62,7,a),(64,4,[0,1]),(67,0,a),(70,5,[0]),(76,6,a),(78,4,a),(79,5,a),(80,4,a),(81,4,a),(82,4,a),(84,4,a),(87,3,a),(88,4,a),(89,4,a),(94,1,a),(95,3,a),(100,6,a),(101,4,[2,3]),(103,5,a),(104,5,a),(108,7,a),(109,5,a),(110,3,a),(111,5,a),(113,6,a),(118,4,a),(119,4,a),(120,3,a),(122,3,a),(123,6,a),(124,4,a),(125,3,[1,2,3,4]),(126,6,a),(127,6,a),(129,4,a),(130,4,a),(131,6,[1]),(132,5,a),(135,6,a),(136,3,a),(138,4,a),(139,6,a),(141,5,a),(144,6,a),(145,4,a)]:
    w('scabbard','scabbards','pelvis',i,j,q,'stiff')
for i,j,q in [(0,4,[0,1]),(41,2,a),(51,4,a),(59,4,a),(61,3,a),(76,5,a),(101,4,[1,4]),(101,4,[5]),(115,3,a),(130,3,a),(145,3,a),(4,6,[0])]: w('quiver','quivers','torso' if i in(61,130) else 'pelvis',i,j,q,'stiff')
for i in(50,63,69,83,98):
    for j in byname(i,'quiver|bowcase'): w('quiver','quivers','pelvis',i,j,None,'stiff')
for i,j,q in [(11,4,a),(83,4,a),(12,5,a),(14,6,a),(16,6,a),(20,5,a),(53,5,[2,3,4,5]),(62,5,a),(79,4,a),(88,6,a),(94,6,a),(101,5,[2]),(106,5,a),(108,5,a),(111,4,a),(113,5,a),(118,6,[1,2]),(125,4,[5]),(126,5,a),(127,3,a),(131,7,[5]),(132,4,a),(135,5,a),(137,4,a),(138,3,a)]: w('shoulder armour','shoulder armour','torso',i,j,q)
# pieces that sit inside other meshes of the mod (loose parts of a body, a torc, a cape)
for i,j,q in [(15,3,[1]),(21,3,[3]),(31,2,[1]),(38,7,a),(56,4,a),(81,3,a),(85,3,a),(86,3,a),(91,3,a),(92,4,a),(93,6,a),(97,3,a),(119,3,a),(128,4,[1,2]),(133,6,a),(139,4,a)]: w('shoulder armour','shoulder armour','torso',i,j,q)
for i,j,q in [(95,4,a)]: w('shoulder armour','shoulder armour','torso',i,j,q,'arm')
for i,j,q in [(1,1,a),(12,4,a),(15,3,[0,2,3]),(16,0,a),(17,8,a),(18,3,a),(19,0,a),(20,4,a),(21,3,[0,1,2]),(25,6,a),(28,4,a),(31,2,[0,2,3]),(32,5,a),(33,4,a),(34,12,a),(37,5,[1,7,8]),(38,0,a),(43,4,a),(70,3,a),(72,3,a),(73,3,a),(76,3,a),(77,0,[0,1,2]),(90,2,a),(104,4,a),(105,4,a),(109,4,a),(120,6,a)]: w('torc','torcs','torso',i,j,q,'neck')
for i,j,q in [(3,6,[0,1]),(40,4,a),(44,4,a),(68,4,a),(109,7,[3,10])]: w('chest piece','chest pieces','torso',i,j,q)
for i,j,q in [(106,7,a),(113,7,a),(127,5,a),(128,5,a),(132,7,a),(133,9,a)]: w('belt strap','belt straps','pelvis',i,j,q)
# one object per shape, with all units that wear it; then onto the user's body
ALIKE={'scabbard':(.06,True),'quiver':(.08,True),'torc':(.08,True)}                # how much two may differ, and whether where they hang matters
for cat,L in WORN.items():
    limit,slide=ALIKE.get(cat,(.035,False));kept=[]
    for t in sorted(L,key=lambda t:-len(t['units'])):
        twin=next((k for k in kept if same(k,t,limit,slide)),None)
        if twin: twin['units']+=[u for u in t['units'] if u not in twin['units']];twin['src'].append(t['i'])
        else: kept.append(dict(t,src=[t['i']]))
    for t in kept:
        P,F,mode=t['P'],t['F'],t['mode'];v=np.unique(F)
        if mode=='stiff': Q=np.zeros_like(P);Q[v]=stiff(P[v],mid=t['bone']=='torso')
        else: Q=neck(P,F) if mode=='neck' else arm(P) if mode=='arm' else warp(P)
        uv=t['uv'];second=None
        if cat=='quiver':
            Q,F,uv,second=rearm(Q,F,uv)
            z=Q[np.unique(F[~second]),2]
            if t['bone']=='pelvis': Q[:,2]+=max(0,HIP[0]-z.max(),HIP[1]-z.min())
        add(cat,t['coll'],t['bone'],Q,F,uv,t['i'],t['src']);OUT[-1].update(mode=mode,units=t['units'],tex=t['tex'])
        if second is not None: OUT[-1]['second']=second
if __name__=='__main__':
    print(len(OUT),collections.Counter(o['cat'] for o in OUT))
    pickle.dump(OUT,open(os.environ['ACC_WORK']+'/out.pkl','wb'))
