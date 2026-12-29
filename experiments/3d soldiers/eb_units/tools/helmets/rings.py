"""The cup of a helmet: the original's own shape, enlarged evenly until his head is inside, then made of clean rings.
1. SIZE (Place): length, height and width grow by one and the same factor, eyes on eyes. Only the edge may lean: evenly, so that a straight edge stays straight, up from his eyes and down at the back of his longer head.
2. RINGS (Helmet): 12 points round, every ring the original's own cross-section, from a flat ring above the edge up to the top.
3. EDGE: the original's lower edge, traced by hand on its side view (rims.json); between it and the lowest ring one band, and one more row where a peak or neck guard leaves the bowl."""
from slices import *
from recognise import by_hand
from scipy.spatial import ConvexHull
# SECTION: LANDMARKS -- his face and the originals'
NOSE_BASE,LIPS=spot(0,.213,1.558)[2],1.520                                       # his mouth: a third of the way from the nose down to the chin
FRONT,BACK=BP[(abs(BP[:,2]-BROW)<.004)][:,1].max(),BP[(abs(BP[:,2]-BROW)<.004)][:,1].min()
MOD_MID=(.207-.118)/2                                                            # middle of the mod's head at the brow
MID=(FRONT+BACK)/2
CROWN=BP[:,2].max()
EAR=dict(y=(.034,.092),z=(EYE-.088,EYE-.004))                                    # where his ears belong: from under the eyes' height to the foot of the nose, behind the middle of the cheek
GAP=.006                                                                         # between his face and what hangs before it
BRIM=.5                                                                          # cartoon look: peak, brim and neck guard stick out half as far again
CURLY,LONGER=np.radians(48),1.2                                                  # cartoon look: a curled tip bends this much further and is this much longer
SMALL,LARGE=1.05,1.17                                                            # how much an original may grow
BACK_LOW,BACK_DEEP=1.552,1.445                                                   # the back reaches down to his neck, and not onto his shoulders
MARKS={int(k):v for k,v in json.load(open('marks.json')).items()}                # eyes, nose, mouth, chin and ears of every original, read off its paint
RIMS={int(k):np.array(v) for k,v in json.load(open('rims.json')).items()}        # the lower edge of every original seen from the side: (forwards, height), front to back
SKULL=None
def skull():
    """points all over his head, his nose left out"""
    global SKULL
    if SKULL is None:S=dense(BP,SK,8);SKULL=S[(S[:,2]>1.47)]
    return SKULL
class Place:
    """where a point of the original belongs on his head"""
    def __init__(s,n,size=1.1):s.n=n;s.size=size;s.dy=0.;s.lean=(0.,0.);s.ends=(FRONT,BACK);s.e=MARKS[n]['eyes'];s.my=0.
    def even(s,P):P=np.asarray(P,float);return np.stack([P[...,0]*s.size,(P[...,1]-s.my-MOD_MID)*s.size+MID+s.dy,(P[...,2]-s.e)*s.size+EYE],-1)
    def side(s,L):
        """a line of the side view"""
        return s.even(np.c_[0*L[:,0],L])[:,1:]
    def leaning(s,P):
        """the edge up in front and down behind, less and less upwards, not at all from the crown up"""
        P=np.array(P,float);f,b=s.ends;a,c=s.lean;w=np.clip((CROWN-P[...,2])/(CROWN-EYE-.05),0,1);P[...,2]+=w*(a+(c-a)*(f-P[...,1])/(f-b));return P
    def __call__(s,P):return s.leaning(s.even(P))
    def back(s,P):
        """his place -> the original's"""
        P=np.array(P,float);Q=P.copy()
        for _ in range(12):Q=Q+(P-s.leaning(Q))
        return np.stack([Q[...,0]/s.size,(Q[...,1]-MID-s.dy)/s.size+MOD_MID+s.my,(Q[...,2]-EYE)/s.size+s.e],-1)
# SECTION: MEASURE -- the original's outline
def pieces(n,k):
    R=recog_(n);return [(k(p),f,q) for p,f,q in R['out']]
def joined(L):
    P=[];F=[];o=0
    for p,f in L:P.append(p);F.append(np.asarray(f)+o);o+=len(p)
    return np.vstack(P),np.vstack(F)
