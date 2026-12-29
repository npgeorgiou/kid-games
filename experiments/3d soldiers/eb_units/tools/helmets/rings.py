"""A helmet the way one models it by hand (ring extrusion, "lofting"):
1. BOWL: one flat closed ring of 22 points round his head, extruded upwards; every next ring is the same ring moved, turned and shrunk, so that front, back and width follow the original's outline.
2. EDGE: the ring's own edges extruded once more, down (cap behind the ears) or outwards (peak, brim, neck guard), to an even lower line.
3. PARTS: cheek guards, masks, crests and knobs are simple shapes of their own (guards.py, crests.py).
The original is only measured, never copied: its size and place are taken relative to the head in it, by the landmarks both heads have (crown, eyes, nose, mouth, chin, ears, back of the head)."""
from slices import *
from crests import first_hit
from recognise import by_hand
# SECTION: LANDMARKS -- the mod's head onto his
NOSE_BASE,LIPS=spot(0,.213,1.558)[2],1.520                                       # his mouth: a third of the way from the nose down to the chin
MOD_NOSE,MOD_LIPS=1.595,1.545
WIDER=.134/.129                                                                  # half widths of the two heads at the brow
FRONT,BACK=BP[(abs(BP[:,2]-BROW)<.004)][:,1].max(),BP[(abs(BP[:,2]-BROW)<.004)][:,1].min()
MOD_FRONT,MOD_BACK=.207,-.118
CROWN=BP[:,2].max()
EAR=dict(y=(.018,.092),z=(EYE-.082,EYE+.014))                                    # human ears: from the brow to the foot of the nose, behind the middle of the head
K_LONG=(FRONT-BACK)/(MOD_FRONT-MOD_BACK)                                          # his head is that much shorter from front to back
BACK_LOW=1.530                                                                   # his head is longer behind: every helmet reaches down to the top of his neck
class Place:
    """where a point of the mod's head n belongs on his. The helmet sits in the middle of his head (shift), the face pieces on his face"""
    def __init__(s,n):
        e,c,m=landmarks(n);d=c-1.465;s.dy=float(np.clip(m-.2355,-.02,.025));s.z=np.array([c-.2,c,MOD_LIPS+d,MOD_NOSE+d,max(e,MOD_NOSE+d+.02),max(e,MOD_NOSE+d+.02)+1.]);s.to=np.array([CHIN-.2*WIDER,CHIN,LIPS,NOSE_BASE,EYE,EYE+WIDER]);s.shift=0.
    def __call__(s,P):
        P=np.asarray(P,float);return np.stack([P[...,0]*WIDER,FRONT+(P[...,1]-s.dy-MOD_FRONT)*K_LONG+s.shift,np.interp(P[...,2],s.z,s.to)],-1)
# SECTION: MEASURE -- the original's outline
COL=np.radians([0,14,28,44,60,75,90,106,122,140,160,180])                         # the ring's points on one side; the ear lies between 75 and 106
FRONT_,EAR_,BACK_=slice(0,6),slice(5,8),slice(7,12)
def pieces(n,k):
    R=recog_(n);return [(k(p),f,q) for p,f,q in R['out']]
def joined(L):
    P=[];F=[];o=0
    for p,f in L:P.append(p);F.append(np.asarray(f)+o);o+=len(p)
    return np.vstack(P),np.vstack(F)
def side_view(P,F,k=1000,splinters=False,neck=9.):
    """the outline seen from the side, as one line of (y, z)"""
    o=np.array([-.6,1.2]);m=np.zeros((1300,1300),np.uint8)
    for f in F:cv2.fillPoly(m,[((P[f][:,1:]-o)*k).round().astype(np.int32)],1)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    if neck<8:m[int((neck-1.2)*k):]=0
    if splinters:u=int((EYE+.06-1.2)*k);m[u:]=cv2.morphologyEx(np.vstack([np.repeat(m[u:u+1],40,0),m[u:]]),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))[40:]    # what is left of a comb that is a piece of its own
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0];return c/k+o
def side_view_of(m,k=1000,o=np.array([-.6,1.2])):
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0];return c/k+o
def walk(X,step=.004):return at(np.asarray(X),step)
def turn(X,i,w):
    a,b=X[i]-X[max(i-w,0)],X[min(i+w,len(X)-1)]-X[i];return np.degrees(np.arctan2(a[0]*b[1]-a[1]*b[0],a@b))
