"""The helmets cut out of the originals' heads and scaled onto his.
1. CUT: the original's own faces, up to the edge that its paint shows (recognise.py); the edge gets few corners, nothing else is made up.
2. SCALE: one scale for the metal, the face's own for what hangs before it (eyes, nose, mouth, chin and ears of the original on his); a little further out only where his head would come through.
3. HIS WISHES: rims, neck guards and plume bases stand out further, plumes are closed, thin sheets get a thickness.
python3 cut.py [numbers from 1]  -> c<number - 1>.npz in the work folder"""
from build import *
from crests import hit
import rings as old
from scipy.optimize import minimize,linprog
SQUARE=BP[:,2].max()                                                            # above his crown a helmet is as round as the original
ROOM=.005                                                                        # between his skin and the metal
WISH=json.load(open(HERE+'/data/wishes.json'))                                   # how much further things stand out than on the original, and on which helmets otherwise
# SECTION: CUT -- the original's pieces with a clean edge
MORE=json.load(open(HERE+'/data/parts.json'))                                    # parts of an original that the rules of recognise.py miss: [number of the loose part, role]; -1: the rules' piece in the same place goes
@__import__('functools').lru_cache(None)
def pieces(n):
    """[(points, triangles, role)] cut from the original: 0 metal, 1 cheek guard, 2 nose guard or mask, 3 hair and feathers, 4 metal on top"""
    from recognise import parts
    L=[(p,f,q) for p,f,q in old.pieces(n,lambda p:p)]
    if str(n+1) not in MORE:return L
    P,F,U,t=original(n);G=parts(P,F)
    for k,role in MORE[str(n+1)]:
        f=G[k][:,::-1];p,g=cards(P,f,U,t) if role==2 else (P,f);p,g=weld(np.asarray(p,float),np.asarray(g));T=cKDTree(dense(P,f,8));L=[x for x in L if x[2]==3 or np.percentile(T.query(dense(x[0],x[1],4))[0],80)>.006]+[(p,g,role)]
    return L
def main_part(P,F):
    """the dome without a peak or brim of its own: of the large parts the highest"""
    I=isl(F);A=area(P,F);size=np.array([A[I==i].sum() for i in range(I.max()+1)]);return F[I==max(np.where(size>.25*size.max())[0],key=lambda i:P[F[I==i]][:,:,2].max())]
def neighbours(F):
    e={}
    for t,f in enumerate(F):
        for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):e.setdefault((min(a,b),max(a,b)),[]).append(t)
    return e
def segment_distance(p,a,b):
    d=b-a;l=d@d;t=np.clip((p-a)@d/l,0,1) if l>1e-14 else np.zeros(len(p));return np.linalg.norm(p-a-t[:,None]*d,axis=1)
def few_corners_edge(P,F,free,stays,tol,flat=.002,most=0):
    """edge collapse: only points that the cut made (free) go; the edge moves by at most tol, the surface by at most flat; stays: how much harder a point goes"""
    F=[tuple(f) for f in F];past={}
    normal=lambda f:np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]])
    while True:
        e=neighbours(F);rim={}
        for (a,b),t in e.items():
            if len(t)==1:rim.setdefault(a,[]).append(b);rim.setdefault(b,[]).append(a)
        near={}
        for a,b in e:near.setdefault(a,set()).add(b);near.setdefault(b,set()).add(a)
        of={}
        for t,f in enumerate(F):
            for v in f:of.setdefault(v,[]).append(t)
        best=None
        for u in near:
            if not free[u]:continue
            for v in(rim[u] if u in rim else near[u]):
                if P[u][0]==0 and P[v][0]!=0:continue
                if u in rim:
                    if len(rim[u])!=2:continue
                    w=[x for x in rim[u] if x!=v]
                    if not w:continue
                    w=w[0];q=np.array([P[u],*past.get((min(u,v),max(u,v)),[]),*past.get((min(u,w),max(u,w)),[])])
                    if P[u][0]==0 and P[w][0]!=0 and P[v][0]==0:c=np.linalg.norm(P[u]-P[v])
                    else:
                        c=segment_distance(q,P[w],P[v]).max();x,y=P[w]-P[u],P[v]-P[u];sharp=x@y>.35*np.linalg.norm(x)*np.linalg.norm(y)
                        if sharp and c<.016:c*=.25                                 # a splinter
                    c+=stays[u]
                    if c>tol:continue
                else:c=0
                bad=False
                for t in of[u]:
                    f=F[t]
                    if v in f:continue
                    g=tuple(v if x==u else x for x in f);n0,n1=normal(f),normal(g);l0,l1=np.linalg.norm(n0),np.linalg.norm(n1)
                    if l1<2e-6 or (l0>4e-6 and n0@n1<.5*l0*l1):bad=True;break
                    if u not in rim:c=max(c,abs((P[u]-P[v])@n1)/l1)
                if bad or u not in rim and c>flat:continue
                c+=1e-3*np.linalg.norm(P[u]-P[v])
                if best is None or c<best[0]:best=(c,u,v,w if u in rim else None)
        if best is None or len(F)<=most:break
        _,u,v,w=best
        if w is not None:past[(min(w,v),max(w,v))]=[P[u],*past.pop((min(u,v),max(u,v)),[]),*past.pop((min(u,w),max(u,w)),[])]
        F=[g for f in F for g in[tuple(v if x==u else x for x in f)] if len(set(g))==3]
    F=np.array(F);u,j=np.unique(F,return_inverse=True);return P[u],j.reshape(-1,3)
def even_faces(P,F):
    """edge flips: of the two ways to halve four points in one plane, the one without splinters"""
    F=[tuple(int(v) for v in f) for f in F]
    def least(a,b,c):
        m=1.
        for x,y,z in((a,b,c),(b,c,a),(c,a,b)):u,v=P[y]-P[x],P[z]-P[x];m=min(m,np.arccos(np.clip(u@v/(np.linalg.norm(u)*np.linalg.norm(v)+1e-12),-1,1)))
        return m
    N=lambda f:(lambda n:n/(np.linalg.norm(n)+1e-12))(np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]))
    for _ in range(12):
        done=0
        for (a,b),t in list(neighbours(F).items()):
            if len(t)!=2:continue
            f,g=F[t[0]],F[t[1]]
            if not({a,b}<=set(f) and {a,b}<=set(g)):continue
            c,d=[v for v in f if v not in(a,b)][0],[v for v in g if v not in(a,b)][0]
            if c==d or N(f)@N(g)<.985:continue
            i=f.index(a);a_,b_=(a,b) if f[(i+1)%3]==b else (b,a);p,q=(a_,d,c),(d,b_,c)
            if min(N(p)@N(f),N(q)@N(f))<.9 or min(least(*p),least(*q))<=min(least(*f),least(*g))+.02:continue
            F[t[0]],F[t[1]]=p,q;done+=1
        if not done:break
    return P,np.array(F)
def half(P,F):
    """the left half, cut at the middle plane; the other side when that one has more"""
    def side(P):
        V=list(P);G=[];mid={}
        def cut(a,b):
            k=(min(a,b),max(a,b))
            if k not in mid:t=P[a][0]/(P[a][0]-P[b][0]);p=P[a]+(P[b]-P[a])*t;p[0]=0;mid[k]=len(V);V.append(p)
            return mid[k]
        for f in F:
            s=[1 if P[v][0]>0 else -1 if P[v][0]<0 else 0 for v in f]
            if min(s)>=0:
                if max(s)>0:G.append(tuple(f))
            elif max(s)>0:
                q=[]
                for i in range(3):
                    a,b=f[i],f[(i+1)%3]
                    if s[i]>=0:q.append(a)
                    if s[i]*s[(i+1)%3]<0:q.append(cut(a,b))
                G+=[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]
        return np.array(V),np.array(G,int).reshape(-1,3)
    P=P.copy();P[abs(P[:,0])<.004,0]=0;a=side(P);Q=P*[-1,1,1];b=side(Q);area=lambda m:np.linalg.norm(np.cross(m[0][m[1]][:,1]-m[0][m[1]][:,0],m[0][m[1]][:,2]-m[0][m[1]][:,0]),axis=1).sum() if len(m[1]) else 0
    if area(b)>1.02*area(a):return b[0],b[1][:,::-1]
    return a
def area(P,F):a=P[F];return np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)/2
def split(V,T,L):
    """faces are cut in two along a line drawn on the side view"""
    V=list(V);T=[tuple(t) for t in T]
    for a,b in zip(L[:-1],L[1:]):
        d=b-a;m=np.array([-d[1],d[0]])/np.linalg.norm(d);h=lambda p:(p[1:]-a)@m;out=[];mid={};lo,hi=np.minimum(a,b)-1e-4,np.maximum(a,b)+1e-4
        for f in T:
            q=np.array([V[v] for v in f]);g=np.array([h(p) for p in q]);g[abs(g)<4e-4]=0
            if g.min()>=0 or g.max()<=0 or (q[:,1:].max(0)<lo).any() or (q[:,1:].min(0)>hi).any():out.append(f);continue
            up,down=[],[]
            for i in range(3):
                j=(i+1)%3
                if g[i]>=0:up.append(f[i])
                if g[i]<=0:down.append(f[i])
                if g[i]*g[j]<0:
                    k=(min(f[i],f[j]),max(f[i],f[j]))
                    if k not in mid:mid[k]=len(V);V.append(q[i]+(q[j]-q[i])*g[i]/(g[i]-g[j]))
                    up.append(mid[k]);down.append(mid[k])
            for u in(up,down):out+=[(u[0],u[i],u[i+1]) for i in range(1,len(u)-1)]
        T=out
    return V,T
