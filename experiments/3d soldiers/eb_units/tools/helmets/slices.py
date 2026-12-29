"""The original helmets cut into slices, to see what the half sphere has to follow."""
from common import *
FIVE=[2,20,31,39,96]                                                             # the ones he judged first; check.py tests these
BACKDOWN,NAPE=(1.5,.03),1.468                                                   # his head is longer than the mod's: behind the ears an edge goes 1.5 times as far below the eyes and 3 cm more, down to his nape at most
def deeper(P,k=None):
    P=P.copy();t=np.clip((.06-P[:,1])/.15,0,1);d=np.clip(EYE-P[:,2],0,None);most=d[P[:,1]<0].max() if (P[:,1]<0).any() else 0
    if k is None:q=np.clip((EYE-NAPE-BACKDOWN[1])/max(most,1e-6),1.,BACKDOWN[0]);k=deeper.k=(q,float(np.clip(EYE-NAPE-most*q,0,BACKDOWN[1])))
    P[:,2]-=((k[0]-1)*d+k[1]*np.clip(d/.03,0,1))*t;return P
import recognise as recog
_G={}
FACE_MARKS=1.657,1.465,.228,1.599                                                # eyes, chin, mouth, nose tip of the mod's face: it is one and the same face on every head
def landmarks(n,shift=0.):
    """the mod's face on this head: always the same one, moved up or down as its nose says"""
    b,c,m,z=FACE_MARKS;q=recog_(n)['nose'];d=0. if q is None else float(np.clip(q[2]-z,-.045,.045));d=0. if q is not None and q[1]>.3 else d;return b+d-shift/UPPER,c+d,(m if q is None or not .22<q[1]<.29 else q[1]-.024)
def recog_(n):
    if n>=1000 and n not in _G:_G[n]=dict(recog.pieces_of(recog.PLAIN),out=recog.pieces_of(recog.PLAIN)['out'][:1]+[x for x in recog.pieces_of(n-1000,True)['out'] if x[2]])      # n+1000: the helmet under the animal hide of n
    if n not in _G:_G[n]=recog.pieces_of(n)
    return _G[n]
def source(n,shift=0.):
    R=recog_(n);k=landmarks(n,shift);B=[(p,f) for p,f,q in R['out'] if q==0];P=[];F=[];o=0
    for p,f in B:P.append(p);F.append(f+o);o+=len(p)
    return deeper(base(np.vstack(P),k)),np.vstack(F),[(base(p,k),f,q) for p,f,q in R['out'] if q]
def no_return(X):
    """what turns up again under the edge is not seen"""
    i=int(X[:,1].argmin());return X[:i+1] if i>2 and X[-1,1]>X[i,1]+.008 and X[i:,0].max()<X[:i+1,0].max()+.003 else X
def slice_(P,F,th,cy):
    """the helmet's outline in the direction th: the bowl's, then what carries on from its edge (guards, brims, peaks that are pieces of their own)"""
    C=chains(P,F,th,cy);C=[c for c in C if len(c)>1];C.sort(key=lambda c:-c[:,1].max());big=[c for c in C if np.ptp(c[:,1])>.06 and c[0,0]<.03] or [c for c in C if np.ptp(c[:,1])>.06];big.sort(key=lambda c:(-round(c[0,1]/.012),-c[-1,0]));X=big[0] if big else max(C,key=lambda c:np.ptp(c[:,1]));rest=[c for c in C if c is not X]
    X=no_return(X)
    slice_.joint=None
    for _ in range(3):
        best=None
        for c in rest:
            Y=at(c,.004)
            if np.linalg.norm(Y[0]-X[-1])>np.linalg.norm(Y[-1]-X[-1]):Y=Y[::-1]
            d=np.linalg.norm(Y-X[-1],axis=1);i=int(d.argmin());Y=Y[i+1:]
            if not len(Y):continue
            lip=int(Y[:,0].argmax())
            if Y[lip,0]>Y[-1,0]+.012 and Y[lip,0]>X[-1,0]+.012:Y=Y[:lip+1]                        # it ends at the lip: what folds back in under it is not seen
            if d[i]<.05 and len(Y)>1 and Y[-1,0]>X[-1,0]-.022 and (Y[-1,1]<X[-1,1]-.006 or Y[-1,0]>X[-1,0]+.01):
                if best is None or d[i]<best[0]:best=(d[i],plain_(Y),c)
        if best is None:break
        slice_.joint=X[-1].copy() if slice_.joint is None else slice_.joint;X=np.vstack([X,best[1]]);rest=[c for c in rest if c is not best[2]]
    return no_return(X)