def on_top(n,place):
    """what stands in the middle of the top as one small thing (a point, a stem, a knob): its lower, wide part is still the bowl's roof. Its pieces, and the height where it is thinnest: from there up it is a knob"""
    L=[(p,f) for p,f,q in pieces(n,place) if q==4 and abs(p[np.unique(f)][:,0]).max()<.07 and np.ptp(p[np.unique(f)][:,1])<.13 and abs(p[np.unique(f)][:,0].mean())<.02]
    if not L or max(p[np.unique(f)][:,2].max() for p,f in L)<max(p[np.unique(f)][:,2].max() for p,f,q in pieces(n,place) if q==0)+.006:return [],9.
    S=np.vstack([dense(p,f,20).reshape(-1,3) for p,f in L]);z=np.arange(S[:,2].min()+.002,S[:,2].max()-.009,.003);w=np.array([max(np.ptp(S[abs(S[:,2]-h)<.004][:,:2],0)) if (abs(S[:,2]-h)<.004).any() else 9. for h in z]);wide=int(w.argmax()) if len(w) and np.ptp(S[:,2])>.03 else 0
    if len(w) and w[wide]>=.05 and wide*.003>.024:return [],9.                       # rods and brackets
    if w[wide]<.05:wide=0                                                          # no roof: only a knob, a ball or a spike
    k=wide+int(np.argmax(w[wide:]<=1.1*w[wide:].min()));return L,float(z[k])
def outline_of(n,place):
    """front and back curve of the bowl in the middle, from the edge up to the top, and where a peak or guard begins on each"""
    L,neck=on_top(n,place);P,F=joined([(p,f) for p,f,q in pieces(n,place) if q==0]);ends=[]
    for th in(0,np.pi):
        X=slice_(P,F,th,CY);ends.append([CY+X[-1,0]*(1 if th==0 else -1),X[-1,1]])
    for p,f,q in pieces(n,place):                                                 # a peak that is a sheet of its own: the outline starts at its lip
        c=p[np.unique(f)]
        if q==0 and c[:,1].min()>CY and np.ptp(c[:,2])<.1 and c[:,1].max()>ends[0][0]+.010:ends[0]=c[c[:,1].argmax()][1:]
    if neck<8:P,F=joined([(P,F)]+L)
    C=side_view(P,F,neck=neck,splinters=bool(by_hand('tail',n)) or any(q==4 and np.ptp(p[:,1])>.15 and abs(p[:,0]).max()<.05 for p,f,q in pieces(n,place)));
    lowest=C[:,1]<EYE+.05
    if by_hand('pushed up',n):ends[0]=C[np.where(lowest|True,C[:,0]-.8*C[:,1],-9).argmax()]                               # worn pushed up: its own eye holes are above the forehead
    ends[1]=C[np.where(lowest,-C[:,0]-.8*C[:,1],-9).argmax()]                                      # behind: the corner that reaches furthest back and down
    i,j=[int(np.linalg.norm(C-e,axis=1).argmin()) for e in ends];A=C[i:j+1] if i<=j else np.vstack([C[i:],C[:j+1]]);B=np.vstack([C[j:],C[:i+1]])[::-1] if i<=j else C[j:i+1][::-1]
    A=max((A,B),key=lambda c:c[:,1].mean());A=walk(cv2.GaussianBlur(A.astype(np.float32),(1,1),0),.004);L=len(A);d=ends[1][0]-ends[0][0],ends[1][1]-ends[0][1]
    T=np.array([turn(A,k,5) for k in range(L)]);sg=np.sign(np.median(T[np.abs(T)>4])) if (np.abs(T)>4).any() else 1;mid=A[:,0]>(A[0,0]+A[-1,0])/2-.10;T=T*sg*mid*(A[:,1]>A[:,1].max()-.035);hi=mid&(A[:,1]>EYE+.6*(A[:,1].max()-EYE));k=int(np.where(hi,T,-99).argmax())
    if T[k]<75:e=np.array([A[-1,0],max(A[-1,1],BACK_LOW)]);k=int((abs((A[:,0]-A[0,0])*(e[1]-A[0,1])-(A[:,1]-A[0,1])*(e[0]-A[0,0]))*hi).argmax())
    if A[:,1].max()<CROWN+.022:k=int(np.where(A[:,1]>A[:,1].max()-.03,abs(A[:,0]-CY+.02),9).argmin())           # a low round cap: its top is over the middle of the head
    f,b=A[:k+1],A[k:][::-1];return P,F,f,b
