"""Step 3: weapons and shields. Each gets the direction, roll, grip and size of the user's own object of the same kind; the most distinct shapes per culture are kept (LIMIT).

A weapon belongs to the soldier type whose animations the mod's files give the units that fight with it (units.py); a shield to every type of its units: first javelins if it holds some, else the most frequent close fight.
Where no unit's animation uses it (officers, weapons that are only worn), its shape decides."""
import os,sys,json,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from comp import comps;from paint import shown,cut;from units import units as UNITS,cultures;from scipy.spatial import cKDTree;import cv2
R=json.load(open(os.environ['ACC_WORK']+'/ref.json'))
HAND=dict(Rhand=np.array([.9718,-.0113,1.1773]),Lhand=np.array([-.9635,-.0113,1.1806]),Lelbow=np.array([-.6211,-.0714,1.214]))
def tri(ps): return np.array([(p[0],p[i],p[i+1]) for p in ps for i in range(1,len(p)-1)])
def mass(P,F):
    """Area-weighted centre and principal directions (longest first)."""
    T=P[F];a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2+1e-12;S=np.concatenate([T.mean(1),T.mean(1)*.4+T[:,0]*.6,T.mean(1)*.4+T[:,1]*.6,T.mean(1)*.4+T[:,2]*.6]);w=np.tile(a,4)
    c=(S*w[:,None]).sum(0)/w.sum();q=(S-c)*np.sqrt(w)[:,None];return c,np.linalg.svd(q,full_matrices=False)[2]
def parts(P,F):
    o=type('o',(),dict(p=[tuple(x) for x in P],f=[tuple(x) for x in F]));return [np.array(c) for c in comps(o)]
def ext(P,c,v): q=P[np.unique(c)]@v.T;return np.ptp(q,0)
def shaft_frame(P,F):
    """x = along the weapon, z = flat of the blade."""
    cs=parts(P,F);L=max(cs,key=lambda c:np.ptp(P[np.unique(c)]@mass(P,c)[1][0]));a=mass(P,L)[1][0]
    q=P-P.mean(0);q=q-np.outer(q@a,a);T=P[F];ar=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);M=ar.T@(ar/np.maximum(np.linalg.norm(ar,axis=1),1e-12)[:,None])
    e=np.linalg.eigh(M)[1];n=e[:,2]-a*(e[:,2]@a);n/=np.linalg.norm(n);return np.array([a,np.cross(n,a),n])
def is_stick(P,c):
    e=np.sort(ext(P,c,mass(P,c)[1]))[::-1];return e[0]>.9 and e[1]<.16
def board_frame(P,F):
    cs=[c for c in parts(P,F) if not is_stick(P,c)];b=max(cs,key=lambda c:np.prod(np.sort(ext(P,c,mass(P,c)[1]))[1:]));q=P[np.unique(b)]
    T=P[b];ar=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n=np.linalg.eigh(ar.T@ar)[1][:,2]
    u=np.cross(n,[0,0,1.]) if abs(n[2])<.9 else np.cross(n,[1.,0,0]);u/=np.linalg.norm(u);v=np.cross(n,u);p2=np.stack([q@u,q@v],1).astype(np.float32)
    (_,_),(w,h),ang=cv2.minAreaRect(p2);t=np.radians(ang);x=u*np.cos(t)+v*np.sin(t);y=np.cross(n,x)
    if w<h: x,y=y,-x
    B=np.array([x,y,np.cross(x,y)]);lo=(q@B.T).min(0);hi=(q@B.T).max(0);return B,(lo+hi)/2@B,hi-lo,b
def nearest(B,G,keep=0):
    """Choose the signs of frame B so that turning it onto G is the smallest turn."""
    best=max(([s*B[0],t*B[1],s*t*B[2]] for s in((1,-1) if not keep else (keep,)) for t in(1,-1)),key=lambda c:np.trace(np.array(c).T@G));return np.array(best)
def rot2(a,b):
    v=np.cross(a,b);K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+a@b)