def side_view(P,F,k=1000,splinters=False,neck=9.):
    """the outline seen from the side, as one line of (y, z)"""
    o=np.array([-.6,1.2]);m=np.zeros((1300,1300),np.uint8)
    for f in F:cv2.fillPoly(m,[((P[f][:,1:]-o)*k).round().astype(np.int32)],1)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    if neck<8:m[int((neck-1.2)*k):]=0
    if splinters:u=int((EYE+.06-1.2)*k);m[u:]=cv2.morphologyEx(np.vstack([np.repeat(m[u:u+1],40,0),m[u:]]),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))[40:]    # what is left of a comb that is a piece of its own
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0];return c/k+o
def side_view_of(m,k=1000,o=np.array([-.6,1.2])):
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0];return c/k+o
def walk(X,step=.004):return at(np.asarray(X),step)
def on_top(n,place):
    """what stands in the middle of the top as one small thing (a point, a stem, a knob): its lower, wide part is still the bowl's roof. Its pieces, and the height where it is thinnest: from there up it is a knob"""
    L=[(p,f) for p,f,q in pieces(n,place) if q==4 and abs(p[np.unique(f)][:,0]).max()<.07 and np.ptp(p[np.unique(f)][:,1])<.13 and abs(p[np.unique(f)][:,0].mean())<.02]
    if any(q==4 and np.ptp(p[np.unique(f)][:,1])>.15 for p,f,q in pieces(n,place)):return [],9.
    if not L or max(p[np.unique(f)][:,2].max() for p,f in L)<max(p[np.unique(f)][:,2].max() for p,f,q in pieces(n,place) if q==0)+.006:return [],9.
    S=np.vstack([dense(p,f,20).reshape(-1,3) for p,f in L]);z=np.arange(S[:,2].min()+.002,S[:,2].max()-.009,.003);w=np.array([max(np.ptp(S[abs(S[:,2]-h)<.004][:,:2],0)) if (abs(S[:,2]-h)<.004).any() else 9. for h in z]);wide=int(w.argmax()) if len(w) and np.ptp(S[:,2])>.03 else 0
    if len(w) and w[wide]>=.05 and wide*.003>.024:return [],9.                       # rods and brackets
    if w[wide]<.05:wide=0                                                          # no roof: only a knob, a ball or a spike
    k=wide+int(np.argmax(w[wide:]<=1.1*w[wide:].min()));return L,float(z[k])

def ring_point(th,r,z):return np.stack([r*np.sin(th),CY+r*np.cos(th),z+0*r],-1)
class Surface:
    """the outside of the original, asked from the axis (direction, height) or from the side (forwards, height)"""
    def __init__(s,P,F):s.P,s.F=P,F
    def out(s,th,z):
        from crests import hit
        th,z=np.broadcast_arrays(np.atleast_1d(th).astype(float),z);u=np.c_[np.sin(th)+1e-5,np.cos(th),0*th];o=np.c_[0*th,0*th+CY,z+1e-5];return np.nan_to_num(hit(s.P,s.F,o,u),nan=0.)
    def wide(s,yz):
        from crests import hit
        yz=np.atleast_2d(yz);return np.nan_to_num(hit(s.P,s.F,np.c_[0*yz[:,0]+1e-5,yz+[1e-5,1e-5]],np.tile([1.,0,0],(len(yz),1))),nan=0.)
def hollow(r,z):
    """(how deep, where): the deepest hollow of a profile above its lip; under it a peak, brim or guard sticks out"""
    d,at_=0.,0
    for j in range(3,len(r)):
        l=r[0]+(r[j]-r[0])*(z[1:j]-z[0])/max(z[j]-z[0],1e-4)-r[1:j];i=int(l.argmax())
        if l[i]>d and r[0]-r[i+1]>.006:d,at_=float(l[i]),i+1
    return d,at_
def cut_through(P,F,c,d):
    """where the plane through c along d (y, z) cuts the triangles: points (across, along)"""
    nrm=np.array([-d[1],d[0]]);h=(P[:,1:]-c)@nrm;u=np.c_[P[:,0],(P[:,1:]-c)@d];hf=h[F];S=[]
    for t in F[(hf.min(1)<0)&(hf.max(1)>=0)]:
        for a,e in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            if (h[a]<0)!=(h[e]<0):k=h[a]/(h[a]-h[e]);S.append(u[a]+(u[e]-u[a])*k)
    return np.array(S).reshape(-1,2)
def section(P,F,f,b,c,th):
    """a ring: the tightest line without hollows round the original's cross-section in the plane through the front point f and the back point b (y, z). How far it is from c in the directions th"""
    d=(f-b)/max(np.linalg.norm(f-b),1e-9);S=cut_through(P,F,c,d);S=S[(S[:,1]<(f-c)@d+.004)&(S[:,1]>(b-c)@d-.004)];S=np.vstack([S,[[0,(f-c)@d],[0,(b-c)@d]]]);S=np.vstack([S,S*[-1,1]])
    if np.ptp(S,0).min()<1e-4:return np.full(len(th),np.nan)
    e=ConvexHull(S).equations;v=np.c_[np.sin(th),np.cos(th)];q=v@e[:,:2].T;return np.where(q>1e-9,-e[:,2]/np.where(q>1e-9,q,1),np.inf).min(1)
