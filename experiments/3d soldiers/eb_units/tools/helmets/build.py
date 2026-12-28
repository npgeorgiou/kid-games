"""Helmets as a half sphere of columns and rows.
1. SLICES: per column the original's outline from top to rim; the rows go where it bends.
2. BAND: per column the outline is moved in or out until it sits BAND off his head; the move fades to the top, where the original's shape stays.
3. EXTRUDED from the rim, sharing its points: neck guard, brim, cheek guards (on his face), nose guard (down his nose)."""
from slices import *
from itertools import combinations
from ladder import *
BAND,TOUCH,CHEEK,NOSE=.009,.0075,.0055,.007
LVL=np.arange(1.40,1.80,.004)
def headr(th,z):
    """how far his skin is from the axis, in direction th at height z (nan above his crown)"""
    th,z=np.broadcast_arrays(np.atleast_1d(np.asarray(th,float)),np.atleast_1d(np.asarray(z,float)));return across(BP,SK,np.c_[np.sin(th)*.1,np.cos(th)*.1+CY,np.clip(z,CHIN+.007,9)])[1]
_c=np.array(sorted([spot(.101,.202,1.456),spot(.121,.186,1.533),spot(.137,.152,1.663),spot(.109,.14,1.745)],key=lambda p:p[2]));_a=np.arctan2(_c[:,0],_c[:,1]-CY)
CORNER=lambda z:np.interp(z,_c[:,2],_a)                                        # the front corner of his head at every height
_b=spot(.137,-.052,1.663);BACK=np.arctan2(_b[0],_b[1]-CY);FRONT=float(CORNER(BROW))
D=np.radians
CURLY,LONGER=np.radians(48),1.2;BRIM,GUARD,CREST=1.8,.02,2.                                                  # cartoon look: brims this much longer, the lower edge of a hanging neck guard this far out, thin crests this much thicker
def at_arc(X,t):
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];return np.c_[np.interp(t*l[-1],l,X[:,0]),np.interp(t*l[-1],l,X[:,1])]
def plain(X,tol=.0025):
    """the outline without points that lie on a straight piece"""
    if len(X)<3:return X
    a,b=X[0],X[-1];d=(b-a)/(np.linalg.norm(b-a)+1e-12);e=abs((X[:,0]-a[0])*d[1]-(X[:,1]-a[1])*d[0]);i=e.argmax()
    return X[[0,-1]] if e[i]<tol else np.vstack([plain(X[:i+1],tol)[:-1],plain(X[i:],tol)])
def cut_brim(X):
    """(wall from the top down, brim beyond it or None): the brim starts where the outline, going down, turns outward again"""
    X=plain(X);i=len(X)-1;sl=lambda k:np.arctan2(X[k][0]-X[k-1][0],abs(X[k][1]-X[k-1][1]))      # 0 = straight down, 90 = straight out
    while i>1 and X[i-1,1]<BROW+.05:
        up=[sl(k) for k in range(max(1,i-3),i) if X[k-1,1]<BROW+.09]
        if sl(i)>D(37) and (not up or sl(i)>D(52) or min(up)<sl(i)-D(12)) or (sl(i)>D(24) and up and min(up)<sl(i)-D(18)):i-=1
        else:break
    if i==len(X)-1 and i>1 and X[i-1,1]<BROW+.05 and flare(X)>.018 and sl(i)>sl(i-1)+D(6):i-=1                 # a gentle one, like the Greek General's front plate
    d=X[-1]-X[i];return (X[:i+1],d) if i<len(X)-1 and np.hypot(*d)>.012 else (X,None)
def flare(X):
    """how far the edge stands out from the narrowest place in the 4.5 cm above it"""
    Y=at_arc(X,np.linspace(0,1,200));return X[-1,0]-Y[(Y[:,1]<X[-1,1]+.045)&(np.arange(200)>90)][:,0].min()
def bend_rows(Xs,k):
    """the k shares of the way down at which straight pieces between them lie closest to all outlines"""
    g=np.linspace(0,1,17);T=np.linspace(0,1,49);best=None
    A=[at_arc(X,T) for X in Xs]
    for c in combinations(range(2,16),k):
        t=np.r_[0,g[list(c)],1];e=0
        for X,a in zip(Xs,A):
            q=at_arc(X,t);y=np.c_[np.interp(T,t,q[:,0]),np.interp(T,t,q[:,1])];e+=((y-a)**2).sum()
        e*=1+.15*np.ptp(np.diff(t))
        if best is None or e<best[0]:best=(e,t)
    return best[1]
