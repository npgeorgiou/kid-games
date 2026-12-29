"""Helmets as a half sphere of columns and rows.
1. SLICES: per column the original's outline from top to rim; the rows go where it bends.
2. BAND: per column the outline is moved in or out until it sits BAND off his head; the move fades to the top, where the original's shape stays.
3. EXTRUDED from the rim, sharing its points: neck guard, brim, cheek guards (on his face), nose guard (down his nose)."""
from slices import *
from itertools import combinations
from ladder import *
from crests import extras,hit
from shapely.geometry import Polygon
from shapely.ops import unary_union
import mapbox_earcut
BAND,TOUCH,CHEEK,NOSE=.009,.0075,.0055,.007
LVL=np.arange(1.40,1.80,.004)
def headr(th,z):
    """how far his skin is from the axis, in direction th at height z (nan above his crown; below his jaw as at the jaw)"""
    th,z=np.broadcast_arrays(np.atleast_1d(np.asarray(th,float)),np.atleast_1d(np.asarray(z,float)));f=lambda t,h:across(BP,SK,np.c_[np.sin(t)*.1,np.cos(t)*.1+CY,h])[1];r=f(th,np.clip(z,CHIN+.007,9))
    for h in(1.478,1.492):
        k=~np.isfinite(r)&(z<1.5)
        if k.any():r[k]=f(th[k],np.full(k.sum(),h))
    return r
_c=np.array(sorted([spot(.09,.174,1.46),spot(.102,.178,1.564),spot(.129,.147,1.684),spot(.106,.145,1.764)],key=lambda p:p[2]));_a=np.arctan2(_c[:,0],_c[:,1]-CY)
CORNER=lambda z:np.interp(z,_c[:,2],_a)                                        # the front corner of his head at every height
_b=spot(.114,-.046,1.688);BACK=np.arctan2(_b[0],_b[1]-CY);FRONT=float(CORNER(BROW))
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
    U=np.c_[np.arctan2(P[:,0],P[:,1]-CY)*.13,P[:,2]];C=outline(U,np.vstack(F),strap=19)[0];top=C[:,1].max();hi=C[C[:,1]>top-.03];mid=np.median(hi[:,0])
    f=int((C[:,1]-1.2*C[:,0]-9*(C[:,1]<top-.045)).argmax());b=int((C[:,1]+1.2*C[:,0]-9*(C[:,1]<top-.06)).argmax());lo=int((C[:,1]+.25*C[:,0]).argmin())
    n=len(C);way=lambda i,j,d:C[[(i+d*k)%n for k in range((d*(j-i))%n+1)]]
    d=1 if (lo-f)%n<(b-f)%n else -1
    return way(f,lo,d),way(b,lo,-d)