def ref(k): return np.array(R[k]['v']),tri(R[k]['polys'])
# what each of the user's objects is, measured once
def long_ref(k):
    P,F=ref(k);h=HAND[R[k]['bone'][5:]];B=shaft_frame(P,F)
    if B[0][1]<0: B=np.array([-B[0],-B[1],B[2]])
    return dict(P=P,F=F,B=B,h=h,t=(P-h)@B[0],lat=None)
def grip(P,F,a,h0=None):
    """A point on the handle line: middle of the rear quarter."""
    t=P@a;q=P[t<=t.min()+.3*np.ptp(t)];return (q.max(0)+q.min(0))/2
KEY={'swordS':'SWORD','swordC':'kopis','falx':'falx','axe':'axe','club':'club','two-hander':'CLUB','javelin':'JAVELIN','spear':'spear','pike':'SARISSA'}
AXE={(1,0),(8,0),(13,2),(48,1),(54,2),(60,1),(68,1),(70,0),(73,1),(77,2),(91,0)};CLUB={(4,1),(102,1),(72,1),(62,3)};TWOH={(121,1)}
CURVED={(10,6),(81,1),(118,2),(123,1),(141,2),(44,0),(58,1),(51,2)};SKIP={(0,0),(0,1),(0,2),(15,0),(45,1),(45,3)}
SCALE={'SWORD':1.405,'kopis':1.405,'falx':1.2,'axe':1.299,'club':1.243,'CLUB':1.1,'JAVELIN':1.537}
def place_long(h,kind):
    r=long_ref(KEY[kind]);P,F=h['P'],h['F'];B=shaft_frame(P,F);Lr=np.ptp(r['P']@r['B'][0]);L=np.ptp(P@B[0])
    if B[0][1]<0: B=np.array([-B[0],-B[1],B[2]])
    if kind=='spear' and P[:,1].max()>-P[:,1].min(): B=np.array([-B[0],-B[1],B[2]])   # head at the same end as his
    G=nearest(B,r['B'],1) if B[2]@r['B'][2]>=-2 else B
    s=SCALE.get(KEY[kind],1.3);M=r['B'].T@G
    if kind in('spear','pike'):
        Lt=Lr if kind=='pike' else min(L*1.3,Lr);Q=(P@G.T)*[Lt/L,1.3,1.3]@r['B'];Ln=Lt
    else:
        s=min(s,1.25*Lr/L);Q=P*s@M.T;Ln=L*s
    a=r['B'][0];g=grip(Q,F,a);gr=grip(r['P'],r['F'],a);Q=Q+(gr-g)-a*((gr-g)@a)       # same handle line
    rear=(r['P']@a).min();hand=r['h']@a;rear_new=rear if kind in('swordS','swordC','pike') else hand-(hand-rear)*Ln/Lr
    return Q+a*(rear_new-(Q@a).min())
def place_board(h,k,s,cap):
    P,F=h['P'],h['F'];rp,rf=ref(k);rB,rc,rd,_=board_frame(rp,rf);B,c,d,b=board_frame(P,F)
    if d[0]/d[1]<1.12:                                                            # square or round: smallest turn
        o=max((np.array([np.cos(q)*B[0]+np.sin(q)*B[1],-np.sin(q)*B[0]+np.cos(q)*B[1],B[2]]) for q in(0,np.pi/2)),key=lambda c:np.trace(nearest(c,rB).T@rB));B=o
    if d[0]/d[1]<1.2: cap=min(cap,1.1)
    G=nearest(B,rB);s=min(s,cap*rd[0]/d[0]);Q=(P-c)*s@(rB.T@G).T+rc
    def run(P,F):                                                                 # common direction of the spare javelins, in the board's plane
        A=[mass(P,q)[1][0] for q in parts(P,F) if is_stick(P,q)];A=[a*np.sign(a@A[0]) for a in A]
        a=np.mean(A,0);a-=rB[2]*(a@rB[2]);return a/np.linalg.norm(a)
    st=[q for q in parts(Q,F) if is_stick(Q,q)]
    if st and k=='shield with javelins':
        a,b2=run(Q,F),run(rp,rf);b2=b2*np.sign(a@b2 or 1);t=np.arctan2(np.cross(a,b2)@rB[2],a@b2);n=rB[2];K_=np.array([[0,-n[2],n[1]],[n[2],0,-n[0]],[-n[1],n[0],0]])
        M=np.eye(3)+np.sin(t)*K_+(1-np.cos(t))*K_@K_;v=np.unique(np.concatenate(st));Q[v]=(Q[v]-rc)@M.T+rc
        for q_ in st:                                                             # one lying across the others joins them
            d_=mass(Q,q_)[1][0];d_=d_*np.sign(d_@b2)
            if d_@b2<.8:
                v_=np.unique(q_);m_=Q[v_].mean(0);Q[v_]=(Q[v_]-m_)@rot2(d_,b2).T+m_
    return Q
