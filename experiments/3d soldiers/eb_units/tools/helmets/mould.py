"""The bowl of a helmet: the original itself, moved onto his head as ONE piece, with a clean net of squares laid on it.
1. FITTED: the whole original (bowl, guards, crests alike) goes through one even move: wider or narrower, longer or shorter, up or down, and its lower part drawn down behind. No spot is ever moved alone, so nothing can bend, dent or wave that did not in the original.
2. NET: from a point low under his chin every spot of the bowl is seen once; columns and rows go where the original bends most (the exact best choice, not by eye), and every point of the net lies on the original.
3. EDGE: the lower edge is the original's own, straightened only where it wavers by less than STRAIGHT."""
from slices import *
from crests import hit
from ladder import curls
D=np.radians;GAP,STRAIGHT,LOWC=.006,.004,1.34
from parts import FRZ
from scipy.optimize import linprog
from scipy.ndimage import grey_opening,gaussian_filter1d
BACKMIN=.062                                                                     # a back edge is at least this far below his eyes
A_=np.arange(0,181,3)
def front_edge(n):
    """height of the original's front edge and of its lowest place behind, on the mod's head"""
    R=recog_(n);P=np.vstack([p[f].reshape(-1,3) for p,f,q in R['out'] if q==0]);return P
class Fit:
    """the even move of a helmet. sx: width; yf, yb: where its front and back come; up: height above the edge"""
    def __init__(s,n):
        s.n=n;R=recog_(n);s.R=R;s.e,s.c,s.m=landmarks(n);s.sx=1.;s.up=1.;s.df=s.db=s.wf=0.;s.tried=0
        s.raw=[(p,f,q) for p,f,q in R['out']];B=[(p,f) for p,f,q in s.raw if q==0];P=[];F=[];o=0
        for p,f in B:P.append(p);F.append(f+o);o+=len(p)
        s.P0,s.F0=np.vstack(P),np.vstack(F);S=dense(s.P0,s.F0,10).reshape(-1,3);w=S[(S[:,2]>s.e-.05)&(S[:,2]<s.e+.09)];s.y1,s.y0=np.percentile(w[:,1],99),np.percentile(w[:,1],1)
        th=np.arctan2(S[:,0],S[:,1]-.05);s.over=bool(recog.by_hand('skin over a helmet',n))
        E=np.array([S[abs(abs(th)-D(a))<.05][:,2].min() if (abs(abs(th)-D(a))<.05).any() else np.nan for a in range(0,181,5)]);s.zf=float(np.nanmedian(E[1:5]));s.zb=float(np.nanmedian(E[-6:]))
        if s.over:s.zf=s.e+FRZ-EYE
        d=s.e-s.zb;s.drop=max(1.13*d+.018,BACKMIN)-d-(s.zf-s.e-(FRZ-EYE));s.zg=s.zb;s.drop=float(np.clip(s.drop,0,max(0,(EYE-NAPE)-(d+s.zf-s.e-(FRZ-EYE)))))
    def __call__(s,P):
        P=np.array(P,float);y=MOUTH+(P[:,1]-s.m);a,b=MOUTH+s.y0-s.m,MOUTH+s.y1-s.m;t=(y-a)/(b-a);y=y+s.df*t+s.db*(1-t)
        z=FRZ+(P[:,2]-s.zf)*np.where(P[:,2]>s.zf,s.up,1.);back=np.clip((b-y)/(b-a),0,1.15);zr=FRZ+(s.zg-s.zf)*back;zt=FRZ+.11;w=np.clip((zt-z)/np.maximum(zt-zr,.05),0,1.)
        return np.c_[P[:,0]*(s.sx+s.wf*np.clip(t,-.2,1.2)),y,z-s.drop*back*w**1.5]
    def face(s,P):
        """cheek and nose guards: at the edge they move with the bowl, at the chin with his face, evenly in between; so a straight sheet stays straight"""
        P=np.array(P,float);k=(FRZ-CHIN)/(s.zf-s.c);Q=P.copy();Q[:,2]=np.where(P[:,2]<s.zf,s.zf+(P[:,2]-s.zf)*k,P[:,2]);d,s.drop=s.drop,0.;R=s(Q);s.drop=d
        u=np.clip((s.zf-P[:,2])/(s.zf-s.c),0,1.2)[:,None];return np.c_[(R*(1-u)+np.c_[P[:,0]*1.02,MOUTH+(P[:,1]-s.m),R[:,2]]*u)[:,:2],R[:,2]]
    def line(s):
        """the metal's edge of a helmet with cloth below, on his head, in the 61 directions"""
        t=D(A_);return s(np.c_[np.sin(t)*.13,.069+np.cos(t)*.13,recog.Z(np.asarray(s.R['line'],float))])[:,2]
    def grow(s,X,T,last=False):
        """how much wider, longer or higher the whole must be so that his head is GAP inside of the finished net everywhere, and not more: the smallest such change, worked out exactly. True when it fits"""
        o=np.array([0,CY,1.665]);v=SKALL-o;r=np.linalg.norm(v,axis=1);u=v/r[:,None];a=X[T[:,0]];e1,e2=X[T[:,1]]-a,X[T[:,2]]-a;h=np.cross(u[:,None],e2[None]);det=(h*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);w=(o-a)[None];U=(h*w).sum(2)/det;q=np.cross(w,e1[None]);V=(u[:,None]*q).sum(2)/det;d=(e2[None]*q).sum(2)/det
        d=np.where((U>=-1e-6)&(V>=-1e-6)&(U+V<=1+1e-6)&(d>.01),d,-1);k=d.argmax(1);d=d.max(1);ok=d>0;u,r,d,k=u[ok],r[ok],d[ok],k[ok];need=r+GAP-d
        s.lack=float(need.max())
        if last or s.tried and s.lack<(.0008 if s.tried<4 else .0025):return True
        s.tried+=1;N=np.cross(e1,e2)[k];N/=np.linalg.norm(N,axis=1,keepdims=True);N*=np.sign((N*u).sum(1))[:,None];c=np.maximum((N*u).sum(1),.2);p=o+u*d[:,None];t=np.clip((p[:,1]+.11)/.32,0,1)
        G=np.c_[N[:,0]*p[:,0]/(s.sx+s.wf*t),N[:,1]*t,-N[:,1]*(1-t),N[:,2]*(p[:,2]-FRZ)/s.up,N[:,0]*p[:,0]*t/(s.sx+s.wf*t)]/c[:,None];now=np.array([s.sx,s.df,-s.db,s.up,s.wf]);lo=np.array([.95,-.012,-.025,1.,0]);hi=np.array([1.2,.06,.05,1.5,.6])
        L=linprog([.2,.8,.8,.16,.05,9],A_ub=-np.c_[G,np.ones(len(G))],b_ub=-need,bounds=[*zip(lo-now,hi-now),(0,None)]);s.sx,s.df,x,s.up,s.wf=now+L.x[:5];s.db=-x;return False