EYESIDE=np.arctan2(EYES[1][:,0],EYES[1][:,1]-CY).max()+.05                         # the outer end of his eyes, seen from the axis
FRZ=EYETOP+.004                                                                  # every helmet's front edge: just above his eyes
BACKLOW=.085                                                                     # and behind at least this much lower
LIMIT=lambda th:FRZ+.004-BACKLOW*(1-np.cos(th))/2                                # the highest an edge may be, face to back
def smooth3(v,k=3):
    """middle value of neighbours, ends kept"""
    v=np.asarray(v,float);w=np.pad(v,k//2,mode='edge');return np.median(np.lib.stride_tricks.sliding_window_view(w,k),1)
class Slices:
    """the original in 61 directions from face (0) to back (180): outline, where the wall ends, what sticks out beyond it"""
    A=np.arange(0,181,3)
    def __init__(s,n,shift=0.):
        s.n,s.shift=n,shift;P0,F0,o=source(n,shift);s.P0,s.F0,s.o=P0,F0,o;R=recog_(n);s.over=recog.by_hand('skin over a helmet',n);s.skin=s.over or recog.by_hand('skin',n);s.R=R;s.stretch=deeper.k;zc,_=curls(P0,F0,BROW);s.ridge=R['ridge'];stem=R['stem'];s.stem=None if stem is None else float(base(np.array([[0,0,stem]]),landmarks(n,shift))[0,2]);s.curl=(P0[abs(P0[:,2]-zc)<.02,1].max()+.005,zc) if zc else None
        # the axis leans from his head's middle to the helmet's own top
        zt=s.curl[1] if s.curl else P0[:,2].max();DS=dense(P0,F0,14)
        if s.curl:DS=DS[DS[:,1]<s.curl[0]]
        hood=not s.curl and DS[(DS[:,2]>EYE+.06)&(DS[:,2]<EYE+.2)][:,1].min()<DS[(DS[:,2]>EYE)&(DS[:,2]<EYE+.04)][:,1].min()-.03 and not s.skin      # its tip hangs back
        zs=np.r_[RING-.015,BROW+(zt-BROW)*np.array([.68,.85,.96])];mid=lambda z:(lambda q:(q[:,1].max()+q[:,1].min())/2)(DS[abs(DS[:,2]-z)<.007])
        if s.curl:zs=np.array([RING-.015,zt])
        zs=np.maximum.accumulate(np.maximum(zs,RING-.015+np.arange(len(zs))*1e-4));cs=[CY]+[mid(z) for z in zs[1:]]
        if s.ridge:cs=[CY]+[CY+(mid(BROW+.6*(zt-BROW))-CY)]*(len(zs)-1)
        if hood:cs=(CY+(DS[DS[:,2]>DS[:,2].max()-.01][:,1].mean()-CY)*(zs-zs[0])/(zs[-1]-zs[0])).tolist()
        s.lean=lambda z:np.interp(z,zs,cs)-CY
        Qs,s.Fs=split(P0,F0,.05);s.Q=Qs.copy();s.Q[:,1]-=s.lean(Qs[:,2])                # the slices need straight edges between the levels of the axis: long triangles are halved first
        s.side=s.nape=None
        if s.skin:s.side=s.outline(D(40))[0]
        if hood and not s.ridge:s.nape=s.outline(D(120))[0]
        s.X=[];s.J=[]
        for a in s.A:x,j=s.outline(D(a));s.X.append(x);s.J.append(j)
        s.read()
    def height(s,row):
        """rows of the traced edge, in the 61 directions, as heights on his head"""
        t=D(s.A);p=np.c_[np.sin(t)*.13,.069+np.cos(t)*.13,recog.Z(np.asarray(row,float))];return deeper(base(p,landmarks(s.n,s.shift)),s.stretch)[:,2]
    def outline(s,th):
        X=slice_(s.Q,s.Fs,np.clip(th,D(7),D(173)),CY);j=slice_.joint
        if s.stem:
            k=X[:,1]<=s.stem
            if k.any() and not k.all():X=np.vstack([[0,s.stem],X[k][X[k][:,0]>.012]])
        if s.ridge:k=X[:,0]>.036;X=X[k] if k.sum()>2 else X;X=np.vstack([[0,X[0,1]+.006],X])
        if s.curl:
            i=np.where(X[:,1]>s.curl[1])[0]
            if len(i) and i[-1]+1<len(X):i=i[-1];a,b=X[i],X[i+1];t=(a[1]-s.curl[1])/(a[1]-b[1]);X=np.vstack([a+(b-a)*t,X[i+1:]])
        if s.side is not None and th<D(40):                                             # an animal's muzzle is made apart: here only its brow
            Y=s.side;X=X[X[:,1]>=X[:,1].min()-1e-9];X=X[np.argsort(-X[:,1],kind='stable')];X=np.c_[np.minimum(X[:,0],np.interp(-X[:,1],-Y[:,1],Y[:,0])*1.02),X[:,1]]
        if s.nape is not None and th>D(132):
            Y=s.nape;X=X[np.argsort(-X[:,1],kind='stable')];X=np.c_[np.minimum(X[:,0],np.interp(-X[:,1],-Y[:,1],Y[:,0])*1.03),X[:,1]]
        return X,j
    def read(s):
        """root: end of the wall (out, up); lip: how far and how low the brim or guard goes beyond it (0 where there is none)"""
        n=len(s.A);fl=s.R['flares'];root=np.zeros((n,2));lip=np.zeros((n,2));has=np.zeros(n,bool);end=np.array([x[-1] for x in s.X])
        inr=np.array([any(a-4<=t<=b+4 for a,b in fl) for t in s.A])
        for i,x in enumerate(s.X):
            w,b=cut_brim(x);root[i]=w[-1]
            if b is None and s.J[i] is not None and inr[i]:                                # a guard that is a piece of its own bends off right where it begins
                y=plain(x);k=int(np.linalg.norm(y-s.J[i],axis=1).argmin());d=y[-1]-s.J[i]
                if np.linalg.norm(y[k]-s.J[i])<.02 and 0<k<len(y)-1:d=y[-1]-y[k];r=y[k]
                else:r=s.J[i]
                if np.hypot(*d)>.015 and d[0]>.010 and r[1]<BROW+.06:b=d;root[i]=r
            if b is not None:has[i]=True;lip[i]=b
        s.flare=smooth3([flare(x) for x in s.X],5);has=(smooth3(has,5)>.5)&(s.flare>.009)
        # one brim or guard: neighbours with it; short gaps are filled, short ones dropped
        runs=[]
        for i in np.where(has)[0]:
            if runs and i-runs[-1][1]<=5:runs[-1][1]=i
            else:runs.append([i,i])
        s.runs=[(0 if a<=3 else a,n-1 if b>=n-4 else b) for a,b in runs if b-a>=3]
        # a guard that goes down more than out is a wall that hangs, not a brim
        steep=[r for r in s.runs if np.median(-lip[r[0]:r[1]+1,1][lip[r[0]:r[1]+1,0]>0]/lip[r[0]:r[1]+1,0][lip[r[0]:r[1]+1,0]>0])>1.6 and np.median(s.flare[r[0]:r[1]+1])<.02 or r[0]==0 and np.median(-lip[r[0]:r[1]+1,1][lip[r[0]:r[1]+1,0]>0]/lip[r[0]:r[1]+1,0][lip[r[0]:r[1]+1,0]>0])>1.6];s.runs=[r for r in s.runs if r not in steep];steep=[r for r in steep if r[0]>0];s.crease=np.full(n,np.nan);s.gentle=False
        for a,b in steep:s.crease[a:b+1]=smooth3(root[a:b+1,1],5)
        s.end=end;ok=lip[:,0]>0;s.lip=np.zeros((n,2))
        if np.percentile(s.flare,8)>.004 and np.median(s.flare)>.02 and s.flare[:8].min()>.02:                     # it widens at its foot all the way round: one brim
            s.gentle=s.runs!=[(0,n-1)];s.runs=[(0,n-1)];steep=[]
            for i in np.where(~ok)[0]:f=.6*s.flare[i];root[i]=end[i]-[f,0]+[0,.6*f];lip[i]=f,-.6*f
            ok[:]=True
        zl_=s.height(s.R['line']);zl_=end[:,1] if s.R['whole'] else zl_
        for a,b in s.runs:
            I=np.arange(a,b+1);g=I[ok[I]]
            if not len(g):continue
            zr=np.interp(I,g,smooth3(root[g,1],5));dx=np.interp(I,g,smooth3(lip[g,0],5));dz=np.interp(I,g,smooth3(lip[g,1],5));cap=.8 if b-a==n-1 else 1.2
            if b-a==n-1:c=np.cos(D(I*3));e_=np.polyval(np.polyfit(c,end[I,1],3),c)
            else:e_=end[I,1]
            if b-a==n-1:zr,dx=[np.polyval(np.polyfit(c,v,3),c) for v in(zr,dx)]
            zr=np.minimum(zr,e_+np.maximum(cap*dx,.008))                              # a brim goes out, not down
            if a>0:zr=np.minimum(zr,zl_[a-1]+.002)                                    # it begins where the edge beside it ends
            for i,z in zip(I,zr):
                x=s.X[i];h=x[:,1];k=np.where((h[:-1]>=z)&(h[1:]<z))[0]
                root[i]=[x[k[0],0]+(x[k[0]+1,0]-x[k[0],0])*(h[k[0]]-z)/(h[k[0]]-h[k[0]+1]),z] if len(k) else [root[i,0],max(z,end[i,1])]
            s.lip[I]=np.c_[np.maximum(end[I,0]-root[I,0],.6*dx),np.maximum(dz,-cap*dx)]
        s.runs=[r for r in s.runs if s.lip[r[0]:r[1]+1,0].max()>0]
        if s.runs and s.runs[0][0]==0 and s.runs[0][1]<n//3:                          # a peak goes on round the side as far as the original's edge stands out
            a,c=s.runs[0]
            while c<n//3 and s.flare[c+1]>.02:c+=1;f=.8*s.flare[c];s.lip[c]=f,-.25*f;root[c]=end[c]-[f,-.25*f]
            s.runs[0]=(a,c)
        off=np.ones(n,bool)
        for a,b in s.runs:off[a:b+1]=False
        for i in np.where(off)[0]:root[i]=end[i]
        # where the wall ends: the traced edge knows it better than the mod's coarse triangles
        k=s.R['line'];zl=s.height(k);h=recog.by_hand('edge',s.n%1000)
        if h and s.R['whole'] and not s.over:zl=s.height(np.interp(s.A,*np.array(h,float).T))
        if not s.R['whole'] or h and not s.over:root[off,1]=zl[off]
        for a,b in steep:
            if not(h and s.R['whole']):root[a:b+1]=end[a:b+1]
        h=recog.by_hand('skirt',s.n)
        if h:root[:,1]=np.minimum(root[:,1],s.height(np.interp(s.A,*np.array(h,float).T)))
        if s.skin:s.runs=[];root[:,1]=np.minimum(root[:,1],end[:,1]) if s.over else root[:,1]
        s.root=root;z=smooth3(root[:,1],3);s.jump=None;best=0;inside=np.zeros(n,bool)
        for a,b in s.runs:inside[a+2:b+1]=True
        for i in range(8,41):
            if inside[i]:continue                
            d=z[i]-z[min(i+4,n-1)]                                                    # the edge drops within a few degrees: the front edge of a wall that hangs down behind the ear, or beside the face
            if d>max(.045,best) and max(z[k]-z[min(k+2,n-1)] for k in range(i,min(i+3,n-2)))>.6*d:best=d;s.jump=i
        if s.jump is not None:
            i=s.jump;m=(z[i]+z[i+4])/2;hi=z[max(i-1,0)];k=next(k for k in range(i,i+5) if z[k]<=min(m+.02,hi-.014));s.jump=D(s.A[k-1]+3*float(np.clip((z[k-1]-hi+.014)/max(z[k-1]-z[k],1e-6),0,1))) if k>i else D(s.A[i])
            s.jump=max(s.jump,EYESIDE);j=np.arange(n);bk=D(s.A)>=s.jump;f=j[~bk][-1];z[max(f-2,0):f+1]=np.maximum(z[max(f-2,0):f+1],hi-.01);t=j[bk][0];z[t:t+4]=np.minimum(z[t:t+4],z[min(t+4,n-1)]+.01)
        elif steep:s.jump=D(s.A[steep[-1][0]])                                       # it begins with no height and grows towards the back
        if s.jump is not None:
            m=D(s.A)>=s.jump;q=smooth3(z[m],5);z[m]=np.convolve(np.pad(q,2,mode='edge'),np.ones(5)/5,'valid')
        s.low=z;s.hang=(D(s.A)>=s.jump) if s.jump is not None else np.zeros(n,bool)
def lowered(X,z0,z1,top):
    """the outline with its end moved from z0 to z1; what is above the lower 60 % stays"""
    zm=z0+.6*(top-z0);u=np.clip((zm-X[:,1])/max(zm-z0,1e-6),0,1);return np.c_[X[:,0],X[:,1]+(z1-z0)*u]
def even_edge(y,z,free):
    """an edge seen from the side: a straight line from where it leaves the front to its end, or, where the original clearly bends, one smooth curve"""
    if len(y)<3:return z
    q=z[0]+(y-y[0])*(z[-1]-z[0])/(y[-1]-y[0]) if abs(y[-1]-y[0])>.02 else z
    if abs(q-z).max()<free:return q
    w=np.ones(len(y));w[[0,-1]]=20;return np.polyval(np.polyfit(y,z,min(3,len(y)-1),w=w),y)
def cut_at(X,z):
    """the outline down to height z (drawn on straight down where it ends before)"""
    h=X[:,1];k=np.where(h<=z)[0]
    if not len(k):return np.vstack([X,[X[-1,0],z]])
    k=k[0]
    if k==0:return X[:1]
    a,b=X[k-1],X[k];return np.vstack([X[:k],a+(b-a)*(a[1]-z)/max(a[1]-b[1],1e-9)])
def columns(s,ck):
    """directions of the columns: his head's corners, the ends of guards, cheek guards and openings, and then wherever the edges would stray most from straight lines between columns"""
    fix=[0,FRONT,BACK,np.pi]
    if ck is not None:fix+=[np.clip(ck[0][0,0]/.13,EYESIDE,D(50)),np.clip(ck[1][0,0]/.13,D(64),D(100))]
    if s.jump:fix+=[s.jump]
    for a,b in s.runs:fix+=[D(s.A[i]) for i in(a,b) if 0<i<len(s.A)-1]
    must=sorted(set(fix));C=[]
    prio=lambda a:0 if a in(0,np.pi) else 1 if s.jump and a==s.jump else 2 if ck is not None and any(abs(a-c)<1e-9 for c in fix[4:6]) else 3 if a==FRONT else 4
    for a in sorted(must,key=prio):
        if all(abs(a-c)>D(8) for c in C):C.append(a)
    A=D(s.A);V=[s.low*1.,s.root[:,0]+s.lip[:,0]]
    while len(C)<14:
        C.sort();best=(0,None);gap=[(b-a,(a+b)/2) for a,b in zip(C,C[1:])];g=max(gap)
        if g[0]>D(36):C.append(g[1]);continue
        for v in V:
            c=np.array(C);y=np.interp(c,A,v)
            if s.jump:
                e=np.zeros(len(A))
                for m in(s.hang,~s.hang):
                    k=(c>=s.jump-1e-6) if m is s.hang else (c<s.jump-1e-6)
                    if k.any() and m.any():e[m]=abs(np.interp(A[m],c[k],np.interp(c[k],A[m],v[m]))-v[m])
            else:e=abs(np.interp(A,c,y)-v)
            e=np.where(np.abs(A[:,None]-c[None]).min(1)<D(8),0,e);i=e.argmax()
            if e[i]>best[0]:best=(e[i],A[i])
        if best[0]<.006:break
        C.append(best[1])
    C=sorted(C)
    if ck is not None:                                                              # a cheek guard follows the round of his face: no wide squares on it
        lo,hi=[min(C,key=lambda c:abs(c-x)) for x in(fix[4],fix[5])];C=sorted(set(C)|{a+(b-a)*k/m for a,b in zip(C,C[1:]) if a>=lo-1e-6 and b<=hi+1e-6 for m in[int(np.ceil((b-a)/D(13)))] for k in range(1,m)})
    elif not s.over:
        e=EYESIDE;add=[e-D(14),e-D(3),e+D(8),e+D(20),e+D(34)]
        if not s.jump or s.jump>add[-1]+D(6):C=sorted({c for c in C if c<add[0]-D(5) or c>add[-1]+D(5)}|set(add))
    if s.runs and s.runs[0][0]==0 and s.runs[0][1]<len(s.A)-1:                       # a peak is one round piece
        e=D(s.A[s.runs[0][1]]);C=sorted({0.,e*.35,e*.7,e}|{c for c in C if c>e+D(5)})
    return np.array(C)
def rounded(r,H,k=5):
    """radii of a ring without waves: the first few waves round the head only"""
    A=np.cos(np.outer(H,np.arange(k)));w=np.gradient(H);return A@np.linalg.lstsq(A*w[:,None]**.5,r*w**.5,rcond=None)[0]
def sphere(n):
    s=Slices(n);z0=float(np.median(s.root[:8,1]));d=FRZ-z0
    if abs(d)>.002 and not s.over:s=Slices(n,float(np.clip(d,-.024,.024)))                         # the whole helmet goes down or up until its front edge is just above his eyes
    P0,F0,o=s.P0,s.F0,s.o;ck=cheeks_of(o);curl,lean,jump,stretch=s.curl,s.lean,s.jump,s.stretch
    H=columns(s,ck);A=D(s.A);n2=len(H);G=np.array([bool(jump) and a>=jump-1e-6 for a in H]);side=lambda v,a,g:np.interp(a,A[s.hang==g],v[s.hang==g]) if (s.hang==g).any() else np.interp(a,A,v)
    X=[s.outline(a)[0] for a in H];top=float(np.mean([x[0,1] for x in X]))
    lip=np.array([[np.interp(a,A,s.lip[:,k]) for k in(0,1)] for a in H]);W=[];GU=[None]*n2;zl=np.zeros(n2)
    brimmed=np.zeros(n2,bool)
    for a,b in s.runs:brimmed|=(H>=A[a]-1e-6)&(H<=A[b]+1e-6)
    for i,a in enumerate(H):                                                         # how low every column goes
        z=side(s.low,a,G[i]);z1=min(z,LIMIT(a)+(.006 if brimmed[i] else 0)+9*bool(s.over));zl[i]=max(z1,FRZ) if a<EYESIDE and not G[i] and not s.over else z1
    ry=np.array([np.hypot(.13*np.cos(a),.12*np.sin(a))*np.cos(a) for a in H])
    if not s.over:
        I=[i for i in range(n2) if not G[i] and H[i]>=EYESIDE-.02];zl[I]=even_edge(ry[I],zl[I],.022)
        if ck is None:                                                                # from over the eyes to the side the edge bends in one round curve
            e=EYESIDE;f=[i for i in range(n2) if not G[i]]
            far=np.interp(e+D(34),H[f],zl[f])
            for i in f:
                if e-D(14)<H[i]<e+D(34) and H[f[-1]]>e+D(20):u=(H[i]-e+D(14))/D(48);zl[i]=FRZ+(far-FRZ)*(u*u*(3-2*u)*.5+.5*u*u)
        I=[i for i in range(n2) if G[i]]
        if len(I)>2:zl[I]=even_edge(ry[I],zl[I],.03)
    for i,(a,x) in enumerate(zip(H,X)):
        z=side(s.low,a,G[i]);w=cut_at(x,z+.010*brimmed[i])
        if brimmed[i] and not G[i] and len(w)>1:w=np.vstack([w,[w[-1,0],z]])           # the wall ends where the brim begins, not out on the brim
        W.append(lowered(w,w[-1,1],zl[i],x[0,1]))
    if jump:                                                                         # the front edge line goes on round the back; what hangs below it is the neck guard
        f=np.where(~G)[0][-1];zr=lambda a:zl[f]-.012*(np.cos(H[f])-np.cos(a))
        for i in np.where(G)[0]:
            if zr(H[i])-zl[i]<.03 and i==np.where(G)[0][0]:zl[i]=zr(H[i])-.0035;W[i]=cut_at(W[i],zl[i])    # a low hanging wall starts from nothing
            z=max(zr(H[i]),zl[i]+.003);c=cut_at(W[i],z);k=W[i][:,1]<z-1e-6;GU[i]=np.vstack([c[-1],W[i][k]]);W[i]=c
    # the move of every column: until it hugs his head
    m_=np.ones(n2)
    for i,w in enumerate(W):
        z=np.array([min(max(w[-1,1],EYE-.035)+.01,RING-.002)]*2);r=np.interp(-z,-w[:,1],w[:,0]);zc=np.arange(z[0],max(RING+.004,z[0]+.001),.006);cov=np.nanmax((headr(H[i],zc)+TOUCH)/np.maximum(np.interp(-zc,-w[:,1],w[:,0]),.03));m_[i]=max(.5*((headr(H[i],z)+BAND)/r)[0]+.5*cov,(headr(H[i],z)[0]+TOUCH)/r[0])
    if s.skin:m_=np.maximum(m_*(1.08 if s.over else 1.03),1.08)                      # a hide hangs loose, as wide as the original's
    v=rounded(m_,H);m_=v+np.clip(m_-v,-.05,.05)
    mean=np.exp(np.average(np.log(m_),weights=np.gradient(H)))
    def move(i,r,z):
        rim=W[i][-1,1];u=np.clip((z-rim)/(top-rim),0,1)**1.6;v=r*(m_[i]+(mean-m_[i])*u);h=np.nan_to_num(headr(np.full(np.shape(z),H[i]),z),nan=0);h=np.where(np.asarray(z)>RING+.027,0,h);return np.maximum(v,h+TOUCH+.014*bool(s.over))
    cloth=recog.by_hand('cloth',n%1000);M=Mesh();full=[(i,1) for i in range(n2)]+[(i,-1) for i in range(n2-2,0,-1)];N=len(full)
    def ring(rz):
        out=[]
        for i,g in full:r,z=rz[i];out.append(M.pt([g*r*np.sin(H[i]),CY+r*np.cos(H[i])+lean(z)*mean,z]))
        return out
    t=bend_rows(W,3 if not curl else 2);rows=[];one=lambda v:float(np.ravel(v)[0])
    for q in (t[1:] if not curl else t):
        rz=[]
        at_=np.array([at_arc(W[i],np.array([q]))[0] for i in range(n2)])
        if q!=t[-1] and not s.skin:                                                   # rows run level round the bowl, without waves up and down
            v=rounded(at_[:,1],H,3);at_=np.array([[np.interp(-z,-w[:,1],w[:,0]),z] for w,z in zip(W,[max(min(z,top-.014),w[-1,1]+.012) for z,w in zip(v,W)])])
        for i,(r,z) in enumerate(at_):rz.append((one(move(i,r,z)),z))
        if q!=t[-1] or not s.skin:
            first=not curl and q==t[1];u=.001 if first else .004 if q!=t[-1] else .006;v=rounded(np.array([x[0] for x in rz]),H,2 if first else 4 if q!=t[-1] else 6);v=v+np.clip(np.array([x[0] for x in rz])-v,-u,u);rz=[(max(a,np.nan_to_num(headr(h,z)[0])+TOUCH) if z<RING+.02 else max(a,.02),z) for a,h,(_,z) in zip(v,H,rz)]
        if q==t[-1]:                                                                # a front that widens without a brim reaches as far before the face as the original's
            for i in range(n2):
                a=H[i]
                if not brimmed[i] and not G[i] and a<FRONT-.02 and np.interp(a,A,s.flare)>.018:rz[i]=(max(rz[i][0],np.interp(a,A,s.end[:,0])),rz[i][1])
        rows.append(ring(rz))
    if not curl:
        pole=M.pt([0,CY+lean(top)*mean,top])
        for j in range(N):M.tri(pole,rows[0][(j+1)%N],rows[0][j],0)
    else:
        T0=np.array([M.P[v] for v in rows[0][:n2]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T0,axis=0),axis=1))];Pt,Ft=split(P0,F0,.012);R_,tp=tube(Pt,Ft,curl[1],n2,6,l/l[-1]);R_,tp=curlier(R_,tp,np.array([0,(T0[0,1]+T0[-1,1])/2,curl[1]]))
        c0=np.array([0,CY+lean(curl[1]),curl[1]]);c1=np.array([0,CY+lean(curl[1])*mean,curl[1]]);prev=rows[0];tube_rows=[]
        for X_ in R_:
            Y_=(X_-c0)*mean+c1;R=[M.pt([g*Y_[i,0] if 0<i<n2-1 else 0,Y_[i,1],Y_[i,2]]) for i,g in full]
            for j in range(N):M.quad(R[j],R[(j+1)%N],prev[(j+1)%N],prev[j],0)
            prev=R;tube_rows.append(R)
        tip=M.pt((tp-c0)*mean*np.array([0,1,1])+c1)
        for j in range(N):M.tri(tip,prev[(j+1)%N],prev[j],0)
    for A_,B_ in zip(rows,rows[1:]):
        for j in range(N):M.quad(A_[j],A_[(j+1)%N],B_[(j+1)%N],B_[j],0)
    rim=rows[-1];low=list(rim)
    if jump:                                                                        # the hanging wall: rows down from the rim, bent off from it in a crease
        prev=list(rim)
        for q in(.33,.67,1.):
            cur=list(prev)
            for j,(i,g) in enumerate(full):
                if GU[i] is None:continue
                z0,z1=GU[i][0,1],GU[i][-1,1];kz=side(s.crease,H[i],True);kz=np.clip(kz,z1+.3*(z0-z1),z0) if np.isfinite(kz) else z0     # where it bends out: the original's own crease, else right at the front edge's height
                z=[kz-(kz-z1)*.02,(kz+z1)/2,z1][round(q*3)-1] if kz<z0-.012 else z0+(z1-z0)*q;out=np.clip((kz-z)/max(kz-z1,1e-6),0,1)
                r=np.interp(-z,-GU[i][:,1],GU[i][:,0]);near=np.nanmax(np.r_[0,headr(H[i],np.arange(z-.012,z+.013,.006))]);p=M.P[rim[j]];rr=np.hypot(p[0],p[1]-CY);wide=np.isfinite(side(s.crease,H[i],True))
                r=min(max(r*m_[i],near+TOUCH,rr*(1-.10*q)),rr*(1+.12*min(1,(z0-z1)/.05))+.002);r=r+GUARD*out*(not brimmed[i])*min(1,(z0-z1)/.05)**2*np.clip((H[i]-jump)/D(20),.25,1)*(max(1,np.interp(H[i],A,s.flare)*BRIM/GUARD) if wide else 1);cur[j]=M.pt([g*r*np.sin(H[i]),CY+r*np.cos(H[i]),z])
            for j in range(N):
                k=(j+1)%N
                if GU[full[j][0]] is not None and GU[full[k][0]] is not None:M.quad(prev[j],prev[k],cur[k],cur[j],8 if cloth else 0)
            prev=cur
        low=prev
    keep=[];front=any(brimmed[i] and D(30)<=H[i]<=D(92) and not G[i] for i in range(n2))
    if brimmed.any():
        E_=list(low)
        for a,b in s.runs:
            I=[i for i in range(n2) if A[a]-1e-6<=H[i]<=A[b]+1e-6]
            if len(I)<2:continue
            allround=a==0 and b==len(A)-1;want=[]
            for i in I:
                p=M.P[low[i]];rr=np.hypot(p[0],p[1]-CY);d=lip[i].copy();fl=np.interp(H[i],A,s.flare);d[0]=max(d[0],.8*fl*(not s.gentle))
                if H[i]<FRONT-.02 and not G[i] and not s.gentle:d[0]=max(d[0],np.interp(H[i],A,s.end[:,0])+.005-rr)   # at the front it reaches as far before the face
                if H[i]>D(100):d[1]=min(d[1]/stretch[0],-.1*d[0])                       # behind, the lip keeps the original's angle, and never turns up
                want.append(d)
            want=np.array(want);w=np.maximum(want[:,0],.004);sl=want[:,1]/w;c=np.cos(H[I]);sl=np.clip(np.polyval(np.polyfit(c,sl,1,w=w),c) if len(I)>2 and np.ptp(c)>.2 else np.full(len(I),np.average(sl,weights=w**2)),np.interp(H[I],[D(50),D(100)],[-.22,-.75]),-.1)   # at the front it must not hang over his eyes
           
            w=w*BRIM;w=w*min(1,max(.125,want[:,0].max())/w.max())
            if allround:w=np.maximum(np.polyval(np.polyfit(c,w,1),c),EVEN*w.max())
            else:                                                                    # an open end runs out against the wall
                far=np.full(len(I),9.)
                if a>0:far=np.minimum(far,H[I]-H[I[0]])
                if b<len(A)-1:far=np.minimum(far,H[I[-1]]-H[I])
                if a>0:w=np.maximum(w,.75*w.max())*np.sqrt(1-(1-np.clip(far/D(60),0,1))**2);sl=np.minimum(sl,-.3)
                else:w=w.max()*np.sqrt(1-np.clip((H[I]-H[I[0]])/(H[I[-1]]-H[I[0]]),0,1)**2)       # a peak: one even curve
            for q,i in enumerate(I):
                if w[q]<.002:continue
                for j,(i2,g) in enumerate(full):
                    if i2!=i:continue
                    p,p1,p2=[M.P[low[x%N]][:2] for x in(j,j-1,j+1)];n1,n2_=[np.array([-e[1],e[0]])/np.linalg.norm(e) for e in(p-p1,p2-p)];n1,n2_=[x*np.sign(x@(p-[0,CY])) for x in(n1,n2_)]
                    v=(n1+n2_)/max(1+n1@n2_,1.45);v=np.r_[v*w[q],w[q]*sl[q]];E_[j]=M.pt(M.P[low[j]]+v);keep.append((low[j],E_[j],v))
        for j in range(N):
            k=(j+1)%N
            if G[full[j][0]]!=G[full[k][0]]:continue
            if E_[j]!=low[j] or E_[k]!=low[k]:M.quad(low[j],low[k],E_[k],E_[j],1)
    role=[0]*len(M.F)
    if ck is not None:cheek_guards(M,role,rim,H,ck,N,front)
    for Pn,Fn,q in o:
        if q==2:nose_guard(M,role,rim,n,Pn,Fn)
    if curl:                                                                        # from the wall into the bent tip without a shoulder: every column behind the ears is one smooth arc
        low_of=lambda j:low[j]
        for j in range(N):
            wt=np.clip((H[full[j][0]]-D(65))/D(75),0,1);wt=wt*wt*(3-2*wt)
            if wt<=0:continue
            col=[r[j] for r in rows[:-1][::-1]]+[r[j] for r in tube_rows[:-1]];X_=np.array([M.P[v] for v in [rim[j]]+col+[tube_rows[-1][j]]])
            e=len(rows)-1+3;a_=X_[0];z_=X_[e];d=np.linalg.norm(z_-a_);T0=(X_[0]-M.P[low_of(j)]) if low_of(j)!=rim[j] else np.array([0,0,1.]);T0=T0/np.linalg.norm(T0);T1=X_[e+1]-X_[e-1];T1=T1/np.linalg.norm(T1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X_[:e+1],axis=0),axis=1))];u=(l/l[-1])[1:e,None]
            X_[1:e]=a_*(2*u**3-3*u**2+1)+T0*d*(u**3-2*u**2+u)+z_*(3*u**2-2*u**3)+T1*d*(u**3-u**2)
            for v,p in zip(col,X_[1:-1]):M.P[v]=M.P[v]*(1-wt)+p*wt
    B,BF_=np.array(M.P),np.array(M.F);gr=np.array(M.G);role=np.array(role)
    B=clear(B,BF_,np.where(gr==1,9,np.where(gr==8,0,role)));B=clear_top(B,BF_[role==0])
    if s.skin:o=[(P,F,4 if q==3 else q) for P,F,q in o]
    for a,b,v in keep:B[b]=B[a]+v                                                   # a brim goes out with the rim it stands on
    def moved(C):
        """a crest, knob or bar goes along with the bowl below it"""
        x,y=C[:,0],C[:,1]-lean(C[:,2])-CY;th=abs(np.arctan2(x,y));u=np.clip((C[:,2]-BROW)/(top-BROW),0,1)**1.6;k=np.interp(th,H,m_);k=k+(mean-k)*u;return np.c_[x*mean if abs(x).max()<.05 else x*k,y*k+CY+lean(C[:,2])*mean,C[:,2]]
    R=extras(o,P0,F0,B,BF_,role,gr,set(M.diag),moved,dict(cols=N,s=m_,H=H,jump=jump))
    if cloth:R[2][:len(gr)][(gr==8)|(gr==1)&(role==0)|(role==1)]=3;R[3][:len(gr)][(role==1)|(gr==1)]=8
    if s.nape is not None:R=joined(R,hood_tip(s,mean))
    if s.skin:R=joined(R,muzzle(s,B,BF_,lean,mean))
    k=recog.by_hand('mask',n%1000)
    if k:R=joined(R,mask(k))
    if recog.by_hand('eye holes',n):R=eye_holes(R)
    return joined(sphere(n+1000),R) if s.over else R
