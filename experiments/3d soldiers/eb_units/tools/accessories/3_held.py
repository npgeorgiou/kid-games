"""Step 3: weapons and shields. Every distinct shape is kept (near-equal ones are one, with all their units).

1. A weapon belongs to the soldier type whose animations the mod's files give the units that fight with it (units.py): two-handed, sword or axe swings,
   or the long weapon's own type; its shape only names it (axe, club, sword, curved sword). A shield goes to every type of its units: first javelins if it holds some, else the most frequent close fight.
2. Swords, axes, clubs and two-handers keep the mod's own grip: all of one kind get the same turn and size, the turn that brings their average direction onto the user's
   object of that kind, around the hand. Long weapons and bows get the direction, roll, grip and size of the user's object; shields its direction and size.
A shield is made anew as one whole board with its boss in the middle (board.py). Spare javelins held behind a board are cut off it: each becomes a javelin of the javelinman, the board a shield of the javelinman and of spearmen, axemen and swordsmen (the unit maker puts the javelins back behind it).
Where no unit's animation uses it (officers, weapons that are only worn), its shape decides."""
import os,sys,json,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *;from comp import comps;from paint import shown,cut;from units import units as UNITS,cultures;from scipy.spatial import cKDTree;from shape import same,stick,tip;from board import rebuild,flat_area;import cv2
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
def is_stick(P,c): return stick(P[np.unique(c)])
def split_javelins(P,F,uv):
    """The board without its spare javelins, and the javelins: each stick with the pieces on its line beyond its middle (heads made apart)."""
    F=np.asarray(F);uv=np.asarray(uv);cs=parts(P,F);sticks=[c for c in cs if is_stick(P,c)];spare=[]
    for c in sticks:
        a=mass(P,c)[1][0];m=P[np.unique(c)].mean(0);L=np.ptp(P[np.unique(c)]@a);V=np.unique(c)
        for q in cs:
            if any(q is x for x in sticks): continue
            v=mass(P,q)[1];e=np.sort(ext(P,q,v))[::-1];d=P[np.unique(q)].mean(0)-m;t=d@a
            if e[0]<.3 and e[0]>2.5*e[1] and abs(v[0]@a)>.9 and np.linalg.norm(d-t*a)<.04 and .4*L<abs(t)<.75*L: V=np.concatenate([V,np.unique(q)])
        spare.append(V)
    def piece(V):
        f=F[np.isin(F[:,0],V)];u,inv=np.unique(f,return_inverse=True);return P[u],inv.reshape(-1,3),uv[u]
    return (*piece(np.setdiff1d(np.arange(len(P)),np.concatenate(spare or [[]]))),[piece(V) for V in spare])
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
def ref(k): return np.array(R[k]['v']),tri(R[k]['polys'])
# what each of the user's objects is, measured once
def long_ref(k):
    P,F=ref(k);h=HAND[R[k]['bone'][5:]];B=shaft_frame(P,F)
    if B[0][1]<0: B=np.array([-B[0],-B[1],B[2]])
    return dict(P=P,F=F,B=B,h=h,t=(P-h)@B[0],lat=None)
def grip(P,F,a,h0=None):
    """A point on the handle line: middle of the rear quarter."""
    t=P@a;q=P[t<=t.min()+.3*np.ptp(t)];return (q.max(0)+q.min(0))/2
KEY={'swordS':'SWORD','swordC':'kopis','axe':'axe','club':'club','two-hander':'CLUB','javelin':'JAVELIN','spear':'spear','pike':'SARISSA'}
AXE={(1,0),(8,0),(13,2),(15,0),(48,1),(54,2),(60,1),(68,1),(73,1),(77,2),(91,0)};CLUB={(4,1),(102,1),(72,1),(62,3)}
CURVED={(10,6),(81,1),(118,2),(123,1),(141,2),(44,0),(58,1),(51,2)};SKIP={(0,1),(0,2),(45,3)}
SCALE={'SWORD':1.4,'kopis':1.4,'axe':1.4,'club':1.4,'CLUB':1.4,'JAVELIN':1.537}                 # swords, axes, clubs and two-handers 1.4 (his number)
SHORT=('swordS','swordC','axe','club','two-hander')
def place_short(group):
    """One turn and one size per kind, around the hand: the mod's grip stays in the hand (standard rigid fit of an average direction)."""
    for k,os_ in group.items():
        r=long_ref(k);dirs=[]
        for o in os_:
            P=o['P'];a=shaft_frame(P,o['F'])[0];dirs.append(a*np.sign(a[1] or 1)*np.ptp(P@a))
        m=np.sum(dirs,0);m/=np.linalg.norm(m);t=r['B'][0];v=np.cross(m,t);c=m@t;V=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);M=np.eye(3)+V+V@V/(1+c)
        for o in os_: o['P']=o['P']@M.T*SCALE[k]+HAND['Rhand']