SKALL=dense(BP,HEAD_F,9).reshape(-1,3);SKALL=SKALL[(SKALL[:,2]>NAPE)&~((abs(SKALL[:,0])<.035)&(SKALL[:,1]>NOSETOP[1]+.004)&(SKALL[:,2]<BROW))]
def seen(P,F,th,ph,oy=CY,comb=False):
    """the outside of the bowl in the directions th (round) x ph (up), from low under his chin"""
    o=np.array([0,oy,LOWC]);F=F[P[F][:,:,0].max(1)>-.004];T,H=np.meshgrid(np.clip(th,D(.4),D(179.6)),np.clip(ph,-1.2,D(89.6)),indexing='ij');u=np.stack([np.sin(T)*np.cos(H),np.cos(T)*np.cos(H),np.sin(H)],-1);v=u.reshape(-1,3);r=np.concatenate([hit(P,F,o,v[i:i+2500]) for i in range(0,len(v),2500)]).reshape(T.shape)
    if comb:x=r*u[...,0];r=np.where((x<.028)&(o[2]+r*u[...,2]>BROW+.03),np.nan,r)      # what is left of a comb in the middle of the bowl
    for j in range(r.shape[1]):                                                     # a slit (where a comb was taken off) is closed from the sides, round the bowl
        k=np.isfinite(r[:,j])
        if k.any() and not k.all():
            for i in np.where(~k)[0]:
                if np.isfinite(r[i,:j]).any() and np.isfinite(r[i,j+1:]).any() or ph[j]>D(80):r[i,j]=np.interp(i,np.where(k)[0],r[k,j])
    w=np.pad(r,((3,3),(0,0)),mode='reflect');md=np.nanmedian(np.lib.stride_tricks.sliding_window_view(w,7,0),-1);n_=np.isfinite(np.lib.stride_tricks.sliding_window_view(w,7,0)).sum(-1);k=np.isfinite(r)&(n_>5)&(abs(r-md)>.012);r=np.where(k,md,r)      # hinges, rivets and torn corners, narrower than three directions, are no part of the shape
    return o+u*r[...,None]
