"""Finds, from the mod's paint and shape alone, where a helmet ends on its head: one line per direction, face to back."""
from originals import *
AXIS,TOP,BOTTOM=.01162,.92,.60;HI,WI=170,91                                      # rows as in the traced edges; one column every 2 degrees, face to back
def unroll(P,F,U,t):
    """the outside of the head rolled out: colour (both halves), how far out, which part; nan where nothing is"""
    p=(P-[0,.052,1.663-.735*1.46])/1.46;H,W=t.shape[:2];rgb=np.zeros((2,HI,WI,3));R=np.full((2,HI,WI),-1.);I=np.full((2,HI,WI),-1);N=np.zeros((2,HI,WI))
    n=24;W3=np.array([(a,b,n-a-b) for a in range(n+1) for b in range(n+1-a)])/n
    prt=parts(P,F);lab=np.concatenate([np.full(len(q),k) for k,q in enumerate(prt)]);G=np.vstack(prt)
    T=p[G];S=np.einsum('ab,tbc->tac',W3,T);UV=np.einsum('ab,tbc->tac',W3,U[G]);px=(np.floor(UV[...,1]*H).astype(int)%H,np.floor(UV[...,0]*W).astype(int)%W);c=t[px];ok=c[...,3]>110
    nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
    th=np.degrees(np.arctan2(S[...,0],S[...,1]-AXIS));r=np.hypot(S[...,0],S[...,1]-AXIS);y=np.round((TOP-S[...,2])/(TOP-BOTTOM)*HI).astype(int);x=np.round(abs(th)/2).astype(int);s=(th<0).astype(int);k=np.repeat(lab[:,None],S.shape[1],1)
    m=ok&(y>=0)&(y<HI);o=np.argsort(r[m]);a=(s[m][o],y[m][o],x[m][o]);rgb[a]=c[m][o][:,:3];R[a]=r[m][o];I[a]=k[m][o];N[a]=np.repeat(nn[:,2:3],S.shape[1],1)[m][o]
    return rgb,R,I,N,prt
def traced(n):
    e=np.array(HE.EDGE[NAMES[n][1]],float);return np.interp(180+np.arange(WI)*2,e[:,0],e[:,1])
from scipy import ndimage as nd
def features(D):
    """what a place on the rolled-out head looks like, next to the bowl above it and the face"""
    rgb,R,I,N=D;out=[]
    for h in(0,1):
        ok=R[h]>0;ix=nd.distance_transform_edt(~ok,return_distances=True,return_indices=True);far,(a,b)=ix;C=cv2.cvtColor(rgb[h][a,b].astype(np.uint8),cv2.COLOR_RGB2LAB).astype(float);r=R[h][a,b];nz=N[h][a,b];C=nd.median_filter(C,(3,3,1))
        has=far<3;M=[C[...,0],C[...,1],C[...,2]];bowl=C[52:74];mu=bowl.reshape(-1,3).mean(0);cb=nd.uniform_filter(C,(1,15,1));near=np.repeat(np.median(C[55:78],axis=0,keepdims=True),HI,0)
        face=C[112:145,3:26].reshape(-1,3);fm=np.median(face,0);iv=np.linalg.inv(np.cov(bowl.reshape(-1,3).T)+20*np.eye(3));fv=np.linalg.inv(np.cov(face.T)+20*np.eye(3))
        md=lambda X,m,v:np.sqrt(np.einsum('...i,ij,...j',X-m,v,X-m))
        db,df=md(C,mu,iv),md(C,fm,fv);dn=np.abs(C-near)
        G=[]
        for w in(3,7,13):
            up=nd.uniform_filter1d(C,w,axis=0,origin=(w//2));dn_=nd.uniform_filter1d(C,w,axis=0,origin=-(w//2));G+=[dn_[...,0]-up[...,0],np.linalg.norm(dn_[...,1:]-up[...,1:],axis=2)]
            ru=nd.uniform_filter1d(r,w,axis=0,origin=(w//2));rd=nd.uniform_filter1d(r,w,axis=0,origin=-(w//2));G+=[rd-ru,md(up,mu,iv)-md(dn_,mu,iv),md(up,fm,fv)-md(dn_,fm,fv)]
        ed=nd.gaussian_filter(np.abs(nd.sobel(C[...,0],axis=0)),1);isl0=(I[h][a,b]==0).astype(float);yy,xx=np.mgrid[:HI,:WI]
        cum=np.cumsum(db*has,0)/np.maximum(np.cumsum(has,0),1);tex_=nd.generic_filter if 0 else np.sqrt(np.maximum(nd.uniform_filter(C[...,0]**2,5)-nd.uniform_filter(C[...,0],5)**2,0))
        F=np.stack(M+[db,df,dn[...,0],np.linalg.norm(dn[...,1:],axis=2),r,r-r[70][None],nz,isl0,ed,tex_,yy,xx,cum,nd.uniform_filter(db,(5,9)),nd.uniform_filter(df,(5,9))]+G,-1);out.append((F,has))
    return out
def path(L,edge,smooth=.5,cap=9.):
    """the best line from face to back: helmet above it, not helmet below; it may jump, but every jump has the same capped price"""
    up=np.cumsum(L,0);tot=up[-1];E=-(2*up-tot)-edge;V=E[:,0].copy();B=[];y=np.arange(HI);J=np.minimum(smooth*abs(y[:,None]-y[None]),cap)
    for x in range(1,WI):
        T=V[None]+J;k=T.argmin(1);B.append(k);V=T[y,k]+E[:,x]
    s=[int(V.argmin())]
    for k in B[::-1]:s.append(int(k[s[-1]]))
    return np.array(s[::-1])
def all_unrolled():
    """every head rolled out; kept in the work folder (150 MB)"""
    import pickle
    if not os.path.exists('unroll.pkl'):pickle.dump({n:unroll(*original(n))[:4] for n in range(len(NAMES))},open('unroll.pkl','wb'))
    return pickle.load(open('unroll.pkl','rb'))
