"""His notes as tests: every helmet against its original. It reads only the built helmets (c<n>.npz) and the original meshes, never the builder's own rules.
1. Two moves lay an original on his head. SHAPE: one even size and a shift, the best fit of dome on dome. FACE: ear on ear, eyes on eyes, nose on nose, mouth on mouth, chin on chin.
2. A general test runs on every helmet it applies to; a single test on the helmet he named. Lengths in mm, limits in data/limits.json: only he changes them.
3. data/noted.json says which tests must fail on the helmets he complained about; prove() checks that they did.
python3 note_tests.py [numbers from 1] -> t<number - 1>.json in the work folder"""
from build import *
from standing import METAL
from crests import first_hit
from scipy.ndimage import distance_transform_edt,map_coordinates
from scipy.optimize import minimize
import rings as old
from extrude import spec,LOOP,SIGHT
LIMIT=json.load(open(HERE+'/data/limits.json'))
EAR_AT=np.array([np.mean(EAR['y']),np.mean(EAR['z'])])
LOW,LEFT,SIZE=1.15,-.62,(1350,1240)                                                # a side, front or top picture: 1 mm a dot
VIEW=dict(side=(1,2),front=(0,2),top=(0,1))
ROUND=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
start=lambda v:np.array([LEFT,LOW if v!='top' else LEFT])
def picture(parts,v,smooth=True):
    """everything the parts cover, seen from the side, the front or the top"""
    m=np.zeros(SIZE,np.uint8)
    for P,F in parts:
        for t in ((P[:,VIEW[v]]-start(v))*1000*16).round().astype(np.int32)[F]:cv2.fillConvexPoly(m,t,1,shift=4)
    if smooth:m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_CLOSE,ROUND),cv2.MORPH_OPEN,ROUND)
    return m
def thin(L,v):return cv2.morphologyEx(picture(L,v,False),cv2.MORPH_CLOSE,ROUND)                       # feathers are thin: nothing is rubbed out
def edge_of(m,v):
    cs=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0];return [c[:,0]/1000+start(v) for c in cs if len(c)>25]
def off(points,m,v):
    """how far these points are from the edge of a picture, in mm"""
    e=np.ones(SIZE,np.uint8);d=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0]
    if not d:return np.full(len(points),999.)
    cv2.drawContours(e,d,-1,0,1);return map_coordinates(cv2.distanceTransform(e,cv2.DIST_L2,5),((points-start(v))*1000).T[::-1],order=1,mode='nearest')
def apart(a,b,v,keep=lambda p:np.ones(len(p),bool),a2=None,b2=None):
    """the largest distance between the edges of two pictures, both ways; a2, b2: the same with its knobs, which may belong to the dome on one of the two"""
    w=[0.]
    for x,y,z in((a,b,b2),(b,a,a2)):
        for l in edge_of(x,v):
            k=keep(l)
            if k.any():w.append((off(l[k],y,v) if z is None else np.minimum(off(l[k],y,v),off(l[k],z,v))).max())
    return max(w)
def loose(F):return [F[isl(F)==i] for i in range(isl(F).max()+1)] if len(F) else []
class Pair:
    def __init__(s,h):
        s.h,s.n=h,h-1;d=np.load(f'c{h-1}.npz');s.d=d;s.P=d['P'];s.new=[(s.P,d['F'][d['pc']==k],int(d['role'][d['pc']==k][0])) for k in np.unique(d['pc'])];s.spec=spec(h)
        s.m=MARKS[h-1];s.old=[(p,f,q) for p,f,q in old.pieces(h-1,lambda p:p)];s.ear=np.array(s.m.get('ear',[.0657,s.m['eyes']-.042]));s.fit()
    def N(s,*r):return [(p,f) for p,f,q in s.new if q in r]
    def O(s,*r,move=None):return [((move or s.shape)(p),f) for p,f,q in s.old if q in r]
    def shape(s,P):
        k,dy,dz=s.q;P=np.asarray(P,float);Q=P*k+[0,dy,dz];sm=s.spec.get('smurf',0)
        if sm:e=s.m['eyes'];t=np.clip((P[...,2]-e-.13)/(s.top-e-.13),0,1);Q[...,1]+=LOOP*sm*t*t*(3-t)/2                      # he asked for the tip further forward
        return Q
    def fit(s):
        """one size and a shift: the two domes above the edge on each other, both ways, seen from the side and the front"""
        s.top=max(p[np.unique(f)][:,2].max() for p,f,q in s.old if q==0);cut=s.m['eyes']+.05;R=[];dist=lambda m:(lambda e:(cv2.drawContours(e,cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],-1,0,1),cv2.distanceTransform(e,cv2.DIST_L2,5))[1])(np.ones(SIZE,np.uint8));s.q=(1,0,0)
        for v in('side','front'):
            a,b=picture([(p+(s.shape(p)-p),f) for p,f,q in s.old if q==0],v),picture(s.N(0),v);x,y=np.vstack(edge_of(a,v)),np.vstack(edge_of(b,v));R.append((v,x[x[:,1]>cut][::4],dist(b),y[y[:,1]>EYE+.05][::4],dist(a)))
        look=lambda d,p,v:np.mean(np.minimum(map_coordinates(d,((p-start(v))*1000).T[::-1],order=1,mode='nearest'),40)**2)
        def bad(q):
            k,dy,dz=q;t=0
            for v,x,db,y,da in R:o=np.array([dy if v=='side' else 0,dz]);t+=look(db,x*k+o,v)+look(da,(y-o)/k,v)
            return t+4000*max(0,.95-k)
        z=EYE-s.m['eyes'];s.q=min((minimize(bad,[k,CY*(1-k),EYE-s.m['eyes']*k],method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=500,initial_simplex=np.array([[k,CY*(1-k),EYE-s.m['eyes']*k]]*4)+[[0,0,0],[.06,0,-.10],[0,.015,0],[0,0,.015]])) for k in(1.02,1.1,1.2)),key=lambda r:r.fun).x;s.size=s.q[0]
        z=lambda A,B,h:first_hit(A,B,np.array([[1e-4,.15,h]]),np.array([[1.,0,0]]))[0];P0,F0,_,_=original(s.n);w=z(P0,F0,s.m['mouth']);s.wide=z(BP,HEAD_F,LIPS)/(w if .07<w<.12 else .095)
        P0,F0,_,_=original(s.n);front=lambda A,B,z:.05+first_hit(A,B,np.array([[1e-4,.05,z]]),np.array([[0,1.,0]]))[0];a=front(P0,F0,s.m['mouth']);s.mouth0=a if np.isfinite(a) and .15<a<.3 else .21;s.mouth1=front(BP,HEAD_F,LIPS)
    def height(s,z):
        m=s.m;a=[m['chin'],m['mouth'],m['nose'],m['eyes']];b=[CHIN,LIPS,NOSE_BASE,EYE];k=(EYE-CHIN)/(m['eyes']-m['chin']);return np.interp(z,[a[0]-.2,*a,a[-1]+.8],[b[0]-.2*k,*b,b[-1]+.8*s.size])
    def face(s,P):
        P=np.asarray(P,float);return np.stack([P[...,0]*s.wide,EAR_AT[0]+(P[...,1]-s.ear[0])*(s.mouth1-EAR_AT[0])/(s.mouth0-s.ear[0]),s.height(P[...,2])],-1)