def place_bow(h):
    k='composite bow' if h['f'].find('eastern')>=0 or h['i'] in(41,63,98,101,130,145,83) else 'bow';rp,rf=ref(k);P,F=h['P'],h['F']
    def fr(P,F):
        a=mass(P,F)[1][0];a=a*np.sign(a[1]);t=P@a;m=(t.max()+t.min())/2;q=P[abs(t-m)<.12*np.ptp(t)];mid=(q.max(0)+q.min(0))/2;e=(P[t.argmax()]+P[t.argmin()])/2;d=mid-e;d-=a*(d@a);d/=np.linalg.norm(d);return np.array([a,d,np.cross(a,d)]),mid
    B,m=fr(P,F);rB,rm=fr(rp,rf);return (P-m)*1.18@(rB.T@B).T+rm
K=dedupe(held());OUT=[]
for h in K:
    key=(h['i'],h['j']);b=h['bone'][5:];P,F=h['P'],h['F'];nm=h['name'].lower()
    units,pic,fight=[],None,collections.Counter();second='econd' in nm or 'eoncd' in nm
    for i,uv,f in h['worn']:                                                       # the units whose paint shows it, not just their model
        u,q=shown(i,uv,f);units+=[x for x in u if x not in units];pic=pic or q
        for x in u:
            ts=UNITS().get(x,{}).get('types',(None,None));fight.update([ts[second]] if b=='Rhand' else ts)
    fight.pop(None,None);cs=set(cultures(units));types=[t for t,_ in fight.most_common()]
    if not pic or key in SKIP or not cs or 'standard' in nm or nm=='draco' or key==(139,3): continue
    L=np.ptp(P[:,1]);faces=len(F);bone=b
    if nm!='primary weapon' or b=='Rhand': P,F,h['uv']=cut(P,F,h['uv'],pic);h.update(P=P,F=F)      # shields, and blades that are painted on plain cards: the painted outline
    if b=='Rhand':
        shape='axe' if key in AXE else 'club' if key in CLUB else 'two-hander' if key in TWOH else 'swordC' if key in CURVED else 'swordS' if L<1.28 and key!=(76,0) else 'javelin' if faces<=26 and L<1.62 else 'pike' if P[:,1].max()>=2 else 'spear'
        long=shape in('javelin','spear','pike');t=types[0] if types else None
        kind={'two_hander':'two-hander','javelinman':'javelin','spearman':'spear','pikeman':'pike'}.get(t,shape) if t in('two_hander','javelinman') or long else shape
        Q=place_long(h,kind);cat=kind[:5] if kind[:5]=='sword' else kind;k=KEY[kind];types=[{'swordS':'swordsman','swordC':'swordsman','axe':'axeman','club':'axeman','two-hander':'two_hander','javelin':'javelinman','spear':'spearman','pike':'pikeman'}[kind]]
    elif nm=='primary weapon': Q=place_bow(h);cat,types,bone,k,kind='bow',['archer'],'Lhand','bow','bow'
    else:
        st=any(is_stick(P,c) for c in parts(P,F));_,_,d,bc=board_frame(P,F);bent=d[2]>.17 and len(np.unique(np.round(P[np.unique(bc)],2),axis=0))>=12 and d[0]/d[1]>1.2
        if b=='Lelbow' and d[0]<.7: k,s,cap,cat,own='SMALL ELBOW SHIELD',1.05,1.2,'small shield','pikeman'
        elif b=='Lelbow': k,s,cap,cat,own='hoplite shield',1.371,1.1,'round shield','spearman'
        elif st: k,s,cap,cat,own='shield with javelins',1.0,1.05,'shield with javelins','javelinman'
        elif bent: k,s,cap,cat,own='Shield',1.22,1.1,'curved shield','swordsman'
        else: k,s,cap,cat,own='small square shield.001',1.22,1.45,'flat shield','swordsman'
        Q=place_board(h,k,s,cap);kind=cat;types=types or [own]
        types.sort(key=lambda t:(t=='javelinman')!=st)                             # a unit that throws and then fights: its shield goes with the javelins only if it holds them
    OUT.append(dict(cat=cat,kind=kind,ref=k,coll={'javelinman':'javelinsman'}.get(types[0],types[0]),types=types,bone='bone_'+bone,P=Q,F=F,uv=h['uv'],src=h['src'],units=units,cult=sorted(cs),key=key,tex=pic))