def above_edge(n,P,F,lift=0.):
    """what lies above the helmet's lower edge, traced on the side view (rims.json): cut straight through the faces, so the edge has only the traced corners"""
    from rings import RIMS
    r=np.asarray(RIMS[n],float)+[0,lift];L=np.vstack([[.6,r[0,1]+(r[0,1]-r[1,1])/max(r[0,0]-r[1,0],1e-3)*(.0)],r,[-.6,r[-1,1]+(r[-1,1]-r[-2,1])/min(r[-1,0]-r[-2,0],-1e-3)*(-.6-r[-1,0]) if abs(r[-1,0]-r[-2,0])>.02 else r[-1,1]]]);area_=Polygon(np.vstack([L,[-.6,3],[.6,3]]));V=list(P);T=[tuple(f) for f in F]
    V,T=split(V,T,L)
    from shapely.geometry import Point
    V=np.array(V);T=np.array(T);c=V[T].mean(1)[:,1:];return V,T[[area_.contains(Point(p)) for p in c]]
EDGE_FACE=.09                                                                   # faces higher above the eyes than this are no edge
def own_faces(n):
    """the original's faces of which the metal is made; those that go on into the face or the neck are cut at the edge"""
    from recognise import parts
    from rings import RIMS
    L=pieces(n);P,F=old.joined([(p,f) for p,f,q in L if q==0 or q==4 and by_hand('tail',n)])
    if n not in RIMS or by_hand('eye holes',n) or by_hand('skin',n) or n+1 in WISH['cut as recognised']:return P,F
    if n+1 in WISH['closed ridge']:p,f=original(n)[:2];return above_edge(n,p,max(parts(p,f),key=lambda g:area(p,g).sum())[:,::-1])           # its comb is a fold of the metal itself
    if str(n+1) in WISH['trimmed']:return above_edge(n,P,F,WISH['trimmed'][str(n+1)])       # the painted cut is right but ragged: a little of it goes
    P0,F0,_,_=original(n);p,f=weld(P,F,2.5e-3);e=np.unique([v for v,t in neighbours(f).items() if len(t)==1])
    if (cKDTree(weld(P0,F0)[0]).query(p[e])[0]>2e-3).mean()<.15:return P,F         # a mesh of its own, nothing to cut
    r=np.asarray(RIMS[n],float);over=lambda q:q[:,2]>np.interp(q[:,1],r[::-1,0],r[::-1,1])+.002
    T=cKDTree(dense(P,F,24));rest=[(p,f if q>2 else f[p[f][:,:,2].min(1)<MARKS[n]['eyes']+.06]) for p,f,q in L if q in(1,2,3,4)];R=cKDTree(dense(*old.joined(rest),24)) if rest else None;out=[]
    for g in parts(P0,F0):
        g=g[:,::-1];seen=lambda q:(T.query(q)[0]<2e-3).mean() if len(q)>2 else 0.;D=[dense(P0,f[None],8) for f in g];near=np.array([seen(q) for q in D]);top_=np.array([seen(q[over(q)]) for q in D]);other=np.array([(R.query(dense(P0,f[None],8))[0]<1.5e-3).mean() for f in g]) if R is not None else 0*near;A=area(P0,g)
        if (near*A).sum()<.004 or (near*A).sum()<.06*area(P,F).sum() and (near*A).sum()<.6*A.sum():continue
        whole=np.array([over(P0[f]).all() for f in g]);use=(top_>.4)&(near>.03)&(other<.5)&(~whole|(near>.6))
        if (near*A).sum()>.9*A.sum() and len(g)<60:out.append((P0,g));continue    # a peak, a neck guard: a part of its own
        if ((near<.93)&use).sum()<=1:out.append((P0,g[use]));continue             # a part of its own: whole
        W=weld(P0,g)[0];key=cKDTree(W).query(P0)[1];edges=lambda t:{tuple(sorted((key[g[t][i]],key[g[t][(i+1)%3]]))) for i in range(3)};have=set().union(*[edges(t) for t in np.where(use)[0]])
        q=P0[g];N=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;who={e:t for t in np.where(use)[0] for e in edges(t)}
        for t in np.where(~use&(other<.5))[0]:                                    # a face that only the traced edge reaches
            if any(N[t]@N[who[e]]>.5 for e in edges(t)&have) and P0[g[t]][:,2].max()<EDGE_FACE+MARKS[n]['eyes'] and P0[g[t]][:,2].min()<P0[g[use]][:,:,2].min()+.05:use[t]=True
        out.append(above_edge(n,P0,g[use]))
    return old.joined(out)
def cup(n,tol=.005):
    """the metal of the helmet with its rim and neck guard, left half"""
    P,F=own_faces(n);P,F=weld(P,F,2e-3);P,F=half(P,F);P,F=weld(P,F,1.5e-3);I=isl(F);A=area(P,F);size=[A[I==i].sum() for i in range(I.max()+1)];main=int(np.argmax(size));face=by_hand('eye holes',n)
    keep=[i for i in range(I.max()+1) if i==main or face or size[i]>.03*size[main] and (np.ptp(P[F[I==i]][:,:,2])>.045 or np.ptp(P[F[I==i]][:,:,:2].reshape(-1,2),axis=0).max()>.10)];drop=WISH['left out'].get(str(n+1),[]);keep=[i for i in keep if sum(size[j]>size[i] for j in keep) not in drop];F=np.vstack([F[I==i] for i in keep])
    O,G=weld(*original(n)[:2]);O=np.vstack([O,O*[-1,1,1]]);free=cKDTree(O).query(P)[0]>1.5e-3;G=np.vstack([G,G+len(O)//2]);E=np.unique(np.sort(np.vstack([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]),1),axis=0);a,b=O[E[:,0]],O[E[:,1]];d=b-a;l=np.linalg.norm(d,axis=1);up=(abs(d[:,2])>.7*l)&(l>.02);a,b=a[up],b[up]
    stays=np.array([.002 if q and min(segment_distance(p[None],x,y)[0] for x,y in zip(a,b))<1.2e-3 else 0. for p,q in zip(P,free)]);P,F=even_faces(*few_corners_edge(P,F,free,stays,tol))
    if str(n+1) in WISH['one skin']:P,F=one_skin(n,P,F,WISH['one skin'][str(n+1)])
    P=upright(P,F)
    for l in WISH['painted bands'].get(str(n+1),[]):P,F=split(P,F,np.array(l)/1000);P,F=weld(np.array(P),np.array(F),1e-3)          # a band of another colour gets edges of its own
    return round_brim(n,P,F) if n+1 in WISH['round brim'] else (P,F)
def upright(P,F):
    """lines from the edge up to the top run straight: a point between the next one above and the next one below moves sideways onto the line between them"""
    c=.057;P=P.copy();N=neighbours(F);rim={v for k,t in N.items() if len(t)==1 and not(P[k[0],0]==0 and P[k[1],0]==0) for v in k};near={}
    for a,b in N:near.setdefault(a,[]).append(b);near.setdefault(b,[]).append(a)
    A=lambda p:np.arctan2(p[0],p[1]-c);R=lambda p:np.hypot(p[0],p[1]-c);slope=lambda p,q:abs(A(p)-A(q))*R(p)/max(abs(p[2]-q[2]),1e-4)
    for _ in range(40):
        Q=P.copy()
        for v,w in near.items():
            p=P[v]
            if v in rim or abs(p[0])<.012 or R(p)<.05:continue
            up=[u for u in w if P[u,2]>p[2]+.012 and R(P[u])>.03];down=[u for u in w if P[u,2]<p[2]-.012]
            if not up or not down:continue
            u,d=min(up,key=lambda u:slope(p,P[u])),min(down,key=lambda u:slope(p,P[u]))
            if max(slope(p,P[u]),slope(p,P[d]))>.42:continue
            t=(p[2]-P[d,2])/(P[u,2]-P[d,2]);a=A(p)+.5*(A(P[d])+(A(P[u])-A(P[d]))*t-A(p));Q[v,:2]=[R(p)*np.sin(a),c+R(p)*np.cos(a)]
        if abs(Q-P).max()<1e-4:break
        P=Q
    return P
def one_skin(n,P,F,tail):
    """a cap whose layers go through each other: its outer skin (convex hull of its points). tail: rungs (upper y, z, lower y, z, half widths), extruded from a face behind"""
    from scipy.spatial import ConvexHull
    from rings import RIMS
    l=np.asarray(RIMS[n],float)[::-1];use=np.unique(F);rim={v for v in use if P[v,2]<np.interp(P[v,1],*l.T)+WISH['trimmed'][str(n+1)]+.004}
    if tail:use=use[P[use,1]>-.121]                                               # what hangs behind is the tail
    Q=np.vstack([P[use],P[use]*[-1,1,1]]);on=np.array([v in rim for v in use]*2);H=ConvexHull(Q);T=[t for t,e in zip(H.simplices,H.equations) if not on[t].all() and e[2]>-.75];V,G=half(Q,np.array(T))
    V,G=weld(V,G,1e-4);G=oriented(V,G)
    if tail:
        L=[(a,b,t) for (a,b),t in neighbours(G).items() if len(t)==1 and V[a,0]==0 and V[b,0]==0 and V[[a,b],1].mean()<.0 and V[[a,b],2].min()>1.70];a,b,t=max(L,key=lambda e:np.linalg.norm(V[e[0]]-V[e[1]]));t=t[0];m1,m2=(a,b) if V[a,2]>V[b,2] else (b,a);side=[v for v in G[t] if v not in(a,b)][0];G=np.delete(G,t,0);V=list(V);old_=None;N=[]
        for yo,zo,yi,zi,wo,wi in np.array(tail)/1000:
            i=len(V);V+=[np.array([0,yo,zo]),np.array([wo,yo,zo]),np.array([wi,yi,zi]),np.array([0,yi,zi])];new=(i,i+1,i+2,i+3)
            if old_ is None:N+=[(m1,side,new[1]),(m1,new[1],new[0]),(side,new[2],new[1]),(side,m2,new[3]),(side,new[3],new[2])]
            else:N+=[x for k in range(3) for x in((old_[k],old_[k+1],new[k+1]),(old_[k],new[k+1],new[k]))]
            old_=new
        N+=[(old_[0],old_[1],old_[2]),(old_[0],old_[2],old_[3])];V=np.array(V);G=np.vstack([G,N])
    return V,G
def round_brim(n,P,F):
    """a wide brim that is painted on a square card: a ring of 12 points round the dome, as far out as its paint"""
    from recognise import parts
    from rings import RIMS
    l=np.asarray(RIMS[n],float)[::-1];edge=lambda y:np.interp(y,*l.T);P0,F0,U,t=original(n);g=max(parts(P0,F0),key=lambda g:np.ptp(P0[g][:,:,0]));S=dense(P0,g,30);uv=dense(np.c_[U,U[:,:1]],g,30)[:,:2];h,w=t.shape[:2];S=S[t[np.floor(uv[:,1]*h).astype(int)%h,np.floor(uv[:,0]*w).astype(int)%w,3]>110];c=.057;F=F[(np.hypot(P[F][:,:,0],P[F][:,:,1]-c).max(1)<.24)&(P[F][:,:,2]>edge(P[F][:,:,1])-.004).all(1)];N=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);F=F[~((np.hypot(P[F][:,:,0]/.145,(P[F][:,:,1]-c)/.205).max(1)>1.08)&(abs(N[:,2])>.62*np.linalg.norm(N,axis=1))&(P[F][:,:,2].min(1)<MARKS[n]['eyes']+.06))];D=dense(P,main_part(P,F),14);low=lambda t:(lambda q:q[np.argmin(q[:,2])])(D[abs(np.arctan2(D[:,0],D[:,1]-c)-t)<.12]);V=[]
    for t_ in np.radians(np.arange(0,181,30)):
        a=low(t_);q=S[abs(np.arctan2(abs(S[:,0]),S[:,1]-c)-t_)<.08];d=np.hypot(q[:,0],q[:,1]-c);e=np.percentile(d,98);z=np.median(q[d>e-.02][:,2]);u=np.array([np.sin(t_),np.cos(t_)]);i=np.hypot(a[0],a[1]-c);V+=[[u[0]*(i-.014),c+u[1]*(i-.014),a[2]+.012],[u[0]*e,c+u[1]*e,z]]
    V=np.array(V);V[[0,1,-2,-1],0]=0;o=len(P);k=len(V)//2;G=[t for i in range(k-1) for t in((o+2*i,o+2*i+1,o+2*i+3),(o+2*i,o+2*i+3,o+2*i+2))];return np.vstack([P,V]),np.vstack([F,G])
def oriented(P,F):
    """neighbouring faces look to the same side, every part outwards"""
    F=np.array(F);e=neighbours(F);seen=np.zeros(len(F),bool)
    for t in range(len(F)):
        if seen[t]:continue
        seen[t]=True;go=[t];part=[t]
        while go:
            i=go.pop();f=F[i]
            for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):
                for j in e[(min(a,b),max(a,b))]:
                    if seen[j]:continue
                    g=F[j].tolist()
                    if (a,b) in((g[0],g[1]),(g[1],g[2]),(g[2],g[0])):F[j]=F[j][::-1].copy()
                    seen[j]=True;go.append(j);part.append(j)
        v=P[F[part]]
        if (np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])*(v.mean(1)-[0,CY,1.66])).sum()<0:F[part]=F[part][:,::-1]
    return F
