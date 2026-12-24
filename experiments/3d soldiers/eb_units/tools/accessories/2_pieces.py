"""Step 2: cuts every accessory out of the EB foot models and places it like the user's own one of the same kind; worn pieces are refitted from the EB body to the base body."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from comp import comps
import json,re,pickle
R=json.load(open(os.environ['ACC_WORK']+'/ref.json'))
H={k:np.array(v) for k,v in dict(Rhand=[.9718,-.0113,1.1773],Lhand=[-.9635,-.0113,1.1806],Lelbow=[-.6211,-.0714,1.214]).items()}
MOD=[load(D+f) for f in FS]
def cult(i):
    f=FS[i][2:]
    for a,b in(('officer_carthaginian','carthaginian'),('officer_celtic','celtic'),('officer_dracones','thracian'),('officer_hellenic','hellenic'),('officer_officer_germanic','germanic'),('officer_roman','italic'),
      ('african_infantry_ethiopioi','celtic'),('arabian_infantry_modarrain','celtic'),('african_infantry_n','carthaginian'),('african_infantry_maures','carthaginian'),('model_african','carthaginian'),
      ('african','african'),('arabian','arabian'),('carthage','carthaginian'),('celtic','celtic'),('goidilic','celtic'),('dacian','thracian'),('eastern','eastern'),('germanic','germanic'),('hellen','hellenic'),('iberian','iberian'),('italic','italic'),('roman','italic'),('steppe','steppe')):
        if f.startswith(a): return b
    raise KeyError(f)
OUT=[]   # dict(cat,coll,bone,P,F,uv,src,tex)
def tex(i): 
    t=MOD[i].texs; return (t[0].split('\\')[-1] if t else 'eb')
def add(cat,coll,bone,P,F,uv,i,srcs=None):
    vi=np.unique(F);mp=np.full(len(P),-1);mp[vi]=np.arange(len(vi))
    OUT.append(dict(cat=cat,coll=coll,bone='bone_'+bone,P=np.asarray(P)[vi],F=mp[np.asarray(F)],uv=np.asarray(uv)[vi],src=sorted(set(srcs or [i])),tex=tex(i)))
def frame(P):
    c=P.mean(0);v=np.linalg.svd(P-c,full_matrices=False)[2];return c,v
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def shaft(P):
    v=frame(P)[1][0];return v*np.sign(v[1] or 1)
ref=lambda k:np.array(R[k]['v'])
# ---------------- held in the hands
K=dedupe(held());KD={(h['i'],h['j']):h for h in K}
SKIP={(0,0),(0,1),(0,2),(15,0),(45,1),(45,3)}   # already in the user's file
AXE={(1,0),(8,0),(13,2),(48,1),(54,2),(60,1),(68,1),(70,0),(73,1),(77,2),(91,0)}
CLUB={(4,1),(102,1),(72,1),(62,3)}
TWOH={(39,1),(46,0),(31,1),(121,1)}
def similarity(k,src):
    """The user's own scale, turn and offset for object k, as (scale*rotation, offset from his bone)."""
    return src