RESULT={};SINGLE={}
def test(key,name,limit,kind='most'):
    def put(f):RESULT[key]=(name,limit,kind,f);return f
    return put
def single(h,name,limit,kind='most',unit='mm'):
    def put(f):SINGLE.setdefault(h,[]).append((name,limit,kind,unit,f));return f
    return put
def lowest(parts,where):
    q=np.vstack([dense(p,f,8) for p,f in parts]);q=q[where(q)];return q[:,2].min() if len(q) else np.nan
# ---- general tests: each gives a number, or None where the original has no such part
@test('back','Back reaches as far down the neck','back')
def _(s):
    rear=lambda q:(abs(q[:,0])<.02)&(q[:,1]<.02);a=lowest([(p,f) for p,f,q in s.old if q==0],rear);b=lowest(s.N(0),rear);w=s.height(a);s.marks['back']=w;d=(b-w)*1000;return abs(d),f'{abs(d):.0f} mm too '+('high' if d>0 else 'low')
RAYS=dict(up=(0,1),front=(1,0),behind=(-1,0),**{'up front':(.707,.707),'up behind':(-.707,.707)})
def gaps(m,o):
    out={}
    for k,u in RAYS.items():
        p=((o+np.outer(np.arange(0,.09,.001),u)-start('side'))*1000).round().astype(int);v=m[p[:,1],p[:,0]];out[k]=np.argmax(v) if v.any() else None
    return out
@test('ear','Gaps around the ear','ear')
def _(s):
    a=gaps(picture([(p,f) for p,f,q in s.old if q in(0,1)],'side'),s.ear);b=gaps(picture(s.N(0,1),'side'),EAR_AT);w=(0,'');s.marks['ear']={}
    for k in RAYS:
        if a[k] is None:continue
        want=a[k]*s.size;s.marks['ear'][k]=want/1000;got=b[k] if b[k] is not None else 90;d=got-want
        if abs(d)>w[0]:w=(abs(d),f"{k}: gap {got:.0f} mm, should be {want:.0f}")
    return w if s.marks['ear'] else None
def guards(s,move):
    e=s.m['eyes'];return [(move(p),f) for p,f,q in s.old if q==1 and p[np.unique(f)][:,2].min()<e-.02]
def under(m,v='side'):r=np.where(m.any(1))[0];return LOW+r.max()/1000 if len(r) else 0
@test('guard side','Cheek guard from the side','guard side')
def _(s):
    a,b=guards(s,s.face),s.N(1)
    if not a:return None
    if not b:return 99,'cheek guard missing'
    a,b=picture(a,'side'),picture(b,'side');top=min(under(a),under(b),EYE)-.008;d=apart(a,b,'side',lambda p:p[:,1]<top);s.outline['side']+=[l for l in edge_of(a,'side')];return d,f'{d:.0f} mm off its outline'
def inner(parts,z):
    q=np.vstack([dense(p,f,10) for p,f in parts]);q=q[(abs(q[:,2]-z)<.004)&(q[:,0]>0)];return q[:,0].min() if len(q) else np.nan