def beyond(P,F):
    """how far every point is from the main part; 0 on it"""
    I=isl(F);A=area(P,F);main=int(np.argmax([A[I==i].sum() for i in range(I.max()+1)]));on=np.zeros(len(P),bool);on[np.unique(F[I==main])]=True;d=cKDTree(dense(P,F[I==main],14)).query(P)[0];d[on]=9;return d
def seams(P,F):
    """parts that lie side by side meet, and holes are closed"""
    I=isl(F);A=area(P,F);main=int(np.argmax([A[I==i].sum() for i in range(I.max()+1)]));edge=[(a,b) for (a,b),t in neighbours(F).items() if len(t)==1];of={v:I[t] for t,f in enumerate(F) for v in f};M=[(P[a],P[b]) for a,b in edge if of[a]==main];P=P.copy()
    for v in {v for e in edge for v in e if of[v]!=main}:
        best=min(((lambda t:(np.linalg.norm(P[v]-a-(b-a)*t),a+(b-a)*t))(np.clip((P[v]-a)@(b-a)/max((b-a)@(b-a),1e-12),0,1)) for a,b in M),key=lambda x:x[0])
        if best[0]<.024:c=best[1]-[0,CY,0];c[2]=0;P[v]=best[1]+[0,0,.006]-c/np.linalg.norm(c)*.0015      # it goes on a little way behind the other part
    L=loops(F);keep=[]
    for i in range(I.max()+1):
        l=[x for x in L if of[x[0]]==i]
        if l:keep.append(max(l,key=lambda x:np.linalg.norm(np.diff(P[x+x[:1]],axis=0),axis=1).sum()))
    F=[tuple(f) for f in F];P=list(P)
    for l in L:
        if not any(l is k for k in keep) and len(l)<40:P.append(np.mean([P[v] for v in l],0));F+=[(l[(i+1)%len(l)],l[i],len(P)-1) for i in range(len(l))]
    return np.array(P),np.array(F)
def both(P,F):
    """with its mirror image, joined in the middle"""
    return weld(np.vstack([P,P*[-1,1,1]]),np.vstack([F,F[:,::-1]+len(P)]),1e-5)
def before_nose(n):
    """a nose guard or a mask hangs from its front edge"""
    return any(q==2 for _,_,q in pieces(n)) or n+1 in WISH['nose guard'] or bool(by_hand('nose bar',n)) or by_hand('mask part',n) is not None