def straight(x,y,tol):
    """places where a line may bend so that it stays within tol of the straight pieces between them"""
    def go(i,j):
        if j-i<2:return []
        e=abs(y[i+1:j]-np.interp(x[i+1:j],[x[i],x[j]],[y[i],y[j]]));k=int(e.argmax())
        return [] if e[k]<tol else go(i,i+1+k)+[i+1+k]+go(i+1+k,j)
    return [0]+go(0,len(x)-1)+[len(x)-1]
def corner_rows(L,K,lam=2e-4,k=41,bend=None):
    """every line of L (n,k,3: one direction from the top to the edge, even steps) gets K places between its ends so that straight pieces between them lie closest to it; neighbours keep theirs side by side"""
    n=len(L);T=np.linspace(0,1,k);c=np.arange(k);g=len(c);E=np.full((n,g,g),9.)
    for a in range(g):
        for b in range(a+1,g):
            i,j=c[a],c[b];t=((np.arange(i,j+1)-i)/(j-i))[None,:,None];E[:,a,b]=((L[:,i:j+1]-L[:,i:i+1]-(L[:,j:j+1]-L[:,i:i+1])*t)**2).sum((1,2))/k
    E[:,0,1:4]+=2e-5;u=T[c]
    for i in range(n):
        if bend is not None and bend[i]:x=E[i,bend[i],g-1];E[i,:,g-1]=9;E[i,bend[i],g-1]=min(x,1e-5)       # one row runs along the foot of a brim
    best=np.tile(np.linspace(0,1,K+2)[1:-1],(n,1));w=0
    for it in range(8):
        near=np.array([np.mean([best[j] for j in(i-1,i+1) if 0<=j<n],0) for i in range(n)]);V=np.full((n,g),np.inf);V[:,0]=0;bk=[]
        for q in range(K+1):
            G=w*(u[None]-near[:,q,None])**2 if q<K else np.broadcast_to(np.where(np.arange(g)==g-1,0,np.inf),(n,g));X=V[:,:,None]+E+G[:,None];j=X.argmin(1);bk.append(j);V=np.take_along_axis(X,j[:,None],1)[:,0]
        p=[np.full(n,g-1)]
        for j in bk[::-1]:p.append(j[np.arange(n),p[-1]])
        best=u[np.array(p[::-1][1:-1]).T];w=lam*(it+1)
    return round_smooth(best[...,None],2.)[...,0]
def round_smooth(Y,s,free=False):
    """rings drawn as smooth closed curves: along every ring each point is evened with its neighbours; the left half mirrors the right"""
    p=8;k=np.exp(-.5*(np.arange(-p,p+1)/s)**2);k/=k.sum();a=Y[1:p+1][::-1].copy();b=Y[-p-1:-1][::-1].copy()
    if Y.shape[-1]==3:a[...,0]*=-1;b[...,0]*=-1
    if free:a=2*Y[:1]-Y[1:p+1][::-1]
    Z=np.concatenate([a,Y,b]);return np.stack([(Z[i:i+2*p+1]*k.reshape(-1,*[1]*(Y.ndim-1))).sum(0) for i in range(len(Y))])
