"""A helmet the way one models it by hand (ring extrusion, "lofting"), measured off the original:
1. EDGE: the original's lower edge is marked all round (Helmet.measure) and set on his head by the marks both heads have (marks.json).
2. RINGS: from the edge up to the top, each ring the original's own cross-section there, made just big enough for his head (section, swell).
3. EDGE STRIPS: what hangs lower, and peak, brim and neck guard, are the lowest ring extruded once more; curled tips are bent last (curl).
Cheek guards, masks, crests and knobs are parts of their own (guards.py, standing.py)."""
from slices import *
from crests import first_hit
from recognise import by_hand
# SECTION: LANDMARKS -- the mod's head onto his
NOSE_BASE,LIPS=spot(0,.213,1.558)[2],1.520                                       # his mouth: a third of the way from the nose down to the chin
WIDER=.134/.129                                                                  # half widths of the two heads at the brow
FRONT,BACK=BP[(abs(BP[:,2]-BROW)<.004)][:,1].max(),BP[(abs(BP[:,2]-BROW)<.004)][:,1].min()
MOD_FRONT,MOD_BACK=.207,-.118
CROWN=BP[:,2].max()
EAR=dict(y=(.034,.092),z=(EYE-.088,EYE-.004))                                    # where his ears belong: from under the eyes' height to the foot of the nose, behind the middle of the cheek
K_LONG=(FRONT-BACK)/(MOD_FRONT-MOD_BACK)                                          # his head is that much shorter from front to back
BACK_LOW=1.530                                                                   # his head is longer behind: every helmet reaches down to the top of his neck
MARKS={int(k):v for k,v in json.load(open('marks.json')).items()}                # eyes, nose, mouth, chin and ears of every original, read off its paint
class Place:
    """where a point of the mod's head n belongs on his, by the marks both heads have. The helmet: eyes on eyes, chin on chin, evenly between, in the middle of his head (shift). What hangs before the face (face=True): nose and mouth on nose and mouth too"""
    def __init__(s,n,face=False):
        m=MARKS[n];s.dy=float(np.clip(landmarks(n)[2]-.2355,-.02,.025));e,c=m['eyes'],m['chin'];k=(c,m['mouth'],m['nose'],e) if face else (c,e);t=(CHIN,LIPS,NOSE_BASE,EYE) if face else (CHIN,EYE)
        s.z=np.array([c-.2,*k,e+1.]);s.to=np.array([CHIN-.2*WIDER,*t,EYE+WIDER]);s.shift=0.
    def __call__(s,P):
        P=np.asarray(P,float);return np.stack([P[...,0]*WIDER,FRONT+(P[...,1]-s.dy-MOD_FRONT)*K_LONG+s.shift,np.interp(P[...,2],s.z,s.to)],-1)
# SECTION: MEASURE -- the original's outline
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
    A=max((A,B),key=lambda c:c[:,1].mean());A=walk(A,.004);k=int(np.where(A[:,1]>A[:,1].max()-.003)[0].mean().round())      # the top: the middle of what is highest
    f,b=A[:k+1],A[k:][::-1];return P,F,f,b
def hollow(X,o):
    """(how deep, where): the deepest hollow in the outline above its foot, o = how far out each point is. A bowl alone has none; under one a peak, brim or guard sticks out"""
    k=[i for i in range(min(len(X),60)) if X[i,1]<=min(X[0,1]+.15,BROW+.10)];k=np.array(k)
    if len(k)<4:return 0.,0
    d,at_=0.,0
    for j in k[3:]:                                                               # against every straight line from the lip to a spot above
        z=X[1:j,1];l=o[0]+(o[j]-o[0])*np.clip((z-X[0,1])/max(X[j,1]-X[0,1],1e-4),0,1)-o[1:j];i=int(l.argmax())
        if l[i]>d and o[0]-o[i+1]>.006:d,at_=float(l[i]),i+1
    return d,at_
def flare(X,front):
    """the point of a curve (edge to top) where the peak or guard meets the bowl; 0 = there is none"""
    d,i=hollow(X,X[:,0]*(1 if front else -1));return i if d>.0025 else 0