def flare(X,front):
    """the point of a curve (edge to top) where the peak or guard meets the bowl: the deepest hollow in the outline, under which it sticks out; 0 = there is none"""
    n=len(X);best=0;hit_=0;o=X[:,0]*(1 if front else -1)
    for w in(3,6):
        for i in range(2,min(n-w,60)):
            if X[i,1]>min(X[0,1]+.13,BROW+.085):break
            a=(o[max(i-w,0)]-o[i],X[i,1]-X[max(i-w,0),1]);b=(o[i]-o[i+w],X[i+w,1]-X[i,1]);t=np.degrees(np.arctan2(b[1],b[0])-np.arctan2(a[1],a[0]))
            if t>max(best,12) and o[0]-o[i]-(X[i,1]-X[0,1])*b[0]/max(b[1],1e-3)>.010:best=t;hit_=i
    return hit_
# SECTION: BOWL -- the ring, extruded, turned and shrunk
GAP=.006                                                                         # between his head and the helmet
SKULL=None
def skull():
    """points all over his head, his nose left out"""
    global SKULL
    if SKULL is None:S=dense(BP,SK,8);SKULL=S[(S[:,2]>1.47)]
    return SKULL
def oval(front,back,half,wide,nf,nb,th):
    """a simple closed curve (superellipse), its ends at front and back, widest at wide; the points in the directions th"""
    out=[]
    for t in th:
        s,c=np.sin(t),np.cos(t);l,n=(front,nf) if c>=0 else (back,nb);out.append(1/((s/half)**n+(abs(c)/l)**n)**(1/n) if l>1e-6 and half>1e-6 else 0)
    return np.array(out)
class Ring:
    """a flat ring through a front point and a back point of the outline: a = half width, nf/nb = how square it is in front and behind"""
    def __init__(s,f,b,half,nf=2.3,nb=2.3):s.f,s.b,s.half,s.nf,s.nb=np.array(f,float),np.array(b,float),float(half),nf,nb;s.d=s.f-s.b;s.len=np.linalg.norm(s.d);s.d=s.d/max(s.len,1e-9);s.at=.5
    def xy(s,P):
        """across, along and above the ring's plane"""
        q=P[:,1:]-s.b;return P[:,0],q@s.d,q@np.array([-s.d[1],s.d[0]])
    def points(s,th=COL):
        c=s.len*s.at;r=oval(s.len-c,c,s.half,c,s.nf,s.nb,th);y=c+r*np.cos(th);return np.c_[r*np.sin(th),s.b[0]+y*s.d[0],s.b[1]+y*s.d[1]]
    def grow(s,p,by):
        """make room for a spot of his head: rounder corners first get squarer, a side wider, front and back longer, the top higher"""
        x,y,h=[float(v[0]) for v in s.xy(p[None])];c=s.len*s.at;t=abs(np.arctan2(x,y-c));t=min(t,np.pi-t);front=y>c
        if h>.6*np.hypot(x,y-c):s.f[1]+=by;s.b[1]+=by
        elif .3<t<1.25 and (s.nf if front else s.nb)<5.5:
            if front:s.nf+=.1
            else:s.nb+=.1
        elif t>.7:s.half+=by
        elif front:s.f=s.f+s.d*by
        else:s.b=s.b-s.d*by
        s.len=np.linalg.norm(s.f-s.b);s.d=(s.f-s.b)/s.len
