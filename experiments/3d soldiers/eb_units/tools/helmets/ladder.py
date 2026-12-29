"""Follows any outline with few squares: a ladder whose rungs go from one side of the outline to the other, set where the outline bends."""
import numpy as np,cv2,scipy.sparse as ss
from scipy.sparse.csgraph import dijkstra,connected_components
def outline(P,F,px=.001,strap=0):
    """the outer outline of flat triangles P (n,2), F: points a few mm apart, one turn; what is narrower than strap mm (a chin strap) goes"""
    lo=P.min(0)-6*px;q=np.round((P-lo)/px).astype(int);m=np.zeros(tuple(q.max(0)[::-1]+7),np.uint8)
    for f in F:cv2.fillPoly(m,[q[f]],1);cv2.polylines(m,[q[f]],True,1)
    m=cv2.morphologyEx(np.pad(m,8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))[8:-8,8:-8]
    if strap:
        q=cv2.morphologyEx(np.pad(m,strap),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(strap,strap)))[strap:-strap,strap:-strap];m=q if q.sum()>.6*m.sum() else m
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0];return c[::3]*px+lo,m,lo
def ends(m,lo,C,px=.001):
    """the two outline points farthest apart, walking inside the shape"""
    k=max(1,int(max(m.shape)/90));s=cv2.resize(m,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA) if k>1 else m
    s=cv2.dilate(m,np.ones((k,k),np.uint8))[::k,::k]>0;I=-np.ones(s.shape,int);I[s]=np.arange(s.sum());r=[];c=[];w=[]
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        a=I[:I.shape[0]-dy,max(0,-dx):I.shape[1]-max(0,dx)];b=I[dy:,max(0,dx):I.shape[1]+min(0,dx)];g=(a>=0)&(b>=0);r.append(a[g]);c.append(b[g]);w.append(np.full(g.sum(),np.hypot(dx,dy)))
    G=ss.coo_matrix((np.concatenate(w),(np.concatenate(r),np.concatenate(c))),shape=(s.sum(),)*2).tocsr();xy=np.argwhere(s)[:,::-1]*k*px+lo
    far=lambda i:np.where(np.isfinite(d:=dijkstra(G,False,i)),d,-1).argmax();a=far(0);b=far(a);a=far(b);return [int(np.linalg.norm(C-xy[i],axis=1).argmin()) for i in(a,b)]
def _cand(X,n):
    keep={int(np.linalg.norm(X*1000-v,axis=1).argmin()) for v in cv2.approxPolyDP((X*1000).astype(np.float32)[:,None],2.5,False)[:,0]}
    return np.array(sorted(keep|set(np.linspace(0,len(X)-1,min(n,len(X))).round().astype(int).tolist())))
def _err(X,c):
    """how far the outline strays from the straight line between two candidates"""
    n=len(c);E=np.full((n,n),np.inf);ds=np.linalg.norm(np.diff(X,axis=0),axis=1).mean()
    for i in range(n):
        E[i,i]=0
        for j in range(i+1,n):
            Y=X[c[i]:c[j]+1];a,b=Y[0],Y[-1];d=b-a;l=d@d;t=np.clip((Y-a)@d/l,0,1) if l>0 else np.zeros(len(Y));E[i,j]=((Y-a-t[:,None]*d)**2).sum()*ds+1e-6*l
    return E
def ladder(A,B,k,rung,freestart=True,stay=3e-7):
    """A and B: the two sides of an outline from the same start to the same end. k+1 rungs; rung(a,b): what a rung costs. Returns the rungs' ends on both sides"""
    ca,cb=_cand(A,34),_cand(B,34);Ea,Eb=_err(A,ca),_err(B,cb);n,m=len(ca),len(cb);np.fill_diagonal(Ea,stay);np.fill_diagonal(Eb,stay)
    R=rung(A[ca][:,None],B[cb][None]);R=np.broadcast_to(R,(n,m)).copy()
    def cap(A,B,ca,cb):
        E=np.zeros((n,m))
        for i,a in enumerate(ca):
            for j,b in enumerate(cb):
                Y=np.vstack([A[:a+1][::-1],B[:b+1]]);d=Y[-1]-Y[0];l=d@d;t=np.clip((Y-Y[0])@d/l,0,1) if l>1e-12 else np.zeros(len(Y));E[i,j]=((Y-Y[0]-t[:,None]*d)**2).sum()*.003
        return E
    V=np.full((n,m),np.inf)
    if freestart:V=cap(A,B,ca,cb)+R
    else:V[0,0]=0
    back=[]
    for _ in range(k):
        T=(V[:,None,:]+Ea[:,:,None]);i=T.argmin(0);T=T.min(0);U=(T[:,:,None]+Eb[None]);j=U.argmin(1);V=U.min(1)+R;back.append((i,j))
    e=cap(A[::-1],B[::-1],len(A)-1-ca,len(B)-1-cb);V=V+e;p=np.unravel_index(V.argmin(),V.shape);out=[p]
    for i,j in back[::-1]:q=j[p[0],p[1]];p=(i[p[0],q],q);out.append(p)
    out=out[::-1];return A[[ca[p[0]] for p in out]],B[[cb[p[1]] for p in out]]
def sides(C,i,j):
    """an outline cut in two at its points i and j, both sides running from i to j"""
    n=len(C);return C[[(i+k)%n for k in range((j-i)%n+1)]],C[[(i-k)%n for k in range((i-j)%n+1)]]