# ---- keep the most distinct shapes: outline seen flat-on and edge-on, compared in the user's own frame
def outline(o):
    rp,rf=ref(o['ref']);long=o['kind'] in KEY or o['cat']=='bow'
    B=long_ref(o['ref'])['B'] if long else board_frame(rp,rf)[0];q=o['P']@B.T;q=q-(q.max(0)+q.min(0))/2;S=np.ptp(q,0).max();im=[]
    for ax,sc in(((0,1),(60/ max(S,1e-6),1)),((0,2),(60/max(S,1e-6),1))):
        img=np.zeros((40,64),np.uint8)
        w=(28/max(S*(.25 if long else 1),1e-6))
        for t in o['F']: cv2.fillConvexPoly(img,np.stack([q[t][:,ax[0]]*60/S+32,q[t][:,ax[1]]*w+20],1).round().astype(np.int32),1)
        im.append(img)
    return np.concatenate(im),S
def differ(a,b):
    (A,x),(B,y)=a['o'],b['o'];return 1-(A&B).sum()/max((A|B).sum(),1)+.8*abs(np.log(x/y))
for o in OUT:o['o']=outline(o)
LIMIT={'swordS':(3,.22),'swordC':(2,.2),'axe':(2,.2),'club':(1,.15),'two-hander':(2,.1),'javelin':(1,.3),'spear':(1,.28),'pike':(1,.25),'bow':(1,.22),'curved shield':(99,.05),'flat shield':(99,.05),'shield with javelins':(99,.08),'round shield':(99,.05),'small shield':(99,.05)}      # shields: every shape
PICK=[]
for kind,(n,th) in LIMIT.items():
    L=[o for o in OUT if o['kind']==kind];sel=[];cnt=collections.Counter()
    while L:
        L=[o for o in L if any(cnt[c]<n for c in o['cult'])]
        if not L: break
        o=max(L,key=lambda o:min([differ(o,s) for s in sel] or [9+len(o['src'])]));d=min([differ(o,s) for s in sel] or [9])
        if d<th: break
        sel.append(o);L=[x for x in L if x is not o]
        for c in o['cult']: cnt[c]+=1
    # an unpicked shape's cultures go to the picked shape it is closest to
    for x in OUT:
        if x['kind']==kind and not any(x is s for s in sel): 
            s=min(sel,key=lambda s:differ(x,s)); twin=differ(x,s)<th
            if twin: s['types']+=[t for t in x['types'] if t not in s['types']];s['cult']=sorted(set(s['cult'])|set(x['cult']));s['units']+=[u for u in x['units'] if u not in s['units']];s['src']+=x['src']
    PICK+=sel
print(len(OUT),'->',len(PICK),collections.Counter((o['kind'],o['types'][0]) for o in PICK))
pickle.dump(PICK,open(os.environ['ACC_WORK']+'/held.pkl','wb'))