def even_steps(X,k=41):
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];t=np.linspace(0,l[-1],k);return np.c_[[np.interp(t,l,X[:,a]) for a in range(3)]].T
def on(L,t):
    """points of even-step lines at the shares t"""
    k=L.shape[1];return np.array([[np.interp(t_,np.linspace(0,1,k),l[:,a]) for a in range(3)] for l,t_ in zip(L,t)]).transpose(0,2,1)
def best_columns(Y,must,most=15,close=.0045,wide=9):
    """which of the directions become columns: as few as keep every point between them within close (metres) of straight; must are always there. Exact, not step by step"""
    n=len(Y);E=np.full((n,n),np.inf);M=np.zeros((n,n))
    for a in range(n):
        for b in range(a+1,min(n,a+wide+4)):
            if any(a<m<b for m in must):break
            if b-a<2 and not(a in must or b in must):continue
            t=((np.arange(a,b+1)-a)/(b-a))[:,None,None];d=np.linalg.norm(Y[a:b+1]-Y[a]-(Y[b]-Y[a])*t,axis=2);E[a,b]=(d**2).sum()+(1e-6 if b-a<=wide else 1e-3);M[a,b]=d.max()
    V=np.full((most+1,n),np.inf);V[0,0]=0;bk=np.zeros((most+1,n),int);out=None
    for q in range(1,most+1):
        X=V[q-1][:,None]+E;bk[q]=X.argmin(0);V[q]=X.min(0)
        if not np.isfinite(V[q,-1]):continue
        p=[n-1]
        for r in range(q,0,-1):p.append(int(bk[r][p[-1]]))
        out=p[::-1]
        if max(M[a,b] for a,b in zip(out,out[1:]))<close:break
    return out
