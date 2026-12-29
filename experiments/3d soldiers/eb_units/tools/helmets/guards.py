"""Cheek guards, nose guards and masks. They are the original's own sheets: enlarged like the cup, stretched downwards as his face is longer (eyes, mouth and chin on eyes, mouth and chin), kept as far from his face as from the original's.
1. CHEEK GUARD: the original's painted outline and its own few faces; its top reaches the cup's edge.
2. NOSE GUARD: a straight bar over his nose.
3. MASK: rows of squares measured on the original's mask, from the edge of the cup down, with holes for his eyes."""
from rings import *
import mapbox_earcut
from shapely.geometry import box as box_
from shapely import affinity
FOLD=.186                                                                        # where the side of his face turns to its front
def polygon_of(P,F,plane=(1,2)):
    g=unary_union([Polygon(P[t][:,plane]).buffer(5e-4) for t in F if abs(np.linalg.det(np.c_[P[t][:,plane],[1,1,1]]))>1e-8]);return max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g
def few_corners(g,most=9):
    """the same outline without small teeth and notches, with at most so many corners"""
    g=Polygon(g.exterior).buffer(.006).buffer(-.012).buffer(.006);g=max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g;t=.002
    while len(g.simplify(t).exterior.coords)-1>most:t*=1.2
    return g.simplify(t)
def outward(V,Q,o=(0,CY,1.62)):
    return V,[q if np.dot(np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]]),V[q[0]]-o)>0 else (q[2],q[1],q[0],q[0]) if q[2]==q[3] else q[::-1] for q in Q]
def down_face(h,P):
    """below the eyes: as much longer as his face is (his chin, mouth and nose on the original's)"""
    m=MARKS[h.n];s=h.place.size;P=np.array(P,float);z=np.array([m['chin'],m['mouth'],m['eyes']]);old=EYE+(z-m['eyes'])*s;k=np.polyfit(old-EYE,np.array([CHIN,LIPS,EYE])-EYE,1)[0];k=float(np.clip(k,1.,1.35));P[:,2]=np.where(P[:,2]<EYE,EYE+(P[:,2]-EYE)*k,P[:,2]);return P
def rim_height(h,P):
    """the cup's edge over a point seen from the side"""
    _,feet,r=h.rows();r=np.array([feet[c] if c>=0 and h.flared[c] else p for p,c in zip(r,h.col)]);o=np.argsort(r[:,1]);       # under a peak or brim: where it leaves the bowl
    return np.interp(P[:,1],r[o,1],r[o,2]),np.interp(P[:,1],r[o,1],r[o,0])
def half_poly(h):
    """the outline of a cheek guard in the original's side view, cleaned: many small teeth become a line, corners stay"""
    out=by_hand('guard',h.n);P0,F0=original(h.n)[:2]
    if out:return Polygon(out),P0,F0,None
    L=[(p*[np.sign(p[np.unique(f)][:,0].mean()) or 1,1,1],f) for p,f,q in recog_(h.n)['out'] if q==1]
    if not L:return None
    area=lambda l:polygon_of(*l).area;big=max(L,key=area);L=[l for l in L if polygon_of(*l).buffer(.004).intersects(polygon_of(*big)) and area(l)>.15*area(big)];P,F=joined(L);g=polygon_of(P,F);g=Polygon(g.exterior).buffer(-.0045).buffer(.0045);g=max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g;return g,P,F,L