# SECTION: BOWL -- the ring, extruded, turned and shrunk
GAP=.006                                                                         # between his head and the helmet
GUARD_LOW=1.512                                                                  # a neck guard's lip hangs a little lower still
SKULL=None
def skull():
    """points all over his head, his nose left out"""
    global SKULL
    if SKULL is None:S=dense(BP,SK,8);SKULL=S[(S[:,2]>1.47)]
    return SKULL
# SECTION: EDGE -- the original's lower edge all round, as marked points
FINE=np.radians(np.arange(0,181,3))
BRIM=.5                                                                          # cartoon look: peak, brim and neck guard stick out half as far again (a hat's wide brim stays)
CURLY,LONGER=np.radians(48),1.2                                                    # cartoon look: a curled tip bends this much further and is this much longer
def corners_(X,tol,must=()):
    """the corners of a line in space: straight between them it is nowhere further off than tol"""
    keep={0,len(X)-1,*must}
    def cut(a,b):
        if b-a<2:return
        d=X[b]-X[a];t=np.clip(((X[a:b+1]-X[a])@d)/max(d@d,1e-12),0,1);e=np.linalg.norm(X[a:b+1]-X[a]-t[:,None]*d,axis=1);i=int(e.argmax())
        if e[i]>tol:keep.add(a+i);cut(a,a+i);cut(a+i,b)
    k=sorted(keep)
    for a,b in zip(k[:-1],k[1:]):cut(a,b)
    return sorted(keep)
def even(v,k):
    """the smooth closed line (k waves at most) most of the points agree on"""
    X=np.cos(np.outer(FINE,range(k+1)));w=np.isfinite(v)*1.;y=np.nan_to_num(v)
    for _ in range(12):
        c=np.linalg.lstsq(X*w[:,None],y*w,rcond=None)[0];e=abs(X@c-y);w=np.isfinite(v)/np.sqrt(1+(e/.006)**2)
    return X@c
def calm(v,k=5):
    """without blips narrower than k points; steps stay"""
    from scipy.ndimage import grey_opening,grey_closing,median_filter
    v=median_filter(v,3,mode='mirror');return (grey_opening(grey_closing(v,k,mode='mirror'),k,mode='mirror')+grey_closing(grey_opening(v,k,mode='mirror'),k,mode='mirror'))/2
def even_out(v,by=.012):
    """the stairs of the paint's pixels taken out; real steps stay"""
    w=np.pad(v,6,mode='reflect');k=np.arange(-6,7);out=[]
    for i in range(len(v)):q=w[i:i+13];g=np.exp(-k**2/(2*2.2**2)-(q-v[i])**2/(2*by**2));out.append((g*q).sum()/g.sum())
    return np.array(out)
def ring_point(th,r,z):return np.stack([r*np.sin(th),CY+r*np.cos(th),z],-1)
def cut_through(P,F,c,d):
    """where the plane through c along d (y, z) cuts the triangles: points (across, along)"""
    nrm=np.array([-d[1],d[0]]);h=(P[:,1:]-c)@nrm;u=np.c_[P[:,0],(P[:,1:]-c)@d];hf=h[F];S=[]
    for t in F[(hf.min(1)<0)&(hf.max(1)>=0)]:
        for a,e in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            if (h[a]<0)!=(h[e]<0):k=h[a]/(h[a]-h[e]);S.append(u[a]+(u[e]-u[a])*k)
    return np.array(S).reshape(-1,2)
def section(P,F,f,b,c,th):
    """a ring: the tightest line without hollows round the original's cross-section and his head's, in the plane through the front point f and the back point b (y, z). How far it is from c in the directions th"""
    from scipy.spatial import ConvexHull
    d=(f-b)/max(np.linalg.norm(f-b),1e-9);S=cut_through(P,F,c,d);S=S[(S[:,1]<(f-c)@d+.012)&(S[:,1]>(b-c)@d-.012)];H=cut_through(BP,SK,c,d);H=H[c[1]+H[:,1]*d[1]>1.49]
    if len(H):H=H*(1+(GAP+.001)/np.maximum(np.linalg.norm(H,axis=1),.03))[:,None]
    S=np.vstack([S,H,[[0,(f-c)@d],[0,(b-c)@d]]]);S=np.vstack([S,S*[-1,1]])
    if np.ptp(S,0).min()<1e-4:return np.full(len(th),np.nan)
    e=ConvexHull(S).equations;v=np.c_[np.sin(th),np.cos(th)];q=v@e[:,:2].T;return np.where(q>1e-9,-e[:,2]/np.where(q>1e-9,q,1),np.inf).min(1)