def head_sides():
    """his head seen from the side (no nose), with room around it"""
    if head_sides.g is None:
        S=skull();S=S[S[:,2]>1.49];head_sides.g=unary_union([Polygon(BP[t][:,1:]) for t in SK if abs(np.linalg.det(np.c_[BP[t][:,1:],[1,1,1]]))>1e-7]).buffer(GAP+.003)
    return head_sides.g
head_sides.g=None
def beside(X,front):
    """an outline that keeps clear of his head: what would be inside goes straight out"""
    g=head_sides().exterior;X=X.copy();C=np.array([g.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,1500)])
    from shapely.geometry import Point
    for q in X:
        if q[1]>1.47 and head_sides().contains(Point(q)):
            D=C[(C[:,0]>CY) if front else (C[:,0]<CY)];out=D[np.linalg.norm(D-q,axis=1).argmin()];q[:]=out
    return X
def head_width(f,b):
    r=Ring(f,b,1);x,y,h=r.xy(skull());m=abs(h)<.007;return abs(x[m]).max()+GAP+.002 if m.any() else 0
def width(P,S,f,b,up):
    """half the bowl's width in the plane through f and b, raised by up"""
    r=Ring(f,b,1);x,y,h=r.xy(S);m=(abs(h-up)<.006)&(y>0)&(y<r.len);return float(np.percentile(abs(x[m]),99.5)) if m.sum()>8 else 0.
OPEN=.075                                                                        # the edge drops so much more steeply behind the ear than from front to back: the helmet leaves the ear free
GUARD_LOW=1.512                                                   # a neck guard's lip hangs a little lower still
EYES_FREE=EYETOP+.006
def levels(X,k):
    """the k heights that keep the outline best (least squares, all others on straight lines between)"""
    n=len(X);E=np.full((n,n),1e9)
    for i in range(n):
        for j in range(i+1,n):E[i,j]=((X[i:j+1]-np.linspace(X[i],X[j],j-i+1))**2).sum()+2e-6
    V=np.full(n,1e9);V[0]=0;bk=[]
    for _ in range(k+1):T=V[:,None]+E;bk.append(T.argmin(0));V=T.min(0)
    s=[n-1]
    for q in bk[::-1]:s.append(int(q[s[-1]]))
    return sorted(set(s))
def hull(x,y):
    """the lowest curve above y without a hollow"""
    k=[0]
    for i in range(1,len(x)):
        while len(k)>1 and (y[k[-1]]-y[k[-2]])*(x[i]-x[k[-1]])<=(y[i]-y[k[-1]])*(x[k[-1]]-x[k[-2]]):k.pop()
        k.append(i)
    return np.interp(x,x[k],y[k])
def pour(X,to,part):
    """a curve whose foot is moved to another place: what is above goes with it less and less, the upper part not at all"""
    if to[1]>X[0,1]+.004 and X[-1,1]>to[1]:X=X[int(np.argmax(X[:,1]>=to[1])):]                 # it ends higher: cut off, not pushed up
    X=X.copy();l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];w=np.clip(1-l/(part*l[-1]),0,1);return X+np.outer(w,np.asarray(to)-X[0])