T_AXE=(np.array([[1.291,-.143,0],[.143,1.291,0],[0,0,1.299]]),np.array([.047,-.099,.02]))
T_JAV=(np.array([[1.533,.102,0],[-.102,1.533,0],[0,0,1.537]]),np.array([.001,-.262,.038]))
T_SJ=(np.array([[.985,0,.172],[0,1,0],[-.172,0,.985]]),np.array([-.033,-.042,.057]))
T_HOP=(np.array([[1.347,.174,-.187],[-.132,1.334,.289],[.218,-.265,1.327]]),np.array([.02,.066,.136]))
T_BOW=(np.eye(3)*1.16,np.array([-.019,.012,.007]))
# sword: a plain gladius turned, scaled and seated like SWORD
g=KD.get((14,1)) or next(h for h in K if (126 in h['src']) and h['bone']=='bone_Rhand')
S=ref('SWORD');s=1.405;A=rot(shaft(g['P']),shaft(S))*s;q=g['P']@A.T
off=S.mean(0)-q.mean(0);off[1]+=S[:,1].min()-(q[:,1].min()+off[1]);T_SW=(A,off-H['Rhand'])
# big hand shields: the oblong EB shield seated like 'square bended shield'
g=next(h for h in K if h['i']==134 and h['j']==4);S=ref('square bended shield');q0=g['P'];s=np.ptp(S[:,1])/np.ptp(q0[:,1])
def long(P): v=P[P[:,0]>np.median(P[:,0])].mean(0)-P[P[:,0]<=np.median(P[:,0])].mean(0);return v
A=rot(long(q0),long(S))*s;T_SH=(A,S.mean(0)-(q0@A.T).mean(0)-H['Lhand'])
print('sword scale',1.405,'shield scale',round(s,2),'offs',T_SW[1],T_SH[1])
sp=ref('spear');sax=shaft(sp);sc=sp.mean(0)
def on_line(c,a,y): return c+a*(y-c[1])/a[1]
sa=ref('SARISSA');pax=shaft(sa);pc=sa.mean(0)
for h in K:
    key=(h['i'],h['j'])
    if key in SKIP: continue
    P,F,b=h['P'],h['F'],h['bone'][5:];L=np.ptp(P[:,1]);a=lambda cat,coll,bone,Q:add(cat,coll,bone,Q,F,h['uv'],h['i'],h['src'])
    nm=h['name'].lower()
    if b=='Rhand':
        put=lambda T,k=1:P@T[0].T*k+T[1]+H['Rhand']
        if key in AXE: a('axe','axeman','Rhand',put(T_AXE))
        elif key in CLUB: a('club','axeman','Rhand',put(T_AXE))
        elif key in TWOH: a('two-hander','two_hander','Rhand',put(T_AXE,.85))
        elif L<1.28 and key!=(76,0): a('sword' if L>.6 else 'short sword','swordsman','Rhand',put(T_SW))
        elif len(F)<=26 and L<1.62: a('javelin','javelinsman','Rhand',put(T_JAV))
        else:
            v=shaft(P);pike=P[:,1].max()>=2.0;c=P.mean(0)
            if pike: ax,cc,Lt,tail=pax,pc,np.ptp(sa[:,1]),sa[:,1].min()
            else:
                ax,cc=sax,sc;Lt=min(L*1.3,np.ptp(sp[:,1]));tail=None
            Q=P-c
            if not pike and P[:,1].max()>-P[:,1].min(): Q=Q*[-1,-1,1];v=v*[-1,-1,1];v=v*np.sign(v[1])  # head to the back end, as his spear
            t=Q@v;side=(Q-np.outer(t,v))*1.3
            M=rot(v,ax);W=np.outer(t*(Lt/np.ptp(t@np.ones(1) if t.ndim>1 else t)/abs(ax[1])),ax)+side@M.T
            y0=tail if pike else H['Rhand'][1]+(sp[:,1].min()-H['Rhand'][1])*Lt/np.ptp(sp[:,1])
            W=W+on_line(cc,ax,0);W+=ax*(y0-W[:,1].min())/ax[1]
            a('pike' if pike else 'spear','pikeman' if pike else 'spearman','Rhand',W)
        continue
    if 'standard' in nm or nm=='draco': a('standard','standards','Lhand',P*1.3+H['Lhand']);continue
    if nm=='primary weapon':
        Q=P@T_BOW[0].T
        if b=='Lelbow':
            Q=Q+H['Lhand']+T_BOW[1];Q+=(ref('composite bow').mean(0)-Q.mean(0))*[1,1,1]
        else: Q=Q+H['Lhand']+T_BOW[1]
        a('bow','archer','Lhand',Q);continue
    if key==(139,3): a('spare javelins','javelinsman','Lhand',P@T_SJ[0].T+T_SJ[1]+H['Lhand']);continue
    def stick(c):
        q=P[np.unique(c)];e=np.sort(np.ptp((q-q.mean(0))@frame(q)[1].T,0))[::-1];return e[0]>.6 and e[1]<.14
    sticks=any(stick(c) for c in comps(type('o',(),dict(p=[tuple(x) for x in P],f=[tuple(x) for x in F]))))
    if b=='Lelbow':
        Q=P@T_HOP[0].T;d=max(np.ptp(P,0))
        if d<.7:
            r=ref('SMALL ELBOW SHIELD');Q=Q/1.371*1.05;Q+=r.mean(0)-Q.mean(0);a('small shield','pikeman','Lelbow',Q)
        else: a('round shield','spearman','Lelbow',Q+T_HOP[1]+H['Lelbow'])
    elif sticks: a('shield with javelins','javelinsman','Lhand',P@T_SJ[0].T+T_SJ[1]+H['Lhand'])
    else: a('shield','swordsman','Lhand',P@T_SH[0].T+T_SH[1]+H['Lhand'])