def head_out(th,z):
    """how far his skin is from the middle in the directions th at the heights z"""
    S=skull();a=np.arctan2(abs(S[:,0]),S[:,1]-CY);r=np.hypot(S[:,0],S[:,1]-CY);return np.array([r[m].max() if (m:=(abs(a-t)<.06)&(abs(S[:,2]-q)<.012)).any() else 0 for t,q in zip(th,z)])
def levels(G,k):
    """the k steps along a row of rings (or of widths) that keep the shape best (least squares, straight in between)"""
    n=len(G);G=np.asarray(G,float).reshape(n,-1);E=np.full((n,n),1e9)
    for i in range(n):
        for j in range(i+1,n):E[i,j]=((G[i:j+1]-np.linspace(G[i],G[j],j-i+1))**2).sum()*3/max(G.shape[1],3)+2e-6
    V=np.full(n,1e9);V[0]=0;bk=[]
    for _ in range(k):T=V[:,None]+E;bk.append(T.argmin(0));V=T.min(0)
    q=[n-1]
    for b in bk[::-1]:q.append(int(b[q[-1]]))
    return sorted(set(q))
# SECTION: HELMET -- rings of the original's own cross-sections, from the edge up to the top
class Helmet:
    """R: the rings, each a row of points in the directions th. edge: strips below the lowest ring (columns, upper row, lower row). low: the finished lower edge, a point per direction"""
    def __init__(s,n):
        s.n=n;s.place=Place(n);s.bent=None
        if by_hand('skin',n):return                                               # an animal's skin: hide() places it
        _,_,f,b=outline_of(n,s.place);i,j=s.joint(f,1),s.joint(b,0);at_=lambda X:np.interp(BROW+.01,X[:,1],X[:,0]) if X[0,1]<BROW else X[0,0]
        i_=max(i,int(np.argmax(f[:,1]>BROW)) if i==0 else i);s.place.shift=(FRONT+BACK)/2-(f[i_,0]+at_(b[j:]))/2;_,_,f,b=outline_of(n,s.place);top=max(f[:,1].max(),b[:,1].max())
        if top<CROWN+.014:s.place.to[-1]=EYE+(s.place.to[-1]-EYE)*(CROWN+.014-EYE)/(top-EYE)      # his crown is higher than this helmet: all of it is drawn up evenly
        s.P,s.F,f,b=outline_of(n,s.place);s.neck=on_top(n,s.place)[1]
        if by_hand('tail',n):s.wall=b[b[:,1]<BROW+.03][:,0].min();b[:,0]=np.maximum(b[:,0],s.wall);b[:,1]=np.maximum.accumulate(b[:,1])            # the tail that hangs behind is a piece of its own: under it the cap goes straight up
        s.f,s.b,s.i,s.j=f,b,s.joint(f,1),s.joint(b,0);s.measure();s.build()
    def joint(s,X,front):
        """where the peak or guard begins: at the hollow in the outline, or where the bowl ends when it is a piece of its own"""
        if front and (by_hand('mask',s.n) or by_hand('pushed up',s.n)):return 0
        i=flare(X,front);L=[p for p in pieces(s.n,s.place) if p[2]==0]
        if i or len(L)<2:return i
        e=slice_(*L[0][:2],0 if front else np.pi,CY)[-1];e=np.array([CY+e[0]*(1 if front else -1),e[1]]);d=np.linalg.norm(X-e,axis=1);k=int(d.argmin());return k if d[k]<.02 and abs(X[0,0]-X[k,0])>.010 and k<60 else 0
    def measure(s):
        """the original's edge in 61 directions: lip = its lowest line, foot = where a peak or guard leaves the bowl (the same as lip where nothing sticks out)"""
        L=pieces(s.n,s.place);own=len([1 for l in L if l[2]==0])>1;lip=[];foot=[];D=dense(s.P,s.F,22).reshape(-1,3);D=D[D[:,2]<BROW+.12];Da=np.arctan2(abs(D[:,0]),D[:,1]-CY);Dr=np.hypot(D[:,0],D[:,1]-CY)
        for th in FINE:
            X=at(slice_(s.P,s.F,th,CY)[::-1],.004);k=0;m=abs(Da-th)<.03;z0=D[m,2].min() if m.any() else 9.
            if X[0,1]>z0+.02 and X[0,0]<Dr[m][D[m,2]<z0+.006].max()+.02:           # the cut missed a sheet: the outside, height by height
                zz=np.arange(z0+.002,D[m,2].max(),.004);X=np.array([(Dr[m][q].max(),z) for z in zz if (q:=abs(D[m,2]-z)<.003).any()]);X[0,1]=z0
            if th>1.5 or not by_hand('mask',s.n) and not by_hand('pushed up',s.n):
                k=flare(np.c_[X[:,0],X[:,1]],True)
                if not k and own:
                    e=slice_(*L[0][:2],th,CY)[-1];d=np.linalg.norm(X-e,axis=1);q=int(d.argmin());k=q if d[q]<.02 and X[0,0]-X[q,0]>.010 and q<60 else 0
            tip=X[0]
            for p,f,q in L[1:]:                                                   # a peak that is a sheet of its own
                if q==0 and not k and not by_hand('mask',s.n) and not by_hand('pushed up',s.n):
                    for c in chains(p,f,th,CY):
                        z=c[c[:,0].argmax()]
                        if z[0]>tip[0]+.008 and abs(z[1]-X[0,1])<.045:tip=z
            lip.append(tip);foot.append(X[k])
        lip,foot=np.array(lip),np.array(foot);out=calm(lip[:,0]-foot[:,0]);up=calm(foot[:,1]-lip[:,1]);on=(out>.006)&((FINE<1.3)|(up>.008)|((out>.006).mean()>.9));keep=np.zeros(61,bool)
        for v in(range(61),range(60,-1,-1)):                                      # a peak goes on from the front, a guard from behind; nothing sticks out in between
            miss=0;met=False
            for q in v:
                miss=0 if on[q] else miss+1;met=met or on[q]
                if miss>(2 if met else 6) or v[0]==0 and 0<q<24 and abs(lip[q,1]-lip[q-1,1])>.02:break
                keep[q]=True
            if not met:keep[:31]=keep[:31]&(v[0]!=0);keep[31:]=keep[31:]&(v[0]==0)
        gap=np.where(~keep)[0]
        if len(gap) and len(gap)<16 and gap[0]>9 and gap[-1]<51 and out[:gap[0]].max()>.02:keep[:]=True          # peak and guard all but meet: one brim
        for g in (out,up):g[keep&~on]=np.interp(np.where(keep&~on)[0],np.where(on)[0],g[on]) if on.any() else 0
        
        for q0,q1 in((0,31),(30,61)):                                             # a peak or guard is wider and longer than a slip of the paint
            m=np.zeros(61,bool);m[q0:q1]=True;m&=keep
            if m.any() and not keep.all() and (m.sum()<(9 if q0==0 else 12) or out[m].max()<.014):keep[m]=False
        lz=even_out(calm(lip[:,1],4));lz[44:]=np.minimum(lz[44:],np.minimum.accumulate(lz[43:])[:-1]+.006);lr=even_out(calm(lip[:,0]));full=bool(keep.mean()>.9);s.around=full and np.percentile(abs(even(lz,4)-lz),90)<.02
        if s.around:                                                              # a brim all round: one even line
            lz,lr,out,up=[even(g,4) for g in(lz,lr,np.where(on,out,np.nan),np.where(on,up,np.nan))]
        elif full:                                                                # one brim that is higher and lower: only its width is even
            X=np.cos(np.outer(FINE,range(5)));z=X@np.linalg.lstsq(X[on],(lz+up)[on],rcond=None)[0];out=even(np.where(on,out,np.nan),4).clip(.006);up=np.clip(z-lz,.004,None)
        else:
            for m in(keep&(np.arange(61)<31),keep&(np.arange(61)>=31)):
                if m.any():
                    q=np.where(m)[0];t=(q-q[0])/(q[-1]-q[0]+1.);t=t if q[0]==0 else 1-(q-q[0]+1)/(q[-1]-q[0]+1.);X=(1-t)[:,None]*np.array([t**0,t,t**2,t**3]).T
                    out[q]=X@np.linalg.lstsq(X,out[q],rcond=None)[0];z,w=np.polyval(np.polyfit(t,lz[q]+up[q],3),t),np.polyval(np.polyfit(t,up[q],3),t);up[q]=np.clip(z-lz[q] if np.std(z-lz[q]-up[q])<np.std(w-up[q]) else w,0,None)      # its foot is an even line, or it is evenly wide
        s.lip=np.c_[lr,lz];s.out=np.where(keep,np.clip(out,0,None),0);s.up=np.where(keep,np.clip(up,0,None),0)
    def build(s):
        T=FINE;lip=s.lip.copy();free=s.lip[(T>1.3)&(T<1.75)][:,1].min()>EAR['z'][1]-.02
        W=max((lip[:,0]-s.out)*np.sin(T));x0=(lip[:,0]-s.out)*np.sin(T)/W;ho=np.maximum(head_out(T,lip[:,1]+s.up)+GAP,lip[:,0]-s.out);x1=ho*np.sin(T)/max(ho*np.sin(T));q=T<1.3;x0,x1=np.maximum.accumulate(x0[q]),np.maximum.accumulate(x1[q]);t1=T.copy();t1[q]=T[q]+(np.interp(x1,x0,T[q])-T[q])*np.clip((1.3-T[q])/.4,0,1)
        for g in(lip[:,1],s.up,s.out):g[:]=np.interp(t1,T,g)                     # seen from the front the edge drops towards the sides as the original's, though his forehead is broader
        back=float(np.median(lip[T>2.6][:,1]));low=np.clip(back,1.475,GUARD_LOW if s.out[-1]>0 else BACK_LOW);y=CY+lip[:,0]*np.cos(T);w=np.clip((T-1.7)/.75,0,1) if free else np.clip((y[0]-y)/(y[0]-y[-1]),0,1);lip[:,1]+=(low-back)*w      # his head is longer behind
        x=lip[:,0]*np.sin(T);see=(x>.036)&(x<.086)&(T<1.2)&((lip[:,1]>EYE-.03)|bool(by_hand('pushed up',s.n)));foot=np.c_[lip[:,0]-s.out,lip[:,1]+s.up]
        if see.any():                                 # his eyes stay free: the edge rises evenly over the face, no more than it must
            lift=max(0,(EYETOP+.004-lip[see][:,1]).max());lip[:,1]+=lift*np.clip(1.5-T/.9,0,1);foot[:,1]=lip[:,1]+s.up
        s.foot,s.lip_=foot,lip;E=ring_point(T,foot[:,0],foot[:,1]);M=ring_point(T,lip[:,0],lip[:,1])
        k=corners_(np.c_[E,M],.0045,[8,17,47]);H=np.array([np.interp(range(61),k,row) for row in np.eye(len(k))]).T;fit=lambda g:H@np.clip(np.linalg.lstsq(H,g,rcond=None)[0],g[k]-.004,g[k]+.004);foot=np.c_[fit(foot[:,0]),fit(foot[:,1])];lip=np.c_[lip[:,0],np.minimum(fit(lip[:,1]),foot[:,1])];E,M=ring_point(T,*foot.T),ring_point(T,*lip.T);full=[k[0]]                  # his forehead's corners get a column of their own
        for a in k[1:]:                                                           # no column wider than 21 degrees
            m=int(np.ceil((a-full[-1])/7.));o=full[-1];full+=[int(round(o+(a-o)*q/m)) for q in range(1,m+1)]
        thin=[0]                                                                  # no slivers: columns nearer than 6 degrees only where the edge steps
        for a in full[1:-1]:
            if a-thin[-1]>1 or max(abs(E[a,2]-E[thin[-1],2]),abs(M[a,2]-M[thin[-1],2]))>.010:thin.append(a)
        thin=thin if 60-thin[-1]>1 else thin[:-1];full=thin+[60]
        s.k=k=np.array(full);s.th=th=T[k];E,M=E[k],M[k];n=len(k)
        # the lowest whole ring: a plane that leans back as far as the edge lets it
        top_f=max(E[th<.9][:,2]);yy=E[:,1];m=min([(top_f-z+.010)/(E[0,1]-y_) for y_,z in E[:,1:] if y_<E[0,1]-.06]+[.6]);m=max(m,0.);F0=np.array([E[0,1],top_f]);plane=lambda y:top_f-m*(E[0,1]-y)
        f,b=s.f,s.b;cut=lambda X:X[int(np.argmax(X[:,1]>=plane(X[:,0]))) if (X[:,1]>=plane(X[:,0])).any() else 0:]
        A0,B0=cut(f[s.i:]),cut(b[s.j:]);on_=lambda X:(lambda l:np.c_[np.interp(g*l[-1],l,X[:,0]),np.interp(g*l[-1],l,X[:,1])])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]);g=np.linspace(0,1,41);A,B=on_(A0),on_(B0);tilt=lambda p,q:np.arctan2(p[1]-q[1],p[0]-q[0]);t0=tilt(A[0],B[0]);J=[0]
        for a_ in range(1,40):                                                    # which back point belongs to which front point: every ring lies a little flatter than the one below
            c=np.arange(J[-1],41);J.append(int(c[np.argmin([abs(tilt(A[a_],B[q])-t0*(1-g[a_])) if A[a_][0]-B[q][0]>.01 else 1 for q in c])]))
        J=np.array(J+[40]);thin=(A[:,0]-B[J][:,0]<.03);l=max(1,int(np.argmax(thin)) if thin.any() else 40);J=np.clip(J,np.floor(.75*np.arange(41)),np.ceil(1.3*np.arange(41)+1)).astype(int).clip(0,40);J=np.maximum.accumulate(J);J[l:]=np.round(np.linspace(J[l-1],40,41-l+1)[1:]).astype(int)
        B=B[J];K=s.F;ok=s.P[K][:,:,2].min(1)<=s.neck;K=K[ok];G=[];C=[]
        for v,p,q in [(g[i],A[i],B[i]) for i in(3,2,1,0,*range(4,40))]:
            mid=(p+q)/2;d=p-q;y0=CY+(mid[0]-CY)*min(v*2.5,1);c=q+d*np.clip((y0-q[0])/(d[0] if abs(d[0])>1e-4 else 1e-4),.25,.75);r=section(s.P,K,p,q,c,th);d=d/max(np.linalg.norm(d),1e-9)
            if not np.isfinite(r).all():r=np.full(n,np.linalg.norm(p-q)/2)
            if v<g[3]:r=np.maximum(r,wide)                                         # at the very edge the cut may miss the helmet: never narrower than just above
            if v==g[3]:wide=r
            G.append(np.c_[r*np.sin(th),c[0]+r*np.cos(th)*d[0],c[1]+r*np.cos(th)*d[1]]);C.append(c)
        s.top=np.array([0,*((A[-1]+B[-1])/2)]);G=np.array(G[3::-1]+G[4:]+[np.tile(s.top,(n,1))]);L=levels(G,9 if 8>s.neck>f[:,1].max()-.03 else 7);R=[G[q].copy() for q in L[:-1]]
        dip=R[0][:,2]-E[:,2];near=dip<.028;r0=np.hypot(R[0][:,0],R[0][:,1]-CY);re=np.hypot(E[:,0],E[:,1]-CY);
        from crests import hit
        u=np.c_[np.sin(th)+1e-5,np.cos(th),0*th];raw=np.nan_to_num(hit(s.P,s.F,np.c_[0*th,0*th+CY,R[0][:,2]],u),nan=0);grown=np.where(raw>0,np.clip(r0-raw,0,.03),0);re=np.where(near,r0,np.maximum(re+grown,head_out(th,E[:,2])+GAP+.002));E=ring_point(th,re,E[:,2]);R[0][near]=E[near];s.R=R;s.edge=[]
        if not near.all():                                                        # what hangs lower: the ring drawn straight down to the edge, with one more row where it is tall
            rows=[R[0],E]
            if dip.max()>.07:
                z=(R[0][:,2]+E[:,2])/2;r=np.maximum((r0+re)/2,head_out(th,z)+GAP+.002);rows.insert(1,np.where(near[:,None],E,ring_point(th,r,z)))
            for a,b_ in zip(rows[:-1],rows[1:]):s.edge.append((slice(0,n),a,b_))
        s.inner=E;s.swell();s.curl();E=s.inner
        # a peak keeps its point though his forehead is broad
        re=np.hypot(E[:,0],E[:,1]-CY);rl=s.lip[k,0]+max(re[0]-(s.lip[0,0]-s.out[0]),0);rl=np.where((th<1.3)&(s.out[k]>0)&(not s.around),np.maximum(np.minimum(rl,re+s.out[k]*1.6),re+.35*s.out[k]),re+s.out[k]);lipk=ring_point(th,rl,M[:,2]);o=s.out[k]>0
        if o.any():
            v=lipk-s.inner;lipk=s.inner+v*(1+(BRIM*np.clip((.10-s.out[k])/.06,0,1))[:,None]*np.array([1,1,.35]));lipk[~o]=s.inner[~o];x=lipk[:,0];q=(x>.036)&(x<.086)&(th<1.2)&(lipk[:,2]>EYE-.03);lipk[:,2]+=(max(0,(EYETOP+.004-lipk[q,2]).max()) if q.any() else 0)*np.clip(1.5-th/.9,0,1);s.edge.append((slice(0,n),s.inner,lipk));s.low=lipk
        else:s.low=s.inner
    def swell(s):
        """no spot of his head comes through: a whole ring gets wider, never one point alone, so its shape stays"""
        n=len(s.th);X=[s.top[None]]+s.R[::-1]+[b for _,_,b in s.edge];S=skull();S=S[S[:,0]>=-1e-6];o=np.array([0,CY,1.64]);v=S-o;r=np.linalg.norm(v,axis=1);u=v/r[:,None]+[1e-5,0,0];T=[(0,a+2,a+1) for a in range(n-1)];row=[0]+[q+1 for q in range(len(X)-1) for _ in range(n)];row=np.array(row)
        for q in range(len(X)-2):
            a=1+q*n;T+=[t for c in range(n-1) for t in((a+c,a+c+1,a+n+c+1),(a+c,a+n+c+1,a+n+c))]
        T=np.array(T)
        for _ in range(25):
            P=np.vstack(X);t=T[np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)>1e-9];a=P[t[:,0]];e1,e2=P[t[:,1]]-a,P[t[:,2]]-a;h=np.cross(u[:,None],e2[None]);det=(h*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);w=o-a;U=(h*w[None]).sum(2)/det;q=np.cross(w,e1);V=(u@q.T)/det;D=(e2*q).sum(1)[None]/det;D=np.where((U>=-1e-6)&(V>=-1e-6)&(U+V<=1+1e-6)&(D>.01),D,np.inf);who=D.argmin(1);d=D.min(1);need=np.where(np.isfinite(d),r+.004-d,-1)
            if need.max()<.0006:break
            mv=np.zeros(len(X));m=need>0
            for c in range(3):np.maximum.at(mv,row[t[who[m],c]],need[m])
            mv=np.maximum(mv,np.r_[mv[1:],0]*.6);mv=np.maximum(mv,np.r_[0,mv[:-1]]*.6)
            for q in range(1,len(X)):
                c=X[q].mean(0)*[0,1,0]+[0,0,0];c[1]=(X[q][0,1]+X[q][-1,1])/2;v_=X[q][:,:2]-c[:2];l=np.linalg.norm(v_,axis=1,keepdims=True)+1e-9;X[q]=X[q]+np.c_[v_/l*mv[q]*.7,np.full(n,mv[q]*.7*float(np.clip((X[q][:,2].mean()-1.72)/.08,0,1)))]
            X[0]=X[0]+[0,0,mv[0]*.8]
        k=len(s.R);s.top=X[0][0];s.R=X[1:k+1][::-1];up_=s.R[0];E=[]
        for x in X[k+1:]:E.append((slice(0,n),up_,x));up_=x
        s.edge=E;s.inner=up_
    def curl(s):
        """cartoon look for a tip that curls forward: from the hollow in front upwards its middle line bends further over, more and more towards the end, and gets longer; every ring turns along with it"""
        F=np.array([r[0,1:] for r in s.R]);h=int(F[1:-1,0].argmin())+1 if len(F)>3 else 0
        s.bent=None
        if not h or max(F[h:,0].max(),s.top[1])<F[h,0]+.008 or F[h,1]<BROW+.05:return
        mid=lambda r:np.array([0,(r[0,1]+r[-1,1])/2,(r[0,2]+r[-1,2])/2]);C=[mid(r) for r in s.R[h:]]+[s.top];old=np.array(C);new=[C[0]];d=np.diff(C,axis=0);l=np.linalg.norm(d,axis=1);u=(np.cumsum(l)-l/2)/l.sum();at_=C[0]
        rot=lambda a:np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])
        for k in range(len(d)):
            m=rot(CURLY*u[k]**1.2);at_=at_+m@d[k]*LONGER;turn_=rot(CURLY*(np.cumsum(l)[k]/l.sum())**1.2)
            new.append(at_)
            if k<len(d)-1:s.R[h+1+k]=at_+(s.R[h+1+k]-C[k+1])@turn_.T
            else:s.top=at_
        s.bent=(old,np.array(new),u,l)
    def put(s,P,rigid=False):
        """a point of the original on his head; what stands on a curled tip bends with it"""
        P=s.place(P);B,Q=s.mesh();o=np.array([1e-4,CY,1.66]);u=P-o;r=np.linalg.norm(u,axis=1);u=u/r[:,None];from crests import hit
        g=np.nan_to_num(hit(B,tri(Q),np.broadcast_to(o,u.shape),u)-hit(s.P,s.F,np.broadcast_to(o,u.shape),u),nan=0) if s.bent is None else 0*r;P=P+u*float(np.clip(np.percentile(g,50),0,.03))                # where the bowl had to grow over his head, what stands on it moves out with it
        if s.bent is None:return P
        if rigid:                                                                 # plumes and feathers keep their direction, their foot goes with the tip
            f=P[np.linalg.norm(P-s.bent[0][-1],axis=1).argmin()][None];g=s.moved(f)-f;return P+g if P[:,2].min()>s.bent[0][0,2] else P
        return s.moved(P)
    def moved(s,P):
        A,B,u,l=s.bent;out=P.copy();d=np.diff(A,axis=0)
        for i,p in enumerate(P):
            if p[2]<A[0,2]:continue
            t=np.clip(((p-A[:-1])*d).sum(1)/np.maximum((d*d).sum(1),1e-12),0,1);t[-1]=max(((p-A[-2])@d[-1])/(d[-1]@d[-1]),0) if t[-1]>=1 else t[-1];q=A[:-1]+t[:,None]*d;k=int(np.linalg.norm(q-p,axis=1).argmin());f=(np.cumsum(l)[k]-l[k]+t[k]*l[k])/l.sum();a=CURLY*min(f,1.)**1.2;m=np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]]);out[i]=B[k]+t[k]*(B[k+1]-B[k])+m@(p-q[k])
        return out
    def mesh(s):
        """points, squares (a triangle repeats its last point)"""
        P=[];Q=[];n=len(s.th)
        def strip(A,B):
            o=len(P);k=len(A);P.extend(A);P.extend(B)
            for t in range(k-1):
                a,b=np.linalg.norm(A[t]-B[t])>.001,np.linalg.norm(A[t+1]-B[t+1])>.001
                if a and b:Q.append((o+k+t,o+k+t+1,o+t+1,o+t))
                elif a:Q.append((o+k+t,o+t+1,o+t,o+t))
                elif b:Q.append((o+k+t+1,o+t+1,o+t,o+t))
        for a,b in zip(s.R[:-1],s.R[1:]):strip(b,a)
        o=len(P);P.extend(s.R[-1]);P.append(s.top);Q.extend((o+t,o+t+1,o+n,o+n) for t in range(n-1))
        for c,a,b in s.edge:strip(a,b)
        P=np.array(P);k=len(P);Q=np.array(Q);P=np.vstack([P,P*[-1,1,1]]);return P,np.vstack([Q,np.where((Q[:,2]==Q[:,3])[:,None],Q[:,[1,0,2,3]],Q[:,[1,0,3,2]])+k])
def tri(Q):
    Q=np.asarray(Q);T=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);return T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