def lean(parts):
    q=np.vstack([dense(p,f,6) for p,f in parts]);q=q[q[:,0]>0];q=q[q[:,2]<min(EYE,q[:,2].max())-.01];z=np.linspace(q[:,2].min()+.006,q[:,2].max(),9);x=[np.median(q[abs(q[:,2]-t)<.006][:,0]) if (abs(q[:,2]-t)<.006).any() else np.nan for t in z];k=np.isfinite(x);return np.degrees(np.arctan(np.polyfit(z[k],np.array(x)[k],1)[0])) if k.sum()>2 else np.nan
@test('guard front','Cheek guard beside the mouth','guard front')
def _(s):
    a,b=guards(s,s.face),s.N(1)
    if not a:return None
    if not b:return 99,'cheek guard missing'
    s.outline['front']+=edge_of(picture(a,'front'),'front');w=(0,'')
    for z in(LIPS,(LIPS+NOSE_BASE)/2,NOSE_BASE):
        x,y=inner(a,z)*1000,inner(b,z)*1000
        if np.isnan(x):continue
        if np.isnan(y):return 99,'does not reach the mouth'
        if abs(y-x)>w[0]:w=(abs(y-x),f'{y:.0f} mm from the middle, should be {x:.0f}')
    return w
@test('guard tilt','Cheek guard leans inwards alike','guard tilt')
def _(s):
    a,b=guards(s,s.face),s.N(1)
    if not a:return None
    if not b:return 99,'cheek guard missing'
    x,y=lean(guards(s,s.shape)),lean(b);return (abs(x-y),f'leans {y:.0f}°, should be {x:.0f}°') if np.isfinite(x-y) else None
@test('guard flat','Cheek guard without waves, eyes free','guard flat')
def _(s):
    if not s.N(1):return None
    q=EYE_P.reshape(-1,3)
    for p,f in s.N(1):
        if np.isfinite(hit(p,f,q-[0,.03,0]+[1e-5,0,1e-5],np.tile([0,1.,0],(len(q),1)))).any():return 99,'covers an eye'
    v=np.vstack([p[np.unique(f)] for p,f in s.N(1)]);v=v[(v[:,0]>0)&(v[:,1]<.12)&(v[:,2]<v[:,2].max()-.02)]
    if len(v)<4:return 0,'flat'
    A=np.c_[v[:,1:],np.ones(len(v))];e=abs(A@np.linalg.lstsq(A,v[:,0],rcond=None)[0]-v[:,0]).max()*1000;return e,f'{e:.0f} mm of waves'
ANG=np.radians(np.arange(0,181,5))
def reach(parts):
    """seen from above, all round from the front to the back: how far the metal goes, and how far it would go if its wall went straight on down to the edge"""
    q=np.vstack([dense(p,f,16) for p,f in parts]);a=np.arctan2(abs(q[:,0]),q[:,1]-CY);r=np.hypot(q[:,0],q[:,1]-CY);b=(a/np.radians(5)).round().astype(int);A,B=[],[]
    for i in range(len(ANG)):
        k=b==i;z=q[k,2]-q[k,2].min() if k.any() else q[k,2];x=r[k];at=lambda t:x[abs(z-t)<.007].max() if (abs(z-t)<.007).any() else np.nan;w=at(.05);A.append(x.max() if len(x) else np.nan);B.append(w+.5*np.clip(w-at(.085),0,None))
    fill=lambda x:np.interp(ANG,ANG[np.isfinite(x)],np.array(x)[np.isfinite(x)]);return fill(A),fill(B)
def brims(s):
    if hasattr(s,'_b'):return s._b
    a,a0=reach(s.O(0));b,b0=reach(s.N(0));back=LIMIT.get(f'one: neck guard {s.h}',LIMIT['neck guard']);more=np.interp(np.degrees(ANG),[0,95,120,180],[LIMIT['front rim']]*2+[back]*2);p=np.clip(a-a0,0,None);s._b=dict(p=p,q=np.clip(b-b0,0,None),more=more,back=back);w=b0+p*more
    s.has=p.max()>.010;l=np.c_[w*np.sin(ANG),CY+w*np.cos(ANG)];s.outline['top']=[np.vstack([l,l[::-1]*[-1,1]])];return s._b
@test('top','Rim seen from the top','top')
def _(s):
    b=brims(s)
    if not s.has:return None
    d=(b['q']-b['p']*b['more'])*1000;i=abs(d).argmax();return abs(d[i]),f"{abs(d[i]):.0f} mm too {'far out' if d[i]>0 else 'short'} at the {'front' if i<8 else 'side' if i<25 else 'back'}"
def times(s,k,limit,what):
    b=brims(s);p,q=b['p'][k].max(),b['q'][k].max()
    if p<.010:return None
    return q/p,f'{q/p:.2f} times the original'
