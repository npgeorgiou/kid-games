"""Cheek guards, nose guards and masks: simple shapes of their own, hung from the helmet's edge and placed by his face (eyes, nose, mouth, chin).
1. CHEEK GUARD: the original's outline from the side with few corners, cut from a flat sheet; one fold where his face turns, when the original's sheet turns there too.
2. NOSE GUARD: a straight bar of two squares over his nose.
3. MASK: one row of squares from ear to ear, extruded downwards; from the side it is as straight as the original's, so far in front that his nose has room behind it."""
from rings import *
from scipy.optimize import linprog
import mapbox_earcut
from shapely.geometry import box as box_,LineString
from shapely import affinity
FOLD=.158                                                                        # where his cheek turns to the front
def polygon_of(P,F,plane=(1,2)):
    g=unary_union([Polygon(P[t][:,plane]).buffer(5e-4) for t in F if abs(np.linalg.det(np.c_[P[t][:,plane],[1,1,1]]))>1e-8]);return max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g
def few_corners(g,most=9):
    """the same outline without small teeth and notches, with at most so many corners"""
    g=Polygon(g.exterior).buffer(.006).buffer(-.012).buffer(.006);g=max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g;t=.002
    while len(g.simplify(t).exterior.coords)-1>most:t*=1.2
    return g.simplify(t)
def rim(h):
    """the height of the helmet's edge beside the face, as a function of y"""
    lower=h.R[0].copy()
    for c,a,b in h.edge:
        for i,q in zip(range(*c.indices(12)),b):
            if i<=5 or h.around:lower[i]=q
    o=np.argsort(lower[:,1]);return lambda y:np.interp(y,lower[o,1],lower[o,2]),lambda y:np.interp(y,lower[o,1],lower[o,0])
def face_side(y,z):
    """half the width of his face at y, z"""
    S=skull();m=(abs(S[:,1]-y)<.012)&(abs(S[:,2]-z)<.012)&(S[:,0]>=0);return S[m,0].max() if m.any() else 0.
def cheek(h):
    """points and squares of the cheek guard on his left, or None"""
    place=Place(h.n);place.shift=0.;L=[(place(p),f) for p,f,q in recog_(h.n)['out'] if q==1];L=[(p*[np.sign(p[:,0].mean()) or 1,1,1],f) for p,f in L]
    if not L:return None
    g=few_corners(max((polygon_of(p,f) for p,f in L),key=lambda q:q.area));P,F=joined(L);low,out=rim(h);g=affinity.translate(g,min(0,.118-g.bounds[0]),0);y0,z0,y1,z1=g.bounds
    a,b=max(y0+.004,min(EAR['y'][1],y1-.04)),min(y1,EYES[0][0,1]-.026)               # it hangs from the edge all along, behind his eye and before his ear
    if b>a+.01:
        ys=np.linspace(a,b,8);upper=[]
        for y in ys:c=g.intersection(LineString([(y,1.2),(y,2.)]));upper.append(c.bounds[3]-.012 if not c.is_empty else z1-.02)
        g=unary_union([g,Polygon(list(zip(ys,upper))+[(y,max(low(y)+.012,u+.001)) for y,u in zip(ys[::-1],upper[::-1])]).buffer(0)])
    under=Polygon([(-.3,1.2),(.4,1.2)]+[(y,low(y)+.010) for y in np.linspace(.4,-.3,30)]);g=g.intersection(under)
    eye=box_(EYES[0][0,1]-.026,EYES[...,2].min()-.006,.5,2.);g=g.difference(eye);g=max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g;g=few_corners(g)
    S=dense(P,F,10).reshape(-1,3);back,front=S[S[:,1]<FOLD],S[S[:,1]>FOLD+.012];tilt_=lambda q:np.polyfit(q[:,1],q[:,0],1)[0];turn_=len(front)>20 and len(back)>20 and np.ptp(front[:,1])>.03 and tilt_(front)<min(tilt_(back)-.35,-.8)
    parts=[g]
    if turn_ and g.bounds[2]>FOLD+.02:parts=[q for q in (g.intersection(box_(-1,0,FOLD,3)),g.intersection(box_(FOLD,0,1,3)))];parts=[max(q.geoms,key=lambda r:r.area) if q.geom_type!='Polygon' else q for q in parts if q.area>2e-4]
    lean=float(np.clip(np.polyfit(S[:,2],S[:,0],1)[0],-.3,.35));X=[]                                                       # flaps that stand away from the jaw
    for q in parts:                                                               # every part is flat: the plane nearest to his face that nowhere cuts into it, as steep as the original's
        y_,z_=np.meshgrid(np.arange(q.bounds[0],q.bounds[2]+.004,.006),np.arange(q.bounds[1],q.bounds[3]+.004,.006));from_=np.c_[y_.ravel(),z_.ravel()];from shapely import contains_xy;m=contains_xy(q.buffer(.004),*from_.T);A=from_[m];f=np.array([face_side(*p) for p in A])+GAP
        hi=A[:,1]>low(A[:,0])-.004;f[hi]=np.minimum(f[hi],1);c=[A[:,0].mean(),A[:,1].mean(),1]
        if len(X):                                                                # the front part starts at the fold
            p0=X[0];r=linprog(c,A_ub=-np.c_[A,np.ones(len(A))],b_ub=-f,A_eq=[[FOLD,0,1],[0,1,0]],b_eq=[p0[0]*FOLD+p0[2]+p0[1]*0,p0[1]],bounds=[(-1.3,0),(None,None),(None,None)]);X.append(r.x if r.success else np.array([-.3,p0[1],p0[2]+(p0[0]+.3)*FOLD]))
        else:r=linprog(c,A_ub=-np.c_[A,np.ones(len(A))],b_ub=-f,bounds=[(-.6,.1),(lean,lean) if lean<-.08 else (0,.35),(None,None)]);X.append(r.x)
    V=[];Q=[]
    for q,p in zip(parts,X):
        c=np.array(q.exterior.coords)[:-1];o=len(V);V+=[(p@[y,z,1],y,z) for y,z in c];Q+=[tuple(o+v for v in t)+(o+t[-1],) for t in mapbox_earcut.triangulate_float64(c,np.array([len(c)],np.uint32)).reshape(-1,3).tolist()]
    V=np.array(V);return outward(V,Q)