DBG=False;EVEN=.7                                                                         # the narrowest place of a brim against its widest
def runs_of(I,G):
    """neighbouring columns with a brim, front edge and neck guard apart"""
    R=[]
    for i in I:
        if R and R[-1][-1]==i-1 and G[i]==G[i-1]:R[-1].append(i)
        else:R.append([i])
    return R
class Mesh:
    def __init__(s):s.P=[];s.F=[];s.G=[];s.diag=set()
    def pt(s,p):s.P.append(np.asarray(p,float));return len(s.P)-1
    def tri(s,a,b,c,g):
        if len({a,b,c})==3:s.F.append((a,b,c));s.G.append(g)
    def quad(s,a,b,c,d,g):
        """a b on top, d c below; all diagonals run the same way, mirrored on the other half"""
        P=s.P
        if P[a][0]+P[b][0]+P[c][0]+P[d][0]>=0:s.tri(a,b,c,g);s.tri(a,c,d,g);s.diag.add((min(a,c),max(a,c)))
        else:s.tri(a,b,d,g);s.tri(b,c,d,g);s.diag.add((min(b,d),max(b,d)))
    def stitch(s,A,aa,B,bb,g):
        """two rings with other numbers of points; aa, bb: their angles, rising, one turn"""
        i=j=0;n,m=len(A),len(B)
        while i<n or j<m:
            x=aa[i+1] if i+1<n else aa[0]+2*np.pi;y=bb[j+1] if j+1<m else bb[0]+2*np.pi
            if j>=m or (i<n and x<=y):s.tri(A[i],A[(i+1)%n],B[j%m],g);i+=1
            else:s.tri(A[i%n],B[(j+1)%m],B[j],g);j+=1
def cheeks_of(o):
    """the right cheek guard rolled out flat (direction round the axis x .13, height): its front side and its back side, both from the top down, and the height where it is cut"""
    R=[(P,F) for P,F,q in o if q==1 and P[:,0].mean()>0]
    if not R:return None
    P=np.vstack([p for p,_ in R]);k=0;F=[]
    for p,f in R:F.append(f+k);k+=len(p)
    U=np.c_[np.arctan2(P[:,0],P[:,1]-CY)*.13,P[:,2]];C=outline(U,np.vstack(F))[0];top=C[:,1].max();hi=C[C[:,1]>top-.03];mid=np.median(hi[:,0])
    f=int((C[:,1]-1.2*C[:,0]-9*(C[:,1]<top-.045)).argmax());b=int((C[:,1]+1.2*C[:,0]-9*(C[:,1]<top-.06)).argmax());lo=int((C[:,1]+.25*C[:,0]).argmin())
    n=len(C);way=lambda i,j,d:C[[(i+d*k)%n for k in range((d*(j-i))%n+1)]]
    d=1 if (lo-f)%n<(b-f)%n else -1
    return way(f,lo,d),way(b,lo,-d)
