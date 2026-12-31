"""A shield of the mod as a drawing in one colour: rendered 1000 high from its model, the boss and the rib taken off, the paint split in ink and field in four ways."""
import draw as shield, itertools
from draw import *
H=1000
def islands(U,t):
    """Triangles joined through shared corners of the picture (one island = one piece of the paint)."""
    k=np.unique((U[t.ravel()]*4096).round().astype(int),axis=0,return_inverse=True)[1].reshape(-1,3);p=list(range(k.max()+1))
    def r(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for a,b,c in k:p[r(b)]=r(a);p[r(c)]=r(a)
    q=[r(a) for a in k[:,0]];u={v:i for i,v in enumerate(dict.fromkeys(q))};return np.array([u[v] for v in q])
def both(P,U,T,A):
    """The shield face-on, H high, which island of the paint each pixel comes from (255: none), and how far it stands out of the shield's smooth curve (128 = not)."""
    shield.S=H+8;keep=[];d0=shield.draw
    def spy(xy,dep,uv,t,a):
        im=d0(xy,dep,uv,t,a);i=islands(uv,t)%200;n=len(t);pal=np.zeros((8,1600,4),np.float32);pal[...,3]=255
        for j in range(200):pal[:,j*8:j*8+8,0]=j
        q=t.reshape(-1);w=np.zeros((3*n,2));w[:,0]=np.repeat((i*8+4)/1600,3);w[:,1]=.5;m=d0(xy[q],dep[q],w,np.arange(3*n).reshape(-1,3),pal)
        u=np.unique(t);p=xy[u];s=np.ptp(p[:,1]);c=(p.max(0)+p.min(0))/2;f=lambda p:np.stack([np.ones(len(p)),*(((p-c)/s).T),((p-c)[:,0]/s)**2,((p-c)[:,1]/s)**2,(p-c)[:,0]*(p-c)[:,1]/s/s],1)
        z=dep[u]/s;g=np.ones(len(u),bool)
        for _ in range(6):                                                          # a fit that lets go of what stands out
            k=np.linalg.lstsq(f(p[g]),z[g],rcond=None)[0];e=z-f(p)@k;g=e<max(.006,np.median(abs(e))*1.5)
            if g.sum()<8:g[:]=True;break
        ramp=np.zeros((8,1024,4),np.float32);ramp[...,3]=255;ramp[...,0]=np.arange(1024)/4
        w[:,0]=np.clip(.5+(dep[q]/s-f(xy[q])@k)*4,.01,.99);r=d0(xy[q],dep[q],w,np.arange(3*n).reshape(-1,3),ramp);keep.append((im,m,r));return im
    shield.draw=spy
    try:im=face(P,U,T,A)
    finally:shield.draw=d0
    if im is None:return None
    def fit(m):return m if m.shape==im.shape[:2] else np.rot90(m) if m.shape==im.shape[1::-1] else cv2.resize(m,im.shape[1::-1],interpolation=cv2.INTER_NEAREST)
    k=[x for x in keep if all(q is not None for q in x)][-1];return im,fit(k[1][...,0]),fit(k[2][...,0])
def cover(im,isl,out):
    """What lies on the paint: the boss, its plate and the wooden rib (their own islands in the middle, or standing out of the curve and joined to the middle)."""
    a=im[...,3]>0;h,w=a.shape;m=np.zeros((h,w),bool)
    for j in np.unique(isl[a]):
        q=(isl==j)&a;ys,xs=np.nonzero(q)
        if .002*a.sum()<q.sum()<.13*a.sum() and abs(ys.mean()-h/2)<.08*h and abs(xs.mean()-w/2)<.1*w and (np.ptp(ys)<.34*h or np.ptp(xs)<.2*w):m|=q
    b=((out>128+7)&a).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((9,9)));n,lb,st,_=cv2.connectedComponentsWithStats(b);yy,xx=np.mgrid[:h,:w];mid=(abs(yy-h/2)<.05*h)&(abs(xx-w/2)<.05*h)
    for j in set(lb[mid])-{0}:
        if st[j,4]<.2*a.sum():m|=lb==j
    return cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))>0
def smooth(im):
    f=cv2.medianBlur(im[...,:3].copy(),7);f=cv2.bilateralFilter(f,11,28,7);return cv2.bilateralFilter(f,11,22,7)
def under(b,cov,v,w,h):
    """What the boss hid stays empty, but the paint beside the thin rib goes on under it."""
    if not cov.any():return b
    yy,xx=np.mgrid[:h,:w];near=cv2.distanceTransformWithLabels((~v).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1];val=np.zeros(near.max()+1,np.uint8);val[near[v]]=b[v];fill=val[near]
    thin=cov&(np.abs(xx-w/2)<.09*w)&(np.abs(yy-h/2)>.12*h);b[cov]=0;b[thin]=fill[thin];ring=(cv2.dilate(cov.astype(np.uint8),np.ones((25,25)))>0)&v&(abs(yy-h/2)<.25*h)
    if ring.any() and b[ring].mean()>.85:b[cov&~thin]=1
    return b
