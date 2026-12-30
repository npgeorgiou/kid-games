"""CUT: the original helmet's own triangles, taken off its head. Nothing is moved, bent or redrawn here.
pieces(n): every piece as (points, triangles, role); own_faces(n): the metal up to its lower edge. n: his number minus one.
Still to be written: SCALE (one number for the whole helmet, then a move) and the parts he ordered changed (docs/helmets-handover.md)."""
from build import *
CUT=json.load(open(HERE+'/data/cut.json'))                                       # helmets whose cut needs a rule of its own
MORE=json.load(open(HERE+'/data/parts.json'))                                    # parts of an original that the rules of recognise.py miss: [number of the loose part, role]; -1: the rules' piece in the same place goes
@__import__('functools').lru_cache(None)
def pieces(n):
    """[(points, triangles, role)] cut from the original: 0 metal, 1 cheek guard, 2 nose guard or mask, 3 hair and feathers, 4 metal on top"""
    from recognise import parts,pieces_of
    L=[(p,f,q) for p,f,q in pieces_of(n)['out']]
    if str(n+1) not in MORE:return L
    P,F,U,t=original(n);G=parts(P,F)
    for k,role in MORE[str(n+1)]:
        f=G[k][:,::-1];p,g=cards(P,f,U,t) if role==2 else (P,f);p,g=weld(np.asarray(p,float),np.asarray(g));T=cKDTree(dense(P,f,8));L=[x for x in L if x[2]==3 or np.percentile(T.query(dense(x[0],x[1],4))[0],80)>.006]+[(p,g,role)]
    return L
def neighbours(F):
    e={}
    for t,f in enumerate(F):
        for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):e.setdefault((min(a,b),max(a,b)),[]).append(t)
    return e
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
    r=np.asarray(RIMS[n],float)+[0,lift];L=np.vstack([[.6,r[0,1]+(r[0,1]-r[1,1])/max(r[0,0]-r[1,0],1e-3)*(.0)],r,[-.6,r[-1,1]+(r[-1,1]-r[-2,1])/min(r[-1,0]-r[-2,0],-1e-3)*(-.6-r[-1,0]) if abs(r[-1,0]-r[-2,0])>.02 else r[-1,1]]]);area_=Polygon(np.vstack([L,[-.6,3],[.6,3]]));V=list(P);T=[tuple(f) for f in F]
    V,T=split(V,T,L)
    from shapely.geometry import Point
    V=np.array(V);T=np.array(T);c=V[T].mean(1)[:,1:];return V,T[[area_.contains(Point(p)) for p in c]]
EDGE_FACE=.09                                                                   # faces higher above the eyes than this are no edge
def own_faces(n):
    """the original's faces of which the metal is made; those that go on into the face or the neck are cut at the edge"""
    from recognise import parts,pieces_of
    L=pieces(n);P,F=joined([(p,f) for p,f,q in L if q==0 or q==4 and by_hand('tail',n)])
    if n not in RIMS or by_hand('eye holes',n) or by_hand('skin',n) or n+1 in CUT['cut as recognised']:return P,F
    if n+1 in CUT['closed ridge']:p,f=original(n)[:2];return above_edge(n,p,max(parts(p,f),key=lambda g:area(p,g).sum())[:,::-1])           # its comb is a fold of the metal itself
    if str(n+1) in CUT['trimmed']:return above_edge(n,P,F,CUT['trimmed'][str(n+1)])       # the painted cut is right but ragged: a little of it goes
    P0,F0,_,_=original(n);p,f=weld(P,F,2.5e-3);e=np.unique([v for v,t in neighbours(f).items() if len(t)==1])
    if (cKDTree(weld(P0,F0)[0]).query(p[e])[0]>2e-3).mean()<.15:return P,F         # a mesh of its own, nothing to cut
    r=np.asarray(RIMS[n],float);over=lambda q:q[:,2]>np.interp(q[:,1],r[::-1,0],r[::-1,1])+.002
    T=cKDTree(dense(P,F,24));rest=[(p,f if q>2 else f[p[f][:,:,2].min(1)<MARKS[n]['eyes']+.06]) for p,f,q in L if q in(1,2,3,4)];R=cKDTree(dense(*joined(rest),24)) if rest else None;out=[]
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
    return joined(out)