def cheek(h):
    """points and squares of the cheek guard on his left, or None"""
    r=half_poly(h)
    if r is None:return None
    g,P,F,own=r;t=.0022
    while len(g.simplify(t).exterior.coords)-1>16:t*=1.15
    c=np.array(g.simplify(t).exterior.coords)[:-1];o=[]
    from crests import hit
    y0,z0,y1,z1=g.bounds;T=P[F];pl=h.place;yf=(FOLD-MID-pl.dy)/pl.size+MOD_MID+pl.my;fold=[]
    if y0+.012<yf<y1-.012:                                                        # his face is a box: the sheet folds where its side turns to the front
        cc=[]
        for a,b in zip(c,np.roll(c,-1,0)):
            cc.append(a)
            if (a[0]-yf)*(b[0]-yf)<0:k=(yf-a[0])/(b[0]-a[0]);q=a+(b-a)*k;cc.append(q);fold.append(q[1])
        c=np.array([p for i,p in enumerate(cc) if i==0 or np.linalg.norm(p-cc[i-1])>.004]);fold=sorted(fold);fold=[(yf,z) for lo,hi in zip(fold[::2],fold[1::2]) for z in np.linspace(lo,hi,max(2,int((hi-lo)/.035)+1))[1:-1]]
    inner=fold+[] if fold else [(a,b) for a,b in np.unique(P[F].reshape(-1,3)[:,1:].round(4),axis=0) if g.buffer(-.012).contains(__import__('shapely').Point(a,b))] if own else [];X=np.vstack([c,np.array(inner).reshape(-1,2)])
    side=lambda q:np.nan_to_num(hit(P,F,np.c_[0*q[:,0]+1e-5,q],np.tile([1.,1e-6,1e-6],(len(q),1))),nan=np.nan);C=np.array(g.centroid.coords[0]);x=side(X)
    for w in(.985,.96,.92,.86,.75):                                              # just inside, where the cleaned outline runs outside the sheet
        m=np.isnan(x)
        if m.any():x[m]=side(C+(X[m]-C)*w)
    x=np.where(np.isnan(x),np.nanmedian(x),x)
    if own is None:x=x+.004
    from scipy.spatial import Delaunay
    D=Delaunay(X).simplices;D=[t_ for t_ in D if g.simplify(t).buffer(2e-4).contains(Polygon(X[t_]).buffer(-2e-4)) and Polygon(X[t_]).area>1e-7];V=np.c_[x,X];V=down_face(h,h.place(V));top=X[:,1]>z1-.35*(z1-z0)
    zr,xr=rim_height(h,V);V0=V.copy();up=np.where(top&(X[:,1]>z1-.03),1.,0.);V[:,2]=np.where((V[:,2]<zr+.004)&(up>0),zr,V[:,2]);V[:,2]=np.where(top,np.minimum(V[:,2],zr),V[:,2]);V[:,0]=np.where((V[:,2]>zr-.006)&(up>0),xr-.004,np.where(V[:,2]>zr-.006,np.minimum(V[:,0],xr-.004),V[:,0]))
    S=dense(BP,SK,16);S=S[(S[:,0]>0)&(S[:,1]>-.02)];tz,bz=V[:,2].max(),V[:,2].min();Q=np.array(D);w=np.clip((tz-V[:,2])/.035,0,1)
    side_=np.array([S[(abs(S[:,1]-min(y,FOLD-.004))<.014)&(abs(S[:,2]-max(z,CHIN+.012))<.014)][:,0].max(initial=0) for _,y,z in V]);V[:,0]=np.where(V[:,1]<FOLD+.006,np.maximum(V[:,0],side_*w+w*(GAP+.003)),V[:,0])      # beside his face
    for i,(x,y,z) in enumerate(V):                                                # before his face
        if y>=FOLD+.006:q=S[(abs(S[:,0]-x)<.014)&(abs(S[:,2]-max(z,CHIN+.012))<.014)];V[i,1]=max(y,(q[:,1].max()+GAP+.003)*w[i]+y*(1-w[i])) if len(q) else y
    ey=(V[:,1]>.15)&(V[:,2]>EYE-.050)&(V[:,0]<.088);V[ey,0]=.088                   # it ends behind his eye
    K=S[(S[:,2]<tz-.012)&(S[:,2]>max(bz,CHIN))]
    for _ in range(20):                                                           # the last millimetres: the points round the spot
        o_=np.c_[0*K[:,0],0*K[:,0]+CY,K[:,2]];u=K-o_;r=np.linalg.norm(u,axis=1);u=u/r[:,None]+[1e-5,0,1e-6];d=hit(V,Q,o_,u);need=np.nan_to_num(r+.003-d,nan=-1);need[need>.05]=-1;i=int(need.argmax())
        if need[i]<.0007:break
        p=o_[i]+u[i]*d[i];k=np.argsort(np.linalg.norm(V-p,axis=1))[:3];V[k,:2]+=u[i,:2]*min(need[i],.006)
    return outward(V,[(*q,q[-1]) for q in Q.tolist()])
def nose_guard(h):
    L=[(down_face(h,h.place(p)),f) for p,f,q in recog_(h.n)['out'] if q==2]
    if not L and not by_hand('nose bar',h.n):return None
    P=joined(L)[0] if L else np.array([[.011,0,NOSETIP[2]+.006]]);w=float(np.clip(abs(P[:,0]).max(),.008,.016));y1,z1=h.rows()[2][0,1:];z0=float(np.clip(P[:,2].min(),NOSETIP[2]+.004,NOSEMID[2]-.01));nose=lambda z:np.interp(z,[NOSETIP[2],NOSEMID[2],NOSETOP[2]],[NOSETIP[1],NOSEMID[1],NOSETOP[1]])+GAP
    R=[(y1-.003,z1+.012),(y1-.003,z1-.004),(max(nose(NOSEMID[2]),y1-.012),NOSEMID[2]),(max(nose(z0),y1-.012),z0)];k=np.linspace(1.1,1.2,len(R));V=[(s*w*a,y,z) for (y,z),a in zip(R,k) for s in(-1,1)];return outward(np.array(V),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(R)-1)])
