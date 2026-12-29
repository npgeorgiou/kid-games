"""His head (points by name, skin, landmarks) and the small geometry tools the other steps share."""
from originals import *
import json,base64,paint,mapbox_earcut
from scipy.spatial import cKDTree
import scipy.sparse as sp
from shapely.geometry import Polygon
from shapely.ops import unary_union
AXIS,TOP,BOTTOM,WIDE,HIGH=.01162,.92,.60,360,170
def isl(F):
    """triangles that share points by number (paint seams split them)"""
    import scipy.sparse as sp
    n=F.max()+1;g=sp.coo_matrix((np.ones(2*len(F)),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(n,n));c=sp.csgraph.connected_components(g,directed=False)[1][F[:,0]]
    return np.unique(c,return_inverse=True)[1]
_n=np.load('newbody.npz')
BP,BF=_n['V'],_n['F']
def spot(x,y,z):
    """the point of his head nearest to here"""
    return BP[np.linalg.norm(BP-[x,y,z],axis=1).argmin()]
NOSETOP,NOSEMID,NOSETIP=spot(0,.205,1.684),spot(0,.232,1.643),spot(0,.26,1.567)
BROW=NOSETOP[2]
CHINPT=spot(0,.227,1.442)
EYES=_n['eyes']                                                                 # middle and edge of his two painted eyes (new_head.py)
EYE,EYETOP=EYES[0][0,2],EYES[...,2].max()
EYE_P=EYES.reshape(-1,3)+[0,.0012,0];EYE_F=np.array([(q*17,q*17+1+(a+1)%16,q*17+1+a) for q in(0,1) for a in range(16)])   # two discs on his face
RING=max(spot(.106,.145,1.764)[2],spot(.078,-.04,1.768)[2])                      # where the crown begins
HEAD_F=BF[(BP[BF][:,:,2].min(1)>1.2)&(abs(BP[BF][:,:,0]).max(1)<.2)]
_h=BP[BF];_nose=((abs(BP[:,0])<.03)&(BP[:,1]>.2)&(BP[:,2]>1.562)&(BP[:,2]<BROW-.01))[BF].any(1)
_i=lambda *p:int(np.linalg.norm(BP-p,axis=1).argmin());_r=[_i(-.056,.188,1.684),_i(0,.205,1.684),_i(.056,.188,1.684),_i(.058,.217,1.558),_i(0,.224,1.558),_i(-.058,.217,1.558)]
SK=np.vstack([BF[(_h[:,:,2]>CHINPT[2]-.004).all(1)&~_nose],[(_r[0],_r[1],_r[4]),(_r[0],_r[4],_r[5]),(_r[1],_r[2],_r[3]),(_r[1],_r[3],_r[4])]])   # his skin; the nose is left out and its place closed
HEAD=np.array([0,.057,1.66])
def smooth_outline(t,cut=1.0):
    k=6;A=t[...,3];big=cv2.GaussianBlur(cv2.resize(cv2.copyMakeBorder(A,8,8,8,8,cv2.BORDER_REPLICATE),None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR),(0,0),k*.9)
    cs,hi=cv2.findContours((big>118).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);out=[];ring=lambda c:(c[:,0]+.5)/k-8
    for n,c in enumerate(cs):
        if hi[0][n][3]>=0 or len(c)<8:continue
        H=[];m=hi[0][n][2]
        while m>=0:
            if cv2.contourArea(cs[m])>40*k*k:H.append(ring(cs[m]))
            m=hi[0][m][0]
        g=Polygon(ring(c),H).buffer(0)
        if g.area>30:out.append(g.simplify(cut*t.shape[0]/256))
    return unary_union(out)
def cards(P,F,U,t,cut=.75):
    g=smooth_outline(t,cut);paint.outline=lambda q,s=0:g;paint.picture=lambda q:t
    return paint.cut(P,F,U,None)[:2]
def weld(P,F,near=2e-3):
    """points in one place become one point"""
    r=np.arange(len(P));q=cKDTree(P).query_pairs(near,output_type='ndarray')
    for a,b in q[np.lexsort((q[:,1],q[:,0]))]:r[b]=min(r[b],r[a])
    T=r[r[F]];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];T=T[np.sort(np.unique(np.sort(T,1),axis=0,return_index=True)[1])];u,j=np.unique(T,return_inverse=True);return P[u],j.reshape(-1,3)
def skin(k=10):
    W=np.array([(a/k,b/k,(k-a-b)/k) for a in range(k+1) for b in range(k+1-a)]);S=np.einsum('ab,tbc->tac',W,BP[SK]).reshape(-1,3);S=S[S[:,2]>1.47]
    S=S[np.unique(S.round(3),axis=0,return_index=True)[1]];r=np.linalg.norm(S-HEAD,axis=1);return S,r,(S-HEAD)/r[:,None]
SKIN=0xd8a080
ONE=0xb9bec6
TWO=0xb03030
CHIN,MOUTH,CY=CHINPT[2],NOSETOP[1]+.0015,.057
UPPER=1.1                                                                       # above the eyes a helmet is as much higher as his head is wider
def base(P,k):
    """the mod's face onto his: eyes on eyes, chin on chin"""
    e,c,m=k;return np.stack([P[:,0],MOUTH+(P[:,1]-m),EYE+(P[:,2]-e)*np.where(P[:,2]>e,UPPER,(EYE-CHIN)/(e-c))],1)
