"""Clean line work from a rough one-colour drawing."""
import numpy as np,cv2,math,json,sys,os
from tags import shield_parts,unary_union,Polygon,affinity,Point
from shapely.geometry import MultiPolygon,LineString
from skimage.morphology import skeletonize
from scipy.ndimage import gaussian_filter1d as gf, distance_transform_edt as edt, label
K=10;N=1100;M=N//2                                                                  # 10 px a unit, 110 units square
def even(R):
    g=Polygon()
    for p in sorted((Polygon(r).buffer(0) for r in R if len(r)>2),key=lambda p:-p.area):g=g.symmetric_difference(p)
    return g.buffer(0)
def ras(g):
    im=np.zeros((N,N),np.uint8);f=lambda c:((np.array(c.coords)[:,:2]*K+M)*16).round().astype(np.int32)
    for p in shield_parts.polys(g):
        m=np.zeros_like(im);cv2.fillPoly(m,[f(c) for c in(p.exterior,*p.interiors)],1,8,4);im|=m
    return im
def warp(s,A):return cv2.warpAffine(s,np.array([[A[0],A[1],M-A[0]*M-A[1]*M+0],[A[2],A[3],M-A[2]*M-A[3]*M]],np.float32),(N,N),flags=cv2.INTER_LINEAR)
rotm=lambda a:(math.cos(a),-math.sin(a),math.sin(a),math.cos(a))
def like(a,b):
    """How far two drawings agree: ink within 1 unit of ink, both ways."""
    if a.sum()<50 or b.sum()<50:return 0
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15));A,B=a>.5,b>.5;DA,DB=cv2.dilate(A.astype(np.uint8),k)>0,cv2.dilate(B.astype(np.uint8),k)>0
    return min((A&DB).sum()/A.sum(),(B&DA).sum()/B.sum())
def vote(m,ops):
    s=cv2.GaussianBlur(m.astype(np.float32),(0,0),4);return (sum(warp(s,o) for o in ops)/len(ops)>.47).astype(np.uint8)