# SECTION: SCALE -- from the original's head to his
class Fit:
    """where a point of the original belongs on his head"""
    def __init__(s,n,V,F):
        s.n=n;s.m=m=MARKS[n];s.e=m['eyes'];s.ear=np.array(m.get('ear',[.0657,s.e-.042]));s.his=np.array([np.mean(EAR['y']),np.mean(EAR['z'])]);s.push=None;s.lift=s.ahead=0.;s.below=(EYE-CHIN)/(s.e-m['chin']);s.front=V[:,1].max();s.V,s.F=both(V,F);s.dome=main_part(s.V,s.F);s.top=V[:,2].max();s.loop=WISH['smurf tip'] if n+1 in WISH['smurf hats'] else 0.
        P0,F0,_,_=original(n);far=lambda A,B,z:.05+hit(A,B,np.array([[1e-4,.05,z]]),np.array([[0,1.,0]]))[0];a=far(P0,F0[:,::-1],m['mouth']);s.mouth0=a if np.isfinite(a) and .15<a<.3 else .21;s.mouth1=far(BP,HEAD_F,LIPS)
        w=lambda A,B,z:hit(A,B,np.array([[1e-4,.15,z]]),np.array([[1.,0,0]]))[0];a=w(P0,F0[:,::-1],m['mouth']);s.wide=w(BP,HEAD_F,LIPS)/(a if .07<a<.12 else .095);s.size()
    def height(s,z):
        m=s.m;k=(EYE-CHIN)/(s.e-m['chin']);return np.interp(z,[m['chin']-.2,m['chin'],m['mouth'],m['nose'],s.e,s.e+.8],[CHIN-.2*k,CHIN,LIPS,NOSE_BASE,EYE,EYE+.8*s.q[2]])
    def __call__(s,P,face=True):
        """face: below the eyes by his face; without it (plumes) the metal's scale everywhere"""
        P=np.asarray(P,float);w,l,h,dy,f,b=s.q;X,Y,Z=P[...,0]*w,(P[...,1]-.057)*l,EYE+(P[...,2]-s.e)*h;k=1+np.where(Y>0,f,b)*(2*X*Y/np.maximum(X*X+Y*Y,1e-9))**2*np.clip((SQUARE+.12-Z)/.12,0,1);X,Y=X*k,CY+dy+Y*k
        if face:
            Z=s.height(P[...,2]);t=np.clip((s.e-P[...,2])/(s.e-s.m['mouth']),0,1);t=t*t*(3-2*t);u=np.clip((P[...,1]-s.ear[0])/.05,0,1);t=t*u*u*(3-2*u);X=X+(P[...,0]*s.wide-X)*t;Y=Y+(s.his[0]+(P[...,1]-s.ear[0])*(s.mouth1-s.his[0])/(s.mouth0-s.ear[0])-Y)*t
        Z=Z+s.lift*np.clip((P[...,1]-s.ear[0])/(s.front-s.ear[0]),0,1)*np.clip((s.e+.20-P[...,2])/.17,0,1);Y=Y+s.ahead*np.clip((P[...,1]-s.ear[0])/(s.front-s.ear[0]),0,1);t=np.clip((P[...,2]-s.e-.13)/(s.top-s.e-.13),0,1);Y=Y+s.loop*t*t*(3-t)/2;return s.out(np.stack([X,Y,Z],-1))
    def face(s,P):
        """ear on ear, eyes on eyes, nose, mouth and chin on his: for what hangs beside his face"""
        P=np.asarray(P,float);return np.stack([P[...,0]*s.wide,s.his[0]+(P[...,1]-s.ear[0])*(s.mouth1-s.his[0])/(s.mouth0-s.ear[0]),s.height(P[...,2])],-1)
    MIDDLE=np.array([1e-4,CY,1.67])
    def out(s,Q):
        """further out where his head would come through, softly fading to all sides"""
        if s.push is None:return Q
        d,need=s.push;v=Q-s.MIDDLE;r=np.linalg.norm(v,axis=-1,keepdims=True);u=v/np.maximum(r,1e-6);a=np.arccos(np.clip(u@d.T,-1,1));return Q+u*(need*np.exp(-(a/.42)**2)).max(-1)[...,None]
    def gaps(s,K):
        v=K-s.MIDDLE;r=np.linalg.norm(v,axis=1);u=v/r[:,None];return hit(s(s.V),s.dome,np.broadcast_to(s.MIDDLE,u.shape),u)-r,u
    def size(s):
        """the smallest even scale that covers his head; length, width and height may differ a little"""
        K=dense(BP,SK,5);K=K[(K[:,2]>EYE+.035)|(K[:,1]<.0)&(K[:,2]>1.50)];K=K[np.unique((K/.010).round(),axis=0,return_index=True)[1]];K=K[K[:,0]>=0]+[1e-4,0,0];best=None;low=(K[:,2]<1.76)&(K[:,2]>EYE+.02);U_=(lambda v:v/np.linalg.norm(v,axis=1)[:,None])(K-s.MIDDLE);ahead,aside,behind=[((U_@np.array(u))>.93)&low for u in((0,1,0),(1,0,0),(0,-1,0))]
        def bad(q):
            s.q=q;g,_=s.gaps(K);m3=[np.nanmean(g[i]) if np.isfinite(g[i]).any() else .02 for i in(ahead,aside,behind)];ok=np.isfinite(g);g=g[ok];m=np.clip(ROOM-g,0,None);A=np.array(q[:3]);return 9000*(m**2).mean()**.5*.35+700*m.max()*.35+2200*(g[low[ok]]**2).mean()+3*A.sum()+(260 if by_hand('skin',s.n) is None or not by_hand('skin',s.n) else 2000)*((A-A.mean())**2).sum()+500*np.var(m3)+7*(q[4]**2+q[5]**2)+4000*(max(0,q[4]-.15)**2+max(0,q[5]-.08)**2)+200*(min(q[4],0)**2+min(q[5],0)**2)
        for k in(1.04,1.12,1.2):
            x0=np.array([k,k,k,0,.06,.04]);r=minimize(bad,x0,method='Nelder-Mead',options=dict(maxiter=520,xatol=2e-4,fatol=1e-3,initial_simplex=np.vstack([x0,x0+np.diag([.06,.06,.06,.012,.06,.05])])))
            if best is None or r.fun<best[0]:best=(r.fun,r.x)
        s.q=best[1]
        if s.n+1 in WISH['pointed']:s.q[4]=0.;s.q[:2]*=1.03
        if s.n+1 in WISH['narrow']:s.q[1]=max(s.q[1],s.q[0]/.99)
        rim=s.V[np.unique([v for (a,b),t in neighbours(s.F).items() if len(t)==1 for v in(a,b)])];r=s(rim);k=(abs(r[:,0])<.085)&(r[:,1]>.16)&(rim[:,2]>s.e-.02)
        if k.any() and by_hand('mask part',s.n) is None:s.lift=float(np.clip(EYETOP+.004-r[k][:,2].min(),0,.03))
        if before_nose(s.n):s.ahead=max(0.,NOSETIP[1]+.006-s(rim)[k][:,1].max()) if k.any() else 0.                         # its front stands further out, so that what hangs from it passes his nose
        D=np.zeros((0,3));N=np.zeros(0)
        for _ in range(8):
            g,u=s.gaps(K);m=ROOM-g;k=np.isfinite(m)&(m>3e-4)
            if not k.any():break
            i=np.argsort(-m[k])[:60];D=np.vstack([D,u[k][i],u[k][i]*[-1,1,1]]);N=np.r_[N,m[k][i],m[k][i]]
            c=np.arccos(np.clip(D@D.T,-1,1));have=np.zeros(len(D)) if s.push is None else (s.push[1]*np.exp(-(np.arccos(np.clip(D@s.push[0].T,-1,1))/.42)**2)).max(-1);n0=0 if s.push is None else len(s.push[1]);N=np.r_[N[:n0],N[n0:]+have[n0:]];s.push=(D,N)
        s.pushed=0 if s.push is None else s.push[1].max()
# SECTION: WISHES -- rims and neck guards stand out further
def wish(kind,n):
    d=WISH[kind];return d.get(str(n+1),d['all'])
ANG=np.radians(np.arange(0,181,5))
def reach(P,F,tall=1.):
    """seen from above, from the front round to the back: how far the metal goes, and how far its wall would go if it went straight on down to the edge"""
    q=dense(P,F,16);a=np.arctan2(abs(q[:,0]),q[:,1]-CY);r=np.hypot(q[:,0],q[:,1]-CY);b=(a/np.radians(5)).round().astype(int);A,B=[],[]
    for i in range(len(ANG)):
        k=b==i;x=r[k];z=q[k,2]-(q[k,2].min() if k.any() else 0);at=lambda t:x[abs(z-t)<.007].max() if (abs(z-t)<.007).any() else np.nan;w=at(.05*tall);A.append(x.max() if len(x) else np.nan);B.append(w+.5*np.clip(w-at(.085*tall),0,None))
    fill=lambda x:np.interp(ANG,ANG[np.isfinite(x)],np.array(x)[np.isfinite(x)]);return fill(A),fill(B)
def rims_measured(n,P,F,tall):
    """the share is measured on the result, and corrected until it is what he asked for"""
    if n+1 in WISH['rims not corrected']:return rims(n,P,F,tall)
    f=b=1.;a,w=reach(P,F,tall);p=np.clip(a-w,0,None);I,J=ANG<np.radians(50),ANG>np.radians(130)
    for _ in range(5):
        Q=rims(n,P,F,tall,f,b);a,w=reach(Q,F);q=np.clip(a-w,0,None)
        if p[I].max()>.01:f*=np.clip(wish('rim',n)*1.03/max(q[I].max()/p[I].max(),.3),.6,1.6)
        if p[J].max()>.01:b*=np.clip(wish('neck guard',n)*1.03/max(q[J].max()/p[J].max(),.3),.6,1.6)
        f,b=min(f,3.),min(b,3.)
    return Q
def rims(n,P,F,tall=1.,f_=1.,b_=1.):
    """every point of a rim goes further out from the wall, by the same share all round, at most MOST further"""
    a,b=reach(P,F,tall);p=np.clip(a-b,0,None);front,back=wish('rim',n)*f_,wish('neck guard',n)*b_;t=np.arctan2(abs(P[:,0]),P[:,1]-CY);r=np.hypot(P[:,0],P[:,1]-CY);w=np.interp(t,ANG,b)
    more=np.interp(np.degrees(t),[0,95,120,180],[front,front,back,back]);p=np.interp(t,ANG,p);low=np.array([P[abs(t-x)<.35][:,2].min() for x in t]);k=np.clip((low+.09*tall-P[:,2])/.02,0,1)*np.clip((p-.006)/.004,0,1)*np.clip((r-w-.004)/.006,0,1)*np.clip((beyond(P,F)-.004)/.02,0,1)
    q=r+np.clip(np.clip(r-w,0,p)*(more-1),None,MOST)*k
    if n+1 in WISH['wide neck guard']:                                             # its middle a little shorter, its corners further out: no point
        d=np.degrees(t);q=q+k*p*np.interp(d,[110,130,150,168,180],[0,.55,.45,-.10,-.30])
    Q=P.copy();Q[:,:2]=[0,CY]+(P[:,:2]-[0,CY])*(q/np.maximum(r,1e-6))[:,None];return Q
MOST=.07
# SECTION: FACE -- what hangs before and beside it
def ray(P,F,o,u,first=True):
    from crests import first_hit
    d=np.concatenate([first_hit(P,F,o[i:i+300],u[i:i+300]) for i in range(0,len(o),300)]);return np.where(np.isfinite(d),d,np.nan)
def tidy(P,F,O,tol):
    """a piece with few corners along its cut edge; what hangs on it by a thread (chin straps) goes"""
    I=isl(F);A=area(P,F);size=np.array([A[I==i].sum()*(P[F[I==i]][:,:,2].min()<EYE) for i in range(I.max()+1)]);F=F[np.isin(I,np.where(size>.25*size.max())[0])];free=cKDTree(O).query(P)[0]>2e-3;return even_faces(*few_corners_edge(P,F,free,0*free.astype(float),tol))
def original_points(n):O=weld(*original(n)[:2])[0];return np.vstack([O,O*[-1,1,1]])
def flat_guard(P,F):
    """a guard that is one flat card: its painted outline as one flat piece"""
    A=np.c_[P[:,1:],np.ones(len(P))];k=np.linalg.lstsq(A,P[:,0],rcond=None)[0]
    if abs(A@k-P[:,0]).max()>.006:return None
    g=unary_union([Polygon(P[f][:,1:]).buffer(3e-4) for f in F]).buffer(.004).buffer(-.009).buffer(.005);g=max(getattr(g,'geoms',[g]),key=lambda a:a.area).simplify(.0022);c=np.array(g.exterior.coords)[:-1];t=mapbox_earcut.triangulate_float64(c,np.array([len(c)],np.uint32)).reshape(-1,3)
    if g.area<.88*unary_union([Polygon(P[f][:,1:]).buffer(3e-4) for f in F]).area:return None
    return even_faces(np.c_[np.c_[c,np.ones(len(c))]@k,c],t)