def joined(A,B):
    """two finished meshes as one"""
    k=len(A[0]);dg=[np.asarray(x).reshape(-1,2) for x in(A[4]['diag'],np.asarray(B[4]['diag'])+k if len(B[4]['diag']) else [])];return np.vstack([A[0],B[0]]),np.vstack([A[1],B[1]+k]),np.r_[A[2],B[2]],np.r_[A[3],B[3]+A[3].max()+1],dict(A[4],diag=np.vstack(dg).astype(int))
def grid(R,g=4,closed=False,holes=()):
    """rows of points as squares"""
    M=Mesh();I=[[M.pt(p) for p in r] for r in R]
    for a in range(len(I)-1):
        for c in range(len(I[0])-(not closed)):
            d=(c+1)%len(I[0])
            if (a,c) not in holes:M.quad(I[a][c],I[a][d],I[a+1][d],I[a+1][c],0)
    return M
def muzzle(s,B,BF,lean,mean):
    """an animal's muzzle: cross sections from the brow to the tip of its nose, as wide and high as the original's"""
    S=dense(s.P0,s.F0,16).reshape(-1,3);S=S[(abs(S[:,0])<.13)&(S[:,1]>CY)];e=np.interp(-S[:,2],-s.side[:,1],s.side[:,0])*1.02;S=S[np.hypot(S[:,0],S[:,1]-CY)>e+.012]
    y0,y1=np.percentile(S[:,1],(25,99.5)) if len(S)>20 else (0,0);R=[]
    if y1-y0<.02:return np.zeros((0,3)),np.zeros((0,3),int),np.zeros(0,int),np.zeros(0,int),dict(diag=[])
    st=np.linspace(y0,y1,4)
    for q,y in enumerate(st):
        t=S[abs(S[:,1]-y)<.016];w=np.percentile(abs(t[:,0]),95);a,b=np.percentile(t[:,2],(98,3))
        if a-b<.02:b=a-.02
        k=1 if q<3 else .8;y_=CY+(y-CY)*mean;R.append([[g*w*k*f,y_,z] for g,f,z in((-1,.55,a),(1,.55,a),(1,1,(a+b)/2),(1,.8,b),(-1,.8,b),(-1,1,(a+b)/2))])
    R=[[[p[0]*1.25,CY+.09,p[2]+(.02 if j<2 else 0)] for j,p in enumerate(R[0])]]+R+[[[p[0]*.35,p[1]+.004,(p[2]+np.mean([x[2] for x in R[-1]]))/2] for p in R[-1]]]
    M=grid(R,closed=True);P,F=np.array(M.P),np.array(M.F);T=P[F];c=P.mean(0);v=(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*(T.mean(1)-c)).sum()
    return P,F if v>0 else F[:,::-1],np.full(len(F),4),np.zeros(len(F),int),dict(diag=np.array(sorted(M.diag)))