def groups2(L,v,K,near):
    """The colours in groups (k-means), the groups split in two so that those that touch most and differ most fall apart (maximum cut); the smaller half is the ink."""
    h,w=v.shape;ok=v&near if (v&near).sum()>3000 else v;X=L[v];Y=L[ok];g=np.random.default_rng(0);X=np.concatenate([X[g.choice(len(X),min(len(X),8000),False)],Y[g.choice(len(Y),min(len(Y),12000),False)]]);cv2.setRNGSeed(1)
    C=list(cv2.kmeans(X,K,None,(3,40,.5),3,cv2.KMEANS_PP_CENTERS)[2])
    while len(C)>2:
        dd,i,j=min((np.linalg.norm(C[i]-C[j]),i,j) for i in range(len(C)) for j in range(i))
        if dd>18:break
        C[j]=(C[i]+C[j])/2;C.pop(i)
    K=len(C);lab=np.stack([((L-c)**2).sum(2) for c in C],-1).argmin(-1);W=np.zeros((K,K));C=np.array(C)
    for s in ((0,3),(3,0)):
        p,q=lab[:h-s[0],:w-s[1]],lab[s[0]:,s[1]:];m=v[:h-s[0],:w-s[1]]&v[s[0]:,s[1]:]&(p!=q);np.add.at(W,(p[m],q[m]),1)
    W=(W+W.T)*np.linalg.norm(C[:,None]-C[None],axis=2);S=np.array(list(itertools.product((0,1),repeat=K-1)));S=np.hstack([np.zeros((len(S),1),int),S]);s=S[((S[:,:,None]!=S[:,None,:])*W).sum((1,2)).argmax()]
    b=s[lab].astype(np.uint8);return 1-b if b[v].mean()>.5 else b
def local(L,a,v,size):
    """The ink is what differs from the usual colour round about (median of a wide window), cut at Otsu's level."""
    h,w=v.shape;k=4;q=cv2.resize(L,(w//k,h//k),interpolation=cv2.INTER_AREA);m=cv2.resize(v.astype(np.uint8),(w//k,h//k),interpolation=cv2.INTER_NEAREST);near=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1];pos=np.zeros((near.max()+1,2),int);yy,xx=np.nonzero(m);pos[near[yy,xx]]=np.stack([yy,xx],1);p=pos[near];q=q[p[...,0],p[...,1]]
    n=int(size*h/k)|1;pad=n//2;q=np.clip(q+[0,60,60],0,255).astype(np.uint8);q=cv2.copyMakeBorder(q,pad,pad,pad,pad,cv2.BORDER_REFLECT);bg=cv2.medianBlur(q,min(n,255))[pad:-pad,pad:-pad].astype(np.float32)-np.array([0,60,60],np.float32)
    d=np.sqrt(((L-cv2.resize(bg,(w,h),interpolation=cv2.INTER_LINEAR))**2).sum(2));e=np.clip(d*3,0,255).astype(np.uint8);t=cv2.threshold(e[v].reshape(-1,1),0,255,cv2.THRESH_OTSU)[0];return (e>max(t,36)).astype(np.uint8)
def variants(im,isl,out):
    a=im[...,3]>0;h,w=a.shape;cov=cover(im,isl,out)&a;v=a&~cov;L=cv2.cvtColor(smooth(im),cv2.COLOR_RGB2LAB).astype(np.float32);L[...,1:]-=128;L[...,0]*=.8;L[...,1:]*=1.4
    gx=cv2.Sobel(L,cv2.CV_32F,1,0);gy=cv2.Sobel(L,cv2.CV_32F,0,1);g=np.sqrt((gx**2+gy**2).sum(2));near=cv2.dilate(((g>90)&v).astype(np.uint8),np.ones((13,13)))>0
    m=v.astype(np.float32);F=L.copy();s=.09*h;low=cv2.GaussianBlur(L[...,0]*m,(0,0),s)/np.maximum(cv2.GaussianBlur(m,(0,0),s),1e-3);F[...,0]=L[...,0]-.8*(low-low[v].mean())
    out=[]
    for b in (groups2(L,v,7,near),groups2(F,v,7,near),local(L,a,v,.3),local(L,a,v,.14)):
        b=np.where(a,b,0).astype(np.uint8);b=clean(under(b,cov,v,w,h));b[~a]=0;out.append(b)
    return out,cov
def clean(b,least=260):
    """Without specks, of ink or of field."""
    for v in (1,0):
        n,lb,st,_=cv2.connectedComponentsWithStats((b==v).astype(np.uint8),connectivity=4);small=st[:,4]<least;small[0]=False;b=np.where(small[lb],1-v,b).astype(np.uint8)
    return b
def rings(b,a):
    """The ink's outlines as smooth curves (level line of the softened ink), in a frame H high: [[x,y..]..]"""
    k=2;s=cv2.GaussianBlur(cv2.resize(b.astype(np.float32),None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR),(0,0),5);s=np.pad(s,2);import contourpy
    out=[]
    for l in contourpy.contour_generator(z=s).lines(.5):
        ar=abs(np.dot(l[:,0],np.roll(l[:,1],1))-np.dot(l[:,1],np.roll(l[:,0],1)))/2/k/k
        if ar<160:continue
        q=cv2.approxPolyDP(((l-2)/k).astype(np.float32),.45,True)[:,0]
        if len(q)>2:out.append(q)
    return out
def paint(R,w,h=1000,s=1):
    im=np.full((int(h*s),int(w*s)),255,np.uint8);cv2.fillPoly(im,[(q*s*16).round().astype(np.int32) for q in R],0,cv2.LINE_AA,4);return im