def levels(G,k):
    """the k steps along a row of rings (or of widths) that keep the shape best (least squares, straight in between)"""
    n=len(G);G=np.asarray(G,float).reshape(n,-1);E=np.full((n,n),1e9)
    for i in range(n):
        for j in range(i+1,n):E[i,j]=((G[i:j+1]-np.linspace(G[i],G[j],j-i+1))**2).sum()*3/max(G.shape[1],3)+2e-6
    V=np.full(n,1e9);V[0]=0;bk=[]
    for _ in range(k):T=V[:,None]+E;bk.append(T.argmin(0));V=T.min(0)
    q=[n-1]
    for b in bk[::-1]:q.append(int(b[q[-1]]))
    return sorted(set(q))
def strip_(P,a,b):
    """squares, and triangles where one row has more points, between an upper row a and a lower row b, both from front to back"""
    way=lambda r:np.maximum.accumulate(np.arctan2(P[r][:,0],P[r][:,1]-CY));ta,tb=way(list(a)),way(list(b));i=j=0;Q=[];n,m=len(a)-1,len(b)-1
    while i<n or j<m:
        if i<n and j<m and abs(ta[i+1]-tb[j+1])<.09:Q.append((b[j],b[j+1],a[i+1],a[i]));i+=1;j+=1
        elif j==m or i<n and ta[i+1]<tb[j+1]:Q.append((b[j],a[i+1],a[i],a[i]));i+=1
        else:Q.append((b[j],b[j+1],a[i],a[i]));j+=1
    return Q