def place_long(h,kind):
    r=long_ref(KEY[kind]);P,F=h['P'],h['F'];B=shaft_frame(P,F);Lr=np.ptp(r['P']@r['B'][0]);L=np.ptp(P@B[0])
    if B[0][1]<0: B=np.array([-B[0],-B[1],B[2]])
    if kind=='spear' and P[:,1].max()>-P[:,1].min(): B=np.array([-B[0],-B[1],B[2]])   # head at the same end as his
    if kind=='javelin' and tip(P,B[0])!=tip(r['P'],r['B'][0]): B=np.array([-B[0],-B[1],B[2]])
    G=nearest(B,r['B'],1) if B[2]@r['B'][2]>=-2 else B
    s=SCALE.get(KEY[kind],1.3);M=r['B'].T@G
    if kind in('spear','pike'):
        Lt=Lr if kind=='pike' else min(L*1.3,Lr);Q=(P@G.T)*[Lt/L,1.3,1.3]@r['B'];Ln=Lt
    else:
        s=min(s,1.25*Lr/L);Q=P*s@M.T;Ln=L*s
    a=r['B'][0];g=grip(Q,F,a);gr=grip(r['P'],r['F'],a);Q=Q+(gr-g)-a*((gr-g)@a)       # same handle line
    rear=(r['P']@a).min();hand=r['h']@a;rear_new=rear if kind in('swordS','swordC','pike') else hand-(hand-rear)*Ln/Lr
    return Q+a*(rear_new-(Q@a).min())
def ref_frame(k):
    """Where the user's own shield k sits: its middle, and right, up and out as the arm is stretched out (up along its long side, out away from the ground)."""
    B,c,_,_=board_frame(*ref(k));u=B[0]*np.sign(B[0][0]);n=B[2]*np.sign(B[2][2]);return np.array([c,np.cross(u,n),u,n])
def place_board(whole,sheets,small,k,s,cap):
    """The board made anew (board.py) at the user's shield k: points, triangles, their side, the frame it sits in."""
    (P,F),rd=sheets,board_frame(*ref(k))[2];B,c,d,_=board_frame(P,F)
    if d[0]/d[1]<1.2: cap=min(cap,1.1)
    rB=board_frame(*ref(k))[0];s=min(s,cap*rd[0]/d[0]);M=(rB.T@nearest(B,rB)).T;at=lambda x:((x[0]-c)*s@M,x[1]);f=ref_frame(k)
    V,T,side,_=rebuild(*at(sheets),at(small),at(whole),f[2]);return V@f[1:]+f[0],T,side,f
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
    fight.pop(None,None);cult=set(cultures(units));types=[t for t,_ in fight.most_common()]
    if not pic or key in SKIP or not cult or 'standard' in nm or nm=='draco' or key==(139,3): continue
    L=np.ptp(P[:,1]);faces=len(F);bone=b
    if b=='Rhand': P,F,h['uv']=cut(P,F,h['uv'],pic);h.update(P=P,F=F)      # blades that are painted on plain cards: the painted outline
    if b=='Rhand':
        shape='axe' if key in AXE else 'club' if key in CLUB else 'swordC' if key in CURVED else 'swordS' if L<1.28 and key!=(76,0) else 'javelin' if faces<=26 and L<1.62 else 'pike' if P[:,1].max()>=2 else 'spear'
        long=shape in('javelin','spear','pike');t=types[0] if types else None
        kind='two-hander' if t=='two_hander' else {'javelinman':'javelin','spearman':'spear','pikeman':'pike'}.get(t,shape) if long else shape
        Q=P if kind in SHORT else place_long(h,kind);cat=kind[:5] if kind[:5]=='sword' else kind;k=KEY[kind]
        types=[t] if t in('swordsman','axeman','two_hander') and kind in SHORT else [{'swordS':'swordsman','swordC':'swordsman','axe':'axeman','club':'axeman','two-hander':'two_hander','javelin':'javelinman','spear':'spearman','pike':'pikeman'}[kind]]
    elif nm=='primary weapon': Q=place_bow(h);cat,types,bone,k,kind='bow',['archer'],'Lhand','bow','bow'
    else:
        painted=cut(P,F,h['uv'],pic);spare=split_javelins(*painted)[3];P,F,uv,_=split_javelins(P,F,h['uv']);st=bool(spare)
        cs=parts(P,F);n=board_frame(P,F)[0];area=[flat_area(P@n.T,c) for c in cs];big=np.concatenate([c for c,x in zip(cs,area) if x>.4*max(area)]);little=[c for c,x in zip(cs,area) if x<=.4*max(area)]      # the board's sheets; its boss and grip
        sheets=cut(P,big,uv,pic)[:2];small=cut(P,np.concatenate(little),uv,pic)[:2] if little else (P[:0],np.zeros((0,3),int));whole,(P,F)=(P,big),sheets;_,_,d,bc=board_frame(P,F);bent=d[2]>.17 and len(np.unique(np.round(P[np.unique(bc)],2),axis=0))>=12 and d[0]/d[1]>1.2
        if b=='Lelbow' and d[0]<.7: k,s,cap,cat,own='SMALL ELBOW SHIELD',1.05,1.2,'small shield','pikeman'
        elif b=='Lelbow': k,s,cap,cat,own='hoplite shield',1.371,1.1,'round shield','spearman'
        else: k,s,cap=('shield with javelins',1.0,1.05) if st else ('Shield',1.22,1.1) if bent else ('small square shield.001',1.22,1.45);cat,own='curved shield' if bent else 'flat shield','swordsman'   # held where it was, javelins or not
        Q,F,side,frame=place_board(whole,sheets,small,k,s,cap);h['uv']=np.zeros((len(Q),2));kind=cat;types=types or [own]
        if st: types=list(dict.fromkeys(['javelinman']+types+['spearman','axeman','swordsman']))
        else: types.sort(key=lambda t:t=='javelinman')                             # a unit that throws and then fights: its shield goes with the javelins only if it held them
        throwers=[u for u in units if 'javelinman' in UNITS().get(u,{}).get('types',())] or units
        for jP,jF,juv in spare: OUT.append(dict(cat='javelin',kind='javelin',ref='JAVELIN',coll='javelinsman',types=['javelinman'],bone='bone_Rhand',P=place_long(dict(P=jP,F=jF),'javelin'),F=jF,uv=juv,src=h['src'],units=throwers,cult=sorted(set(cultures(throwers))),key=key,tex=pic))
    OUT.append(dict(cat=cat,kind=kind,ref=k,coll={'javelinman':'javelinsman'}.get(types[0],types[0]),types=types,bone='bone_'+bone,P=Q,F=F,uv=h['uv'],src=h['src'],units=units,cult=sorted(cult),key=key,tex=pic,**({'side':side,'frame':frame} if 'shield' in cat else {})))
