from mod_files import *
S=512
def draw(xy,dep,uv,T,A):
    lo=xy[np.unique(T)].min(0);hi=xy[np.unique(T)].max(0);s=(S-8)/(hi-lo).max();q=(xy-(lo+hi)/2)*s+S/2;im=np.zeros((S,S,4),np.float32);zb=np.full((S,S),-1e9);H,W=A.shape[:2]
    for t in T:
        a,b,c=q[t];d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-3:continue
        x0,y0=np.floor(q[t].min(0)).astype(int).clip(0,S-1);x1,y1=np.ceil(q[t].max(0)).astype(int).clip(0,S-1);X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;m=(u>=-.004)&(v>=-.004)&(u+v<=1.004)
        z=dep[t[0]]*(1-u-v)+dep[t[1]]*u+dep[t[2]]*v;zz=zb[y0:y1+1,x0:x1+1];m&=z>zz-1e-6
        if not m.any():continue
        tx=(1-u-v)[...,None]*uv[t[0]]+u[...,None]*uv[t[1]]+v[...,None]*uv[t[2]]
        col=cv2.remap(A,((tx[...,0]%1)*W-.5).astype(np.float32),((tx[...,1]%1)*H-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
        m&=col[...,3]>90;zz[m]=z[m];im[y0:y1+1,x0:x1+1][m]=col[m]
    n,lb,st,_=cv2.connectedComponentsWithStats((im[...,3]>60).astype(np.uint8))
    if n>2:im[lb!=1+st[1:,4].argmax()]=0
    al=im[...,3]
    if (al>60).sum()<400:return None
    im=im.clip(0,255).astype(np.uint8);im[...,3]=np.where(im[...,3]>60,255,0);ys,xs=np.nonzero(im[...,3]);return im[ys.min():ys.max()+1,xs.min():xs.max()+1]
def comps(P,T):
    _,inv=np.unique(P.round(4),axis=0,return_inverse=True);inv=inv.ravel();p=np.arange(inv.max()+1)
    def r(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for t in inv[T]:
        a=r(t[0]);p[r(t[1])]=a;p[r(t[2])]=a
    k=np.array([r(i) for i in inv[T[:,0]]]);return [T[k==j] for j in np.unique(k)]
def board(P,T):
    keep=[]
    for c in comps(P,T):
        q=P[np.unique(c)];e=np.sort(np.ptp((q-q.mean(0))@np.linalg.svd(q-q.mean(0),full_matrices=False)[2].T,0))[::-1]
        if not(e[0]>.4 and e[1]<.12):keep.append(c)
    return np.concatenate(keep) if keep else T[:0]
def outside(P,T):
    """Outer normal: the shield's flat axis; in the left hand the outer side is up (arms are stretched out), on the back it is behind."""
    q=P[np.unique(T)];n=np.linalg.svd(q-q.mean(0),full_matrices=False)[2]
    N=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);w=np.linalg.eigh(N.T@N/ max(1e-12,np.linalg.norm(N)))[1][:,2]
    c=q.mean(0);back=abs(c[0])<.45 and c[2]<-.04 and abs(w[2])>.6
    return w*np.sign((-w[2]) if back else w[1]),back
def solid(a):
    if a is None:return 1,None
    m=np.pad((a[...,3]>0).astype(np.uint8),8);c=max(cv2.findContours(m,0,2)[0],key=cv2.contourArea);h=cv2.convexHull(c);H=np.zeros_like(m);cv2.fillPoly(H,[h],1);s=m.sum()/H.sum();hole=((H-m*H)>0).astype(np.uint8)
    n,lb,st,cen=cv2.connectedComponentsWithStats(cv2.erode(hole,np.ones((7,7))))
    if n<2:return s,None
    i=1+st[1:,4].argmax();S_=st[1:,4].sum()
    if st[i,4]<.7*S_:return s,None                                                # one single notch, not two
    y,x=np.nonzero(m);dx,dy=cen[i][0]-(x.min()+x.max())/2,cen[i][1]-(y.min()+y.max())/2
    return s,(0 if dy<0 else 2) if abs(dy)>abs(dx) else (1 if dx>0 else 3)
def face(P,U,T,A,flip=False):
    T=board(P,T)
    if len(T)<4:return None
    n0,_=outside(P,T);n0=-n0 if flip else n0
    N=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);ar=np.linalg.norm(N,axis=1);t=T[(N@n0>ar*.15)&(ar>1e-9)]
    if len(t)<2:return None
    back=T[(N@n0<-ar*.15)&(ar>1e-9)]
    a=np.cross(n0,[0,1.,0]) if abs(n0[1])<.9 else np.cross(n0,[0,0,1.]);a/=np.linalg.norm(a);b=np.cross(a,n0)       # left-handed space, seen from outside: right = n x up
    xz=np.stack([P@a,P@b],1);g=np.zeros(2)
    for tr in t:
        e=np.array([U[tr[1]]-U[tr[0]],U[tr[2]]-U[tr[0]]]);h=np.array([xz[tr[1]]-xz[tr[0]],xz[tr[2]]-xz[tr[0]]])
        if abs(np.linalg.det(e))<1e-9:continue
        J=np.linalg.solve(e,h);g+=-J[1]/np.linalg.norm(J[1]+1e-9)*abs(np.linalg.det(h))
    _,(w0,h0),an=cv2.minAreaRect(xz[np.unique(t)].astype(np.float32));an=np.radians(an);x=np.array([np.cos(an),np.sin(an)]);y=np.array([-x[1],x[0]])
    up=x if w0>h0*1.12 else y if h0>w0*1.12 else g/np.linalg.norm(g) if np.linalg.norm(g)>1e-6 else np.array([0,1.])
    if up@g<0:up=-up
    r=np.array([up[1],-up[0]]);pl=np.stack([xz@r,-(xz@up)],1);im=draw(pl,P@n0,U,t,A);s,cut=solid(im)
    if s<.93 and len(back):                                              # some models have front triangles wound the wrong way: fill the holes with what lies behind
        n=len(P);j=draw(np.vstack([pl,pl]),np.concatenate([P@n0,P@n0-.01]),np.vstack([U,U]),np.vstack([t,back+n]),A);s2,c2=solid(j)
        if s2>s+.04 and s<.8:im,s,cut=j,s2,c2
    if .78<s<.93 and cut is not None:im=np.rot90(im,cut).copy()                 # crescent shields: the notch goes up
    return im
def sheet(ims,path,s=150,W=12):
    c=Image.new('RGB',(W*s,-(-len(ims)//W)*s),(247,245,240))
    for i,a in enumerate(ims):
        if a is None:continue
        m=Image.fromarray(a);m.thumbnail((s-8,s-8),Image.LANCZOS);c.paste(m,(i%W*s+4,i//W*s+4),m)
    c.save(path,quality=88)