def solid_piece(P,Q):
    F=np.array([t for c in Q for t in((c[0],c[1],c[2]),(c[0],c[2],c[3]))]);return P,F,np.full(len(F),4),np.zeros(len(F),int),dict(diag=np.array([sorted((c[0],c[2])) for c in Q]))
def hood_tip(s,mean):
    """the end of a hood that hangs back: a tail that starts inside the hood and bends over to the original's tip"""
    S=dense(s.P0,s.F0,16).reshape(-1,3);e=np.interp(-S[:,2],-s.nape[:,1],s.nape[:,0])*1.03;S=S[(np.hypot(S[:,0],S[:,1]-CY)-e>.022)&(S[:,1]<CY)&(abs(S[:,0])<.08)&(S[:,2]>EYE+.03)]
    if len(S)<30:return joined_nothing()
    tip=S[np.argsort(S[:,1]+.6*S[:,2])[:max(8,len(S)//50)]].mean(0)*[0,1,1];zt=s.P0[:,2].max();A=np.array([0,CY-.085,zt-.075]);B=np.array([0,tip[1]+.015,zt-.035]);w=np.percentile(abs(S[:,0]),92);n=7;m=8;R=[]
    for u in np.linspace(0,1,n):
        c=A*(1-u)**2+2*B*u*(1-u)+tip*u*u;d=2*(B-A)*(1-u)+2*(tip-B)*u;d/=np.linalg.norm(d);up=np.cross([1.,0,0],d);k=(1-u)**.8;R+=[c+np.array([1.,0,0])*(w*k+.007)*np.cos(x)+up*(.05*k+.007)*np.sin(x) for x in np.arange(m)*2*np.pi/m]
    P=np.array(R);Q=[(m*r+a,m*r+(a+1)%m,m*r+m+(a+1)%m,m*r+m+a) for r in range(n-1) for a in range(m)];t=m*(n-1);Q+=[(t,t+a,t+a+1,t+a+2) for a in(1,3,5)];T=[P[list(q)] for q in Q[:m]];v=sum(np.dot(np.cross(x[1]-x[0],x[2]-x[0]),x.mean(0)-P[:m].mean(0)-(P[m:2*m].mean(0)-P[:m].mean(0))/2) for x in T);return solid_piece(P,Q if v>0 else [q[::-1] for q in Q])
def joined_nothing():return np.zeros((0,3)),np.zeros((0,3),int),np.zeros(0,int),np.zeros(0,int),dict(diag=[])
def eye_holes(R):
    """a face helmet pushed up: the two openings for the eyes, cut out of the bowl, and the ridge of its nose between them"""
    P,F,role,pc,I=R;P=P.copy();th=np.arctan2(P[:,0],P[:,1]-CY);z0=EYE+.115;hole=lambda g:Polygon([(g*x*.13,z0+y) for x,y in((.09,-.006),(.2,.020),(.44,.022),(.62,.002),(.42,-.022),(.22,-.022))]);both=unary_union([hole(1),hole(-1)]);keep=[];add=[];N=[]
    for k,f in enumerate(F):
        a=np.c_[th[f]*.13,P[f,2]]
        if role[k]!=0 or abs(a[:,0]).max()>.2 or a[:,1].min()>z0+.03 or a[:,1].max()<z0-.03 or not (t:=Polygon(a)).is_valid or t.area<1e-9 or not t.intersects(both):keep.append(k);continue
        g=t.difference(both);M=np.c_[a,np.ones(3)].T
        for p in(g.geoms if hasattr(g,'geoms') else [g]):
            if p.area<1e-7:continue
            c=np.array(p.exterior.coords)[:-1];tri=mapbox_earcut.triangulate_float64(c,np.array([len(c)],dtype=np.uint32)).reshape(-1,3);X=np.linalg.solve(M,np.c_[c,np.ones(len(c))].T).T@P[f]
            for x in tri:
                q=X[x];s_=np.dot(np.cross(q[1]-q[0],q[2]-q[0]),np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]));m=len(P)+len(N);N+=list(q if s_>0 else q[::-1]);add.append(((m,m+1,m+2),pc[k]))
    if add:P=np.vstack([P,N]);F=np.vstack([F[keep],[t for t,_ in add]]);pc=np.r_[pc[keep],[c for _,c in add]];role=np.r_[role[keep],np.zeros(len(add),int)]
    R=P,F,role,pc,I;bowl=F[role==0];from_=lambda z:hit(P,bowl,np.array([[1e-4,CY,z]]),np.array([[0,1.,0]]))[0];zs=np.linspace(z0+.022,z0-.055,4);G=[];ok=True
    for z,h,w in zip(zs,(.0,.014,.018,.012),(.004,.007,.009,.011)):
        r=from_(z);ok&=bool(np.isfinite(r));G.append([[-w,CY+r-.004,z],[0,CY+r+h,z],[w,CY+r-.004,z]])
    if not ok:return R
    M=grid(G);Pn,Fn=np.array(M.P),np.array(M.F);T=Pn[Fn];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);Fn=Fn if n[:,1].sum()>0 else Fn[:,::-1];return joined(R,(Pn,Fn,np.full(len(Fn),4),np.zeros(len(Fn),int),dict(diag=np.array(sorted(M.diag)))))