def sphere(n):
    P0,F0,o=source(n);stretch=deeper.k;ck=cheeks_of(o);zc_,_=curls(P0,F0,BROW);ridge=recog_(n)['ridge'];stem=recog_(n)['stem'];stem=None if stem is None else float(base(np.array([[0,0,stem]]),landmarks(n))[0,2]);curl=(P0[abs(P0[:,2]-zc_)<.02,1].max()+.005,zc_) if zc_ else None
    # the axis leans from his head's middle to the helmet's own top
    zt=curl[1] if curl else P0[:,2].max();DS=dense(P0,F0,14)
    if curl:DS=DS[DS[:,1]<curl[0]]
    zs=np.r_[RING-.015,BROW+(zt-BROW)*np.array([.68,.85,.96])];mid=lambda z:(lambda q:(q[:,1].max()+q[:,1].min())/2)(DS[abs(DS[:,2]-z)<.007])
    if curl:zs=np.array([RING-.015,zt])
    cs=[CY]+[mid(z) for z in zs[1:]]
    if ridge:cs=[CY]+[CY+(mid(BROW+.6*(zt-BROW))-CY)]*(len(zs)-1)
    lean=lambda z:np.interp(z,zs,cs)-CY;Q=P0.copy()
    # the slices need straight edges between the levels of the axis: long triangles are halved first
    Qs,Fs=split(P0,F0,.05);Q=Qs.copy();Q[:,1]-=lean(Qs[:,2])
    def outline_(th):
        X=slice_(Q,Fs,np.clip(th,D(7),D(173)),CY);outline_.joint=slice_.joint
        if stem:
            k=X[:,1]<=stem
            if k.any() and not k.all():X=np.vstack([[0,stem],X[k][X[k][:,0]>.012]])
        if ridge:k=X[:,0]>.036;X=X[k];a=X[min(4,len(X)-1)] ;X=np.vstack([[0,X[0,1]+.006],X])
        if curl:
            i=np.where(X[:,1]>curl[1])[0]
            if len(i):i=i[-1];a,b=X[i],X[i+1];t=(a[1]-curl[1])/(a[1]-b[1]);X=np.vstack([a+(b-a)*t,X[i+1:]])
        return X
    # where the bowl's edge drops to the neck guard
    A=D(np.arange(62,150,3));E=np.array([cut_brim(outline_(a))[0][-1,1] for a in A]);j=np.diff(E);jump=None
    if j.min()<-.04:
        i=j.argmin();lo,hi=A[i],A[i+1]
        for _ in range(7):
            m=(lo+hi)/2
            if cut_brim(outline_(m))[0][-1,1]>E[i]-.03:lo=m
            else:hi=m
        jump=hi+D(1)
    col=[0,None,FRONT,D(90),BACK,(BACK+np.pi)/2,np.pi];col[1]=D(30)
    if ck is not None:col[1],col[3]=np.clip(ck[0][0,0]/.13,D(24),D(44)),np.clip(ck[1][0,0]/.13,D(70),D(92))
    if jump and jump>D(124):jump=None                                              # so far back it is no neck guard of its own
    if jump:
        if abs(jump-col[3])<D(9):jump=col[3]=max(jump,col[3])
        else:col.insert(4,jump)
    H=np.array(col);X=[];JO=[]
    for a in H:X.append(outline_(a));JO.append(outline_.joint)
    W=[];BR=[];GU=[];pre=[i for i,a in enumerate(H) if not jump or a<jump-1e-6]
    ends={}
    seam=[i for i in range(len(H)) if JO[i] is not None and any(a-4<=np.degrees(H[i])<=b+4 for a,b in recog_(n)['flares'])];inr=[i for i in range(len(H)) if any(a-4<=np.degrees(H[i])<=b+4 for a,b in recog_(n)['flares'])];bent=sum(cut_brim(X[i])[1] is not None for i in inr)
    if len(seam)<len(inr)-1 or bent>=len(inr)*.6:JO=[None]*len(H)                  # only when the guard shows no crease of its own, and then on all its columns
    for i,x in enumerate(X):
        w,b=cut_brim(x)
        if JO[i] is not None and any(a-4<=np.degrees(H[i])<=b+4 for a,b in recog_(n)['flares']):                                                       # a guard or brim that is a piece of its own is bent off right where it begins
            y=plain(x);k=int(np.linalg.norm(y-JO[i],axis=1).argmin())
            if np.linalg.norm(y[k]-JO[i])>.012:q=np.where(x[:,1]>=JO[i][1]-1e-6)[0];y=np.vstack([plain(x[:q[-1]+1]) if len(q)>1 else y[:1],x[-1]]);k=len(y)-2
            d=y[-1]-y[k]
            if 0<k<len(y)-1 and np.hypot(*d)>.015 and d[0]>.012 and y[k,1]<BROW+.05:w,b=y[:k+1],d
        W.append(w);BR.append(b)
    G=[bool(jump) and i not in pre for i in range(len(H))];end=[plain(x)[-1] for x in X];FL=[flare(x) for x in X]
    for g in(False,True):
        I=[i for i in range(len(H)) if G[i]==g];B_=[i for i in I if BR[i] is not None]
        if not B_:continue
        yb=np.array([W[i][-1,0]*np.cos(H[i]) for i in B_]);zb_=np.array([W[i][-1,1] for i in B_]);runs=max(B_)-min(B_)+1;allround=min(B_)<=1 and max(B_)>=len(H)-2
        line=np.polyfit(yb,zb_,1) if len(B_)>2 and np.ptp(yb)>.05 else [0,zb_.max()]
        for i in I:
            if i not in B_ and not allround and not (min(B_)-1<=i<=max(B_)+1 and i in(0,len(H)-1)) and not min(B_)<i<max(B_):continue
            w=plain(X[i]);zc=np.polyval(line,.16*np.cos(H[i]))
            for _ in range(4):
                if not w[-1,1]<zc<w[0,1]:break
                m=np.where((w[:,1]<zc)&(np.arange(len(w))>0))[0][0];a,b=w[m-1],w[m];c=a+(b-a)*(a[1]-zc)/(a[1]-b[1]);zc=np.polyval(line,c[0]*np.cos(H[i]))
            else:
                d=w[-1]-c;W[i]=np.vstack([w[:m],c]);BR[i]=d if np.hypot(*d)>.006 else None
    if jump:                                                                        # the front edge line goes on round the back; what hangs below it is the neck guard
        y=np.array([W[i][-1,0]*np.cos(H[i]) for i in pre[1:]]);z=np.array([W[i][-1,1] for i in pre[1:]]);k=np.polyfit(y,z,1)
    for i,w in enumerate(W):
        g=None
        if jump and i not in pre:
            zr=max(np.polyval(k,.15*np.cos(H[i])),w[-1,1]+.03);m=np.where(w[:,1]<zr)[0][0];a,b=w[m-1],w[m];c=a+(b-a)*(a[1]-zr)/(a[1]-b[1]);g=np.vstack([c,w[m:]]);W[i]=np.vstack([w[:m],c])
        GU.append(g)
    I=[i for i in range(len(H)) if GU[i] is not None]
    if len(I)>2:
        e=np.array([GU[i][-1,1] for i in I]);x=np.cos(H[I]);k=np.polyfit(x,e,1);q=np.abs(np.polyval(k,x)-e)
        if q.max()>.012:m=q<=np.median(q)*1.5+1e-6;k=np.polyfit(x[m],e[m],1) if m.sum()>1 and np.ptp(x[m])>.05 else [0,np.median(e)]
        for i,a,v in zip(I,e,np.polyval(k,x)):
            g=GU[i];
            if abs(a-v)>.008 and g[0,1]-v>.02:GU[i]=np.c_[g[:,0],g[0,1]+(g[:,1]-g[0,1])*(g[0,1]-v)/max(g[0,1]-a,.01)]
    # the move of every column
    s=np.ones(len(H));s2=np.ones((len(H),2))
    for i,w in enumerate(W):
        z=np.array([min(max(w[-1,1],BROW-.063)+.01,RING-.002)]*2);r=np.interp(-z,-w[:,1],w[:,0]);zc=np.arange(z[0],max(RING+.004,z[0]+.001),.006);cov=np.nanmax((headr(H[i],zc)+TOUCH)/np.interp(-zc,-w[:,1],w[:,0]));s[i]=max(.5*((headr(H[i],z)+BAND)/r)[0]+.5*cov,(headr(H[i],z)[0]+TOUCH)/r[0]);s2[i]=s[i]      # half way between hugging the rim and clearing the crown's corner
    mean=np.exp(np.average(np.log(s2[:,1]),weights=np.gradient(H)));top=W[0][0,1]
    def move(i,r,z):
        rim=W[i][-1,1];u=np.clip((z-rim)/(top-rim),0,1)**1.6;v=r*(s[i]+(mean-s[i])*u);h=np.nan_to_num(headr(np.full(np.shape(z),H[i]),z),nan=0);h=np.where(np.asarray(z)>RING+.027,0,h);return np.maximum(v,h+TOUCH)
    M=Mesh();n2=len(H);full=[(i,1) for i in range(n2)]+[(i,-1) for i in range(n2-2,0,-1)];ang=[H[i] if g>0 else 2*np.pi-H[i] for i,g in full];N=len(full)
    def ring(rz):
        out=[]
        for i,g in full:r,z=rz[i];out.append(M.pt([g*r*np.sin(H[i]),CY+r*np.cos(H[i])+lean(z)*mean,z]))
        return out
    t=bend_rows(W,3 if not curl else 2);rows=[]
    for q in (t[1:] if not curl else t):
        rz=[]
        for i in range(n2):r,z=at_arc(W[i],np.array([q]))[0];rz.append((float(move(i,r,z)[()]) if np.ndim(move(i,r,z))==0 else float(move(i,r,z)[0]),z))
        if q==t[-1]:                                                                # a front that widens without a brim reaches as far before the face as the original's
            for i in range(n2):
                if BR[i] is None and not G[i] and H[i]<FRONT-.02 and FL[i]>.018:rz[i]=(max(rz[i][0],end[i][0]),rz[i][1])
        rows.append(ring(rz))
    if not curl:
        pole=M.pt([0,CY+lean(np.mean([x[0,1] for x in W]))*mean,np.mean([w[0,1] for w in W])])
        for j in range(N):M.tri(pole,rows[0][(j+1)%N],rows[0][j],0)
    else:
        T0=np.array([M.P[v] for v in rows[0][:n2]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T0,axis=0),axis=1))];Pt,Ft=split(P0,F0,.012);R_,tp=tube(Pt,Ft,curl[1],n2,6,l/l[-1]);R_,tp=curlier(R_,tp,np.array([0,(T0[0,1]+T0[-1,1])/2,curl[1]]))
        c0=np.array([0,CY+lean(curl[1]),curl[1]]);c1=np.array([0,CY+lean(curl[1])*mean,curl[1]]);prev=rows[0]
        for X_ in R_:
            Y_=(X_-c0)*mean+c1;R=[M.pt([g*Y_[i,0] if 0<i<n2-1 else 0,Y_[i,1],Y_[i,2]]) for i,g in full]
            for j in range(N):M.quad(R[j],R[(j+1)%N],prev[(j+1)%N],prev[j],0)
            prev=R
        tip=M.pt((tp-c0)*mean*np.array([0,1,1])+c1)
        for j in range(N):M.tri(tip,prev[(j+1)%N],prev[j],0)
    for A_,B_ in zip(rows,rows[1:]):
        for j in range(N):M.quad(A_[j],A_[(j+1)%N],B_[(j+1)%N],B_[j],0)
    rim=rows[-1];low=list(rim)
    if jump:                                                                        # neck guard: two rows down from the rim
        prev=list(rim)
        for q in(.45,1.):
            cur=list(prev)
            for j,(i,g) in enumerate(full):
                if GU[i] is None:continue
                r,z=at_arc(GU[i],np.array([q]))[0];r=max(r*s2[i,0],float(np.nan_to_num(headr(H[i],z),nan=0)[0])+TOUCH)+GUARD*q**2*(BR[i] is None);cur[j]=M.pt([g*r*np.sin(H[i]),CY+r*np.cos(H[i]),z])
            for j in range(N):
                k=(j+1)%N
                if GU[full[j][0]] is not None and GU[full[k][0]] is not None:M.quad(prev[j],prev[k],cur[k],cur[j],0)
            prev=cur
        low=prev
    if '-d' in sys.argv:print('brims',[None if b is None else b.round(3).tolist() for b in BR],'rims',[w[-1].round(3).tolist() for w in W])
    keep=[]
    front=any(BR[i] is not None for i in pre if D(30)<=H[i]<=D(92))
    if any(b is not None for b in BR):
        E_=list(low);want={}
        for j,(i,g) in enumerate(full):
            if BR[i] is None or g<0:continue
            p=M.P[low[j]];d=BR[i].copy()
            rr=np.hypot(p[0],p[1]-CY);zz=p[2]+d[1]+.045                                # it stands out from the wall above it as far as the original's edge does
            if GU[i] is None and zz>p[2] and FL[i]>.015:d[0]=max(FL[i]-(rr-min(rr,float(np.ravel(move(i,np.interp(-zz,-W[i][:,1],W[i][:,0]),zz))[0]))),FL[i]*.8)
            else:d[0]=max(d[0],FL[i]*.8)
            if H[i]<FRONT-.02 and not G[i]:d[0]=max(d[0],end[i][0]+.005-np.hypot(p[0],p[1]-CY))         # and at the front reaches as far before the face
            if H[i]>D(100):d[1]=min(d[1]/stretch,-.1*d[0])                               # behind, the lip keeps the original's angle, and never turns up
            want[i]=d
        for I in runs_of(sorted(want),G):                                           # one brim: its width changes slowly along the edge, and it goes straight out from the edge, not from the axis
            w=np.maximum([want[i][0] for i in I],.004);sl=np.array([want[i][1] for i in I])/w;c=np.cos(H[I]);fit=lambda y,q:np.polyval(np.polyfit(c,y,1,w=q),c) if len(I)>2 else np.full(len(I),np.average(y,weights=q))
            w_=fit(w,np.ones(len(I)));w_=w_*w.max()/w_.max();w_=np.clip(w_,(EVEN if len(I)>=len(H)-1 else .42)*w_.max(),None)*BRIM;top_w=max(.125,w.max());w_*=min(1,top_w/w_.max());sl=np.clip(fit(sl,w**2),-.75,-.1)          # wide places say how it slopes; never steeper than this, so that it sticks out and does not hang
            if DBG:print('  brim',np.degrees(H[I]).round(),'orig out',[int(FL[i]*1000) for i in I],'orig lip',[(BR[i]*1000).round().tolist() for i in I],'wanted',(w*1000).round(),'now',(w_*1000).round(),'slope',sl.round(2))
            for q,i in enumerate(I):
                for j,(i2,g) in enumerate(full):
                    if i2!=i:continue
                    p,a,b=[M.P[low[x%N]][:2] for x in(j,j-1,j+1)];n1,n2_=[np.array([-e[1],e[0]])/np.linalg.norm(e) for e in(p-a,b-p)];n1,n2_=[x*np.sign(x@(p-[0,CY])) for x in(n1,n2_)]
                    v=(n1+n2_)/max(1+n1@n2_,1.45);v=np.r_[v*w_[q],w_[q]*sl[q]];E_[j]=M.pt(M.P[low[j]]+v);keep.append((low[j],E_[j],v))
        for j in range(N):
            k=(j+1)%N
            if G[full[j][0]]!=G[full[k][0]]:continue
            if E_[j]!=low[j] or E_[k]!=low[k]:M.quad(low[j],low[k],E_[k],E_[j],1)
    role=[0]*len(M.F)
    if ck is not None:
        lf,lb=ladder(ck[0],ck[1],6,lambda x,y:4e-4*(x[...,1]-y[...,1])**2+1e-3*np.clip(.02-(y[...,0]-x[...,0]),0,None)**2,False)
        for g_ in(1,-1):
            prev=[rim[i] if g_>0 else rim[(N-i)%N] for i in(1,2,3)];out=[max(np.hypot(M.P[v][0],M.P[v][1]-CY)-headr(H[i],M.P[v][2])[0]-CHEEK,0) for v,i in zip(prev,(1,2,3))];zt3=[M.P[v][2] for v in prev]
            for (tf,zf),(tb,zb_) in zip(lf[1:]/[.13,1],lb[1:]/[.13,1]):
                tm=np.clip(CORNER((zf+zb_)/2),tf+.3*(tb-tf),tb-.3*(tb-tf));cur=[];zm=zf+(zb_-zf)*float(np.clip((tm-tf)/max(tb-tf,1e-3),0,1))
                for th,ou,z3,zz in zip((tf,tm,tb),out,zt3,(zf,zm,zb_)):
                    r=np.nanmax([headr(th,zz)[0],headr(th,max(zz,CHIN+.007)+.02)[0]-.006]+([headr(th+q_,zz)[0]-.003 for q_ in(-.12,.12)] if zz<CHIN+.059 else []))+CHEEK+ou*max(0,1-(z3-zz)/.07);cur.append(M.pt([g_*r*np.sin(th),CY+r*np.cos(th),zz]))
                for a in(0,1):M.quad(*((prev[a],prev[a+1],cur[a+1],cur[a]) if g_>0 else (prev[a+1],prev[a],cur[a],cur[a+1])),2 if front else 0);role+=[1]*(len(M.F)-len(role))
                prev=cur
    for Pn,Fn,q in o:
        if q!=2:continue
        S=dense(Pn,Fn,16);zt2,zb=S[:,2].max(),S[:,2].min();wd=lambda z:np.ptp(S[abs(S[:,2]-z)<.004][:,0])/2;modtip=nosetip(n);share=min(1.,(BROW-zb)/(BROW-modtip));ridge=lambda z:np.interp(-z,[-NOSETOP[2],-NOSEMID[2],-NOSETIP[2]],[NOSETOP[1],NOSEMID[1],NOSETIP[1]])
        c=rim[0];r1,l1=rim[1],rim[-1];w=max(wd(min(zt2,BROW)-.006)*1.6,.017);ids=[]
        for v in(r1,l1):                                                            # the rim gets a point where the guard begins
            a,b=M.P[c],M.P[v];x=M.pt(a+(b-a)*(w/abs(b[0]-a[0])));ids.append(x)
            for k,fa in enumerate(M.F):
                if c in fa and v in fa and M.G[k]==0 and role[k]==0:
                    M.F[k]=tuple(x if y==v else y for y in fa);M.F.append(tuple(x if y==c else y for y in fa));M.G.append(0);role.append(0);break
        prev=[ids[0],c,ids[1]]
        for q in(.35,.7,1.):
            zz=BROW-q*share*(BROW-NOSETIP[2]);ww=max(wd(BROW-q*(BROW-zb)*.97)*1.6,.004);y=ridge(zz)+NOSE
            cur=[M.pt([ww,y,zz]),M.pt([0,y+.004,zz-(.004 if q==1 else 0)]),M.pt([-ww,y,zz])]
            for a in(0,1):M.quad(prev[a+1],prev[a],cur[a],cur[a+1],0)
            role+=[2]*(len(M.F)-len(role));prev=cur
    B,BF_=np.array(M.P),np.array(M.F);gr=np.array(M.G);role=np.array(role)
    N_=np.cross(B[BF_[:,1]]-B[BF_[:,0]],B[BF_[:,2]]-B[BF_[:,0]]);C_=B[BF_].mean(1)-[0,CY,BROW];
    B=clear(B,BF_,np.where(gr==1,9,role))
    for a,b,v in keep:B[b]=B[a]+v                                                   # a brim goes out with the rim it stands on
    # crests: moved like the bowl below them, then let down until they stand on it
    PP=[B];FF=[BF_];off=len(B);dg=set(M.diag)
    for Pc,Fc,q in o:
        if q not in(3,4):continue
        x,y=Pc[:,0],Pc[:,1]-lean(Pc[:,2])-CY;th=abs(np.arctan2(x,y));r=np.hypot(x,y);sc=np.interp(th,H,s);u=np.clip((Pc[:,2]-BROW)/(top-BROW),0,1)**1.6;k=sc+(mean-sc)*u;C=np.c_[x*mean if abs(x).max()<.05 else x*k,y*k+CY+lean(Pc[:,2])*mean,Pc[:,2]]
        middle=abs(C[:,0].mean())<.01 and np.ptp(C,0).max()>.06;big_=np.ptp(C,0).max();lengthwise=middle and np.ptp(C[:,0])<=1.15*np.ptp(C[:,1])
        C0=C
        try:C,Qc=crest(C,Fc,10 if big_>.4 else 6 if big_>.25 else 4 if big_>.15 or middle else 1,(CREST if q==3 else 1.4) if middle and np.ptp(C[:,0] if lengthwise else C[:,1])<.06 else 1.35 if middle and q==3 else 1.)
        except Exception:C,Qc=C0,[tuple(f) for f in Fc]                              # no board, tail or ball (several strands): it keeps the original's triangles
        if lengthwise and big_>.12:
            for _ in range(2):
                h=above_bowl(B,BF_[gr[:len(BF_)]==0],C);k=np.isfinite(h)&(h>-.004)&(h<.035)
                if len(Qc[0])==4 and len(C)%4==0 and len(Qc)==len(C)-2:q_=np.arange(len(C))^2;k&=C[:,2]<=C[q_,2]+1e-9      # only the foot of a board, never its top edge
                C[k,2]-=h[k]+.003
        Fc=np.array([t for Q_ in Qc for t in(((Q_[0],Q_[1],Q_[2]),(Q_[0],Q_[2],Q_[3])) if len(Q_)==4 else (Q_,))]);dg|={tuple(sorted((Q_[0]+off,Q_[2]+off))) for Q_ in Qc if len(Q_)==4}
        PP.append(C);FF.append(Fc+off);off+=len(C);role=np.r_[role,np.full(len(Fc),q)];gr=np.r_[gr,np.full(len(Fc),gr.max()+1)]
    return np.vstack(PP),np.vstack(FF),role,gr,dict(cols=N,s=s,H=H,jump=jump,diag=np.array(sorted(dg)))