def scaled(T,P):
    """T without its bends: one stretch for each direction, so that a guard or a mask keeps the original's shape"""
    Q=T(P);out=[]
    for c in range(3):A=np.c_[P[:,c],np.ones(len(P))];k,b=np.linalg.lstsq(A,Q[:,c],rcond=None)[0] if np.ptp(P[:,c])>.02 else (1,(Q-P)[:,c].mean());out.append(k*P[:,c]+b)
    return np.stack(out,1)
CORNER=.160                                                                      # where the side of his face turns to the front
def beside(V,F,gap):
    """as near to the original's place as his skin allows: the whole piece moves sideways and may bend once, along the upright line where his boxy face turns"""
    V,F=split(V,F,np.array([[CORNER,9.],[CORNER,-9.]]));V,F=np.array(V),np.array(F);use,i=np.unique(F,return_inverse=True);V,F=V[use],i.reshape(-1,3)
    S=dense(V,F,8);need=hit(BP,HEAD_F,S*[0,1,1]+[1e-4,0,1e-5],np.tile([1.,0,0],(len(S),1)))+gap-S[:,0];k=np.isfinite(need);S,need=S[k],need[k]
    if not len(S) or need.max()<=0:return V,F
    c=V.mean(0);X=lambda P:np.c_[np.ones(len(P)),(P[:,2]-c[2])/.05,np.clip(P[:,1]-CORNER,0,None)/.05];N=len(V);A=X(V);I=np.eye(N)
    for lean in(.006,.03,None):
        r=linprog(np.r_[0,0,0,np.ones(N)],A_ub=np.vstack([np.hstack([-X(S),np.zeros((len(S),N))]),np.hstack([A,-I]),np.hstack([-A,-I])]),b_ub=np.r_[-need,np.zeros(2*N)],bounds=[(None,None),(None if lean is None else -lean,lean),(-.062,.0)]+[(0,None)]*N)
        if r.status==0:break
    V=V.copy();V[:,0]+=A@r.x[:3];return V,F
SIGHT=.185                                                                       # beside his eyes a guard goes no further forwards
def under_rim(p,P,F):
    """where a guard starts: on the inner side of the wall, just above the edge"""
    z=np.arange(p[2]-.012,p[2]+.05,.003);x=ray(P,F,np.c_[0*z+1e-4,0*z+p[1]+1e-5,z],np.tile([1.,0,0],(len(z),1)));k=np.isfinite(x)&(x>.03)
    if not k.any():return p
    i=np.where(k&(x<np.nanmin(np.where(k,x,np.nan))+.005))[0][0];return np.array([x[i]-.0015,p[1],z[i]+.004])
def cheek(n,T,C,P,F):
    """the original's own cheek guard. C: the cup on the original (points, triangles); P, F: on his head"""
    L=[(p,f) for p,f,q in pieces(n) if q==1 and p[f][:,:,0].mean()>.02]
    if not L:return None
    C=(C[0],main_part(*C));F=main_part(P,F);p,f=weld(*old.joined(L));p,f=flat_guard(p,f) or tidy(p,f,original_points(n),.003);rim=np.unique([v for e,t in neighbours(f).items() if len(t)==1 for v in e]);edge=[(C[0][a],C[0][b]) for (a,b),t in neighbours(C[1]).items() if len(t)==1]
    hang=[v for v in rim if min(segment_distance(p[v][None],a,b)[0] for a,b in edge)<.034 and p[v,2]>p[:,2].max()-.045];q=T.face(p);hi=q[:,2]>EYE-.03;q[:,1]-=max(0,(q[hi,1].max() if hi.any() else 0)-SIGHT)*np.clip((q[:,2]-NOSE_BASE)/(EYE-.03-NOSE_BASE),0,1);top_=q[hang];q,f=beside(q,f,.004);hang=[v for v in range(len(q)) if len(top_) and np.linalg.norm(top_[:,1:]-q[v,1:],axis=1).min()<1e-6]
    for v in hang:q[v]=under_rim(q[v],P,F)
    rest=np.setdiff1d(np.arange(len(q)),hang)
    for _ in range(12):
        S=dense(q,f,10);S=S[S[:,2]<min(q[hang,2].min() if len(hang) else 9,EYE)-.012];d=hit(BP,HEAD_F,S*[0,1,1]+[1e-4,0,1e-5],np.tile([1.,0,0],(len(S),1)))+.002-S[:,0]
        if not np.nanmax(np.nan_to_num(d,nan=0),initial=0)>0:break
        q[rest,0]+=.001
    for v in rest:                                                               # near the edge a guard is no wider than the edge
        if len(hang) and q[v,2]>q[hang,2].min()-.09:
            w=under_rim(q[v]+[0,0,q[hang,2].min()-q[v,2]],P,F)[0];z=hit(BP,HEAD_F,np.array([[1e-4,q[v,1],q[v,2]+1e-5]]),np.array([[1.,0,0]]))[0];q[v,0]=max(min(q[v,0],w+.001),(z if np.isfinite(z) else 0)+.003)
    return q,f
def clear_of_face(q,f):
    """a sheet goes outwards softly where his skin would come through"""
    o=np.array([0,CY,0])
    for _ in range(40):
        S=dense(q,f,8);v=(S-o)*[1,1,0];l=np.linalg.norm(v,axis=1);u=v/l[:,None];d=hit(BP,HEAD_F,np.c_[0*l+1e-4,0*l+CY,S[:,2]+1e-5],u)+.004-l;k=np.isfinite(d)&(d>0)
        if not k.any():break
        j=np.where(k)[0][np.argsort(-d[k])[:40]];g=(np.exp(-((q[:,None]-S[j][None])**2).sum(2)/.05**2)*d[j]).max(1);w=(q-o)*[1,1,0];q=q+w/np.linalg.norm(w,axis=1)[:,None]*g[:,None]
    return q
def mask(n_,T,P,F):
    """the original's own mask with a long narrow slit before each eye, scaled as a whole and as far forwards as his nose needs"""
    n=n_;p,f=weld(*old.joined([(p,f) for p,f,q in pieces(n) if q==2]));p,f=half(p,f);p,f=tidy(p,f,original_points(n),.004 if by_hand('mask',n)=='mail' else .007)
    if by_hand('mask',n)!='mail':p,f=slit(p,f,(.024,.086),(MARKS[n]['eyes']-.004,MARKS[n]['eyes']+.005))
    if by_hand('mask',n)=='mail':
        q=clear_of_face(T(p),f)
        q[p[:,0]==0,0]=0;return hidden_top(p,q,P,F),f
    q=scaled(T,p);q[:,2]=np.where(q[:,2]<LIPS,CHIN+(q[:,2]-q[:,2].min())*(LIPS-CHIN)/(LIPS-q[:,2].min()),q[:,2]);q[p[:,0]==0,0]=0;z0=q[:,2].max();S=dense(q,f,10);S=S[S[:,1]>.12];d=hit(BP,HEAD_F,S*[1,0,1]+[1e-4,.05,1e-5],np.tile([0,1.,0],(len(S),1)))+.05+.005-S[:,1];k=np.isfinite(d);h=(z0-S[k,2])/.1;H=(z0-q[:,2])/.1
    r=linprog([1,H.mean()],A_ub=-np.c_[np.ones(k.sum()),h],b_ub=-d[k],bounds=[(-.002,.004),(-.03,.05)]);r=r if r.status==0 else linprog([1,H.mean()],A_ub=-np.c_[np.ones(k.sum()),h],b_ub=-d[k],bounds=[(None,None)]*2);q[:,1]+=r.x[0]+r.x[1]*H
    S=dense(q,f,10);S=S[S[:,0]>.05];d=hit(BP,HEAD_F,S*[0,1,1]+[1e-4,0,1e-5],np.tile([1.,0,0],(len(S),1)))+.004;w=np.nanmax(d/S[:,0]) if np.isfinite(d).any() else 1;q[:,0]*=max(1,min(w,1.25))
    k=q[:,0]<1e-6;o=np.argsort(q[k,2]);z,y=q[k][o][:,2],q[k][o][:,1];a,b=np.interp(z.max(),z,y),np.interp(CHIN,z,y);t=lambda h:np.clip((z.max()-h)/(z.max()-CHIN),0,1);n=NOSETIP[1]+.006;tn=t(NOSETIP[2]);b=min(b,n-.004);bow=np.clip((n-(a+(b-a)*tn))/(4*tn*(1-tn)),.002,.009);want=lambda h:a+(b-a)*t(h)+4*bow*t(h)*(1-t(h));low=max(0,n-want(NOSETIP[2]));q[:,1]+=want(q[:,2])+low-np.interp(q[:,2],z,y)      # from the side one slight curve over the nose
    S=dense(q,f,12);S=S[S[:,1]>.10];hs=np.linspace(CHIN,z.max(),14);w=np.array([S[abs(S[:,2]-h)<.01][:,0].max(initial=0) for h in hs]);good=w>.05;l_=np.polyfit(hs[good],w[good],1);q[:,0]*=np.clip(np.maximum(np.polyval(l_,q[:,2]),.108)/np.maximum(np.interp(q[:,2],hs[good],w[good]),.05),.7,1.5)      # from the front straight sides
    q=clear_of_face(q,f);q[p[:,0]==0,0]=0;return hidden_top(p,q,P,F,MARKS[n_]['eyes']+.012),f
def hidden_top(p,q,P,F,over=0.):
    """the upper edge of what hangs under the helmet goes on behind the helmet's own edge"""
    t=np.arctan2(p[:,0],p[:,1]-CY);top=np.array([p[v,2]>p[abs(t-t[v])<.16][:,2].max()-.008 for v in range(len(p))])
    for v in np.where(top&(p[:,2]>over))[0]:
        h=np.arange(q[v,2]-.02,q[v,2]+.06,.002);u=q[v]-[0,CY,0];u[2]=0;u/=np.linalg.norm(u);x=ray(P,F,np.c_[0*h+1e-5,0*h+CY,h],np.tile(u+1e-6,(len(h),1)));i=np.where(np.isfinite(x)&(x>.05))[0]
        if len(i):q[v]=np.array([0,CY,h[i[0]]+.006])+u*(x[i[0]]-.002);q[v,0]=0 if p[v,0]==0 else q[v,0]
    return q