class Helmet:
    def __init__(s,n):
        s.n=n;s.place=Place(n);_,_,f,b=outline_of(n,s.place);i,j=s.joint(f,1),s.joint(b,0);at_=lambda X:np.interp(BROW+.01,X[:,1],X[:,0]) if X[0,1]<BROW else X[0,0]
        i_=max(i,int(np.argmax(f[:,1]>BROW)) if i==0 else i);s.place.shift=(FRONT+BACK)/2-(f[i_,0]+at_(b[j:]))/2;_,_,f,b=outline_of(n,s.place);top=max(f[:,1].max(),b[:,1].max())
        if top<CROWN+.014:s.place.to[-1]=EYE+(s.place.to[-1]-EYE)*(CROWN+.014-EYE)/(top-EYE)      # his crown is higher than this helmet: all of it is drawn up evenly
        s.P,s.F,f,b=outline_of(n,s.place);s.S=dense(s.P,s.F,14).reshape(-1,3);s.neck=on_top(n,s.place)[1];s.S=s.S[s.S[:,2]<=s.neck];s.f,s.b,s.i,s.j=f,b,s.joint(f,1),s.joint(b,0)
        E=[]
        for th in COL:X=slice_(s.P,s.F,th,CY);E.append(X[-1])
        s.E=np.array(E);painted=float(s.place(np.array([0,0,recog.Z(recog_(n)['line'][0])]))[2])+.012;s.E[:3,1]=np.minimum(s.E[:3,1],painted);s.painted=painted;L=pieces(s.n,s.place);O=np.array([slice_(*L[0][:2],th,CY)[-1] for th in COL]) if len([1 for l in L if l[2]==0])>1 else s.E;y=CY+O[:,0]*np.cos(COL);m=(O[0,1]-O[11,1])/(y[0]-y[11]);under=O[0,1]+m*(y-y[0])-O[:,1];s.drop=O[5,1]-O[8,1]-(y[5]-y[8])*m;s.under=under;s.open=bool(s.drop>OPEN);flat=s.j and abs(O[5,1]-np.interp(y[5],[s.b[s.j][0],s.f[s.i][0]],[s.b[s.j][1],s.f[s.i][1]]))<.018;s.open=under[5]<-.048 or s.open and not flat or s.E[5:7,1].min()-s.E[8:10,1].mean()>.115 and not by_hand('mask',s.n)
        s.around=np.median(s.E[5:8,0])>.22;s.open=s.open and not s.around
        s.deep=0 if s.open or flat or s.around or (under[5:7].min()<.035 or s.E[6,1]>EYE-.035) and by_hand('mask',s.n)!='mail' or by_hand('pushed up',s.n) else next(k for k in range(3,7) if under[k]>.02);s.build()
    def joint(s,X,front):
        """where the peak or guard begins: at the hollow in the outline, or where the bowl ends when it is a piece of its own"""
        if front and (by_hand('mask',s.n) or by_hand('pushed up',s.n)):return 0
        i=flare(X,front);L=[p for p in pieces(s.n,s.place) if p[2]==0]
        if i or len(L)<2:return i
        e=slice_(*L[0][:2],0 if front else np.pi,CY)[-1];e=np.array([CY+e[0]*(1 if front else -1),e[1]]);d=np.linalg.norm(X-e,axis=1);k=int(d.argmin());return k if d[k]<.02 and abs(X[0,0]-X[k,0])>.010 and k<60 else 0
    def build(s):
        f,b,i,j,E=s.f,s.b,s.i,s.j,s.E;F0,B0=f[i].copy(),b[j].copy();F0[1]=F0[1] if i else min(F0[1],s.painted);lip_f,lip_b=f[0].copy(),b[0].copy()
        low=np.clip(lip_b[1],1.475,GUARD_LOW if j else BACK_LOW);drop=low-lip_b[1];lip_b[1]+=drop;B0[1]+=drop if j else 0
        if not j:B0=lip_b.copy()
        if by_hand('mask',s.n):F0[0]=max(F0[0],NOSETIP[1]-.014)                    # the mask hangs from the front edge, before his nose
        steep=lambda p:0. if s.open or s.deep else max(0,(p[1]-lip_b[1])/(p[0]-lip_b[0]))
        for p in (F0,lip_f):p[1]=max(p[1],EYES_FREE+steep(p)*(p[0]-EYES[0][0,1]+.01))          # his eyes stay free
        fc,bc=beside(pour(f[i:],F0,.4),True),beside(pour(b[j:],B0,.5),False)
        if s.open or s.deep:                                                      # the ring runs above the ear; the back (and the sides, when it is deep) is extruded down from it
            ear=max(E[5:7,1].mean(),EAR['z'][1]+.004) if s.open else F0[1]-.02;t=np.clip((F0[1]-ear)/(F0[0]-CY),-.1,.45);k=int(np.argmin(abs(bc[:,1]-(F0[1]-t*(F0[0]-bc[:,0])))));foot=bc[0].copy();bc=bc[k:]
        # the outline as pairs of points, front and back, and the width between them
        g=np.linspace(0,1,41);on_=lambda X:(lambda l:np.c_[np.interp(g*l[-1],l,X[:,0]),np.interp(g*l[-1],l,X[:,1])])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]);A,B=on_(fc),on_(bc);A0,B0_=on_(f[i:]),on_(b[j:]);h_=int(A[:,0].argmin());curl=A[h_:,0].max()>A[h_,0]+.012 and g[h_]<.95 or A[-1,1]<A[:,1].max()-.015
        for X,d in((A,1),(B,-1)):                                                 # no step in the lower wall
            X[:,1]=np.maximum.accumulate(X[:,1]) if not curl else X[:,1];X[:12,0]=d*hull(X[:12,1]+np.arange(12)*1e-6,d*X[:12,0])
        if s.open or s.deep:B0_=on_(b[max(j,0):][int(np.argmin(abs(b[j:][:,1]-bc[0,1]))):])
        if not curl:                                                              # every ring lies a little flatter than the one below, in even steps
            tilt=lambda p,q:np.arctan2(p[1]-q[1],p[0]-q[0]);t0=tilt(A[0],B[0]);k=0;J=[]
            for a_,p in enumerate(A):
                if a_:c=np.arange(k,41);k=int(c[np.argmin([abs(tilt(p,B[m])-t0*(1-g[a_])) if p[0]-B[m][0]>.01 else 1+m*0 for m in c])]) if a_<40 else 40
                J.append(k)
            J=np.array(J);l=max(1,int(np.argmax(A[:,0]-B[J][:,0]<.03)) if (A[:,0]-B[J][:,0]<.03).any() else 40);J[l:]=np.maximum.accumulate(np.round(np.linspace(J[l-1],40,41-l+1)[1:]).astype(int)) if l<=40 else 40;J[-1]=40;B,B0_=B[J],B0_[J]
        else:                                                                     # a tip that curls forward: the rings turn with it, level at the hollow in front
            h=int(A[:,0].argmin()) or 20;tilt=lambda p,q:np.arctan2(p[1]-q[1],p[0]-q[0]);t0=tilt(A[0],B[0]);k=0;J=[0]
            for a_ in range(1,40):
                want=t0*(1-a_/h) if a_<h else -.6*(a_-h)/(40-h);c=np.arange(k,41);k=int(c[np.argmin([abs(tilt(A[a_],B[m])-want) for m in c])]);J.append(k)
            J=np.r_[J,40];J[h:]=np.maximum.accumulate(np.round(np.linspace(J[h],40,41-h)).astype(int));B,B0_=B[J],B0_[J]
        W=np.array([width(s.P,s.S,p,q,.012 if v<.03 else 0) for v,p,q in zip(g,A0,B0_)]);bad=W<=0;bad[-1]=False;W[-1]=0;W=np.interp(g,g[~bad],W[~bad]);W[0]=max(W[0],W[1],W[2],BP[:,0][abs(BP[:,2]-BROW)<.004].max()+GAP+.002 if s.open or s.deep else 0);W=np.array([max(w,head_width(p,q)) if v<.97 else w for v,w,p,q in zip(g,W,A,B)]);W=np.minimum(W,1.04*np.minimum.accumulate(W));W[:21]=hull(g[:21],W[:21]);L=levels(np.c_[A,B,W*1.5],8 if curl or 8>s.neck>f[:,1].max()-.03 else 6)
        s.rings=[Ring(A[q],B[q],W[q]) for q in L[:-1]];s.top=np.array([0,*((A[-1]+B[-1])/2)]);base=s.rings[0]
        s.clear()
        while not curl and len(s.rings)>3 and s.rings[-1].half<.035 and s.top[2]-(s.rings[-2].f[1]+s.rings[-2].b[1])/2<.022:s.rings.pop()      # a flat top closes with one point, no nib
        l=s.rings[-1];mid=(l.f+l.b)/2;h=float(l.xy(s.top[None])[2][0])
        if h<.022 and not curl:s.top[1:]=mid+np.array([-l.d[1],l.d[0]])*np.clip(h,.12*l.half,.022)
        R=[r.points() for r in s.rings];s.R=R
        s.edge=[]                                                                 # strips below the ring: (columns, upper row, lower row)
        up_=R[0];c0=7 if s.open else s.deep or 6;c=slice(c0,12);th=COL[c]
        if s.open or s.deep:
            y,z=CY+E[c,0]*np.cos(th),E[c,1];slope=np.clip(np.polyfit(y,z,1)[0],0,.5);end=foot if j else lip_b;q=up_[c].copy();base_y=q[:,1]
            k=(q[:,1]-q[-1,1])/(q[0,1]-q[-1,1]);dn=q.copy();dn[:,1]=q[:,1]+(end[0]-q[-1,1])*(1-k);dn[:,2]=end[1]+slope*(dn[:,1]-dn[-1,1]);r_=(E[c,0]*np.sin(th))[:4].max();now=abs(q[:,0]).max();dn[:,0]*=np.clip(r_/now,.86,1.1) if not j else np.clip(width(s.P,s.S,[.2,end[1]],[-.2,end[1]],0.)/now,.86,1.05)
            dn=s.outside(dn);dn[:,2]=end[1]+slope*(dn[:,1]-dn[-1,1]);s.edge+=s.wall(c,up_[c],dn);up_=np.vstack([up_[:c0],dn])
        if j:
            c=slice(c0,12);q=up_[c];full=q[-1,2]-lip_b[1];w0=1. if s.open or s.deep else float(np.clip((R[0][7,2]-(E[7,1]+drop))/max(full,.01),0,1));w0=0 if w0<.25 else w0;w=np.clip(w0+(1-w0)*(np.arange(c0,12)-c0)/2.,0,1);w=w if w0 else np.clip((np.degrees(COL[c])-90)/45,0,1);out=lip_b-np.array([q[-1,1],q[-1,2]]);rad=np.hypot(q[:,0],q[:,1]-CY);v=(q[:,:2]-[0,CY])/rad[:,None];dr=E[c,0]-np.hypot(q[:,0],q[:,1]-CY);u=(np.degrees(COL[c])-90)/90;u=np.clip(u if w0<1 else .35+.65*u,0,1);p=min((.5,.75,1,1.5,2,3),key=lambda p:((np.clip(dr,0,None)-abs(out[0])*u**p)[2:-1]**2).sum());dn=q+np.c_[v*(abs(out[0])*u**p)[:,None],out[1]*w];s.edge.append((c,q,dn))
        if s.open and not i and not by_hand('mask',s.n) and not any(x[2]==1 for x in recog_(s.n)['out']):s.sideburns(R,E)
        s.around=s.around or bool(i and j and not s.open and not s.deep)            # peak and guard in one lip
        if s.around:                                                                # a brim all round: the whole ring extruded outwards, its lip one even curve
            q=R[0];rad=np.hypot(q[:,0],q[:,1]-CY);M=np.cos(np.outer(COL,[0,1,2]));dr=np.maximum(M@np.linalg.lstsq(M,np.r_[lip_f[0]-CY,E[1:-1,0],CY-lip_b[0]]-rad,rcond=None)[0],.003);v=(q[:,:2]-[0,CY])/rad[:,None];X=np.c_[q[:,:2]+v*dr[:,None],0*rad];X[:,2]=np.interp(X[:,1],[lip_b[0],lip_f[0]],[lip_b[1],lip_f[1]]);X[:,2]=np.minimum(X[:,2],q[:,2]+.0);X[:,2]-=min(.02,.12*dr.min())*np.sin(COL)**2;z=X[:,2].copy();X=s.outside(X);X[:,2]=z;s.edge=[(slice(0,12),q,X)]
        elif i:
            th0=np.radians(75 if E[5,0]-np.hypot(*(R[0][5,:2]-[0,CY]))<.02 else 90);c=slice(0,6 if th0<1.4 else 7);u=COL[c]/th0;q=R[0][c];rad=np.hypot(q[:,0],q[:,1]-CY);d0=lip_f-q[0,1:];k=np.maximum(E[c,0]-rad,0);m=u*(1-u);cf=float(np.clip((m@(k-d0[0]*(1-u)))/(m@m),-d0[0],1.2*d0[0]));dr=np.maximum(d0[0]*(1-u)+cf*m,0);v=(q[:,:2]-[0,CY])/rad[:,None];X=q+np.c_[v*dr[:,None],0*dr];X[:,2]=np.minimum(lip_f[1]+(q[-1,2]-lip_f[1])*u,q[:,2]);s.edge.append((c,q,X))
    def sideburns(s,R,E):
        """a cap runs down before the ear: the ring's edges beside the face, drawn down in one curve"""
        c=slice(2,6);q=R[0][c];dip=float(np.clip(q[-1,2]-E[5,1],0,.03))
        if dip>.020:dn=q-np.c_[0*q[:,0],0*q[:,0],dip*np.linspace(0,1,4)];s.edge.append((c,q,s.outside(dn)))
    def clear(s):
        """no spot of his head may come nearer than GAP to the bowl: the ring next to it makes room"""
        o=np.array([0,CY,1.68]);S=skull();S=S[S[:,0]>=-1e-6];v=S-o;r=np.linalg.norm(v,axis=1);u=v/r[:,None];u=u+[1e-5,0,0]
        for _ in range(70):
            R=[q.points() for q in s.rings];s.top[2]=max(s.top[2],R[-1][:,2].mean()+.001);P=np.vstack(R+[s.top[None]]);k=len(R);T=np.array([t for a in range(k-1) for c in range(11) for t in((12*a+c,12*a+c+1,12*a+c+13),(12*a+c,12*a+c+13,12*a+c+12))]+[(12*k-12+c,12*k-11+c,12*k) for c in range(11)])
            d=first_hit(P,T,np.broadcast_to(o,u.shape),u);need=r+GAP-d;need[~np.isfinite(d)]=-1
            if need.max()<=.0005:break
            H=np.array([q.xy(S)[2] for q in s.rings]);band=np.clip((H>=0).sum(0)-1,0,k-1)
            for i in range(k):
                for up_ in(0,1):                                                  # the rings below and above the spot share the room it needs
                    m=(band==i-up_)&(need>.0005)
                    if m.any():w=int(np.where(m,need,-1).argmax());s.rings[i].grow(S[w],max(float(need[w])*.5,.0007))
            hi=(need>.0005)&(band==k-1)
            if hi.any():s.top[2]+=float(need[hi].max())*.7
    def wall(s,c,A,B):
        """a strip from row A down to row B; one more row where his head is widest, when it would come through"""
        t=np.clip((A[:,2]-BROW)/(A[:,2]-B[:,2]),.05,.95);M=A+(B-A)*t[:,None];O=s.outside(M);return [(c,A,O),(c,O,B)] if np.linalg.norm(O-M,axis=1).max()>.001 else [(c,A,B)]
    def outside(s,X):
        """a lower row stays outside his head"""
        S=skull();X=X.copy()
        for p in X:
            v=np.array([p[0],p[1]-CY]);r=np.linalg.norm(v);v/=r;h=S[abs(S[:,2]-p[2])<.012];a=h[:,:2]-[0,CY];l=a@v;o=abs(a@np.array([-v[1],v[0]]));m=(o<.015)&(l>0)
            if m.any():p[:2]=[0,CY]+v*max(r,l[m].max()+GAP+.002)
        return X
    def mesh(s):
        """points, squares (a triangle repeats its last point)"""
        P=[];Q=[]
        def strip(A,B):
            o=len(P);k=len(A);P.extend(A);P.extend(B);Q.extend((o+k+t,o+k+t+1,o+t+1,o+t) for t in range(k-1) if np.linalg.norm(A[t]-B[t])+np.linalg.norm(A[t+1]-B[t+1])>.002)
        for a,b in zip(s.R[:-1],s.R[1:]):strip(b,a)
        o=len(P);P.extend(s.R[-1]);P.append(s.top);Q.extend((o+t,o+t+1,o+12,o+12) for t in range(11))
        for c,a,b in s.edge:strip(a,b)
        P=np.array(P);n=len(P);Q=np.array(Q);P=np.vstack([P,P*[-1,1,1]]);return P,np.vstack([Q,Q[:,[1,0,3,2]]+n])
def tri(Q):
    Q=np.asarray(Q);T=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);return T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