def curlier(R,tip,c0):
    """cartoon look for any curled tip: its middle line bends CURLY further over, a little more towards the end, and is LONGER times longer; every ring turns along with it"""
    C=np.vstack([c0,R.mean(1)*[0,1,1],tip]);d=np.diff(C,axis=0);th=np.unwrap(np.arctan2(d[:,1],d[:,2]));L=np.hypot(d[:,1],d[:,2]);u=np.cumsum(L)-L/2;ex=CURLY*np.sign(d[:,1].sum())*(u/L.sum())**1.2;t2=th+ex
    N=np.vstack([c0,c0+np.cumsum(np.c_[0*L,np.sin(t2)*L,np.cos(t2)*L]*LONGER,axis=0)]);O=[]
    for k,X in enumerate(R):
        a=(ex[k]+ex[k+1])/2;x=X-C[k+1];O.append(N[k+1]+np.c_[x[:,0],x[:,1]*np.cos(a)+x[:,2]*np.sin(a),-x[:,1]*np.sin(a)+x[:,2]*np.cos(a)])
    if DBG:print('  tip turns',np.degrees(th[-1]-th[0]).round(),'now',np.degrees(t2[-1]-t2[0]).round())
    return np.array(O),N[-1]
def above_bowl(P,F,Q):
    """how high every point of Q is above the bowl right below or above it (nan beside it)"""
    a,b,c=[P[F[:,i]] for i in range(3)];d=(b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0];ok=abs(d)>1e-10;d=np.where(ok,d,1);q=Q[:,None,:2]-a[None,:,:2]
    u=(q[...,0]*(c-a)[:,1]-q[...,1]*(c-a)[:,0])/d;v=((b-a)[:,0]*q[...,1]-(b-a)[:,1]*q[...,0])/d;h=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);z=a[:,2]+u*(b-a)[:,2]+v*(c-a)[:,2]
    z=np.where(h,z,-9).max(1);return np.where(z>0,Q[:,2]-z,np.nan)