def mask(h):
    """rows from the cup's edge down; every row the tightest line round the original's mask there, so it bulges outwards and closes against the cup"""
    kind=by_hand('mask',h.n)
    if not kind:return None
    P,F=original(h.n)[:2];f=recog.parts(P,F)[by_hand('mask part',h.n)];mail=kind=='mail';P=h.place(P);P=down_face(h,P) if not mail else P;q=P[np.unique(f)];bottom=max(q[:,2].min(),CHIN-.035) if not mail else 0
    ex,er=EYES[1][0,0],.0235;ez0,ez1=EYES[...,2].min()-.006,EYES[...,2].max()+.005;rim=h.rows()[2];ta=np.arctan2(rim[:,0],rim[:,1]-CY);end=np.pi if mail else np.radians(50) if kind=='face' else float(np.percentile(np.arctan2(abs(q[:,0]),q[:,1]-CY),92));Sf=dense(P,f,24).reshape(-1,3)
    def row(z,th):
        s=Sf[abs(Sf[:,2]-np.clip(z,Sf[:,2].min()+.006,Sf[:,2].max()-.006))<.007][:,:2]-[0,CY];e=ConvexHull(np.vstack([s,s*[-1,1]])).equations;v=np.c_[np.sin(th),np.cos(th)]@e[:,:2].T;return np.where(v>1e-9,-e[:,2]/np.where(v>1e-9,v,1),np.inf).min(1)
    g=np.linspace(1e-3,end,90);to=lambda x,z:float(np.interp(x,np.maximum.accumulate(row(z,g)*np.sin(g))[:45]+1e-7*np.arange(45),g[:45]))
    low=(lambda th:np.interp(th,[0,.30,.75,1.4,np.pi],[NOSETIP[2]+.004,1.560,1.548,1.560,rim[-1,2]-.055])) if mail else (lambda th:bottom+0*th)
    Z=[None,ez1,ez0,NOSETIP[2] if not mail else None,LIPS,(LIPS+CHIN)/2,'low'] if not mail else [None,ez1,ez0,'low'];rest=[1.25,1.75,2.4,np.pi] if mail else [end*.62,end*.8,end];V=[];K=NOSE_[NOSE_[:,2]<rim[0,2]]
    cols=[]
    for z in Z:
        zz=(ez1 if z is None else ez0 if z=='low' else z);t=np.array([1e-3,to(ex-er,zz),to(ex+er,zz)]);cols.append(np.r_[t,[max(r_,t[-1]+.08) for r_ in rest]])
    n=len(cols[0])
    for z,t in zip(Z,cols):
        r_z=np.interp(t,ta,rim[:,2]);r_r=np.interp(t,ta,np.hypot(rim[:,0],rim[:,1]-CY));zz=r_z+.003 if z is None else low(t) if z=='low' else np.minimum(z,r_z-.004);r=np.array([row(a,np.array([b]))[0] for a,b in zip(zz,t)])
        if z is None:r=np.minimum(r_r-.001,np.maximum(r,r_r-.012))
        V.append(ring_point(t,r,zz))
    V=np.array(V);m=len(V);T=np.array([t for a in range(1,m-1) for c in range(n-1) for t in((n*a+c,n*a+n+c,n*a+n+c+1),(n*a+c,n*a+n+c+1,n*a+c+1))]);from crests import hit
    if not mail:K=K[(K[:,2]>bottom)]
    for _ in range(30):                                                           # his face behind it: the whole mask a little larger from the edge downwards, no single dent
        W=V.reshape(-1,3);o=np.c_[0*K[:,0],0*K[:,0]+CY,K[:,2]];u=K-o;r=np.linalg.norm(u,axis=1);u=u/r[:,None]+[1e-5,0,1e-6];d=hit(W,T,o,u);need=np.nan_to_num(r+.003-d,nan=-1)
        if need.max()<.0005:break
        k=min(need.max(),.004)/.2;w=np.clip((h.rows()[2][0,2]-V[...,2:])/.045,0,1);V[...,:2]=[0,CY]+(V[...,:2]-[0,CY])*(1+k*w)
    V=V.reshape(-1,3);Q=[(n*a+c,n*a+n+c,n*a+n+c+1,n*a+c+1) for a in range(m-1) for c in range(n-1) if not(c==1 and a==1)];return outward(V,Q)
NOSE_=dense(BP,HEAD_F,8);NOSE_=NOSE_[(NOSE_[:,2]>1.43)&(NOSE_[:,0]>=0)&(NOSE_[:,1]>CY)]      # his face with the nose