def plain_(X,tol=.0015):
    if len(X)<3:return X
    a,b=X[0],X[-1];d=(b-a)/(np.linalg.norm(b-a)+1e-12);e=abs((X[:,0]-a[0])*d[1]-(X[:,1]-a[1])*d[0]);i=e.argmax();return X[[0,-1]] if e[i]<tol else np.vstack([plain_(X[:i+1],tol)[:-1],plain_(X[i:],tol)])
def at(X,step):
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];t=np.linspace(0,l[-1],max(3,int(l[-1]/step)));return np.c_[np.interp(t,l,X[:,0]),np.interp(t,l,X[:,1])]
def chains(P,F,th,cy):
    """the helmet's outline in the direction th (0 = face, 180 = back) from the upright axis at y=cy: (out, up) from the top to the edge"""
    th+=.0021;d=np.array([np.sin(th),np.cos(th)]);nrm=np.array([np.cos(th),-np.sin(th)]);xy=P[:,:2]-[0,cy];h=xy@nrm;r=xy@d;pt={};nb={}
    for f in F:
        c=[]
        for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):
            if (h[a]>0)!=(h[b]>0):
                k=(min(a,b),max(a,b));t=h[k[0]]/(h[k[0]]-h[k[1]]);pt[k]=(r[k[0]]+(r[k[1]]-r[k[0]])*t,P[k[0],2]+(P[k[1],2]-P[k[0],2])*t);c.append(k)
        if len(c)==2:nb.setdefault(c[0],[]).append(c[1]);nb.setdefault(c[1],[]).append(c[0])
    out=[];seen=set()
    for s in nb:
        if len(nb[s])!=1 or s in seen:continue
        L=[s];p=None;c=s
        while True:
            q=[x for x in nb[c] if x!=p and x not in L]
            if not q:break
            up=[k for k in q if pt[k][1]>=pt[c][1]-.004];p,c=c,(max(up,key=lambda k:abs(pt[k][0])) if up else max(q,key=lambda k:pt[k][1]));L.append(c)                       # where sheets meet, on over the top
        seen|={L[0],L[-1]};X=np.array([pt[k] for k in L])
        if X[0,0]<X[-1,0]:X=X[::-1]
        if X[0,0]<=0:continue                                                   # on the other side of the head
        i=np.where(X[:,0]<=0)[0]
        if len(i):i=i[0];a,b=X[i-1],X[i];t=a[0]/(a[0]-b[0]);X=np.vstack([X[:i],[0,a[1]+(b[1]-a[1])*t]])
        out.append(X[::-1])
    return out
if __name__=='__main__':
    S=300;im=[]
    for n in FIVE:
        P,F,o=source(n);ya=P[P[:,2].argmax(),1];row=[]
        for a in(0,30,55,90,128,155,180):
            c=np.full((S,S,3),255,np.uint8);X=slice_(P,F,np.radians(a),.06);q=lambda X:np.c_[X[:,0]*900+30,S-(X[:,1]-1.44)*620].astype(int)
            hz=np.arange(1.46,1.79,.01);H=across(BP,SK,np.c_[np.full(len(hz),np.sin(np.radians(a))*.1),np.full(len(hz),np.cos(np.radians(a))*.1+CY),hz])[1];cv2.polylines(c,[q(np.c_[H,hz][np.isfinite(H)])],False,(120,150,230),2);cv2.polylines(c,[q(X)],False,(60,60,60),1,16)
            for p in q(X):cv2.circle(c,tuple(int(v) for v in p),3,(200,60,0),-1)
            cv2.putText(c,f'{NAMES[n][0][:9]} {a}',(5,14),0,.45,(0,0,0),1);row.append(c)
        im.append(np.hstack(row));print(NAMES[n][0],'top at',P[P[:,2].argmax()].round(3))
    cv2.imwrite('sl.png',np.vstack(im))