def slit(P,F,xs,zs):
    """cuts a straight slit into a sheet, seen from the front"""
    from shapely.geometry import box as box_
    hole=box_(xs[0],zs[0],xs[1],zs[1]);V=[];G=[];o=0
    for f in F:
        t=P[f];g=Polygon(t[:,[0,2]])
        if g.area<1e-6 or not g.intersects(hole):V.append(t);G.append([[o,o+1,o+2]]);o+=3;continue
        n=np.cross(t[1]-t[0],t[2]-t[0]);d=g.difference(hole)
        for h in getattr(d,'geoms',[d]):
            if h.is_empty or h.area<1e-7:continue
            c=np.array(h.exterior.coords)[:-1];u=[len(c)]
            for r in h.interiors:c=np.vstack([c,np.array(r.coords)[:-1]]);u.append(len(c))
            k=mapbox_earcut.triangulate_float64(c,np.array(u,np.uint32)).reshape(-1,3);y=t[0,1]-(n[0]*(c[:,0]-t[0,0])+n[2]*(c[:,1]-t[0,2]))/n[1];v=np.c_[c[:,0],y,c[:,1]]
            a=np.cross(v[k[:,1]]-v[k[:,0]],v[k[:,2]]-v[k[:,0]])@n;k[a<0]=k[a<0][:,::-1];V.append(v);G.append(k+o);o+=len(c)
    return weld(np.vstack(V),np.vstack(G),4e-4)
grid=lambda m,n:[(n*a+c,n*a+c+1,n*a+n+c+1,n*a+n+c) for a in range(m-1) for c in range(n-1)]
def nose_guard(P,F):
    """the metal itself goes on down over his nose: extruded from the middle of its front edge"""
    P=list(P);F=[tuple(f) for f in F];e=neighbours(F);rim=[k for k,t in e.items() if len(t)==1];at=lambda v:np.array(P[v]);mid=[v for k in rim for v in k if abs(P[v][0])<1e-4 and P[v][1]>.15];m=min(mid,key=lambda v:P[v][2]);side=[]
    for g in(1,-1):
        k=next(k for k in rim if m in k and P[k[0] if k[1]==m else k[1]][0]*g>0);v=k[0] if k[1]==m else k[1];w=NOSE_WIDE/abs(P[v][0])
        if w<.85:                                                                # a new point on the edge
            i=len(P);P.append(at(m)+(at(v)-at(m))*w);t=e[k][0];f=F[t];F[t]=tuple(i if x==v else x for x in f);F.append(tuple(i if x==m else x for x in f));v=i
        side.append(v)
    a=at(m);z=NOSETIP[2]+.004;tip=NOSETIP[1]+.008;y=max(a[1],tip);old_=(side[1],m,side[0]);w0=abs(P[side[0]][0])
    for t,g in((.5,.8),(1.,.62)):
        i=len(P);h=a[2]+(z-a[2])*t;c=a[1]+(y-a[1])*t;P+=[[-w0*g,c-.006,h],[0,c,h],[w0*g,c-.006,h]];new=(i,i+1,i+2);F+=[(old_[0],old_[1],new[1]),(old_[0],new[1],new[0]),(old_[1],old_[2],new[2]),(old_[1],new[2],new[1])];old_=new
    P=np.array(P);return P,oriented(P,np.array(F))
NOSE_WIDE=.016
# SECTION: TOP -- crests, plumes, feathers, knobs, bands: the original's own pieces, closed
METAL={int(k):np.array(v) for k,v in json.load(open('metal.json')).items()}      # the metal in which a crest stands where the original has it in one piece with the hair: outer and inner line (forwards or across, height)
def side_board(v,f,P,F,half,metal=(),most=16):
    """an upright crest: its own side view without what would stand in the dome, as a board"""
    flat=lambda t:abs((t[1,1]-t[0,1])*(t[2,2]-t[0,2])-(t[1,2]-t[0,2])*(t[2,1]-t[0,1]))<1e-9;g=unary_union([Polygon(v[t][:,1:]).buffer(4e-4) for t in f if not flat(v[t])]);D=unary_union([Polygon(P[t][:,1:]).buffer(4e-4) for t in main_part(P,F) if not flat(P[t])]).buffer(-.008);D=unary_union([D]+[unary_union([Polygon(a[t][:,1:]).buffer(4e-4) for t in b if not flat(a[t])]).buffer(-.006) for a,b in metal])
    g=g.buffer(.004).buffer(-.006).buffer(.002).difference(D).buffer(-.003).buffer(.003);g=max(getattr(g,'geoms',[g]),key=lambda a:a.area);t=.001
    while len(g.simplify(t).exterior.coords)-1>most:t*=1.1
    k=np.array(g.simplify(t).exterior.coords)[:-1];k=k if Polygon(k).exterior.is_ccw else k[::-1];n=len(k);x=mapbox_earcut.triangulate_float64(k,np.array([n],np.uint32)).reshape(-1,3);V=np.vstack([np.c_[np.full(n,h),k] for h in(half,-half)]);G=np.vstack([x,x[:,::-1]+n]+[[(i,i+n,(i+1)%n),((i+1)%n,i+n,(i+1)%n+n)] for i in range(n)]);return V,turned(V,G)
def standing(R,P,F):
    """antennas are thick enough to be seen, feathers come out of their ends, and nothing floats"""
    rods=[]
    for j,(v,f,q) in enumerate(R):
        m=v.mean(0);a=np.linalg.svd(v-m,full_matrices=False)[2][0];a=a if a[2]>0 else -a;l=np.ptp((v-m)@a)
        if q==4 and abs(m[0])>.045 and np.ptp(v,0).max()<.14 and l>.05 and np.ptp(v,0)[2]>.6*l:
            t=((v-m)@a)[:,None]*a;w=np.linalg.norm((v-m)-t,axis=1).max();v=m+t+((v-m)-t)*max(WISH['antenna']/w,1.);b=v[v[:,2]<v[:,2].min()+.02];S_=dense(P,main_part(P,F),14);v=v+(S_[cKDTree(S_).query(b)[1]]-b).mean(0)*[1,1,0];m=v.mean(0);R[j]=(v,f,q);rods.append(m+a*l/2)
    for j,(v,f,q) in enumerate(R):
        e=np.ptp(v,0)
        if q==3 and abs(v[:,0].mean())<.03 and e[0]<.085 and e[1]>.2:R[j]=(*side_board(v,f,P,F,max(.9*np.percentile(abs(v[:,0]-np.median(v[:,0])),90),.013),[(a,b) for a,b,k in R if k==4 and np.ptp(a,0)[1]>.15 and np.ptp(a,0)[0]<.12]),q)
    for j,(v,f,q) in enumerate(R):                                               # few faces, and a foot no deeper in the metal than needed
        e=np.sort(np.ptp(v,axis=0));most=WISH['faces']['knob' if e[2]<.12 else 'crest' if np.ptp(v,0)[1]>.25 else 'feather' if e[0]<.05 and e[1]<.24 and abs(v[:,0].mean())>.03 or e[1]<.10 else 'crest']
        if len(f)>most:
            flat=.002
            while len(f)>most and flat<.02:w,g=few_corners_edge(v,f,np.ones(len(v),bool),np.zeros(len(v)),flat,flat,most);v,f=w,g;flat*=1.35
        if q==3 and abs(v[:,0].mean())<.03:
            o=np.array([1e-4,CY,1.68]);d=v-o;l=np.linalg.norm(d,axis=1);u=d/l[:,None];w=hit(P,F,np.broadcast_to(o,u.shape),u+1e-6);k=np.isfinite(w)&(l<w-.008)&(v[:,2]>EYE);v=v.copy();v[k]=o+u[k]*(w[k]-.007)[:,None]
        R[j]=(v,f,q)
    for j,(v,f,q) in enumerate(R):                                               # the metal under a crest is a little wider than the crest
        if q==4 and np.ptp(v,0)[1]>.12 and np.ptp(v,0)[0]<.12:
            c=[abs(w[:,0]).max() for w,_,k in R if k==3 and np.ptp(w,0)[1]>.2 and np.ptp(w,0)[0]<.12]
            if c and abs(v[:,0]).max()<c[0]+.004:v=v*[(c[0]+.004)/abs(v[:,0]).max(),1,1];R[j]=(v,f,q)
    M=[dense(P,F,10)]+[dense(v,f,8) for v,f,q in R if q==4]
    for j,(v,f,q) in enumerate(R):
        if q!=3:continue
        same=[e for e in rods if e[0]*v[:,0].mean()>0 and abs(v[:,0].mean())>.045]
        if same:e=min(same,key=lambda e:np.linalg.norm(v-e,axis=1).min());foot=v[v[:,2]<v[:,2].min()+.012].mean(0);R[j]=(v+e-foot-[0,0,.012],f,q);continue
        if any(k!=j and w[2]==3 and area(*w[:2]).sum()>area(v,f).sum() and cKDTree(dense(w[0],w[1],8)).query(dense(v,f,8))[0].min()<.012 for k,w in enumerate(R)):continue      # it hangs on another plume
        S=dense(v,f,8);d,i=cKDTree(np.vstack(M)).query(S);k=int(d.argmin())
        if d[k]>.0005:u=(np.vstack(M)[i[k]]-S[k])*([0,1,1] if abs(v[:,0].mean())<.03 else [1,1,1]);R[j]=(v+u*(1+.008/d[k]),f,q)
    return R