@test('front rim','Front rim sticks out enough','front rim','least')
def _(s):
    r=times(s,ANG<np.radians(50),0,'front');band=lambda L:[(p,f) for p,f in L if np.ptp(p[np.unique(f)][:,0])>.2 and np.ptp(p[np.unique(f)][:,2])<.1 and p[np.unique(f)][:,1].max()>.17 and np.median(p[np.unique(f)][:,1])>.1];a,b=band(s.O(4)),band(s.N(4))
    if a:
        out=lambda L,D_:(lambda q:np.percentile(np.hypot(q[:,0],q[:,1]-CY)-hit(np.vstack([p for p,f in D_[:1]]),D_[0][1],np.c_[0*q[:,0]+1e-4,0*q[:,0]+CY,q[:,2]],(lambda u:u/np.linalg.norm(u,axis=1)[:,None])(np.c_[q[:,0],q[:,1]-CY,0*q[:,0]])+1e-6),90))((lambda q:q[q[:,1]>.16])(np.vstack([dense(p,f,8) for p,f in L])))
        x=out(a,s.O(0));y=out(b,s.N(0)) if b else 0;k=y/max(x,.004)
        if r is None or k<r[0]:r=(k,f'front band {k:.2f} times the original')
    return r
@test('neck guard','Neck guard sticks out enough','neck guard','least')
def _(s):return None if s.h==39 else times(s,ANG>np.radians(130),0,'back')
@test('nose','Nose guard is part of the helmet and reaches the nose tip','nose tip')
def _(s):
    if s.spec.get('mask') or not(any(q==2 for _,_,q in s.old) or s.spec.get('nose') or by_hand('nose bar',s.n)):return None
    L=s.N(2);C=np.vstack([p[np.unique(f)] for p,f in s.N(0)])
    if L:
        if (cKDTree(C).query(L[0][0][np.unique(L[0][1])])[0]<LIMIT['nose joined']/1000).sum()<3:return 99,'a separate piece'
        C=L[0][0][np.unique(L[0][1])]
    d=(C[(abs(C[:,0])<.02)&(C[:,1]>.2)][:,2].min()-NOSETIP[2])*1000;return max(d,0),f'ends {d:.0f} mm above the nose tip'
def profile(p,f):
    q=dense(p,f,12);q=q[abs(q[:,0])<.0015];z=np.arange(q[:,2].min(),q[:,2].max()+.001,.004);return np.array([(q[abs(q[:,2]-t)<.003][:,1].max(),t) for t in z if (abs(q[:,2]-t)<.003).any()])
@test('mask','Mask straight, one slight curve from the side','mask bend')
def _(s):
    if not s.spec.get('mask') and not s.spec.get('mail'):return None
    p,f=s.N(2)[0];l=profile(p,f)*1000;a,b=l[0],l[-1];u=(b-a)/np.linalg.norm(b-a);d=(l-a)@[u[1],-u[0]];turn=np.sign(d[abs(d)>LIMIT['mask wobble']]);v=p[np.unique(f)];v=v[(v[:,1]>.10)&(v[:,0]>.02)];side=np.array([(v[abs(v[:,2]-z)<.012][:,0].max(),z) for z in np.linspace(v[:,2].min(),v[:,2].max(),8) if (abs(v[:,2]-z)<.012).any()])*1000;e=abs(np.polyval(np.polyfit(side[:,1],side[:,0],1),side[:,1])-side[:,0]).max()
    if len(set(turn))>1:return 99,'bends both ways'
    if e>LIMIT['mask straight']:return max(LIMIT['mask bend']+e,abs(d).max()),f'sides {e:.0f} mm off straight, curve {abs(d).max():.0f} mm deep'
    return abs(d).max(),f'curve {abs(d).max():.0f} mm deep'
@test('faces','Top details with few faces','knob faces')
def _(s):
    w=None
    for p,f,q in s.new:
        if q not in(3,4):continue
        for g in loose(f):
            e=np.sort(np.ptp(p[np.unique(g)],axis=0));up=np.ptp(p[np.unique(g)][:,2]);kind='knob' if e[2]<.12 else 'feather' if e[0]<.05 and e[1]<.24 and abs(p[g][:,:,0].mean())>.03 or e[1]<.10 else 'crest';lim=LIMIT[kind+' faces'];r=len(g)/lim
            if w is None or r>w[0]:w=(r,len(g),kind,lim)
    return None if w is None else (w[0]*LIMIT['knob faces'],f'{w[2]} of {w[1]} triangles, at most {w[3]}')
def above(parts,dome,mid=np.array([1e-4,CY,1.70])):
    """how far metal stands above the dome, and how wide it is across"""
    q=np.vstack([dense(p,f,8) for p,f in parts]);u=q-mid;r=np.linalg.norm(u,axis=1);D_=np.vstack([p for p,f in dome]);o=np.cumsum([0]+[len(p) for p,f in dome]);T_=np.vstack([f+a for (p,f),a in zip(dome,o)]);d=hit(D_,T_,np.broadcast_to(mid,u.shape),u/r[:,None]+1e-6);h=r-d;k=np.isfinite(h)&(h>-.002);return (np.percentile(h[k],85) if k.any() else 0),q[k]