K=np.arange(0,8)
TH=np.linspace(0,np.pi,91)
def outline(c,th):return np.interp(abs(th),TH,c[0]) if np.ndim(c)==2 else 1+np.cos(np.multiply.outer(th,K))@c
def across(P,F,S):
    """how far out the helmet is, level with every spot of skin, along the way out from the upright axis"""
    v=S[:,:2]-[0,CY];r=np.linalg.norm(v,axis=1);u=np.c_[v/r[:,None],np.zeros(len(v))];O=np.c_[np.zeros(len(S)),np.full(len(S),CY),S[:,2]];n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    a=P[F[:,0]];e1,e2=P[F[:,1]]-a,P[F[:,2]]-a;h=np.cross(u[:,None],e2[None]);det=(h*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);s=O[:,None]-a[None];U=(h*s).sum(2)/det;q=np.cross(s,e1[None]);V=(u[:,None]*q).sum(2)/det;d=(e2[None]*q).sum(2)/det
    d=np.where((U>=-1e-6)&(V>=-1e-6)&(U+V<=1+1e-6)&(d>.02),d,np.nan);ok=np.isfinite(d).any(1);return r,np.where(ok,np.nanmax(np.where(np.isfinite(d),d,-1),1),np.nan),np.arctan2(v[:,0],v[:,1])
SKA=skin(8)[0]
SKA=SKA[SKA[:,2]<RING+.002]
def split(P,F,longest=.075):
    """edges longer than this get a point in their middle, on both sides alike"""
    P=list(P);F=[tuple(map(int,f)) for f in F]
    while True:
        E={tuple(sorted((f[i],f[(i+1)%3]))) for f in F for i in range(3)};L=[(np.linalg.norm(P[a]-P[b]),a,b) for a,b in E];l=max(L)[0]
        if l<=longest:return np.array(P),np.array(F)
        for d,a,b in L:
            if d<l-1e-4:continue
            m=len(P);P.append((P[a]+P[b])/2);N=[]
            for f in F:
                if a in f and b in f:N+=[tuple(m if v==a else v for v in f),tuple(m if v==b else v for v in f)]
                else:N.append(f)
            F=N
def dense(P,F,k=8):
    W=np.array([(a/k,b/k,(k-a-b)/k) for a in range(k+1) for b in range(k+1-a)]);return np.einsum('ab,tbc->tac',W,P[F]).reshape(-1,3)
BK=np.array([.56,.65,.75,.85,.92,.97])
def low(P,F,ref):
    """height of the lower edge of bowl and neck guard, from beside the ears (.45) to the very back (1)"""
    S=dense(P,F,14);t=(CY-S[:,1])/(CY-S[S[:,2]<BROW][:,1].min());return np.array([S[abs(t-a)<.03][:,2].min() if (abs(t-a)<.03).any() else np.nan for a in BK])-ref
def profile(P,F):
    """half width of the bowl at 9 heights from brow to top, as shares of the widest at the brow"""
    S=dense(P,F,14);S=S[S[:,2]>BROW];top=S[:,2].max();w=[]
    for h in np.linspace(.08,.92,9):
        q=S[abs(S[:,2]-BROW-h*(top-BROW))<.006];w.append(np.ptp(q[:,0])/2 if len(q) else np.nan)
    w=np.array(w);return w/w[0]
def sound(P,F):
    k=np.unique((P/2e-4).round().astype(int),axis=0,return_inverse=True)[1].ravel()[F];F2=k[(k[:,0]!=k[:,1])&(k[:,1]!=k[:,2])&(k[:,0]!=k[:,2])];e=np.sort(np.vstack([F2[:,[0,1]],F2[:,[1,2]],F2[:,[2,0]]]),1);c=np.unique(e,axis=0,return_counts=True)[1]
    n=k.max()+1;g=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n));l=sp.csgraph.connected_components(g,directed=False)[1];return len(np.unique(l[np.unique(F2)])),int(c.max())
def spots(P,F,see=None):
    from scipy import ndimage as nd
    c=0
    for a in range(0,360,30):
        for e in(-10,10,35,65):
            im=shot([(BP,HEAD_F,None,None,0xff0000,None),(P,F,None,None,0x00ff00,None)],a,e,260,.5,(0,.04,1.68),ss=1).astype(int);r=im[...,2]>im[...,1]+20;g=im[...,1]>im[...,2]+20;lab,m=nd.label(r)
            for q in range(1,m+1):
                z=lab==q;ring=nd.binary_dilation(z,iterations=2)&~z;yy,xx=np.where(z)
                if 2<z.sum()<150 and min(np.ptp(yy),np.ptp(xx))<=4 and g[ring].mean()>.97 and np.ptp(yy)<=2*np.ptp(xx)+2:       # upright slits are the ear openings between cheek and neck guard
                    c+=1
                    if see is not None:see.append((a,e,int(xx.mean()),int(yy.mean()),int(z.sum()),im.astype(np.uint8)))
    return c