def loops(F):
    """the open edges as closed rows of points"""
    nxt={}
    for f in F:
        for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):nxt.setdefault((a,b),0)
    go={b:a for a,b in nxt if (b,a) not in nxt};out=[]
    while go:
        a,b=go.popitem();l=[a]
        while b!=a and b in go:l.append(b);b=go.pop(b)
        if b==a and len(l)>2:out.append(l)
    return out
def closed(P,F):
    """open ends get a lid"""
    F=[tuple(f) for f in F];P=list(P)
    for l in loops(F):P.append(np.mean([P[v] for v in l],0));F+=[(l[i],l[(i+1)%len(l)],len(P)-1) for i in range(len(l))]
    return np.array(P),np.array(F)
def slab(C,thick,most):
    """a painted sheet as a board: its outline with few corners, a thickness"""
    c=C[0].mean(0);X=C[0]-c;ax=np.linalg.svd(X,full_matrices=False)[2];U=X@ax[:2].T;o,_,_=outline(U,C[1],strap=0);g=Polygon(o).buffer(.012).buffer(-.018).buffer(.006);g=max(getattr(g,'geoms',[g]),key=lambda a:a.area) if g.area>.6*Polygon(o).area else Polygon(o);o=np.array(g.exterior.coords)[:-1];t=.002
    while True:
        k=cv2.approxPolyDP((o*1e4).astype(np.float32)[:,None],t*1e4,True)[:,0]/1e4
        if len(k)<=most:break
        t*=1.12
    k=k if Polygon(k).exterior.is_ccw else k[::-1];n=len(k);t=mapbox_earcut.triangulate_float64(k,np.array([n],np.uint32)).reshape(-1,3);V=np.vstack([c+k@ax[:2]+ax[2]*g*thick/2 for g in(1,-1)]);F=np.vstack([t,t[:,::-1]+n]+[[(i,i+n,(i+1)%n),((i+1)%n,i+n,(i+1)%n+n)] for i in range(n)]);v=V[F];return V,F if np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum()-0>np.einsum('ij,ij->i',v[:,0]*0+c,np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])).sum()*0 else F[:,::-1]
def turned(P,F):
    """every loose part looks outwards"""
    out=[]
    I=isl(F)
    for i in np.unique(I):f=F[I==i];v=P[f]-P[f].mean((0,1));s=np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum();out.append(f if s>=0 else f[:,::-1])
    return np.vstack(out)
def sheets(L):
    """sheets that lie on each other are one thing"""
    out=[]
    for p,f in sorted(L,key=lambda l:-area(*l).sum()):
        for m in out:
            a,b=dense(p,f,4),dense(*m,8)
            if np.percentile(cKDTree(b).query(a)[0],80)<.034 or max(np.ptp(p,0).max(),np.ptp(m[0],0).max())<.17 and np.linalg.norm(p.mean(0)-m[0].mean(0))<.03:m[0],m[1]=np.vstack([m[0],p]),np.vstack([m[1],f+len(m[0])]);break
        else:out.append([p,f])
    return out
def metal_strip(n,T,half):
    """the strip of metal at the foot of a crest"""
    out,inn=METAL[n];across=n in by_hand('crest across',n,True)
    y=np.median(np.vstack([p for p,f,q in pieces(n) if q==3])[:,1]) if across else 0
    A,B=[np.c_[l[:,0],0*l[:,0]+y,l[:,1]] if across else np.c_[0*l[:,0],l] for l in(out,inn)]
    if across:A,B=[np.vstack([l[::-1]*[-1,1,1],l[1:] if l[0,0]==0 else l]) for l in(A,B)]
    g=wish('plume base',n);A,B=T(A),T(B);A=B+(A-B)*g;s=np.array([0,1.,0]) if across else np.array([1.,0,0]);h=half*min(g,1.8);V=np.array([v for p,q in zip(A,B) for v in(q-s*h,p-s*h,p+s*h,q+s*h)]);k=len(A);Q=[(4*j+c,4*j+(c+1)%4,4*j+4+(c+1)%4,4*j+4+c) for j in range(k-1) for c in range(4)]+[(3,2,1,0),(4*k-4,4*k-3,4*k-2,4*k-1)];F=np.array([t for q in Q for t in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]);return V,turned(V,F)
def top(n,T,P,F,V0):
    """[(points, triangles, role)]: hair and feathers in one even size, metal by the dome it stands on"""
    k_=(T.q[1]+T.q[2])/2;c0=np.array([0,.05,V0[:,2].max()]);c1=T(c0[None],False)[0];G=lambda p,q=3:c1+(np.asarray(p,float)-c0)*k_ if q==3 else T(p,False);out=[];thin=[];L=[]
    for p,f,q in pieces(n):
        if q not in(3,4) or q==4 and (by_hand('tail',n) or n+1 in WISH['closed ridge']):continue
        p,f=weld(p,f,1.5e-3)
        for i in np.unique(isl(f)):u,j=np.unique(f[isl(f)==i],return_inverse=True);L.append((p[u],j.reshape(-1,3),q))
    for p,f,q in L:
        if q==4 and np.percentile(cKDTree(dense(P,F,14)).query(dense(G(p,q),f,6))[0],85)<.008:continue          # it is part of the cup already
        if q==4 and (len(f)<=2 or n+1 in WISH['feathers beside'] and p[:,2].min()>1.8):continue
        if q==3 and abs(p[:,0].mean())>.045 and len(f)<30 and sum(len(t)==1 for t in neighbours(f).values())>.45*len(neighbours(f)):thin.append((p,f,q));continue
        if q==3 and (n+1 in WISH['feathers beside'] or np.ptp(p[:,0])>.35 and n in by_hand('crest across',n,True)):thin.append((p,f,q));continue
        if np.ptp((p-p.mean(0))@np.linalg.svd(p-p.mean(0),full_matrices=False)[2][2])<(.012 if q==3 else .002) or q==3 and np.ptp(p[:,0])<.045 and sum(len(t)==1 for t in neighbours(f).values())>.4*len(neighbours(f)):thin.append((p,f,q))
        else:out.append((p,f,q))
    hair=[x for x in out+thin if x[2]==3 and np.ptp(x[0][:,0])<.09]
    if len(hair)>3 and all(abs(x[0][:,0].mean())<.04 for x in hair):out=[x for x in out if x[2]!=3];thin=[x for x in thin if x[2]!=3]+[(*old.joined([x[:2] for x in hair]),3)]
    R=[]
    for q in(3,4):
        for p,f in sheets([(p,f) for p,f,r in thin if r==q]):
            mid=abs(p[:,0].mean())<.03;e=np.ptp(p,0)
            if mid and e[0]>.35:v,g=slab((p*[1,0,1]+[0,p[:,1].mean(),0],f),.045,24)
            elif mid and e[1]>.2:v,g=slab((p,f),max(2*np.percentile(abs(p[:,0]),80),.026),18)
            elif max(e)<.17 and q==3 and mid and len(f)>40:                       # a tuft: a ball
                v,g=ball(p)
            elif e.max()<.2 and q==4:v,g=slab((p,f),.010,9)
            else:v,g=slab((p,f),.010,7 if e.max()<.6 and e[1]<.21 or e.max()>.25 and e[1]<.21 else 9)
            if n+1 in WISH['feathers beside']:                                    # one on each side of the tip
                if not any(r[2]==3 for r in R):v=v-[v[:,0].mean()-.05,0,.05];g=turned(v,g);R+=[(G(v),g,3),(G(v*[-1,1,1]),g[:,::-1],3)]
                continue
            R.append((G(v,q),turned(v,g),q))
    B=dense(P,F,10);tree=cKDTree(B)
    for p,f,q in out:
        e=np.ptp(p,0);mid=abs(p[:,0].mean())<.03
        if mid and e[:2].max()<.1 and len(f)>36:R.append((*(lambda v,g:(G(v,q),turned(v,g)))(*knob(p,f)),q));continue
        if q==4 and mid and e[1]>.18 and e[0]<.08:p,f=both(*half(p,f))
        p,f=closed(p,f);f=turned(p,f)
        if q==4 and e[0]>.2 and e[2]<.06:                                          # a bar over the brow
            v=G(p,q);r=v-[0,CY,0];r[:,2]=0;l=np.linalg.norm(r,axis=1);u=r/l[:,None];w=hit(P,F,np.c_[0*l+1e-4,0*l+CY,v[:,2]],u);k=np.isfinite(w)&(l>w);v[k]+=u[k]*((l-w)[k]*(wish('front band',n)-1))[:,None];R.append((v,f,q));continue
        if q==4 and e[0]>.2 and wish('plume base',n)>1:                             # an arch from side to side: higher and wider
            v=G(p,q);g=wish('plume base',n);o=np.array([1e-4,CY,1.70]);d=v-o;l=np.linalg.norm(d,axis=1);u=d/l[:,None];w=hit(P,F,np.broadcast_to(o,u.shape),u);k=np.isfinite(w)&(l>w);v[k]+=u[k]*((l-w)[k]*(g-1))[:,None];y=np.median(v[:,1]);a=np.polyfit(v[:,2],v[:,1],1);y=np.polyval(a,v[:,2]);v[:,1]=y+(v[:,1]-y)*g;R.append((v,f,q));continue
        v=G(p,q);g=wish('low comb',n)
        if q==4 and g>1:                                                          # a low comb: higher, and wider on its outer side
            o=np.array([1e-4,CY,1.66]);d=v-o;l=np.linalg.norm(d,axis=1);u=d/l[:,None];w=np.nan_to_num(hit(P,F,np.broadcast_to(o,u.shape),u),nan=9);v=v+u*(np.clip(l-w,0,None)*(g-1)+.006*(l>w-.004))[:,None];x=abs(v[:,0]);v[:,0]=np.sign(v[:,0])*(x+(x>np.median(x))*.012)
        R.append((v,f,q))
    if n in METAL and (n in by_hand('crest across',n,True) or not any(q==4 and np.ptp(v[:,1])>.18 for v,f,q in R)):
        hair=[v for v,f,q in R if q==3 and (np.ptp(v[:,1])>.2 or n in by_hand('crest across',n,True))];wide=np.percentile(abs(hair[0][:,1 if n in by_hand('crest across',n,True) else 0]-(np.median(hair[0][:,1]) if n in by_hand('crest across',n,True) else 0)),50)+.004 if hair else .02;R.append((*metal_strip(n,lambda p:G(p,4),min(max(wide,.014),.032)),4))
    return standing(R,P,F)