def solid(Q,P):
    """squares facing outwards"""
    v=sum(np.dot(P[q[0]],np.cross(P[q[a]],P[q[a+1]])) for q in Q for a in range(1,len(q)-1));return Q if v>0 else [q[::-1] for q in Q]
def crest(P,F,k,thick=1.):
    """a crest, plume or feather again, from squares: a ladder in its own plane, as thick at every rung as the original"""
    c=P.mean(0);X=P-c;ext=np.ptp(P,0)
    if abs(c[0])<.01:ax=np.eye(3)[[1,2,0]] if ext[0]<=1.15*ext[1] else np.linalg.svd(X,full_matrices=False)[2]                 # lengthwise or crosswise
    else:ax=np.linalg.svd(X,full_matrices=False)[2]
    U=X@ax[:2].T;h=X@ax[2]
    e=np.sort(ext)
    if e[2]<1.35*e[0] and e[2]<.08:                                               # a ball
        w=np.array([.28,.53,.53,.28])*max(ext[:2])
        z=np.array([-.5,-.24,.24,.5])*ext[2]
        V=[c+[r*np.sin(a),r*np.cos(a),y] for y,r in zip(z,w) for a in np.arange(6)*np.pi/3];Q=[(r*6+a,r*6+(a+1)%6,r*6+6+(a+1)%6,r*6+6+a) for r in range(3) for a in range(6)]+[(3,2,1,0),(5,4,3,0),(18,19,20,21),(18,21,22,23)]
        V=np.array(V);return V,solid(Q,V-c)
    C,m,lo=outline(U,F);i,j=ends(m,lo,C);e2=np.ptp(C,0)
    if m.sum()*1e-6>.9*cv2.contourArea(cv2.convexHull(C.astype(np.float32))) and e2.max()<1.8*e2.min():w=int(e2.argmax());i,j=int(C[:,w].argmin()),int(C[:,w].argmax())       # a compact plate, no tail: from one side to the other
    A,B=sides(C,i,j);a,b=ladder(A,B,k,lambda x,y:3e-4*((x-y)**2).sum(-1))
    t=np.zeros_like(m);pl=np.round((np.vstack([a,b[::-1]])-lo)/.001).astype(np.int32);cv2.fillPoly(t,[pl],1);fits=(t&m).sum()/max((t|m).sum(),1)
    if fits<.72:raise ValueError('no board or tail')
    if ext.min()>.15:raise ValueError('several strands or a bundle, no board')
    s=[];r=np.random.default_rng(0).dirichlet((1,1,1),30)
    S=np.einsum('rk,fkc->frc',r,np.c_[U,h][F]).reshape(-1,3);S=np.vstack([S,np.c_[U,h]]);V=[];mid=(h.max()+h.min())/2 if abs(c[0])>=.01 or ext[0]>1.15*ext[1] else -c[0]
    W=[]
    for x,y in zip(a,b):                                                          # how thick it is from one end of the rung to the other
        w=[]
        for t in(0,.25,.5,.75,1):
            q=x+(y-x)*(t+(.5-t)*min(1,.01/(np.linalg.norm(y-x)+1e-9)));d=np.linalg.norm(S[:,:2]-q,axis=1);g=d<max(.008,np.sort(d)[10]);w.append(np.percentile(abs(S[g,2]-mid),95))
        W.append(w)
    W=np.array(W);L=np.linalg.norm(a-b,axis=1);big=L>.4*L.max();round_=np.median(W[big][:,1:4].max(1)/np.maximum(W[big][:,[0,4]].mean(1),1e-4))>1.4   # widest in its middle: a round plume; else a flat board
    for x,y,w in zip(a,b,W):
        m=max(w.max() if round_ else np.median(w),.003)
        for p,t in(((x,max(w[0],.003)),((x+y)/2,m),(y,max(w[4],.003))) if round_ else((x,m),(y,m))):
            for g in(1,-1):V.append(c+p@ax[:2]+ax[2]*(mid+g*t*thick))
    V=np.array(V);n=6 if round_ else 4;loop=[0,1,3,5,4,2] if round_ else [0,1,3,2];caps=[(0,1,3,2),(2,3,5,4)] if round_ else [(0,1,3,2)]
    Q=list(caps)+[(n*t+x,n*t+n+x,n*t+n+y,n*t+y) for t in range(k) for x,y in zip(loop,loop[1:]+loop[:1])]+[tuple(n*k+v for v in q[::-1]) for q in caps]
    return V,solid(Q,V-c)
def curls(P,F,above):
    """the height from which a helmet has to be followed along its own bend: a neck, well narrower than the head, whose top hangs over; or None"""
    N=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);A=np.linalg.norm(N,axis=1)/2;c=P[F].mean(1);o=c-[0,P[:,1].mean(),above];sg=np.sign((N*o).sum());nz=sg*N[:,2]/(2*A+1e-12);k=(nz<-.25)&(c[:,2]>above+.06)
    if A[k].sum()<.0012:return None,0
    z=P[F[k]][:,:,2].min()-.004;W=np.random.default_rng(1).dirichlet((1,1,1),60);S=np.einsum('rk,fkc->frc',W,P[F]).reshape(-1,3);q=S[abs(S[:,2]-z)<.012];y=np.ptp(q[:,1]) if len(q) else 9
    return (z if .1<y<.25 and np.ptp(q[:,0])<.2 and P[:,2].max()-z>.07 else None),A[k].sum()