def outward(V,Q,o=(0,CY,1.62)):
    return V,[q if np.dot(np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]]),V[q[0]]-o)>0 else (q[2],q[1],q[0],q[0]) if q[2]==q[3] else q[::-1] for q in Q]
def nose_guard(h):
    place=Place(h.n);place.shift=0.;L=[(place(p),f) for p,f,q in recog_(h.n)['out'] if q==2]
    if not L:return None
    P,F=joined(L);w=float(np.clip(abs(P[:,0]).max(),.008,.016));z1=h.R[0][0,2] if not h.edge or h.edge[-1][0].start!=0 else h.edge[-1][2][0,2];y1=h.R[0][0,1];z0=float(np.clip(P[:,2].min(),NOSETIP[2]+.004,NOSEMID[2]-.01));nose=lambda z:np.interp(z,[NOSETIP[2],NOSEMID[2],NOSETOP[2]],[NOSETIP[1],NOSEMID[1],NOSETOP[1]])+GAP
    Z=[z for z in (z1-.004,NOSEMID[2],z0) if z>=z0];R=[(y1-.004,z1+.012)]+[(max(nose(z),y1-.004) if z==Z[0] else nose(z),z) for z in Z];k=np.linspace(1.1,1.2,len(R));V=[(s*w*a,y,z) for (y,z),a in zip(R,k) for s in(-1,1)];return outward(np.array(V),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(R)-1)])
def mask(h):
    kind=by_hand('mask',h.n)
    if not kind:return None
    place=Place(h.n);place.shift=0.;P,F,U,t=original(h.n);P=place(P);low,out=rim(h);S=dense(P,F,6).reshape(-1,3);S=S[(S[:,2]>1.40)&(S[:,2]<h.R[0][0,2])&(S[:,1]>CY)]
    zs=np.linspace(h.R[0][0,2]-.02,max(S[S[:,1]>.17][:,2].min(),1.44),8);f=np.array([S[abs(S[:,2]-z)<.012][:,1].max() for z in zs]);slope=float(np.clip(np.polyfit(zs,f,1)[0],-.35,.2))
    bottom=1.575 if kind=='mail' else CHIN-.008;deep=.075 if kind=='face' else .125;y_=lambda z:NOSETIP[1]+.004+slope*(z-NOSETIP[2]);y_top=h.R[0][0,1];z_top=h.R[0][0,2]+.004
    ex,er=EYES[1][0,0],.0215;ez0,ez1=EYES[...,2].min()-.003,EYES[...,2].max()+.003;cols=[0,ex-er,ex+er,.112];rows=[z_top,ez1,ez0,(ez0+LIPS)/2,LIPS-.01,bottom];rows=[z for z in rows if z>=bottom-1e-6];rows=sorted(set(rows),reverse=True);V=[];side=[]
    w=max(out(.16),.13)
    for z in rows:
        front=max(y_(z),0) if z<z_top else max(y_top-.004,min(y_(z),y_top));half=w-.022*np.clip((EYE-z)/(EYE-CHIN),0,1.1);drop=.022*(z==rows[-1])
        for x,back in((0,0),(ex-er,.006),(ex+er,.030),(half*.93,.52*deep),(half,deep)):V.append((x if x<ex+er+.001 else x,front-back,z+drop*(x/half)**2 if z==rows[-1] else z))
    k=5;Q=[(k*a+b,k*a+k+b,k*a+k+b+1,k*a+b+1) for a in range(len(rows)-1) for b in range(k-1) if not(b==1 and rows[a]==ez1)]
    V=np.array(V);S=skull()
    return outward(V,Q)