def knob(p,f):
    """a knob or spike: 20 points, rings of 5 where the original is widest and narrowest; its foot, wide as the roof it stands on, is left out"""
    S=dense(p,f,20);z=np.linspace(S[:,2].min(),S[:,2].max(),61);w=np.array([np.ptp(S[abs(S[:,2]-t)<.004][:,0])/2 if (abs(S[:,2]-t)<.004).any() else np.nan for t in z]);w=np.interp(z,z[np.isfinite(w)],w[np.isfinite(w)]);y=np.array([(lambda q:(q.max()+q.min())/2 if len(q) else np.nan)(S[abs(S[:,2]-t)<.004][:,1]) for t in z]);y=np.interp(z,z[np.isfinite(y)],y[np.isfinite(y)]);c=1.2*w[20:].max();i=int(np.where(w>c)[0].max())+1 if (w>c).any() else 0;z,w,y=z[i:],w[i:],y[i:];best=None
    from itertools import combinations
    for c in combinations(range(2,len(z)-1,3),2):
        k=[0,*c,len(z)-1];e=((np.interp(range(len(z)),k,w[k])-w)**2).sum()
        if best is None or e<best[0]:best=(e,k)
    V=[[max(w[j],.004)*np.cos(a),y[j]+max(w[j],.004)*np.sin(a),z[j]-(.006 if j==0 else 0)] for j in best[1] for a in np.arange(5)*np.pi*.4];F=[t for r in range(3) for a in range(5) for t in((5*r+a,5*r+(a+1)%5,5*r+5+(a+1)%5),(5*r+a,5*r+5+(a+1)%5,5*r+5+a))]+[(15,16+a,17+a) for a in range(3)]+[(0,2+a,1+a) for a in range(3)];return np.array(V),np.array(F)
def ball(p):
    """a tuft or a knob: a ball of 6 by 3"""
    c=(p.max(0)+p.min(0))/2;r=np.ptp(p,0)/2*.85;V=[c+[0,0,r[2]]]+[c+[r[0]*np.cos(a)*w,r[1]*np.sin(a)*w,h*r[2]] for h,w in((.5,.87),(-.5,.87)) for a in np.arange(6)*np.pi/3]+[c-[0,0,r[2]]];F=[(0,1+i,1+(i+1)%6) for i in range(6)]+[t for i in range(6) for t in((1+i,7+i,7+(i+1)%6),(1+i,7+(i+1)%6,1+(i+1)%6))]+[(13,7+(i+1)%6,7+i) for i in range(6)];return np.array(V),np.array(F)
# SECTION: HELMET
def helmet(h):
    n=h-1;V,F=cup(n);T=Fit(n,V,F);P,G=both(V,F);P=T(P);G=oriented(P,G);P=flaps(cover(rims_measured(n,cover(upright(P,G),G),G,T.below),G),G);P,G=(P,G) if by_hand('eye holes',n) else seams(P,G);L=[(P,G,0)];two=lambda p,Q:both(p,tris(Q))
    if n+1 in WISH['front crest']:k=(abs(P[:,0])<.02)&(P[:,1]>.05)&(P[:,2]>EYE+.12);u=P[k]-[0,.03,1.70];P[k]+=u/np.linalg.norm(u,axis=1)[:,None]*.014;L[0]=(P,G,0)
    c=cheek(n,T,(V,F),P,G)
    if c:p,f=c;f=outward_(p,f);L+=[(p,f,1),(p*[-1,1,1],f[:,::-1],1)]
    if by_hand('mask part',n) is not None:p,f=mask(n,T,P,G);L.append((*both(p,outward_(p,f)),2))
    elif before_nose(n):L[0]=(*nose_guard(P,G),0)
    if by_hand('eye holes',n):                                                   # the original itself, only stretched; behind its eyes and nose a sheet, so that they are decoration
        k=(T.q[1]+T.q[2])/2;c0=np.array([0,.05,V[:,2].max()]);c1=T(c0[None],False)[0];L=[L[0]]+[x for x in L if x[2]==1];X,Z=np.meshgrid(np.linspace(-.075,.075,5),np.linspace(EYETOP+.012,EYE+.17,6));o=np.c_[X.ravel()+1e-4,0*X.ravel()+.03,Z.ravel()];y=.03+hit(BP,HEAD_F,o,np.tile([0,1.,0],(len(o),1)));y=np.where(np.isfinite(y),y,np.nanmin(y))+.004;b=np.c_[X.ravel(),y,Z.ravel()];return T,L+[(b,outward_(b,tris(grid(6,5))),2)]+[(c1+(p-c0)*k,f,q) for p,f,q in pieces(n) if q>2],(V,F)
    return T,L+top(n,T,P,G,V),(V,F)
def flaps(P,F):
    """cheeks that are one with the cup go outwards softly where his face would come through"""
    P=P.copy();low=np.clip((EYE+.03-P[:,2])/.03,0,1)*np.clip((P[:,1]-.0)/.03,0,1)
    if low.max()==0:return P
    for _ in range(30):
        S=dense(P,F,8);S=S[(S[:,2]<EYE)&(S[:,1]>.0)&(S[:,0]>.03)]
        if not len(S):break
        d=hit(BP,HEAD_F,S*[0,1,1]+[1e-4,0,1e-5],np.tile([1.,0,0],(len(S),1)))+.004-S[:,0];k=np.isfinite(d)&(d>0)
        if not k.any():break
        i=np.where(k)[0][np.argsort(-d[k])[:40]];g=np.exp(-(((abs(P[:,0:1])-S[i,0])**2+(P[:,1:2]-S[i,1])**2+(P[:,2:]-S[i,2])**2))/.05**2)*d[i];P[:,0]+=np.sign(P[:,0])*low*np.maximum(g.max(1),0)*1.05
    return P
def cover(P,F):
    """where his head still comes through the metal, the metal goes a little out, softly"""
    K=dense(BP,SK,8);K=K[(K[:,2]>EYE+.05)|(K[:,1]<-.02)&(K[:,2]>P[P[:,1]<0][:,2].min()+.01)];o=Fit.MIDDLE;v=K-o;l=np.linalg.norm(v,axis=1);u=v/l[:,None]
    D=main_part(P,F)
    for _ in range(6):
        d=l+.003-hit(P,D,np.broadcast_to(o,u.shape),u);k=np.isfinite(d)&(d>0)
        if not k.any():break
        i=np.where(k)[0][np.argsort(-d[k])[:60]];w=P-o;m=np.linalg.norm(w,axis=1);a=np.arccos(np.clip(w/m[:,None]@u[i].T,-1,1));g=((np.exp(-(a/.35)**2)*d[i]).max(1)/m)[:,None];P=P+w*g*np.c_[g*0+1,g*0+1,w[:,2:]>0]                  # below the middle only outwards, never down
    return P
def outward_(P,F):
    v=P[F];s=(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])*(v.mean(1)-[0,CY,1.6])).sum();return F if s>=0 else F[:,::-1]
def edge_lines(V,F):
    """the edge of the cup, as pairs of points, both sides"""
    e=np.array([(a,b) for (a,b),t in neighbours(F).items() if len(t)==1 and not (V[a][0]==0 and V[b][0]==0)]).ravel();return np.vstack([V[e],V[e]*[-1,1,1]])
def save(h):
    T,L,(V,F)=helmet(h);n=h-1;o=0;P=[];G=[];role=[];pc=[]
    for k,(v,f,q) in enumerate(L):f=f[area(v,f)>1e-8];x=v[f];f=f[2*area(v,f)/np.linalg.norm(x-np.roll(x,1,1),axis=2).max(1)>=4.2e-4];f=f[np.sort(np.unique(np.sort(f,1),axis=0,return_index=True)[1])];P.append(v);G.append(f+o);role+=[q]*len(f);pc+=[k]*len(f);o+=len(v)
    m=MARKS[n];P0,F0,_,_=original(n);role=np.array(role);c=L[0]
    np.savez(f'c{n}.npz',P=np.vstack(P),F=np.vstack(G),role=role,pc=np.array(pc),sec=role==3,diag=np.zeros((0,2),int),q=T.q,m0=face_lines(P0,F0,m,.045,m.get('ear',[.0657,m['eyes']-.042])),m1=edge_lines(V,F),m2=face_lines(BP,HEAD_F,dict(eyes=EYE,nose=NOSE_BASE,mouth=LIPS,chin=CHIN),EYES[1][0,0],(np.mean(EAR['y']),np.mean(EAR['z']))),m3=c[0][[v for (a,b),t in neighbours(c[1]).items() if len(t)==1 for v in(a,b)]]);return T
if __name__=='__main__':
    for h in [int(x) for x in sys.argv[1:]] or [n+1 for n in sorted(MARKS) if n+1 not in(29,48,49,85,104)]:
        try:T=save(h);print(h,*T.q.round(3),'push',round(float(T.pushed),3),flush=True)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__)[-1];print('FAIL',h,repr(e)[:90],t.name,t.lineno,flush=True)