# SECTION: HELMET
class Helmet:
    """R: the rings (half: 7 points from front to back), rim: the finished lower edge, foot: where peak or guard leaves the bowl"""
    def __init__(s,n):
        s.n=n;s.bent=None;s.place=Place(n)
        if by_hand('skin',n):return                                               # an animal's skin: hide() places it
        for size in np.arange(SMALL,LARGE+.001,.02):                              # as small as his head lets it be
            my=s.place.my;s.place=Place(n,float(size));s.place.my=my;s.build();c=(s.R[0][0,1]+s.R[0][-1,1])/2-MID-.008
            if abs(c)>.004:s.place.my+=c/size;s.build()                               # the cup sits in the middle of his head
            if s.through()<.004:break
        s.settle()
    def build(s):
        n=s.n;L=pieces(n,s.place.even);P,F=joined([(p,f) for p,f,q in L if q==0]);s.neck=max(on_top(n,s.place.even)[1],P[np.unique(F)][:,2].max()+.002);r=recog_(n);Pc=s.place.even(r['comp'][0]);Fc=r['comp'][1];m=by_hand('mask part',n)
        if m is not None:gone={tuple(x) for x in original(n)[0][np.unique(recog.parts(*original(n)[:2])[m])].round(4).tolist()};out=lambda p,f:f[~np.array([all(tuple(v) in gone for v in p[t].round(4).tolist()) for t in f])];Fc=out(r['comp'][0],Fc);L=[(p,out(q0,f),q) for (p,f,q),(q0,_,_) in zip(L,r['out'])];P,F=joined([(p,f) for p,f,q in L if q==0 and len(f)])
        low=Fc[Pc[Fc][:,:,2].max(1)<BROW+.045]
        if s.neck<8:P,F=joined([(P,F)]+on_top(n,s.place.even)[0])
        s.P,s.F=joined([(P,F),(Pc,low)]) if len(low) else (P,F);s.trace=T=s.place.side(RIMS[n]);S=Surface(s.P,s.F);s.S=S
        D=dense(s.P,s.F,40).reshape(-1,3);D=D[(D[:,2]<BROW+.10)&(D[:,1]>CY)];Da=np.arctan2(abs(D[:,0]),D[:,1]-CY);Dr=np.hypot(D[:,0],D[:,1]-CY);s.fine=th=np.radians(np.arange(0,181,5.));lip=[];foot=[];s.prof=[]
        zs=np.arange(T[:,1].min()-.05,BROW+.10,.003)
        U=T[np.r_[True,np.diff(np.minimum.accumulate(T[:,0]))<-1e-4]];sl=lambda a,b:(a[1]-b[1])/(a[0]-b[0]);step=lambda y:np.where(y>U[0,0],U[0,1]+(y-U[0,0])*sl(U[0],U[1]),np.where(y<U[-1,0],U[-1,1]+(y-U[-1,0])*sl(U[-2],U[-1]),np.interp(y,U[::-1,0],U[::-1,1])))
        for t in th:                                                              # the lip in every direction: the first spot, from below, that lies on or over the traced edge
            r_=S.out(np.full(len(zs),t),zs);y=CY+r_*np.cos(t);ok=(zs>=step(y))&(r_>.05);i=int(ok.argmax()) if not by_hand('hat',n) else int(np.where(zs<BROW+.03,r_,0).argmax());w=r_[i:i+11];jump=w.max()>r_[i]+.03;i+=int(w.argmax()) if jump else 0;pr=np.c_[r_[i:],zs[i:]];pr=pr[pr[:,0]>.03];pr[0,0]=max(pr[:4,0])
            if np.cos(t)>.3 and not jump and pr[0,0]<np.median(pr[4:12,0])+.012 and not by_hand('hat',n):                             # a peak is a thin sheet, a little above or below the traced line
                up=D[:,2]-step(D[:,1]);m=(abs(Da-t)<.045)&(up>-.014)&(up<.028)&(Dr<np.median(pr[4:12,0])+.08)
                if m.any() and Dr[m].max()>np.median(pr[4:12,0])+.018:j=np.where(m)[0][Dr[m].argmax()];jump=True;pr=np.vstack([[Dr[j],D[j,2]],pr[pr[:,1]>D[j,2]+.004]]);pr[1:4,0]=np.minimum(pr[1:4,0],np.median(pr[4:12,0])+.004)
            d,k=hollow(*pr[pr[:,1]<pr[0,1]+.12].T);s.prof.append(pr);lip.append([pr[0,0],step(CY+pr[0,0]*np.cos(t)) if not by_hand('hat',n) and not(jump and np.cos(t)>.3) else pr[0,1]]);foot.append(pr[k] if d>.003 and pr[0,0]-pr[k,0]>.007 and pr[k,1]-pr[0,1]<.10 else [np.nan]*2)
        lip,foot=np.array(lip),np.array(foot);on=np.isfinite(foot[:,0])
        s.round=on.mean()>.65
        for m in(range(0,19),range(36,17,-1)) if not s.round else ():                                    # a peak goes on from the front, a guard from behind
            stop=False;miss=0
            for i in m:
                miss=0 if on[i] else miss+1;stop=stop or miss>1
                if stop:on[i]=False
        if on[:19].sum()<3:on[:19]=False
        if on[18:].sum()<3:on[18:]=False
        g=np.where(on)[0]
        for i in range(37):
            if len(g) and not on[i] and on[max(i-1,0)] and on[min(i+1,36)]:on[i]=True
        for c in(0,1):
            if len(g):foot[:,c]=np.interp(range(37),g,foot[g,c])
        if s.round:on[:]=True;w=np.cos(np.outer(th,range(4)));foot=w@np.linalg.lstsq(w,foot,rcond=None)[0]      # a brim all round leaves the bowl in one even line
        foot[~on]=lip[~on];s.lip,s.foot,s.on=lip,foot,on
        # the lowest whole ring: a plane just above the edge (above the hollow where something sticks out)
        yz=np.c_[CY+foot[:,0]*np.cos(th),foot[:,1]];inner=np.vstack([yz,[q for q in T if yz[-1,0]<q[0]<yz[0,0] and not on[int(np.abs(CY+lip[:,0]*np.cos(th)-q[0]).argmin())]] or yz[:1]]);best=None
        for m in np.arange(-.05,.62,.01):
            c=(inner[:,1]-m*inner[:,0]).max();v=(c+m*yz[:,0]-yz[:,1]).mean()+.02*abs(m)
            if best is None or v<best[0]:best=(v,m,c)
        dT=np.diff(T,axis=0);steep=(-dT[:,1]>.8*np.abs(dT[:,0]))&(-dT[:,1]>.008);s.step=None          # where the edge turns down behind the ear or beside the face
        if steep.any() and not s.round:
            i=int(np.argmax(steep));j=i
            while j+1<len(dT) and steep[j+1]:j+=1
            if T[i,1]-T[j+1,1]>.045:s.step=(i,j+1)
        if s.step:
            y0=T[i,0];fro=np.vstack([yz[(yz[:,0]>y0)&(th<2.)],T[:i+1]]);best=min(((c+m*fro[:,0]-fro[:,1]).mean()+.05*abs(m-.1),m,c) for m in np.arange(-.05,.36,.01) for c in[(fro[:,1]-m*fro[:,0]).max()])
        _,m,c=best;base=lambda y:c+m*y;gap=base(yz[:,0])-yz[:,1]
        if s.step:q=(T[i]+T[j+1])/2;q=np.array([np.interp(q[1],T[i:j+2][::-1,1],T[i:j+2][::-1,0]),q[1]]);E=float(np.arctan2(max(S.wide(q)[0],.03),q[0]-CY));E=np.clip(E,np.radians(35),np.radians(130))
        else:E=np.pi/2
        # front and back of the bowl, seen from the side, from that plane up to the top
        o=np.array([-.6,1.2]);M=np.zeros((1300,1300),np.uint8)
        for f in joined([(P,F),(Pc,low)])[1] if False else F:cv2.fillPoly(M,[((P[f][:,1:]-o)*1000).round().astype(np.int32)],1)
        for f in low:cv2.fillPoly(M,[((Pc[f][:,1:]-o)*1000).round().astype(np.int32)],1)
        M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));yy,xx=np.mgrid[:1300,:1300]/1000.;M[(yy+o[1])<base(xx+o[0])]=0
        if s.neck<8:M[int((s.neck-1.2)*1000):]=0
        if by_hand('tail',n):M[:,:int((yz[-1,0]+.6)*1000)-2]=0
        if any(q==4 and np.ptp(p[:,1])>.13 and abs(p[:,0]).max()<.06 for p,f,q in L):u=int((EYE+.07-1.2)*1000);M[u:]=cv2.morphologyEx(np.vstack([np.repeat(M[u:u+1],40,0),M[u:]]),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))[40:]
        C=side_view_of(M);top=int(np.where(C[:,1]>C[:,1].max()-.003)[0].mean().round());h=C[:,1]-base(C[:,0]);i0,i1=int((C[:,0]-1.2*h).argmax()),int((C[:,0]+1.2*h).argmin());N=len(C);go=lambda a,b,d:C[np.arange(a,a+d*((d*(b-a))%N)+d,d)%N];fa=min((go(i0,top,1),go(i0,top,-1)),key=len);ba=min((go(i1,top,1),go(i1,top,-1)),key=len)
        g=np.linspace(0,1,41);on_=lambda X:(lambda l:np.c_[np.interp(g*l[-1],l,X[:,0]),np.interp(g*l[-1],l,X[:,1])])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))+1e-9*np.arange(1,len(X))]);A,B=on_(fa),on_(ba);tilt=lambda p,q:np.arctan2(p[1]-q[1],p[0]-q[0]);t0=tilt(A[0],B[0]);J=[0]
        for a in range(1,40):                                                     # which back point belongs to which front point: every ring lies a little flatter than the one below
            k=np.arange(J[-1],41);J.append(int(k[np.argmin([abs(tilt(A[a],B[q])-t0*(1-g[a])) if A[a][0]-B[q][0]>.01 else 1 for q in k])]))
        J=np.array(J+[40]);thin=A[:,0]-B[J][:,0]<.03;l=max(1,int(np.argmax(thin)) if thin.any() else 40);J=np.maximum.accumulate(np.clip(J,np.floor(.75*np.arange(41)),np.ceil(1.3*np.arange(41)+1)).astype(int).clip(0,40));J[l:]=np.round(np.linspace(J[l-1],40,41-l+1)[1:]).astype(int);B=B[J];ok=P[F][:,:,2].min(1)<=s.neck;PF=(P,F[ok])
        def rings(t):
            G=[]
            for v,p,q in zip(g[:-1],A[:-1],B[:-1]):
                mid=(p+q)/2;d=p-q;y0=CY+(mid[0]-CY)*min(v*2.5,1);c_=q+d*np.clip((y0-q[0])/(d[0] if abs(d[0])>1e-4 else 1e-4),.25,.75);r_=section(*(joined([PF,(Pc,low)]) if v<.12 and len(low) else PF),p,q,c_,t);d=d/max(np.linalg.norm(d),1e-9);r_=r_ if np.isfinite(r_).all() else np.full(len(t),np.linalg.norm(p-q)/2);G.append(np.c_[r_*np.sin(t),c_[0]+r_*np.cos(t)*d[0],c_[1]+r_*np.cos(t)*d[1]])
            return np.array(G)
        s.middle=np.vstack([A,B[::-1]]);s.top=np.array([0,*((A[-1]+B[-1])/2)]);X=rings(th);X[0]=np.where((X[0][:,0]<.8*X[2][:,0])[:,None],X[2]-[0,0,A[2][1]-A[0][1]],X[0])
        # the 7 directions: the outline's own corners
        def bad(ix):
            t=0
            for a,b in zip(ix[:-1],ix[1:]):
                w=np.linspace(0,1,b-a+1)[:,None]
                for q in(1,10,20,28):t+=((X[q][a:b+1]-(X[q][a]*(1-w)+X[q][b]*w))**2).sum()
            return t
        e=int(np.abs(th-E).argmin());fr=min(((a,b) for a in range(2,e-3) for b in range(a+2,e-1)),key=lambda q:bad((0,*q,e)));bk=min(((a,b) for a in range(e+2,33) for b in range(a+2,35)),key=lambda q:bad((e,*q,36)));s.k=k=np.array([0,*fr,e,*bk,36]);s.th=th[k];s.e=3
        G=np.concatenate([X[:,k],np.tile(s.top,(1,7,1))]);q=levels(G,9 if by_hand('pushed up',n) or 8>s.neck>C[:,1].max()-.03 or self_curls(A) else 6);s.R=[G[i].copy() for i in q[:-1]]
        # the edge, a point in every direction and at every corner of the traced line
        s.gap=gap[k];R=[];run=lambda y,z:None;near=s.gap<.014;pts=[(ring_point(th[i],*lip[i]),c_) for c_,i in enumerate(k)];tr=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T,axis=0),axis=1))]
        def along(p):
            d=np.diff(T,axis=0);t=np.clip(((p-T[:-1])*d).sum(1)/(d*d).sum(1),0,1);i=int(np.linalg.norm(T[:-1]+t[:,None]*d-p,axis=1).argmin());return tr[i]+t[i]*np.linalg.norm(d[i])
        R=[(along(p[1:]),p,c_) for p,c_ in pts]
        X_=S.wide(T);yes=(X_>.06)|(X_>.03)&(T[:,0]>.21);yes[[0,-1]]=False;X_=np.interp(tr,tr[yes],X_[yes]) if yes.any() else 0*tr+.13; wide_=lambda q:max(float(np.interp(along(q),tr,X_)),.03)      # just outside the original's edge there is nothing to meet: as wide as its neighbours
        if s.step:
            i0_,j0_=s.step;mz=(T[i0_,1]+T[j0_,1])/2;im=int(np.abs(T[i0_:j0_+1,1]-mz).argmin())+i0_;half=im if abs(T[im,1]-mz)<.03 and i0_<im<j0_ else None
            q=T[im] if half is not None else np.array([np.interp(mz,T[i0_:j0_+1][::-1,1],T[i0_:j0_+1][::-1,0]),mz]);R=[r_ for r_ in R if r_[2]>3 and r_[1][1]<T[j0_:,0].max()-.012 or r_[2]<3 and r_[1][1]>T[i0_,0]+.012];R.append((along(q),np.array([wide_(q),*q]),3));s.corner=tr[i0_]
        for i,q in enumerate(T[1:-1]):
            if s.step and half==i+1:continue
            x=float(X_[i+1])
            if x>.03 and max(r_[1][1] for r_ in R)-.012>q[0]>min(r_[1][1] for r_ in R)+.012:R.append((tr[i+1],np.array([x,*q]),-1))
        if by_hand('hat',n):R=[(float(c_),p,c_) for _,p,c_ in R if c_>=0]
        R.sort(key=lambda r_:r_[0]);keep=[]
        for r_ in R:                                                              # a direction next to a corner takes the corner
            if keep and np.linalg.norm(r_[1]-keep[-1][1])<.012:
                if keep[-1][2]<0:keep[-1]=(keep[-1][0],keep[-1][1],r_[2])
                elif r_[2]<0 and keep[-1][2] not in(0,3,6):keep[-1]=(r_[0],r_[1],keep[-1][2])
                continue
            keep.append(r_)
        s.rim=np.array([r_[1] for r_ in keep]);s.col=np.array([r_[2] for r_ in keep]);s.at=np.array([r_[0] for r_ in keep])
        s.feet=np.array([ring_point(th[i],*foot[i]) for i in k]);s.flared=on[k]
    def through(s,rows=None):
        """how far his head comes through the bowl, in metres (all but the worst hundredth of it)"""
        from crests import hit
        P,Q=s.mesh(s.place);T=tri(Q);K=skull();K=K[(K[:,0]>=-1e-6)&(K[:,2]>EYE+.03)][::2];o=np.array([1e-4,CY,1.66]);u=K-o;r=np.linalg.norm(u,axis=1);d=hit(P,T,np.broadcast_to(o,u.shape),u/r[:,None]);return float(np.percentile(np.nan_to_num(r-d,nan=-1),98.5 if rows is None else rows))
    def settle(s):
        """up from his eyes, down to his neck; then the details that stick out, the curled tip, and the last bit of room"""
        pl=s.place;Q=pl.even;rim=s.rim;x=rim[:,0];front=rim[0,1];unlean=lambda R:np.c_[R[:,0]/pl.size,(R[:,1]-MID-pl.dy)/pl.size+MOD_MID+pl.my,(R[:,2]-EYE)/pl.size+pl.e];s.middle0=unlean(np.c_[0*s.middle[:,0],s.middle]);s.mark0=np.c_[s.rim[:,0]/pl.size,(s.rim[:,1]-MID-pl.dy)/pl.size+MOD_MID+pl.my,(s.rim[:,2]-EYE)/pl.size+pl.e];pl.ends=(float(rim[0,1]),float(rim[-1,1]));xs=np.linspace(.040,.082,8);z=np.interp(xs,np.maximum.accumulate(x[:4])+1e-6*np.arange(len(x[:4])),rim[:4,2]);up=0. if by_hand('mask',s.n) else float(np.clip(EYETOP+.004-z.min(),0,.05));b=float(rim[-1,2]);down=float(np.clip(BACK_LOW-b,-.035,0)) if b>BACK_LOW else float(np.clip(BACK_DEEP-b,0,.12));pl.lean=(up,down);s.swell()
        if not by_hand('mask',s.n):                                               # the lip sticks out further and hangs lower: his eyes stay free under it too
            r_=s.rows()[2];z=np.interp(xs,np.maximum.accumulate(r_[:4,0])+1e-6*np.arange(4),r_[:4,2]);pl.lean=(up+float(np.clip(EYETOP+.003-z.min(),0,.05)),down)
        s.curl();s.room()
        from crests import hit
        q=EYES.reshape(-1,3)
        for _ in range(8 if not by_hand('mask',s.n) else 0):                      # and seen from straight ahead nothing covers them
            V,Q=s.mesh()
            if not np.isfinite(hit(V,tri(Q),q-[0,.03,0]+[1e-5,0,1e-5],np.tile([0,1.,0],(len(q),1)))).any():break
            pl.lean=(pl.lean[0]+.003,pl.lean[1])
    push=None
    def room(s):
        """a corner of his forehead that still shows: the points round it, a few millimetres"""
        from crests import hit
        K=dense(BP,SK,12);K=K[(K[:,0]>=-1e-6)&(K[:,2]>EYE-.06)];o=np.array([1e-4,CY,1.66]);u=K-o;r=np.linalg.norm(u,axis=1);u=u/r[:,None];V,Q=s.mesh();n=len(V)//2;s.push=np.zeros(n)
        for _ in range(12):
            V,Q=s.mesh();V,T=V[:n],tri(Q);T=T[(T<n).all(1)];d=hit(V,T,np.broadcast_to(o,u.shape),u);need=np.nan_to_num(r+.0015-d,nan=-1);need[need>.03]=0
            if need.max()<.0005:break
            m=need>0;c=(o+u*d[:,None])[m];k=cKDTree(V).query(c,3)[1];mv=np.zeros(n)
            for j in range(3):np.maximum.at(mv,k[:,j],need[m])
            s.push=np.minimum(s.push+mv,np.where(V[:,2]>EYE+.02,.012,.02))
    def rows(s):
        """base ring, feet, rim as finished points in his place"""
        lean=s.place.leaning;base=lean(s.R[0]);rim=lean(s.rim);feet=lean(s.feet)
        for i,c in enumerate(s.col):                                              # the lip further out: along its own line, most in front and behind
            if c>=0 and s.flared[c]:v=rim[i]-feet[c];w=np.linalg.norm(v[:2]);rim[i]=feet[c]+v*(1+BRIM*(1. if w<.10 else .3)*(.25+.75*abs(np.cos(s.th[c]))))
        return base,feet,rim
    def mesh(s,place=None):
        """points, squares (a triangle repeats its last point), both halves"""
        lean=s.place.leaning;base,feet,rim=s.rows();R=[lean(r) for r in s.R];top=lean(s.top);P=[*R[0]];Q=[];n=7;own=np.zeros(7,int)
        near=(s.gap<.014)                                                         # there the lowest ring is the foot itself
        for c in range(7):
            if near[c]:i=np.where(s.col==c)[0];P[c]=feet[c] if s.flared[c] or not len(i) else rim[i[0]]
        for a in R[1:]:P.extend(a)
        for a in range(len(R)-1):Q+=[(n*a+c,n*a+c+1,n*a+n+c+1,n*a+n+c) for c in range(n-1)]
        o=n*(len(R)-1);t=len(P);P.append(top);Q+=[(o+c,o+c+1,t,t) for c in range(n-1)]
        r0=len(P);P.extend(rim);ids=np.arange(len(rim))+r0
        for i,c in enumerate(s.col):
            if c>=0 and near[c] and not s.flared[c]:ids[i]=c
        cols={int(c):i for i,c in enumerate(s.col) if c>=0};parts=[]
        if s.step and all(c in cols for c in(3,5,6)) or (s.gap[4:]>.034).all() and s.flared[4:].all() and all(c in cols for c in(3,4,5,6)):   # a deep back gets one more row: at the foot of the guard, or half way down
            f=[];i3=cols[3];iT=int(np.abs(s.at-s.corner).argmin()) if s.step else i3
            for c in(4,5,6):
                zr=s.rim[cols[c],2] if c in cols else np.interp(c,[3,5],[s.rim[i3,2],s.rim[cols[5],2]])
                if s.flared[c]:p=feet[c]
                else:
                    z=(s.R[0][c,2]+zr)/2;rr=float(s.S.out(s.th[c],z)[0]);a=np.hypot(s.R[0][c,0],s.R[0][c,1]-CY);b=np.hypot(s.rim[cols[c],0],s.rim[cols[c],1]-CY) if c in cols else a;rr=np.clip(rr*s.wider,min(a,b)*.97,max(a,b)*1.04);p=lean(ring_point(s.th[c],rr,z))
                f.append(len(P));P.append(p)
            parts=[(list(range(0,4)),ids[:iT+1].tolist()),([3,4,5,6],[*ids[iT:i3+1],*f]),([ids[i3],*f],ids[i3:].tolist())]
        else:parts=[(list(range(7)),ids.tolist())]
        P=np.array(P)
        if s.push is not None and len(s.push)==len(P):w=P[:,:2]-[0,CY];P[:,:2]+=w/np.maximum(np.linalg.norm(w,axis=1,keepdims=True),1e-6)*s.push[:,None]
        for a,b in parts:
            Q+=strip_(P,a,b)
        Q=[q for q in Q if len(set(q))>2];o=np.array([0,CY,1.62]);W=[]
        for q in Q:
            q=list(q);u=list(dict.fromkeys(q));u=u if u[0]!=u[-1] else u[:-1]
            if len(u)<3 or np.linalg.norm(np.cross(P[u[1]]-P[u[0]],P[u[2]]-P[u[0]]))+np.linalg.norm(np.cross(P[u[2]]-P[u[0]],P[u[-1]]-P[u[0]]))<1e-7:continue
            nrm=np.cross(P[u[1]]-P[u[0]],P[u[2]]-P[u[0]]);c=P[u].mean(0);u=u if nrm@(c-[0,CY,min(c[2],1.66)])>0 else u[::-1];W.append((*u,u[-1])[:4])
        Q=np.array(W);k=len(P);return np.vstack([P,P*[-1,1,1]]),np.vstack([Q,np.where((Q[:,2]==Q[:,3])[:,None],Q[:,[1,0,2,3]],Q[:,[1,0,3,2]])+k])
    wider=1.
    def swell(s):
        """the last millimetres of room: the whole cup a little wider, all rings alike, so its shape stays"""
        for _ in range(8):
            d=s.through()
            if d<.0015:break
            k=1+min(d,.004)/.15
            for r in[*s.R,s.rim,s.feet]:r[:,0]*=k;r[:,1]=CY+(r[:,1]-CY)*k
            s.top[2]+=min(d,.004);
            for i,r in enumerate(s.R):r[:,2]+=min(d,.004)*np.clip((r[:,2]-1.70)/.1,0,1)
            s.wider*=k
    def curl(s):
        """cartoon look for a tip that curls forward: from the hollow in front upwards its middle line bends further over, more and more towards the end, and gets longer; every ring turns along with it"""
        F=np.array([r[0,1:] for r in s.R]);h=int(F[1:-1,0].argmin())+1 if len(F)>3 else 0
        if by_hand('pushed up',s.n) or not h or max(F[h:,0].max(),s.top[1])<F[h,0]+.008 or F[h,1]<BROW+.05:return
        mid=lambda r:np.array([0,(r[0,1]+r[-1,1])/2,(r[0,2]+r[-1,2])/2]);C=[mid(r) for r in s.R[h:]]+[s.top];old=np.array(C);new=[C[0]];d=np.diff(C,axis=0);l=np.linalg.norm(d,axis=1);u=(np.cumsum(l)-l/2)/l.sum();at_=C[0]
        rot=lambda a:np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])
        for k in range(len(d)):
            m=rot(CURLY*u[k]**1.2);at_=at_+m@d[k]*LONGER;turn_=rot(CURLY*(np.cumsum(l)[k]/l.sum())**1.2);new.append(at_)
            if k<len(d)-1:s.R[h+1+k]=at_+(s.R[h+1+k]-C[k+1])@turn_.T
            else:s.top=at_
        s.bent=(old,np.array(new),u,l)
    def put(s,P,rigid=False):
        """a point of the original on his head; what stands on a curled tip goes with it"""
        P=s.place(P)
        if s.bent is None:return P
        if rigid:f=P[np.linalg.norm(P-s.bent[0][-1],axis=1).argmin()][None];return P+(s.moved(f)-f) if P[:,2].min()>s.bent[0][0,2] else P      # plumes and feathers keep their direction
        return s.moved(P)
    def moved(s,P):
        A,B,u,l=s.bent;out=P.copy();d=np.diff(A,axis=0)
        for i,p in enumerate(P):
            if p[2]<A[0,2]:continue
            t=np.clip(((p-A[:-1])*d).sum(1)/np.maximum((d*d).sum(1),1e-12),0,1);t[-1]=max(((p-A[-2])@d[-1])/(d[-1]@d[-1]),0) if t[-1]>=1 else t[-1];q=A[:-1]+t[:,None]*d;k=int(np.linalg.norm(q-p,axis=1).argmin());f=(np.cumsum(l)[k]-l[k]+t[k]*l[k])/l.sum();a=CURLY*min(f,1.)**1.2;m=np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]]);out[i]=B[k]+t[k]*(B[k+1]-B[k])+m@(p-q[k])
        return out
def self_curls(A):
    h=int(A[:,0].argmin());return A[h:,0].max()>A[h,0]+.012 and A[h,1]>BROW+.05
def tri(Q):
    Q=np.asarray(Q);T=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);return T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
