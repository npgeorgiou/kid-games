"""Cheek guards, nose guards and masks: sheets of squares that begin at the helmet's edge, point on point, and lie along his face.
1. CHEEK GUARD: the original's outline read as directions round the head and heights, set on his face by the marks (eyes, nose, mouth, chin): rows of squares from the edge down, every row as wide as the original's there.
2. NOSE GUARD: a straight bar over his nose.
3. MASK: the same rows from ear to ear, over his nose in front, with holes for his eyes."""
from rings import *
import mapbox_earcut
from shapely import affinity
def polygon_of(P,F,plane=(1,2)):
    g=unary_union([Polygon(P[t][:,plane]).buffer(5e-4) for t in F if abs(np.linalg.det(np.c_[P[t][:,plane],[1,1,1]]))>1e-8]);return max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g
def few_corners(g,most=9):
    """the same outline without small teeth and notches, with at most so many corners"""
    g=Polygon(g.exterior).buffer(.006).buffer(-.012).buffer(.006);g=max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g;t=.002
    while len(g.simplify(t).exterior.coords)-1>most:t*=1.2
    return g.simplify(t)
_FACE=None
NOSE_=dense(BP,HEAD_F,8);NOSE_=NOSE_[(NOSE_[:,2]>1.43)&(abs(NOSE_[:,0])>.035)]                                  # his skin beside the nose
def face_out(th,z,nose=False):
    """how far his skin is from the middle, without steps: the tightest line without hollows round every height"""
    global _FACE
    if _FACE is None:
        from scipy.spatial import ConvexHull
        S=dense(BP,SK,30);S=S[S[:,2]>1.465];A=np.radians(np.arange(0,181,2));H=np.arange(1.40,1.72,.005);R=[]
        for q in H:
            m=S[abs(S[:,2]-max(q,1.475))<.007][:,:2]-[0,CY];e=ConvexHull(np.vstack([m,m*[-1,1]])).equations;v=np.c_[np.sin(A),np.cos(A)]@e[:,:2].T;R.append(np.where(v>1e-9,-e[:,2]/np.where(v>1e-9,v,1),np.inf).min(1))
        from scipy.interpolate import RegularGridInterpolator
        _FACE=RegularGridInterpolator((H,A),np.array(R),bounds_error=False,fill_value=None)
    return _FACE(np.stack(np.broadcast_arrays(np.clip(z,1.40,1.71),th),-1))
def edge_at(h,th):
    """the helmet's edge in the directions th: how far out, how high"""
    E=h.inner;return np.interp(th,h.th,np.hypot(E[:,0],E[:,1]-CY)),np.interp(th,h.th,E[:,2])
def sheet(h,rows,cols,off,hole=None):
    """squares from the edge down: rows = [(height, front direction, back direction)], off = how far from the skin at each row. The first row lies on the edge itself"""
    V=[];n=cols;full=[];fo=[]
    for k,(q,f_) in enumerate(zip(rows,off)):                                     # no row further than 3 cm from the next, so that the sheet follows his face
        if k:
            m=max(1,int(np.ceil((rows[k-1][0]-q[0])/.032)))
            for i in range(1,m):w=i/m;full.append(tuple(a+(b-a)*w for a,b in zip(rows[k-1],q)));fo.append(off[k-1]+(f_-off[k-1])*w)
        full.append(q);fo.append(f_)
    rows,off=full,fo
    for k,(z,a,b) in enumerate(rows):
        t=np.linspace(a,b,n)
        if k==0:r,zz=edge_at(h,t);r=r-.002;zz=zz+.004
        else:r0,z0=edge_at(h,t);zz=z0-.014 if k==1 else np.minimum(z,z0-.014-.004*(k-1));w=np.clip((z0-zz)/.05,0,1);r=face_out(t,zz)+GAP+.002+off[k];r=np.maximum(r,(1-w)*(r0-.002)+w*r)
        V.append(ring_point(t,r,zz))
    m=len(rows);V=np.vstack(V);V[n:]=clear_of(V[n:],n,m-1);return V,[(n*a+c,n*a+n+c,n*a+n+c+1,n*a+c+1) for a in range(m-1) for c in range(n-1)]