def mask(kind='face'):
    """a metal face over his own: his skin and nose, a little further out, open at the eyes"""
    A=D(np.array([0,4,11,20,39,50,62.]));Zs=[FRZ+.003,EYE+.018,EYE-.019,NOSETIP[2]+.05,NOSETIP[2]+.012,NOSETIP[2]-.016,MOUTHZ,CHIN+.004]
    def r(a,z):t,h=np.meshgrid(a+np.array([-.05,0,.05])*(a>.05),z+np.array([-.022,-.01,0,.01,.022]));return np.nanmax(across(BP,HEAD_F,np.c_[np.sin(t.ravel())*.1,np.cos(t.ravel())*.1+CY,np.clip(h.ravel(),CHIN+.006,9)])[1])
    th=np.r_[-A[:0:-1],A];R=[[(lambda q:[q*np.sin(t),CY+q*np.cos(t),z])(r(abs(t),z)+.009) for t in th] for z in Zs];n=len(A)-1
    if kind=='beard':R+=[[[p[0]*k,p[1]-.010*q,CHIN-.022*q] for p,k in zip(R[7],[.75+.0*abs(t) for t in th])] for q in(1,)]
    if kind=='mail':R=R[:5]+[[[p[0],p[1],NOSETIP[2]-.004] for p in R[4]]]
    M=grid(R,holes={(1,n+3),(1,n-4)});P,F=np.array(M.P),np.array(M.F);P=clear(P,F,np.ones(len(F),int),.004);T=P[F];v=(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*(T.mean(1)-[0,CY,1.58])).sum();return P,F if v>0 else F[:,::-1],np.full(len(F),4),np.zeros(len(F),int),dict(diag=np.array(sorted(M.diag)))