@test('plume base','Metal base of the plume high and wide','plume base','least')
def _(s):
    if not(s.n in METAL or s.spec.get('arch') or s.h==40):return None
    def wide(q):
        if not len(q):return 0
        if by_hand('crest across',s.n):return np.ptp(q[abs(q[:,0])<.03][:,1])
        if not s.spec.get('arch'):return 2*np.percentile(abs(q[:,0]),95)
        a=np.arctan2(q[:,0],q[:,2]-1.70);return np.median([np.ptp(q[abs(a-t)<.05][:,1]) for t in np.linspace(-.8,.8,9) if (abs(a-t)<.05).any()] or [0])
    big=lambda L:[(p,f) for p,f in L if np.ptp(p[np.unique(f)],axis=0).max()>.12];b=big(s.N(4))
    if not b:return 0,'no metal base'
    if s.n in METAL:
        out,inn=METAL[s.n];side=bool(by_hand('crest across',s.n));to=lambda l:s.shape(np.c_[l[:,0],0*l[:,0]+.04,l[:,1]] if side else np.c_[0*l[:,0],l]);A,B=to(out),to(inn);k=len(A);V=np.vstack([A,B]);F=np.array([t for i in range(k-1) for t in((i,i+1,k+i),(i+1,k+i+1,k+i))]);h0,_=above([(V,F)],s.O(0));c=[(p,f) for p,f in s.O(3) if np.ptp(p[np.unique(f)][:,0 if side else 1])>.12];w0=min([np.ptp((lambda q:q[abs(q[:,0])<.03][:,1])(dense(p,f,8))) if side else 2*np.percentile(abs(dense(p,f,4)[:,0]),90) for p,f in c] or [.03])
    else:
        a=big(s.O(4))
        if not a:return 0,'no metal base'
        h0,q=above(a,s.O(0));w0=wide(q)
    h1,q=above(b,s.N(0));w1=wide(q);r=min(h1/max(h0,.004),w1/max(w0,.006));return r,f'{h1/max(h0,.004):.1f} times as high, {w1/max(w0,.006):.1f} times as wide'
@test('crest outline','Plumes and crests follow their outline','crest outline')
def _(s):
    a,b=s.O(3,4),s.N(3,4)
    if not a:return None
    w=(0,'')
    for v in('side','front'):
        dome0,dome1=picture(s.O(0),v),picture(s.N(0),v);x,y=thin(a,v)*(1-dome0),thin(b,v)*(1-dome1) if b else dome1*0
        
        if not x.any():continue
        s.outline[v]+=edge_of(x,v)
        if not y.any():return 99,'top detail missing'
        free=lambda l:(off(l,dome0,v)>8)&(off(l,dome1,v)>8);out=lambda l,m:m[tuple(((l-start(v))*1000).round().astype(int).T[::-1])]==0
        d=max([off(l,y,v)[free(l)&out(l,dome1)].max(initial=0) for l in edge_of(x,v)]+[off(l,x,v)[free(l)&out(l,dome0)].max(initial=0) for l in edge_of(y,v)])
        if d>w[0]:w=(d,f'{d:.0f} mm off its outline from the {v}')
    return w
@test('crest in metal','Plumes never cut through metal, nothing floats','crest in metal')
def _(s):
    L=s.N(3);M_=s.N(0,4)
    if not L:return None
    w=(0,'clean');mid=np.array([1e-4,CY,1.70])
    for p,f in L:
        for g in loose(f):
            q=dense(p,g,8);d=min(cKDTree(dense(a,b,12)).query(q)[0].min() for a,b in M_)*1000
            if d>LIMIT['floating'] and d>w[0]:w=(d,f'floats {d:.0f} mm off')
            u=q-mid;r=np.linalg.norm(u,axis=1)
            for a,b in s.N(0):
                k=np.nan_to_num(hit(a,b,np.broadcast_to(mid,u.shape),u/r[:,None]+1e-6)-r,nan=-1)[q[:,2]>EYE+.05].max(initial=-1)*1000-12                      # a foot may stand 12 mm deep
                if k>w[0]:w=(k,f'{k+12:.0f} mm deep inside the dome')
            for a,b in s.N(4):
                if np.ptp(a[np.unique(b)],axis=0).max()<.12:continue
                m=picture([(a,b)],'side',False);t=((q[:,1:]-start('side'))*1000).round().astype(int);on=m[t[:,1],t[:,0]]>0
                if on.any() and not s.spec.get('arch'):
                    k=(abs(q[on][:,0]).max()-abs(a[np.unique(b)][:,0]).max())*1000
                    if k>-1 and k+4>w[0]:w=(k+4,'plume comes through the sides of its metal base')
    return w
@test('shape','Shape and proportions from the front and side','shape')
def _(s):
    w=(0,'')
    for v in('front','side'):
        a,b=picture(s.O(0),v),picture(s.N(0),v);cut=EYE+.05;l=edge_of(a,v);s.outline[v]+=[k[k[:,1]>EYE+.01] for k in l];d=apart(a,b,v,lambda p:p[:,1]>cut,thin(s.O(0,4),v),thin(s.N(0,4),v))
        if d>w[0]:w=(d,f'{d:.0f} mm off from the {v}')
    return w