short=collections.defaultdict(list)
for o in OUT:
    if o['kind'] in SHORT: short[o['ref']].append(o)
place_short(short)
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
    if 'side' in a: return 0. if alike(a,b) else 9.
    (A,x),(B,y)=a['o'],b['o'];return 1-(A&B).sum()/max((A|B).sum(),1)+.8*abs(np.log(x/y))
def boss(o): return 'side' in o and 2 in o['side']
def face_on(o):
    """The board's outline seen face-on, 5 mm to the pixel."""
    if '_face' not in o:
        q=((o['P']-o['frame'][0])@o['frame'][1:3].T/.005+160).round().astype(np.int32);im=np.zeros((320,320),np.uint8)
        for t in o['F'][o['side']==1]: cv2.fillConvexPoly(im,q[t],1)
        o['_face']=im
    return o['_face']
def bulge(o): return np.ptp(((o['P'][np.unique(o['F'][o['side']==1])]-o['frame'][0])@o['frame'][3]))
def alike(a,b):
    """One shield: the same size and outline seen face-on (a hexagon is no hourglass), as deep, both with a boss or both without; the grip behind does not count."""
    A,B=face_on(a),face_on(b);return boss(a)==boss(b) and abs(bulge(a)-bulge(b))<.04 and (A&B).sum()>.95*(A|B).sum()
def merge(s,x): s['types']+=[t for t in x['types'] if t not in s['types']];s['cult']=sorted(set(s['cult'])|set(x['cult']));s['units']+=[u for u in x['units'] if u not in s['units']];s['src']+=x['src']
kept=[]                                                                           # near-equal shields are one, with all their units
for o in OUT:
    twin=next((s for s in kept if 'shield' in o['kind'] and s['kind']==o['kind'] and alike(s,o)),None)
    if twin: merge(twin,o)
    else: kept.append(o)
OUT=kept
for o in OUT:o['o']=outline(o);o.pop('_pts',None)
LIMIT={'swordS':(99,.22),'swordC':(99,.2),'axe':(99,.2),'club':(99,.15),'two-hander':(99,.1),'javelin':(99,.08),'spear':(99,.28),'pike':(99,.25),'bow':(99,.22),'curved shield':(99,.05),'flat shield':(99,.05),'round shield':(99,.05),'small shield':(99,.05)}      # every shape that differs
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
            if twin: merge(s,x)
    PICK+=sel
print(len(OUT),'->',len(PICK),collections.Counter((o['kind'],o['types'][0]) for o in PICK))
pickle.dump(PICK,open(os.environ['ACC_WORK']+'/held.pkl','wb'))