MOUTHZ=(NOSETIP[2]+CHIN)/2-.005
def cheek_guards(M,role,rim,H,ck,N,front):
    """on his face, hung from the rim: as many columns as the rim has between its two edges, following the original's outline"""
    lf,lb=ladder(ck[0],ck[1],6,lambda x,y:4e-4*(x[...,1]-y[...,1])**2+1e-3*np.clip(.02-(y[...,0]-x[...,0]),0,None)**2,False)
    I=[i for i in range(len(H)) if abs(H[i]-H).size and H[np.abs(H-max(ck[0][0,0]/.13,EYESIDE)).argmin()]-1e-6<=H[i]<=H[np.abs(H-ck[1][0,0]/.13).argmin()]+1e-6]
    if len(I)<2:I=[I[0],I[0]+1]
    fr=np.array([(H[i]-H[I[0]])/(H[I[-1]]-H[I[0]]) for i in I]);corner=int(np.abs(H[I]-FRONT).argmin())
    for g_ in(1,-1):
        prev=[rim[i] if g_>0 else rim[(N-i)%N] for i in I];out=[max(np.hypot(M.P[v][0],M.P[v][1]-CY)-headr(H[i],M.P[v][2])[0]-CHEEK,0) for v,i in zip(prev,I)];zt=[M.P[v][2] for v in prev]
        for (tf,zf),(tb,zb) in zip(lf[1:]/[.13,1],lb[1:]/[.13,1]):
            tf=max(tf,np.interp(zf,[EYE-.045,EYE-.018],[0,EYESIDE]));tb=max(tb,tf+.1);th=tf+(tb-tf)*fr
            if 0<corner<len(I)-1:                                                    # one column runs down the edge of his face
                tm=np.clip(CORNER((zf+zb)/2),tf+.25*(tb-tf),tb-.25*(tb-tf));th=np.interp(fr,[0,fr[corner],1],[tf,tm,tb])
            cur=[]
            for q,(a,ou,z3) in enumerate(zip(th,out,zt)):
                z=min(zf+(zb-zf)*(a-tf)/max(tb-tf,1e-3),z3-.004);r=np.nanmax([headr(a,z)[0],headr(a,max(z,CHIN+.007)+.02)[0]-.006]+([headr(a+q_,z)[0]-.003 for q_ in(-.05,.05)] if z<CHIN+.059 else []))+CHEEK+ou*max(0,1-(z3-z)/.05);cur.append(M.pt([g_*r*np.sin(a),CY+r*np.cos(a),z]))
            for a in range(len(I)-1):M.quad(*((prev[a],prev[a+1],cur[a+1],cur[a]) if g_>0 else (prev[a+1],prev[a],cur[a],cur[a+1])),2 if front else 0)
            role+=[1]*(len(M.F)-len(role));prev=cur