# ---------------- worn: EB body -> base body, slice by slice
ZE=[-.95,-.46,-.05,.13,.30,.43,.51,.60,.659,.9];ZB=[-.03,.30,.62,.80,1.02,1.20,1.33,1.42,1.47,1.79]
SX=[1.35,1.38,1.38,1.66,1.85,1.93,1.95,1.5,1.46,1.46];YB=[1.,1.,1.28,1.05,1.32,1.32,1.3,1.3,1.2,1.2];YF=[.9,.9,.95,1.16,1.25,1.25,1.3,1.4,1.5,1.5]
def warp(P):
    z=P[:,2];f=lambda t:np.interp(z,ZE,t)
    return np.stack([P[:,0]*f(SX),np.where(P[:,1]<0,P[:,1]*f(YB),P[:,1]*f(YF)),f(ZB)],1)
def stiff(P,k=1.3,mid=False):
    """Rigid things (scabbards, quivers): one scale, hung where their top meets the warped body."""
    t=P[P[:,2]>P[:,2].max()-(.12 if not mid else 9)].mean(0,keepdims=True);return (P-t)*k+warp(t)
def get(i,j,q=None):
    o=MOD[i].meshes[j];k=MOD[i].w[7][1]/.659;P=np.array(o.p)[:,[0,2,1]]/k;cs=sorted(comps(o),key=len,reverse=True)
    if q is not None: cs=[cs[x] for x in q if x<len(cs)]
    return P,np.array([t for c in cs for t in c]),np.array(o.uv),o
def byname(i,rx): return [j for j,o in enumerate(MOD[i].meshes) if re.search(rx,o.name,re.I)]
WORN=collections.defaultdict(list)
def w(cat,coll,bone,i,j,q=None,mode='warp',P=None):
    P0,F,uv,o=get(i,j,q)
    if cat=='body armour': F=F[abs(P0[F][:,:,0]).mean(1)<.205]
    WORN[cat].append((coll,bone,i,(P0 if P is None else P),F,uv,mode))
a=None
for i,j,q in [(2,5,[0,1,3]),(3,3,a),(4,3,a),(6,5,[1,2,3,4]),(7,4,a),(10,8,a),(11,5,a),(12,6,a),(13,5,a),(14,4,a),(16,7,a),(17,4,a),(18,4,[0]),(19,4,a),(20,6,a),(23,0,a),(24,4,[5]),(24,4,[6]),(26,4,a),(28,5,a),(29,5,a),(31,4,[1]),(31,4,[2,3]),(32,6,a),(33,5,a),(34,8,a),(36,5,[4]),(37,5,[5,3]),(40,5,a),(41,3,a),(42,3,[5]),(42,3,[7]),(43,5,a),(46,4,[0]),(47,3,[1,2]),(51,5,a),(52,4,a),(52,5,[0]),(53,5,[0]),(55,3,[1,2]),(56,5,a),(57,4,a),(58,3,a),(59,5,a),(61,0,a),(62,6,a),(62,7,a),(64,4,[0,1]),(67,0,a),(70,5,[0]),(76,6,a),(78,4,a),(79,5,a),(80,4,a),(81,4,a),(82,4,a),(84,4,a),(87,3,a),(88,4,a),(89,4,a),(94,1,a),(95,3,a),(100,6,a),(101,4,[2,3]),(103,5,a),(104,5,a),(108,7,a),(109,5,a),(110,3,a),(111,5,a),(113,6,a),(118,4,a),(119,4,a),(120,3,a),(122,3,a),(123,6,a),(124,4,a),(125,3,[1,2,3,4]),(126,6,a),(127,6,a),(129,4,a),(130,4,a),(131,6,[1]),(132,5,a),(135,6,a),(136,3,a),(138,4,a),(139,6,a),(141,5,a),(144,6,a),(145,4,a)]:
    w('scabbard','scabbards','pelvis',i,j,q,'stiff')
for i,j,q in [(0,4,[0,1]),(41,2,a),(51,4,a),(59,4,a),(61,3,a),(76,5,a),(101,4,[1,4]),(101,4,[5]),(115,3,a),(130,3,a),(145,3,a),(4,6,[0])]: w('quiver','quivers','torso' if i in(61,130) else 'pelvis',i,j,q,'stiff')
for i in(50,63,69,83,98):
    for j in byname(i,'quiver|bowcase'): w('quiver','quivers','pelvis',i,j,None,'stiff')