def clear_of(V,n,m,skin=None):
    """the whole sheet a little further out, as far as his face still shows through it"""
    S=skull() if skin is None else skin;S=S[(S[:,0]>=0)&(S[:,2]<V[:,2].max()+.01)&(S[:,2]>V[:,2].min()-.01)];o=np.c_[0*S[:,0],0*S[:,0]+CY,S[:,2]];u=S-o;r=np.linalg.norm(u,axis=1);u=u/np.maximum(r,1e-6)[:,None]+[1e-5,0,1e-6];T=np.array([t for a in range(m-1) for c in range(n-1) for t in((n*a+c,n*a+n+c,n*a+n+c+1),(n*a+c,n*a+n+c+1,n*a+c+1))])
    for _ in range(4):
        a=V[T[:,0]];e1,e2=V[T[:,1]]-a,V[T[:,2]]-a;h_=np.cross(u[:,None],e2[None]);det=(h_*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);s=o[:,None]-a[None];U=(h_*s).sum(2)/det;q=np.cross(s,e1[None]);W=(u[:,None]*q).sum(2)/det;d=(e2[None]*q).sum(2)/det;d=np.where((U>=0)&(W>=0)&(U+W<=1)&(d>.01),d,np.inf).min(1);need=np.where(np.isfinite(d),r+.003-d,0).max()
        if need<.0005:break
        v=V[:,:2]-[0,CY];V=V+np.c_[v/np.linalg.norm(v,axis=1,keepdims=True)*min(need,.003),0*V[:,0]]
    return V
def cheek(h):
    """points and squares of the cheek guard on his left, or None"""
    place=Place(h.n,True);place.shift=0.;L=[(place(p),f) for p,f,q in recog_(h.n)['out'] if q==1];L=[(p*[np.sign(p[:,0].mean()) or 1,1,1],f) for p,f in L]
    if not L:return None
    L=[max(L,key=lambda l:np.linalg.norm(np.cross(l[0][l[1][:,1]]-l[0][l[1][:,0]],l[0][l[1][:,2]]-l[0][l[1][:,0]]),axis=1).sum())];P,F=joined(L);S=dense(P,F,24).reshape(-1,3);t=np.arctan2(np.maximum(S[:,0],1e-4),S[:,1]-CY);z=S[:,2];g=np.radians(np.arange(4,120,1.))
    x=face_out(g[None],np.clip(z,1.45,1.7)[:,None])*np.sin(g);t2=np.array([np.interp(q,np.maximum.accumulate(r_),g) for q,r_ in zip(S[:,0],x)]);w=np.clip((.85-S[:,0]/x.max(1))/.3,0,1);t=t*(1-w)+t2*w                                                     # seen from the front as far from the mouth as on the original
    r=np.hypot(S[:,0],S[:,1]-CY);H=np.arange(z.min()+.003,z.max(),.004);A=[];O=[]
    for q in H:
        m=abs(z-q)<.004;A.append(np.percentile(t[m],(1,99)) if m.sum()>4 else (np.nan,np.nan));O.append(np.median(r[m]-face_out(t[m],z[m])) if m.sum()>4 else np.nan)
    A=np.array(A);O=np.array(O);k=np.isfinite(A[:,0]);H,A,O=H[k],A[k],O[k];top=float(edge_at(h,np.array([A[-6:].mean()]))[1][0]);use=H<top-.012
    if use.sum()<4:return None
    H,A,O=H[use][::-1],A[use][::-1],O[use][::-1]                                  # from the edge down
    for v,s_ in((A[:,0],1),(A[:,1],-1)):v[:]=calm(v,3)
    eye=(H>EYES[...,2].min()-.006);A[eye,0]=np.maximum(A[eye,0],np.radians(38));lips=(H<LIPS+.02);A[:,0]=np.maximum(A[:,0],[float(np.interp(.027 if l else .036,face_out(g,q)*np.sin(g),g)) for q,l in zip(H,lips)]);A[:,1]=np.maximum(A[:,1],A[:,0]+.03)
    k=corners_(np.c_[A*.13,H],.0035);k=k if len(k)<11 else corners_(np.c_[A*.13,H],.006);u_=H<H[0]-.02;off=np.clip(np.polyval(np.polyfit(H[u_],np.clip(O[u_],-.02,.08),1),H)-.012,0,.05)*np.clip((top-H)/.07,0,1) if u_.sum()>5 else 0*H
    a,b=A[:3].mean(0);near=H>H[0]-.035;b=max(A[near,1].max(),a+.12);A[near,1]=np.maximum(A[near,1],b)                                       # joined to the edge as wide as it is below it
    k=[i for c,i in enumerate(k) if c in(0,len(k)-1) or H[k[c-1]]-H[i]>.010 and H[i]-H[k[-1]]>.010];low_=edge_at(h,np.linspace(a,b,7))[1].min()-.014;k=[i for i in k if H[i]<low_-.010]
    rows=[(top,a,b),(low_,np.interp(low_,H[::-1],A[::-1,0]),b)]+[(H[i],*A[i]) for i in k];off=np.r_[0,np.interp(low_,H[::-1],off[::-1]),off[k]];V,Q=sheet(h,rows,7,off);return outward(V,Q)