def nose_guard(M,role,rim,n,Pn,Fn):
    S=dense(Pn,Fn,16);zt2,zb=S[:,2].max(),S[:,2].min();wd=lambda z:np.ptp(S[abs(S[:,2]-z)<.004][:,0])/2 if (abs(S[:,2]-z)<.004).any() else 0;modtip=nosetip(n);c=rim[0];z0=M.P[c][2];share=min(1.,(z0-zb)/max(z0-modtip,.01));line=lambda z:np.interp(-z,[-NOSETOP[2],-NOSEMID[2],-NOSETIP[2]],[NOSETOP[1],NOSEMID[1],NOSETIP[1]])
    r1,l1=rim[1],rim[-1];w=max(wd(min(zt2,z0)-.006)*1.6,.017);ids=[]
    for v in(r1,l1):                                                                # the rim gets a point where the guard begins
        a,b=M.P[c],M.P[v];x=M.pt(a+(b-a)*(w/abs(b[0]-a[0])));ids.append(x)
        for k,fa in enumerate(M.F):
            if c in fa and v in fa and M.G[k]==0 and role[k]==0:M.F[k]=tuple(x if y==v else y for y in fa);M.F.append(tuple(x if y==c else y for y in fa));M.G.append(0);role.append(0);break
    prev=[ids[0],c,ids[1]]
    for q in(.35,.7,1.):
        zz=z0-q*share*(z0-NOSETIP[2]);ww=max(wd(z0-q*(z0-zb)*.97)*1.6,.004);y=line(zz)+NOSE;cur=[M.pt([ww,y,zz]),M.pt([0,y+.004,zz-(.004 if q==1 else 0)]),M.pt([-ww,y,zz])]
        for a in(0,1):M.quad(prev[a+1],prev[a],cur[a],cur[a+1],0)
        role+=[2]*(len(M.F)-len(role));prev=cur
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
CROWN=dense(BP,HEAD_F,10);CROWN=CROWN[CROWN[:,2]>RING-.01]
def clear_top(P,F,gap=.006):
    """where his crown comes through, the points of that triangle go up"""
    P=P.copy()
    for _ in range(30):
        h=-above_bowl(P,F,CROWN)+0;n=np.where(np.isfinite(h)&(h<gap-1e-4))[0]
        if not len(n):break
        a,b,c=[P[F[:,i]] for i in range(3)];d=(b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0];ok=abs(d)>1e-10;d=np.where(ok,d,1);q=CROWN[n][:,None,:2]-a[None,:,:2];u=(q[...,0]*(c-a)[:,1]-q[...,1]*(c-a)[:,0])/d;v=((b-a)[:,0]*q[...,1]-(b-a)[:,1]*q[...,0])/d;hit_=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);z=np.where(hit_,a[:,2]+u*(b-a)[:,2]+v*(c-a)[:,2],-9);k=z.argmax(1);push=np.zeros(len(P))
        for i,(t,j) in enumerate(zip(k,n)):
            for x in F[t]:push[x]=max(push[x],gap-h[j])
        P[:,2]+=push
    return P
def nosetip(n):return float(base(np.array([[0,.257,FACE_MARKS[3]+landmarks(n)[0]-FACE_MARKS[0]]]),landmarks(n))[0,2])
if __name__=='__main__':
    for n in [int(x) for x in sys.argv[1:]] or FIVE:
        try:P,F,role,pc,I=sphere(n)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__);t=[x for x in t if '/helmets/' in x.filename];print('FAIL',n,NAMES[n][0][:20],repr(e)[:70],[(x.filename[-9:],x.lineno) for x in t[-3:]],flush=True);continue
        np.savez(f'c{n}.npz',P=P,F=F,role=role,pc=pc,sec=role==3,diag=I['diag']);print(NAMES[n][0],'columns',I['cols'],'triangles',int((role!=3).sum()),'cols at',np.degrees(I['H']).round().astype(int),'move',I['s'].round(2),flush=True)