for i,j,q in [(9,3,a),(24,4,[3]),(28,7,[0]),(31,4,[0]),(39,4,a),(49,2,[2]),(68,3,[2]),(125,3,[0]),(131,5,[0]),(131,6,[0]),(44,5,[5,6])]: w('belt','belts','pelvis',i,j,q)
for i,j,q in [(0,4,[3]),(0,4,[4]),(6,3,[0]),(18,4,[1]),(30,3,[2]),(40,6,a),(41,4,a),(46,4,[1]),(76,7,a),(80,5,a),(79,8,[2,3]),(102,4,a),(104,6,a),(108,8,a),(111,6,a),(118,6,[0]),(124,3,a),(126,8,a),(127,9,a),(130,6,[0]),(133,10,a),(134,6,a),(136,4,a),(144,5,a),(77,4,[1]),(63,5,a)]: w('strap','straps','torso',i,j,q)
for i,j,q in [(1,1,a),(18,3,a),(72,3,a),(15,3,a),(31,2,[0,2,3]),(12,4,a),(16,None,'torc'),(17,None,'torc')]:
    if j is None: j=byname(i,'^torc')[0];q=a
    w('torc','torcs','torso',i,j,q)
for i,j,q in [(11,4,a),(83,4,a),(12,5,a),(14,6,a),(16,6,a),(20,5,a),(53,5,[2,3,4,5]),(62,5,a),(79,4,a),(88,6,a),(94,6,a),(101,5,[2]),(106,5,a),(108,5,a),(111,4,a),(113,5,a),(118,6,[1,2]),(125,4,[5]),(126,5,a),(127,3,a),(131,7,[5]),(132,4,a),(135,5,a),(137,4,a),(138,3,a)]: w('shoulder armour','shoulder armour','torso',i,j,q)
for i,j,q in [(25,7,a),(42,3,[4]),(65,5,[5]),(68,4,a),(3,6,[0]),(44,4,[0]),(40,4,a),(109,7,[3])]: w('body armour','body armour','torso',i,j,q)
for i,j,q in [(28,6,a),(35,4,a),(116,4,a),(39,6,a),(74,5,a),(42,3,[6]),(131,7,[6]),(125,5,[3,4])]: w('skirt','skirts','pelvis',i,j,q)
for i,m in enumerate(MOD):
    for j,o in enumerate(m.meshes):
        if o.rigid is not None and j<4 and 'loak' not in o.name: continue
        P0,F0,uv,_=get(i,j);
        for q,c in enumerate(sorted(comps(o),key=len,reverse=True)):
            v=np.unique(c);d=np.ptp(P0[v],0);b=collections.Counter(m.names[o.b[x]] for x in v)
            if b.most_common(1)[0][0] in('bone_torso','bone_cloak_top','bone_cloak_mid','bone_cloak_bottom') and any('cloak' in x for x in b) and len(c)>=40 and d[2]>.25: w('cloak','cloaks','torso',i,j,[q])
for i,j,l,r in [(46,2,1,2),(118,7,6,5),(40,7,10,11),(86,6,1,2)]:
    w('greave left','greaves','Llowerleg',i,j,[l]);w('greave right','greaves','Rlowerleg',i,j,[r])