def outward(V,Q,o=(0,CY,1.62)):
    return V,[q if np.dot(np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]]),V[q[0]]-o)>0 else (q[2],q[1],q[0],q[0]) if q[2]==q[3] else q[::-1] for q in Q]
def nose_guard(h):
    place=Place(h.n,True);place.shift=0.;L=[(place(p),f) for p,f,q in recog_(h.n)['out'] if q==2]
    if not L:return None
    P,F=joined(L);w=float(np.clip(abs(P[:,0]).max(),.008,.016));z1=h.inner[0,2];y1=h.inner[0,1];z0=float(np.clip(P[:,2].min(),NOSETIP[2]+.004,NOSEMID[2]-.01));nose=lambda z:np.interp(z,[NOSETIP[2],NOSEMID[2],NOSETOP[2]],[NOSETIP[1],NOSEMID[1],NOSETOP[1]])+GAP
    Z=[z for z in (z1-.004,NOSEMID[2],z0) if z>=z0];R=[(y1-.004,z1+.012)]+[(max(nose(z),y1-.004) if z==Z[0] else nose(z),z) for z in Z];k=np.linspace(1.1,1.2,len(R));V=[(s*w*a,y,z) for (y,z),a in zip(R,k) for s in(-1,1)];return outward(np.array(V),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(R)-1)])
def mask(h):
    kind=by_hand('mask',h.n)
    if not kind:return None
    bottom=1.575 if kind=='mail' else CHIN-.012;ex,er=EYES[1][0,0],.0235;ez0,ez1=EYES[...,2].min()-.005,EYES[...,2].max()+.004;back=np.radians(72 if kind!='face' else 60);Z=[z for z in(ez1,ez0,(ez0+NOSETIP[2])/2,NOSETIP[2],LIPS,(LIPS+CHIN)/2,CHIN+.01,bottom) if z>=bottom-1e-6];V=[];n=7
    side=lambda z:float(np.interp(z,[CHIN-.02,LIPS,EYE],[back*.72,back*.9,back]));g=np.radians(np.arange(2,100,1.));to=lambda x,z:float(np.interp(x,np.maximum.accumulate(face_out(g,z)*np.sin(g)),g))
    y_top=float(h.inner[0,1]);ridge=lambda z:float(np.interp(z,[CHIN-.02,NOSETIP[2],h.inner[0,2]],[NOSETIP[1]-.012,NOSETIP[1]+GAP,y_top]))      # from the side one line from the edge over the nose and on down
    for k,z in enumerate([None]+Z):
        q=ez1 if z is None else z;t=np.array([1e-3,to(ex-er,q),to(ex+er,q)]);e=max(side(q),t[2]+.12);t=np.r_[t,np.linspace(t[2],e,5)[1:]]
        if z is None:r,zz=edge_at(h,t);r=r-.002;zz=zz+.004
        else:
            r0,z0=edge_at(h,t);zz=np.full(n,z);zz=np.minimum(zz,z0-.001);r=face_out(t,zz)+GAP+.002;r[0]=ridge(z)-CY;r[1]=max(r[1],r[1]*.45+.55*(r[0]-(r[0]-r[2])*.35) if z<EYE-.02 else 0)
            if z==bottom:zz=zz+.03*(t/t[-1])**2
        V.append(ring_point(t,r,zz))
    m=len(V);V=np.vstack(V);V[n:]=clear_of(V[n:],n,m-1,NOSE_)
    N=dense(BP,HEAD_F,12);N=N[(N[:,0]>=0)&(N[:,0]<.035)&(N[:,2]<h.inner[0,2])&(N[:,2]>bottom+.03)&(N[:,1]>CY)];T=np.array([t for a in range(1,m-1) for t in((n*a,n*a+n,n*a+n+1),(n*a,n*a+n+1,n*a+1))])
    from crests import hit
    for _ in range(12):                                                           # over the sides of his nose
        d=CY+hit(V,T,N*[1,0,1]+[1e-5,CY,0],np.tile([0,1.,0],(len(N),1)))-N[:,1]
        if not np.nanmin(np.where(np.isfinite(d),d,9))<.003:break
        V[n+1::n,1]+=.002
    Q=[(n*a+c,n*a+n+c,n*a+n+c+1,n*a+c+1) for a in range(m-1) for c in range(n-1) if not(c==1 and a==1)];return outward(np.vstack(V),Q)