@test('vertical','Vertical lines straight','vertical')
def _(s):
    if 'rings' not in s.spec:return None
    n=len(s.spec['rings'])+len(s.spec.get('ribbon',[]));p,f=s.N(0)[0];v=p[np.unique(f)];V=p[:7*n].reshape(n,7,3);w=(0,'')
    for c in range(1,6):
        t=V[1:-1,c+1]-V[1:-1,c-1];t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;h=(V[1:-1,c,2]-V[:-2,c,2])/(V[2:,c,2]-V[:-2,c,2]+1e-9);e=abs(((V[1:-1,c]-V[:-2,c]-(V[2:,c]-V[:-2,c])*np.clip(h,0,1)[:,None])*t)[...].sum(1))[V[1:-1,c,2]<V[-1,:,2].max()].max(initial=0)*1000                      # sideways, along the ring
        if e>w[0]:w=(e,f'a line is {e:.0f} mm off straight')
    return w
@test('head','Head stays inside the helmet','head')
def _(s):
    K=dense(BP,SK,10);K=K[K[:,2]>EYE+.05];o=np.array([1e-4,CY,1.67]);u=K-o;r=np.linalg.norm(u,axis=1);g=(r-np.nanmax([hit(p,f,np.broadcast_to(o,u.shape),u/r[:,None]) for p,f,_ in s.new],0)).max()*1000;return max(g-1,0),'inside' if g<=1 else f'comes {g:.0f} mm through'
@test('mesh','Clean mesh','bad faces')
def _(s):
    bad=0
    for p,f,q in s.new:
        a=p[f];l=np.linalg.norm(a-np.roll(a,1,1),axis=2);h=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)/l.max(1);bad+=int((h<.0004).sum());e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);bad+=int((np.unique(e,axis=0,return_counts=True)[1]>2).sum())
    return bad,f'{bad} bad faces or edges'
LOCK=HERE+'/data/locked.json'
@test('locked','Finished helmet has not moved','moved')
def _(s):
    L=json.load(open(LOCK)) if os.path.exists(LOCK) else {}
    if str(s.h) not in L:return None
    e=np.array(L[str(s.h)]);d=999 if len(e)!=len(s.P) else abs(e-s.P).max()*1000;return (0 if d<.5 else d),'not moved' if d<.5 else 'moved'
# ---- tests on the one helmet he named
far=lambda L,k,f:f(np.vstack([p[np.unique(t)] for p,t in L])[:,k])
@single(1,'Plume as far back as the original',5)
def _(s):a,b=far(s.O(3,4),1,np.min)*1000,far(s.N(3,4),1,np.min)*1000;return max(b-a,0),f'{b-a:.0f} mm too short'
def rear_edge(s,half=.06):
    q=np.vstack([dense(p,f,14) for p,f in s.N(0)]);q=q[q[:,1]<.0];return np.array([q[abs(q[:,0]-x)<.005][:,2].min() for x in np.linspace(0,half,7)])
@single(16,'Bottom of the back is flat',5)
def _(s):e=rear_edge(s)*1000;return np.ptp(e),f'{np.ptp(e):.0f} mm point'
@single(21,'Neck guard less pointed',.5,'least','')
def _(s):b=brims(s);w=(b['q'][24:]>.8*b['q'][24:].max()).mean();return w,f'{w*100:.0f}% of its width is at full length, at least 50%'
@single(24,'Front arched above the eyes',5)
def _(s):
    def bow(L):q=np.vstack([dense(p,f,16) for p,f in L]);q=q[q[:,1]>.10];z=np.array([q[abs(abs(q[:,0])-x)<.004][:,2].min() for x in np.arange(0,.09,.01)]);return (z-z[0])*1000
    a,b=bow(s.O(0)),bow(s.N(0));d=abs(a-b).max();return d,f'edge {d:.0f} mm off the original\'s two arches'
@single(24,'Neck guard curved',5,unit='°')
def _(s):
    f=lambda L:corner(L,True,.08);a,b=f(s.O(0)),f(s.N(0));return abs(a-b),f'bends {b:.0f}° seen from the top, should be {a:.0f}°'
def profile_back(L):
    q=np.vstack([dense(p,f,14) for p,f in L]);q=q[(abs(q[:,0])<.012)&(q[:,1]<.03)];z=np.linspace(q[:,2].min(),EYE+.02,16);return np.array([(q[abs(q[:,2]-t)<.006][:,1].min(),t) for t in z if (abs(q[:,2]-t)<.006).any()])
@single(35,'No loose triangles behind the ears',0,unit='')
def _(s):k=sum(1 for p,f in s.N(4) if p[f][:,:,2].max()<EYE+.06 and abs(p[f][:,:,0]).min()>.05);return k,f'{k} loose pieces'
@single(38,'Neck guard not bulged from the side',5)
def _(s):
    a,b=[profile_back(L) for L in([(s.face(p),f) for p,f,q in s.old if q==0],s.N(0))];z=np.linspace(max(a[0,1],b[0,1]),EYE,9);d=np.interp(z,b[:,1],b[:,0])-np.interp(z,a[:,1],a[:,0]);d=np.ptp(d)*1000;return d,f'{d:.0f} mm off its profile'