class Net:
    """the bowl as profiles in 61 directions, each from the top to the edge"""
    def __init__(s,fit,zc=None,oy=None,both=True):
        s.fit=fit;s.zc=zc;P=fit(fit.P0);F=fit.F0;T=None
        if zc:P,F=split(P,F,.02);F=F[P[F][:,:,2].max(1)<zc+.012]
        P,F=(np.vstack([P,P*[-1,1,1]]),np.vstack([F,F[:,::-1]+len(P)])) if both else (P,F);s.th=D(A_);ph=D(np.arange(0,90.1,.6));D_=dense(P,F,6).reshape(-1,3);zt_=D_[:,2].max();pt=D_[D_[:,2]>zt_-.006];s.oy=float(np.clip((pt[:,1].min()+pt[:,1].max())/2,CY-.075,CY+.075)) if not zc else CY
        if oy is not None:s.oy=oy
        s.X=seen(P,F,s.th,ph,s.oy,s.fit.R['ridge']);n=len(A_)
        ok=np.isfinite(s.X[...,0]);s.ph=ph;e=np.zeros(n)
        for i in range(n):
            k=np.where(ok[i])[0]
            if not len(k):e[i]=np.nan;continue
            for a in range(3):s.X[i,:,a]=np.interp(ph,ph[k],s.X[i,k,a])
            e[i]=ph[k[0]]
        k=np.isfinite(e);e=np.interp(np.arange(n),np.where(k)[0],e[k]);w_=9;l_=grey_opening(np.r_[e[12:0:-1],e],w_);w_=w_//2;old=e.copy();e[:w_]=np.minimum(e[:w_],l_[12:12+w_])
        for i in range(w_):                                                          # and is closed with what stands beside it
            for q in np.where((ph>=e[i]-D(1))&(ph<old[i]))[0]:
                j=next((j for j in range(i+1,n) if old[j]<=ph[q]),None)
                if j is not None:rr=np.hypot(s.X[j,q,0],s.X[j,q,1]-s.oy);s.X[i,q]=[rr*np.sin(s.th[i]),s.oy+rr*np.cos(s.th[i]),s.X[j,q,2]]
        s.edge0=e.copy();                    # a slot in the middle of the front is no edge
        s.edge=smooth(grey_opening(e,9,mode='nearest') if recog.by_hand('skirt',fit.n) else e);z=s.at(np.arange(n),s.edge)[:,2];s.jump=None;best=.032
        for i in range(8,46):                                                      # the edge drops within a few degrees: a wall that hangs down behind the ear or beside the face
            w_=3 if i<22 else 4;d=z[i]-z[min(i+w_,n-1)]
            if d>max(best,.042*(i<22)) and d>.55*(z[max(i-6,0)]-z[i+w_:min(i+9,n)].min()):best=d;s.jump=i+w_//2
        if not fit.R.get('whole') and not fit.R.get('flares') and not recog.by_hand('skin',fit.n) and both:      # an edge read off the paint trembles: drawn again as even lines, corners kept
            for a,b in ((0,s.jump),(s.jump,n)) if s.jump else ((0,n),):
                if b-a>5:s.edge[a:b]=gaussian_filter1d(s.edge[a:b],1.8,mode='nearest')
            z=s.at(np.arange(n),s.edge)[:,2]
        if s.jump is None:
            for a,b in fit.R.get('flares') or ():                                      # a neck guard of its own begins behind the ear
                if 60<a<125 and b>165:s.jump=int(round(a/3))+1
        s.z=z
    def at(s,i,p):
        """points of the profiles i at the heights p (angles)"""
        i=np.atleast_1d(i);p=np.atleast_1d(p);return np.array([[np.interp(q,s.ph,s.X[k,:,a]) for a in range(3)] for k,q in zip(i,p)])
    def nearest(s,a):
        """the direction (0..60) whose edge lies at the angle a round his head"""
        X=s.at(np.arange(len(s.X)),s.edge);return int(abs(np.arctan2(X[:,0],X[:,1]-CY)-a)[1:-1].argmin())+1
    def angle_at(s,z):
        """how high (as an angle) the profile crosses the heights z, coming from the top"""
        z=np.broadcast_to(z,len(s.X));r=[]
        for i in range(len(s.X)):k=np.where((s.X[i,:,2]<z[i])&(s.ph>=s.edge[i]))[0];r.append(s.ph[k[-1]] if len(k) else s.edge[i])
        return smooth(np.array(r))
    def line(s,i,lo,hi=None):
        """the profile from the top (or hi) down to lo"""
        hi=s.ph[-1] if hi is None else hi;q=np.r_[hi,s.ph[(s.ph<hi)&(s.ph>lo)][::-1],lo];X=s.at(np.full(len(q),i),q)
        if s.zc:k=np.where(X[:,2]>s.zc)[0];X=X if not len(k) or hi<s.ph[-1] else X[k[-1]+1:]
        return X
def smooth(v):
    w=np.pad(v,2,mode='reflect');return np.median(np.lib.stride_tricks.sliding_window_view(w,5),1)
if __name__=='__main__':
    im=[]
    for a in sys.argv[2:]:
        n=int(a)-1;f=Fit(n);N=Net(f);c=np.full((220,900,3),255,np.uint8);print(n+1,'zf',round(f.zf-f.e,3),'back',round(f.zb-f.e,3),'drop',round(f.drop,3),'y',round(f.y0,3),round(f.y1,3),'jump',N.jump)
        for j,i in enumerate((0,10,20,30,40,50,60)):
            X=N.X[i];k=N.ph>=N.edge[i];r=np.hypot(X[:,0],X[:,1]-CY);q=np.c_[r*600+j*128+5,(1.95-X[:,2])*420].astype(np.int32);cv2.polylines(c,[q[k]],False,(0,0,0),1,16)
            hz=np.arange(1.46,1.80,.01);H=across(BP,SK,np.c_[np.full(len(hz),np.sin(N.th[i]+.01)*.1),np.full(len(hz),np.cos(N.th[i]+.01)*.1+CY),hz])[1];cv2.polylines(c,[np.c_[H*600+j*128+5,(1.95-hz)*420][np.isfinite(H)].astype(np.int32)],False,(120,150,230),1,16)
        cv2.putText(c,str(n+1),(850,30),0,.8,(0,0,255),2);im.append(c)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(im[i:i+2]) for i in range(0,len(im)//2*2,2)]))
