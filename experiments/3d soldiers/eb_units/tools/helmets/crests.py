"""Small tools for the parts: rays against a surface, sheets of one thing put together, how much two things look alike, strips."""
from common import *
from ladder import crest,outline,ends,sides,ladder,solid
def hit(P,F,o,u):
    """how far from o the surface is in every direction u (nan where it is not), the outermost sheet"""
    if len(u)>300:o=np.broadcast_to(o,u.shape);return np.concatenate([hit(P,F,o[i:i+300],u[i:i+300]) for i in range(0,len(u),300)])
    a=P[F[:,0]];e1,e2=P[F[:,1]]-a,P[F[:,2]]-a;o=np.broadcast_to(o,u.shape);h=np.cross(u[:,None],e2[None]);det=(h*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);s=o[:,None]-a[None];U=(h*s).sum(2)/det;q=np.cross(s,e1[None]);V=(u[:,None]*q).sum(2)/det;d=(e2[None]*q).sum(2)/det
    d=np.where((U>=-1e-6)&(V>=-1e-6)&(U+V<=1+1e-6)&(d>.01),d,-1).max(1);return np.where(d>0,d,np.nan)
def merged(L):
    """sheets of one thing in the same place become one piece"""
    out=[];area=lambda b:max(b[4]-b[1],.004)*max(b[5]-b[2],.004)
    for C,F,q in sorted(L,key=lambda l:-np.prod(np.ptp(l[0],0)[1:]+.004)):
        b=np.r_[C.min(0),C.max(0)]
        for m in out:
            w=m['b'];lo=np.maximum(b[:3],w[:3]);hi=np.minimum(b[3:],w[3:]);v=np.maximum(hi-lo,0);mid=max(abs(b[0]+b[3]),abs(w[0]+w[3]))<.05
            if m['q']==q and mid and v[1]*v[2]>.55*area(b) and b[3]-b[0]<.16 and w[3]-w[0]<.16:m['F']=np.vstack([m['F'],F+len(m['C'])]);m['C']=np.vstack([m['C'],C]);m['b']=np.r_[np.minimum(b[:3],w[:3]),np.maximum(b[3:],w[3:])];break
        else:out.append(dict(C=C,F=F,q=q,b=b))
    return out
def first_hit(P,F,o,u):
    """how far the nearest sheet is from the points o in the directions u"""
    a=P[F[:,0]];e1,e2=P[F[:,1]]-a,P[F[:,2]]-a;h=np.cross(u[:,None],e2[None]);det=(h*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);s=o[:,None]-a[None];U=(h*s).sum(2)/det;q=np.cross(s,e1[None]);V=(u[:,None]*q).sum(2)/det;d=(e2[None]*q).sum(2)/det
    return np.where((U>=-1e-6)&(V>=-1e-6)&(U+V<=1+1e-6)&(d>.01),d,np.inf).min(1)
def strands(F,P):
    from common import isl,weld
    p,f=weld(P,F,1e-3);I=isl(f);return [(lambda u,i:(p[u],i.reshape(-1,3)))(*np.unique(f[I==v],return_inverse=True)) for v in range(I.max()+1)]
def ribbon(C,F,k):
    """a plume or tail that is wide: a ladder where it is seen from its edge, as wide at every rung as the original"""
    c=C.mean(0);best=None;e=np.ptp(C,0)
    for ax in(0,1):
        o=[i for i in range(3) if i!=ax];U=C[:,o]-c[o];X,m,lo=outline(U,F)
        a=m.sum()*(1 if ax==0 or e[0]>e[1] else 3)                                 # seen from the side, unless it lies across
        if best is None or a<best[0]:best=(a,ax,o,U,X,m,lo)
    _,ax,o,U,X,m,lo=best;i,j=ends(m,lo,X);A,B=sides(X,i,j);a,b=ladder(A,B,k,lambda x,y:3e-4*((x-y)**2).sum(-1));S=dense(C,F,14).reshape(-1,3);T=cKDTree(S[:,o]-c[o]);V=[]
    for x,y in zip(a,b):
        w=[];mid=[]
        for q in(x,(x+y)/2,y):
            g=S[T.query(q,k=60)[1]][:,ax];w.append((np.percentile(g,97)-np.percentile(g,3))/2);mid.append((np.percentile(g,97)+np.percentile(g,3))/2)
        d=(y-x)/(np.linalg.norm(y-x)+1e-9);y,x=(y+d*max(0,.022-np.linalg.norm(y-x))/2,x-d*max(0,.022-np.linalg.norm(y-x))/2)
        for p,ww,mm in((x,w[0],mid[0]),((x+y)/2,max(w),mid[1]),(y,w[2],mid[2])):
            for g in(1,-1):v=np.zeros(3);v[o]=c[o]+p;v[ax]=mm+g*max(ww,.004);V.append(v)
    V=np.array(V);loop=[0,1,3,5,4,2];caps=[(0,1,3,2),(2,3,5,4)];Q=caps+[(6*t+x,6*t+6+x,6*t+6+y,6*t+y) for t in range(k) for x,y in zip(loop,loop[1:]+loop[:1])]+[tuple(6*k+v for v in q[::-1]) for q in caps];return V,solid(Q,V-c)
def flat_view(P,F,ax):
    """what one sees of it along an axis, 2 mm squares"""
    o=[i for i in range(3) if i!=ax];U=((P[:,o]-VIEW0[o])/.002).round().astype(np.int32);m=np.zeros((420,420),np.uint8)
    for f in F:cv2.fillPoly(m,[U[f]],1)
    return m>0
def same_look(P,F,Q,G,each=False):
    """how much two things look alike from the front, the side and above: 1 = the same outline. The view that shows most of it counts most"""
    s=w=0;L=[]
    for ax in range(3):
        a,b=flat_view(P,F,ax),flat_view(Q,G,ax);u=(a|b).sum()
        if u:k=float(a.sum())**2;s+=k*(a&b).sum()/u;w+=k;L.append((a&b).sum()/u)
    return L if each else s/max(w,1e-9)
def solid_thing(F,P):
    """a body with an inside (not a painted sheet): hardly any edge has only one triangle"""
    p,f=weld(P,F,1.5e-3);e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);c=np.unique(e,axis=0,return_counts=True)[1];return len(p)>5 and (c==1).mean()<.25 and np.sort(np.ptp(P,0))[0]>.012
def itself(C,F):
    """the original's own few triangles, every loose part turned outwards"""
    out=[]
    for p,f in strands(F,C):
        t=p[f];v=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*(t.mean(1)-p.mean(0))).sum();out.append((p,[tuple(x if v>=0 else x[::-1])+(int(x[-1 if v>=0 else 0]),) for x in f.tolist()]))
    return out
VIEW0=np.array([-.42,-.45,1.35])
tris=lambda Q:np.array([t for c in Q for t in((c[0],c[1],c[2]),(c[0],c[2],c[3])) if len(set(t))==3])