_j=dense(BP,HEAD_F,20);JAW=_j[(_j[:,2]>CHIN-.02)&(_j[:,2]<CHIN+.09)&(np.hypot(_j[:,0],_j[:,1]-CY)>.05)]   # his jaw with its sharp edges
def clear(P,F,role,gap=.005):
    """where his head still comes through between two points, the points of that triangle go straight out"""
    P=P.copy()
    for rs in((0,),(1,)):
        T=F[np.isin(role,rs)]
        if not len(T):continue
        S=SKA if rs==(0,) else np.vstack([SKA[SKA[:,2]<BROW-.01],JAW]);v=S[:,:2]-[0,CY];r=np.linalg.norm(v,axis=1);u=np.c_[v/r[:,None],np.zeros(len(v))]
        for _ in range(40):
            a=P[T[:,0]];e1,e2=P[T[:,1]]-a,P[T[:,2]]-a;h=np.cross(u[:,None],e2[None]);det=(h*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);s=np.c_[np.zeros(len(S)),np.full(len(S),CY),S[:,2]][:,None]-a[None];U=(h*s).sum(2)/det;q=np.cross(s,e1[None]);V=(u[:,None]*q).sum(2)/det;d=(e2[None]*q).sum(2)/det
            d=np.where((U>=-1e-6)&(V>=-1e-6)&(U+V<=1+1e-6)&(d>.02),d,-1);k=d.argmax(1);o=d[np.arange(len(S)),k];n=np.where((o>0)&(o<r+gap-1e-4))[0]
            if not len(n):break
            push=np.zeros(len(P))
            for i in n:
                w=np.array([1-U[i,k[i]]-V[i,k[i]],U[i,k[i]],V[i,k[i]]]);g=r[i]+gap-o[i]
                for x,y in zip(T[k[i]],w):push[x]=max(push[x],g*y)
            w=P[:,:2]-[0,CY];l=np.linalg.norm(w,axis=1);m=l>1e-6;P[m,:2]+=w[m]/l[m,None]*push[m,None]*1.2
    return P
def nosetip(n):return float(base(np.array([[0,.257,FACE_MARKS[3]+landmarks(n)[0]-FACE_MARKS[0]]]),landmarks(n))[0,2])
if __name__=='__main__':
    for n in [int(x) for x in sys.argv[1:]] or FIVE:
        try:P,F,role,pc,I=sphere(n)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__);t=[x for x in t if '/helmets/' in x.filename];print('FAIL',n,NAMES[n][0][:20],repr(e)[:70],[(x.filename[-9:],x.lineno) for x in t[-3:]],flush=True);continue
        np.savez(f'c{n}.npz',P=P,F=F,role=role,pc=pc,sec=role==3,diag=I['diag']);print(NAMES[n][0],'columns',I['cols'],'triangles',int((role!=3).sum()),'cols at',np.degrees(I['H']).round().astype(int),'move',I['s'].round(2),flush=True)