@single(39,'Neck guard curve toned down','one: neck guard 39',unit='')
def _(s):b=brims(s);r=b['q'][26:].max()/max(b['p'][26:].max(),1e-3);return r,f'{r:.2f} times the original, at most 0.80'
@single(40,'Metal part of the plume is there',1,'least','')
def _(s):k=any(np.ptp(p[np.unique(f)][:,1])>.1 for p,f in s.N(4));return int(k),'there' if k else 'missing'
@single(43,'One ball and straight feathers',36,unit='')
def _(s):k=max(len(f) for p,f in s.N(3,4) );return k,f'one piece has {k} triangles'
@single(46,'Mask edge is not the beard',0)
def _(s):p,f=s.N(2)[0];d=(CHIN-p[np.unique(f)][:,2].min())*1000;return max(d,0),f'hangs {d:.0f} mm below the chin'
@single(52,'Not too wide',1.04,unit='')
def _(s):
    w=lambda L:(lambda q:np.ptp(q[:,0])/np.ptp(q[:,1]))((lambda q:q[abs(q[:,2]-EYE-.06)<.01])(np.vstack([dense(p,f,10) for p,f in L])));r=w(s.N(0))/w(s.O(0));return r,f'{r:.2f} times as wide for its length'
@single(54,'Forehead covered',8,'least')
def _(s):o=np.array([[1e-4,.05,EYETOP+.035]]);u=np.array([[0,1.,0]]);d=np.nanmax([hit(p,f,o,u)[0] for p,f in s.N(0)])-hit(BP,HEAD_F,o,u)[0];return d*1000,f'metal {d*1000:.0f} mm before the forehead, at least 8'
@single(54,'Two crests higher, wider on the outside',1.4,'least','')
def _(s):
    h0,q0=above(s.O(4),s.O(0));h1,q1=above(s.N(4),s.N(0));w=np.percentile(abs(q1[:,0]),98)/np.percentile(abs(q0[:,0]),98);r=min(h1/max(h0,.004),w);return r,f'{h1/max(h0,.004):.1f} times as high, {w:.1f} times as wide'
def lip(L):
    q=np.vstack([dense(p,f,16) for p,f in L]);t=q[:,2].max();q=q[(abs(q[:,0])<.004)&(q[:,1]>.08)];a=np.array([(q[abs(q[:,2]-z)<.004][:,1].max(),z) for z in np.arange(EYE+.06,q[:,2].max()-.004,.006)]);b=a[[0,-1]];u=(b[1]-b[0])/np.linalg.norm(b[1]-b[0]);d=(a-b[0])@[u[1],-u[0]];return -d.min()
@single(56,'Small crest on the front stands out',1.4,'least','')
def _(s):a,b=lip(s.O(0)),lip(s.N(0));return b/max(a,.003),f'{b/max(a,.003):.1f} times the original'
@single(57,'Tail is part of the cap',0,unit='')
def _(s):k=len(s.N(4));return k,'part of it' if not k else 'a separate piece'
@single(63,'Antennas stand on the helmet',3)
def _(s):
    D_=np.vstack([dense(p,f,14) for p,f in s.N(0)]);t=cKDTree(D_);w=0
    for p,f in s.N(4):
        q=dense(p,f,8);foot=q[q[:,2]<q[:,2].min()+.02];w=max(w,t.query(foot)[0].max()*1000)
    return w,f'foot stands {w:.0f} mm off'
@single(63,'Neck guard is there',1.5,'least','')
def _(s):b=brims(s);p,q=b['p'][28:].max(),b['q'][28:].max();return q/max(p,.004),f'sticks out {q*1000:.0f} mm, the original {p*1000:.0f}'
@single(80,'Cloth behind has four curved tails',4,'least','')
def _(s):
    q=np.vstack([dense(p,f,20) for p,f in s.N(0)]);q=q[(q[:,1]<.09)&(q[:,2]<EYE)];a=np.arctan2(q[:,0],-(q[:,1]-CY));b=np.linspace(a.min(),a.max(),40);z=np.array([q[abs(a-t)<.06][:,2].min() for t in b]);k=z<z.min()+.03;n=int(k[0])+int((k[1:]&~k[:-1]).sum());return n,f'{n} of 4 tails'
def corner(L,back,x1=.05):
    """seen from the top: how much the middle of the edge stands before its sides, as an angle"""
    q=np.vstack([dense(p,f,14) for p,f in L]);y=lambda x:(lambda t:t.min() if back else t.max())(q[(abs(abs(q[:,0])-x)<.004)&((q[:,1]<CY)==back)][:,1]);return np.degrees(np.arctan2(abs(y(x1)-y(0)),x1))
@single(94,'Angle in front and behind seen from the top',5,unit='°')
def _(s):
    w=(0,'')
    for k,n in((False,'front'),(True,'back')):
        a,b=corner(s.O(0),k),corner(s.N(0),k)
        if abs(a-b)>=w[0]:w=(abs(a-b),f'{n}: {b:.0f}°, should be {a:.0f}°')
    return w
@single(96,'Triangular gap at the mouth',1,'least','')
def _(s):
    p,f=s.N(2)[0];q=dense(p,f,14);q=q[q[:,1]>.12];z=lambda x:q[abs(q[:,0]-x)<.005][:,2].min();d=(z(0)-z(.05))*1000;return d/15,f'gap {max(d,0):.0f} mm high, at least 15'