def symmetry(m,round_,th=.8):
    """The turns and mirrors that leave the drawing (almost) as it is; the drawing then becomes the average of all of them (what most copies show)."""
    s=cv2.GaussianBlur(m.astype(np.float32),(0,0),2);T=lambda o:like(s,warp(s,o))
    LR,UD,HT=(-1,0,0,1),(1,0,0,-1),(-1,0,0,-1);best=[(1,0,0,1)];name='1'
    if round_:
        sc={n:T(rotm(2*math.pi/n)) for n in(3,4,5,6,7,8,9,10,12,14,16)};n=max((n for n in sc if sc[n]>max(th,.84) and (n%2 or True)),default=0)
        if n:
            ops=[rotm(2*math.pi*i/n) for i in range(n)];v=vote(m,ops);name=f'C{n}'
            mir=max(((like(v.astype(np.float32),warp(v.astype(np.float32),mm)),a) for a in np.arange(0,math.pi/n,math.pi/180) for mm in [(-math.cos(2*a),-math.sin(2*a),-math.sin(2*a),math.cos(2*a))]))
            if mir[0]>.9:a=mir[1];mm=np.array([[-math.cos(2*a),-math.sin(2*a)],[-math.sin(2*a),math.cos(2*a)]]);ops+=[tuple((np.array(o).reshape(2,2)@mm).ravel()) for o in ops[:]];name=f'D{n}'
            return vote(m,ops),name
    l,u,h=T(LR),T(UD),T(HT)
    if l>th and u>th:return vote(m,[best[0],LR,UD,HT]),'D2'
    k=max((l,'LR',LR),(u,'UD',UD),(h,'HT',HT))
    if k[0]>th:return vote(m,[best[0],k[2]]),k[1]
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),3)>.5,'1'
# ---- pen strokes along the middle of a line drawing
def graph(sk):
    ys,xs=np.nonzero(sk);S={(y,x) for y,x in zip(ys,xs)};nb=lambda p:[(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if (a or b) and (p[0]+a,p[1]+b) in S]
    deg={p:len(nb(p)) for p in S};J={p for p in S if deg[p]>2};jl=np.zeros(sk.shape,int)
    for p in J:jl[p]=1
    jl,_=label(jl,np.ones((3,3)));used=set();E=[]
    for p in S:
        if p in J:continue
        if p in used:continue
        if deg[p]<=1 or any(q in J for q in nb(p)):
            path=[p];used.add(p);a=next((jl[q] for q in nb(p) if q in J),0);cur=p;end=0
            while True:
                nx=[q for q in nb(cur) if q not in used and q not in J]
                if not nx:
                    js=[jl[q] for q in nb(cur) if q in J]
                    if len(path)>1:end=js[0] if js else 0
                    elif len(set(js))>1:end=[j for j in js if j!=a][0]
                    break
                cur=min(nx,key=lambda q:abs(q[0]-cur[0])+abs(q[1]-cur[1]));used.add(cur);path.append(cur)
            E.append([a,end,path])
    for p in S:                                                                     # closed rings without a junction
        if p in J or p in used:continue
        path=[p];used.add(p);cur=p
        while True:
            nx=[q for q in nb(cur) if q not in used and q not in J]
            if not nx:break
            cur=nx[0];used.add(cur);path.append(cur)
        E.append([-1,-1,path])
    cen={j:np.array(np.nonzero(jl==j)).mean(1) for j in range(1,jl.max()+1)};return E,cen
def brush(P,r,closed=False):
    if closed:P=np.vstack([P,P[:1]]);r=np.r_[r,r[0]]
    return unary_union([MultiPolygon([Point(P[i]).buffer(max(r[i],.05),10),Point(P[i+1]).buffer(max(r[i+1],.05),10)]).convex_hull for i in range(len(P)-1)])
def strokes(m,soft=1.0):
    """The drawing drawn over with a pen: skeleton, short spurs off, branches joined where they run on, each smoothed with its width."""
    D=edt(np.pad(m,1))[1:-1,1:-1];sk=skeletonize(m>0);E,cen=graph(sk)
    for _ in range(3):                                                              # spurs
        n={}
        for a,b,p in E:
            for j in(a,b):n[j]=n.get(j,0)+1
        keep=[]
        for a,b,p in E:
            j=a or b
            if j>0 and (a==0)!=(b==0):
                w=D[tuple(np.round(cen[j]).astype(int))]
                if len(p)<1.15*w+3 and n[j]>2:n[j]-=1;continue
            keep.append([a,b,p])
        E=keep
        for j in list(cen):                                                         # a junction left with two branches: one line
            L=[e for e in E if j in(e[0],e[1])]
            if len(L)==2 and L[0] is not L[1]:
                e,f=L;p=e[2] if e[1]==j else e[2][::-1];q=f[2] if f[0]==j else f[2][::-1];a=e[0] if e[1]==j else e[1];b=f[1] if f[0]==j else f[0];E=[x for x in E if x is not e and x is not f]+[[a,b,p+[tuple(np.round(cen[j]).astype(int))]+q]]
    # through a junction the two branches that run on most straight are one stroke
    S=[dict(a=a,b=b,p=([tuple(cen[a])] if a>0 else [])+list(p)+([tuple(cen[b])] if b>0 else []),closed=a==-1 or (a>0 and a==b and len(p)>30)) for a,b,p in E]
    def direc(s,end):
        p=np.array(s['p'][::-1] if end=='b' else s['p'],float);k=min(len(p)-1,22);v=p[k]-p[0];return v/(np.linalg.norm(v)+1e-6)
    for j in cen:
        while True:
            L=[(s,e) for s in S for e in('a','b') if s[e]==j and not s['closed']];best=None
            for x in range(len(L)):
                for y in range(x):
                    if L[x][0] is L[y][0]:continue
                    c=direc(*L[x])@direc(*L[y])
                    if c<-.75 and (best is None or c<best[0]):best=(c,L[x],L[y])
            if not best:break
            _,(s,e),(t,f)=best;p=s['p'] if e=='b' else s['p'][::-1];q=t['p'] if f=='a' else t['p'][::-1];S=[x for x in S if x is not s and x is not t]+[dict(a=s['a' if e=='b' else 'b'],b=t['b' if f=='a' else 'a'],p=list(p)+list(q)[1:],closed=False,)]
            for z in('a','b'):
                if S[-1][z]==j:S[-1][z]=-j                                          # used up here
    out=[]
    for s in S:
        P=np.array(s['p'],float);r=D[np.clip(np.round(P[:,0]).astype(int),0,N-1),np.clip(np.round(P[:,1]).astype(int),0,N-1)]
        if len(P)<4:
            if s['a']==0 and s['b']==0:out.append(Point((P[0,1]-M)/K,(P[0,0]-M)/K).buffer(r.max()/K,24))
            continue
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=max(6,int(d[-1]/3));u=np.linspace(0,d[-1],n);Q=np.stack([np.interp(u,d,P[:,1]),np.interp(u,d,P[:,0])],1);q=np.interp(u,d,r);w=np.median(q);sg=max(1.5,w*1.1/3)*soft
        if s['closed']:Q=gf(Q,sg,axis=0,mode='wrap');q=gf(q,sg*3,mode='wrap')
        else:
            e0,e1=Q[0].copy(),Q[-1].copy();Z=gf(np.vstack([2*Q[0]-Q[1:][:60][::-1],Q,2*Q[-1]-Q[:-1][::-1][:60]]),sg,axis=0);k=min(60,n-1);Q=Z[k:k+n];q=gf(q,sg*1.6,mode='nearest')
            for end,j in((0,s['a']),(-1,s['b'])):
                if j==0:                                                           # a free end goes out to where the ink ends
                    v=Q[end]-Q[min(5,n-1) if end==0 else -min(6,n)];v/=np.linalg.norm(v)+1e-6;L=0
                    while L<w*2 and m[int(np.clip(Q[end][1]+v[1]*(L+1),0,N-1)),int(np.clip(Q[end][0]+v[0]*(L+1),0,N-1))]:L+=1
                    x=max(0,L-q[end]);Q[end]=Q[end]+v*x
        out.append(brush((Q-M)/K,q/K,s['closed']))
    return unary_union(out) if out else Polygon()
# ---- outlines of solid shapes: straight sides straight, curves smooth, corners sharp
def side(P,eps):
    """One side between two corners: straight if it nearly is, else a smooth curve."""
    a,b=P[0],P[-1];L=np.hypot(*(b-a))
    if L>1e-6:
        dev=np.abs(np.cross(np.append(b-a,0)[:2],P-a))/L if False else np.abs((b-a)[0]*(P-a)[:,1]-(b-a)[1]*(P-a)[:,0])/L
        if dev.max()<max(eps*1.3,.035*L):return np.array([a,b])
    n=len(P);k=min(40,n-1);Z=gf(np.vstack([2*a-P[1:k+1][::-1],P,2*b-P[-k-1:-1][::-1]]),max(2,eps*7),axis=0);Q=Z[k:k+n];Q[0],Q[-1]=a,b;return Q
def outline(c,eps=.45,sharp=140):
    P=np.array(c.coords)[:-1,:2];r=LineString(np.vstack([P,P[:1]]));L=r.length
    if L<2:return P
    n=max(24,int(L/.25));P=np.array([r.interpolate(i/n,True).coords[0] for i in range(n)]);G=gf(P,2,axis=0,mode='wrap')
    dp=cv2.approxPolyDP(G.astype(np.float32),eps,True)[:,0];C=[]
    idx=[int(np.argmin(((G-q)**2).sum(1))) for q in dp];idx=sorted(set(idx));m=len(idx)
    if m<3:return gf(P,5,axis=0,mode='wrap')
    for i,k in enumerate(idx):
        reach=max(4,int(1.6/.25));u=G[(k-reach)%n]-G[k];v=G[(k+reach)%n]-G[k];an=math.degrees(math.acos(np.clip(u@v/(np.linalg.norm(u)*np.linalg.norm(v)+1e-9),-1,1)))
        if an<sharp:C.append(k)
    if len(C)<2:return gf(P,7,axis=0,mode='wrap')
    out=[]
    for a,b in zip(C,C[1:]+[C[0]+n]):out.append(side(np.take(P,range(a,b+1),axis=0,mode='wrap'),eps)[:-1])
    return np.vstack(out)
def solid(g,eps=.45):
    out=Polygon()
    for p in shield_parts.polys(g):
        if p.area<.4 or len(outline(p.exterior,eps))<4:continue
        q=Polygon(outline(p.exterior,eps)).buffer(0)
        for h in p.interiors:
            if Polygon(h).area>.5 and len(outline(h,eps))>3:q=q.difference(Polygon(outline(h,eps)).buffer(0))
        out=out.union(q)
    return out
def vec(m):
    s=cv2.GaussianBlur(m.astype(np.float32),(0,0),2.2);import contourpy
    R=[(l-M)/K for l in contourpy.contour_generator(z=s).lines(.5) if len(l)>12];return even([r for r in R if Polygon(r).area>.35])
def iou(a,b):A,B=a>0,b>0;return (A&B).sum()/max(1,(A|B).sum())