# ---------------- helmets, hair and beards
plain=np.concatenate([np.array(MOD[i].meshes[-1].p)[:,[0,2,1]] for i in(114,)])
plain=plain[(plain[:,2]>.62)&(abs(plain[:,0])<.13)]
def headmap(P): return np.stack([P[:,0]*1.55,.057+1.42*(P[:,1]+.0075),1.663+1.36*(P[:,2]-.735)],1)
from scipy.spatial import cKDTree
KT=cKDTree(plain)
LOG=[];ODD=6
for i,m in enumerate(MOD):
    parts=[];main=None;k=m.w[7][1]/.659;hair=[];kinds=[]
    for j,o in enumerate(m.meshes):
        if o.rigid is not None and m.names[o.rigid]!='bone_head': continue
        P=np.array(o.p)[:,[0,2,1]]/k;uv=np.array(o.uv);nm=o.name.lower()
        for c in sorted(comps(o),key=len,reverse=True):
            c=np.array(c);v=np.unique(c);hb=np.array([m.names[o.b[x]]=='bone_head' for x in v]);z=P[v]
            if hb.mean()<.5 and not(len(c)>200 and hb.any()) and z[:,2].min()<.56: 
                if 'hair' in nm and z[:,2].min()>.3 : hair.append((P,c,uv))
                continue
            face=((abs(z[:,0])<.03)&(z[:,1]>.095)&(z[:,2]>.63)&(z[:,2]<.70)).sum()>=3
            if face and not re.search('helm',nm) and (o.rigid is None or len(c)>=60) and np.ptp(z[:,2])>.2:
                if main is None or len(c)>len(main[1]): main=(P,c,uv,o)
                continue
            if re.search('beard',nm) or (len(c)<=16 and z[:,2].max()<.67 and z[:,1].min()>.02 and abs(z[:,0]).max()<.09 and abs(z[:,0]).min()<.01): hair.append((P,c,uv));continue
            if z[:,2].max()<.655 or re.search('torc',nm) and z[:,2].max()<.66: continue
            if re.search('hair',nm) and not re.search('helmet',nm): hair.append((P,c,uv));continue
            ring=(z[:,2]>.70)&(z[:,2]<.82);parts.append((P,c,uv));kinds.append((len(c),len(c)>=28 and (ring&(z[:,1]<-.07)).any() and (ring&(z[:,0]>.075)).any() and (ring&(z[:,0]<-.075)).any() and z[:,2].max()>.83,0,0))
    own=any(k[1] for k in kinds) and i!=126
    cap=None;odd=0
    if main is not None:
        P,c,uv,o=main;ct=P[c].mean(1);hb=np.array([[m.names[o.b[x]]=='bone_head' for x in t] for t in c]).all(1)
        top=P[c][:,:,2].min(1)>=.715
        back=(ct[:,1]<.045)&(ct[:,2]>.66)&(P[c][:,:,1].max(1)<.09)
        flare=((abs(ct[:,0])>.10)|(ct[:,1]<-.125))&(ct[:,2]>.60)
        keep=hb&(top|back|flare)&(ct[:,2]>.6)
        cap=(P,c[keep],uv)
        cv=P[np.unique(c[hb&top])] if (hb&top).any() else None
        if cv is not None:odd=(KT.query(cv)[0]>.022).sum()
    use=[]
    if cap is not None and not own and (odd>=4 or parts) and len(cap[1]): use.append(cap)
    use+=parts
    LOG.append((i,len(parts),own,odd,len(use),len(hair)))
    for lst,cat,coll in((use,'helmet','helmets'),(hair,'hair','hair and beards')):
        if not lst: continue
        if cat=='helmet' and (not parts and odd<ODD or not parts and i in(0,1,15,23,25,36,47,55,57,66,67,70,92,106,110,113,127) or i==127): continue
        Ps=[];Fs=[];Us=[];n=0
        for P,c,uv in lst:Ps.append(P);Fs.append(np.asarray(c)+n);Us.append(uv);n+=len(P)
        WORN[cat].append((coll,'head' if cat=='helmet' or min(P[np.unique(c)][:,2].min() for P,c,_ in lst)>.5 else 'head',i,np.concatenate(Ps),np.concatenate(Fs),np.concatenate(Us),'head'))
# drop near-copies, then map
for cat,L in WORN.items():
    kept=[]
    for t in L:
        coll,bone,i,P,F,uv,mode=t;Q=P[np.unique(F)];d=np.ptp(Q,0);dup=None
        for g in kept:
            if len(g[1])==len(F) and np.all(abs(g[2]-d)<.02) and np.abs(g[3]-Q.mean(0)).max()<.03: dup=g;break
        if dup: dup[4].append(i)
        else: kept.append([t,F,d,Q.mean(0),[i]])
    for (coll,bone,i,P,F,uv,mode),_,_,_,src in kept:
        Q=stiff(P[np.unique(F)],mid=bone=='torso') if mode=='stiff' else dict(warp=warp,head=headmap)[mode](P)
        if mode=='stiff':
            full=np.zeros_like(P);full[np.unique(F)]=Q;Q=full
        add(cat,coll,bone,Q,F,uv,i,src);OUT[-1]['mode']=mode;OUT[-1]['plain']=cat=='helmet' and any(l[0]==i and not l[1] for l in LOG)
if __name__=='__main__':
    print(len(OUT),collections.Counter(o['cat'] for o in OUT))
    print([l for l in LOG if l[4] and not l[1]])
    print([o['cat'] for o in OUT if not np.isfinite(o['P']).all()])
    for o in OUT:o['cult']=[c for c,_ in collections.Counter(cult(x) for x in o['src']).most_common()]
    pickle.dump(OUT,open(os.environ['ACC_WORK']+'/out.pkl','wb'))