@single(98,'One smooth curve from the side, no teeth',1,unit='')
def _(s):
    m=picture(s.N(0,3,4),'side',False);x=np.where(m.any(0))[0];top=np.array([np.where(m[:,i])[0].max() for i in x]).astype(float);k=len(x)//8;d=np.diff(cv2.GaussianBlur(top[k:-k][None],(0,0),2)[0]);g=np.sign(d[abs(d)>.12]);n=int((g[1:]!=g[:-1]).sum());return n,f'{n} ups and downs'
for h_ in(101,102):
    @single(h_,'The original itself, only stretched',1)
    def _(s):
        P0,F0,_,_=original(s.n);S=np.vstack([dense(s.shape(p),f,4) for p,f,q in s.old]);w=max(np.percentile(cKDTree(S).query(p[np.unique(f)])[0],95) for p,f,q in s.new)*1000;return w,f'{w:.0f} mm off the original'
BY_EYE={36:'top',62:'top detail',64:'neck guard',65:'front view',71:'plume',72:'front view',74:'width and height',76:'cheek guards',81:'top detail',90:'top from the side',93:'top from the side',95:'top detail'}
def verdict(v,limit,kind):return bool(v>=limit-1e-9 if kind=='least' else v<=limit+1e-9)
def stamp(n):return __import__('hashlib').md5(open(f'c{n}.npz','rb').read()).hexdigest()[:12]                       # which built helmet a result belongs to
def run(h):
    s=Pair(h);s.outline=dict(side=[],front=[],top=[]);s.marks={};out=[]
    def add(key,name,limit,kind,f):
        lim=LIMIT[limit] if isinstance(limit,str) else limit
        if key=='neck guard':limit=f'one: neck guard {h}' if f'one: neck guard {h}' in LIMIT else limit;lim=LIMIT[limit]
        try:r=f(s)
        except Exception as e:out.append(dict(key=key,name=name,state='not run',text=repr(e)[:80]));return
        if r is None:out.append(dict(key=key,name=name,state='none',text='the original has none'));return
        v,t=r;out.append(dict(key=key,name=name,state='ok' if np.isfinite(v) and verdict(v,lim,kind) else 'fail',text=t,value=round(float(v),2),limit=lim,rule=limit if isinstance(limit,str) else '',kind=kind))
    for k,(name,limit,kind,f) in RESULT.items():add(k,name,limit,kind,f)
    for i,(name,limit,kind,unit,f) in enumerate(SINGLE.get(h,[])):add(f'only {h}.{i+1}',name,limit,kind,f)
    eye=json.load(open(HERE+'/data/seen.json')).get(str(h)) if os.path.exists(HERE+'/data/seen.json') else None
    out.append(dict(key='eye',name='Compared by eye'+(f' ({BY_EYE[h]})' if h in BY_EYE else ''),state=dict(ok='ok',bad='fail').get((eye or {}).get('is'),'not run'),text=(eye or {}).get('text','not compared yet')))
    cut=lambda v,L:[np.asarray(l)[::3].round(4).tolist() for l in L if len(l)>3]
    if 'back' in s.marks:s.outline['side'].append(np.array([(-.17,s.marks['back']),(-.12,s.marks['back']),(-.07,s.marks['back']),(-.02,s.marks['back'])]).repeat(3,0))
    for k,g in s.marks.get('ear',{}).items():s.outline['side'].append((EAR_AT+np.outer([0,.3,.7,1],np.array(RAYS[k])*g)).repeat(3,0))
    json.dump(dict(h=h,of=stamp(s.n),when=__import__('time').time(),size=round(float(s.size),3),tests=out,outline={v:cut(v,l) for v,l in s.outline.items()}),open(f't{s.n}.json','w'));return out
def prove():
    """every note of his must show up as a failed test on the helmets as they were when he wrote it"""
    J=json.load(open(HERE+'/data/noted.json'));miss=[]
    for h,keys in J.items():
        T={t['key']:t for t in json.load(open(f't{int(h)-1}.json'))['tests']}
        for k in keys:
            if T.get(k,{}).get('state')!='fail':miss.append((int(h),k,T.get(k,{}).get('state'),T.get(k,{}).get('text')))
    return miss
def ideal(h):
    """the tests themselves on trial: the original, laid on his head by the same two moves, must pass where today's helmet fails"""
    s=Pair(h);s.new=[((s.face if q==1 else s.shape)(p),f,q) for p,f,q in s.old];s.outline=dict(side=[],front=[],top=[]);s.marks={};out={}
    for k in('guard side','guard front','crest outline','shape'):
        r=RESULT[k][3](s)
        if r:out[k]=(round(float(r[0]),2),verdict(r[0],LIMIT[RESULT[k][1]],RESULT[k][2]))
    return out
if __name__=='__main__':
    if sys.argv[1:2]==['ideal']:
        n=0
        for h in map(int,sys.argv[2:]):
            for k,(v,ok) in ideal(h).items():
                n+=1
                if not ok:print('TEST IS WRONG',h,k,v)
        print('tried',n)
    elif sys.argv[1:]==['prove']:
        for m in prove():print('NOT CAUGHT',*m)
    else:
        for h in map(int,sys.argv[1:]):
            for t in run(h):
                if t['state']=='not run' and t['key']!='eye':print('NOT RUN',h,t['key'],t['text'])
