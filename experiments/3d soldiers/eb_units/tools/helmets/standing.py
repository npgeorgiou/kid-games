"""What stands on a helmet: simple shapes, each one ring or one strip, extruded, bent and shrunk. It goes on his head by the same move as the bowl.
1. COMBS AND CRESTS: one long strip bent along the original's outline, with few rungs and straight edges.
2. KNOBS, SPIKES, HORNS: a ring of 6 points pushed along its axis, wider and narrower where the original is.
3. HOLDERS: where the paint of a crest shows metal at its foot, that part is a strip of its own in the helmet's colour."""
from guards import *
from ladder import crest,outline,ends,sides,ladder,solid
from crests import flat_view,same_look,solid_thing,itself,merged,ribbon,strands,hit
tris=lambda Q:tri(np.array([tuple(q) if len(q)==4 else (*q,q[-1]) for q in Q]))
BIGGER=1.5                                                                      # cartoon look: knobs, spikes and short horns this much bigger
THICK=2.                                                                          # cartoon look: crests this much thicker
def rung_curve(X,most):
    """a curve with at most so many corners"""
    t=.002
    while True:
        k=cv2.approxPolyDP((X*1e4).astype(np.float32)[:,None],t*1e4,False)[:,0]/1e4
        if len(k)<=most:return k
        t*=1.15
def comb(top,h,w0,w1,color=4):
    """a thin upright comb from front to back: its upper edge is the original's with few corners, its foot stands in the bowl; it gets thinner upwards"""
    P,Q=h.mesh();T=tri(Q);o=np.array([1e-4,CY,1.70]);K=rung_curve(top,7);foot=[]
    for q in K:
        u=np.array([0,q[0]-o[1],q[1]-o[2]]);r=np.linalg.norm(u);d=float(np.nan_to_num(hit(P,T,o,(u/r)[None])[0],nan=r));foot.append(o[1:]+u[1:]/r*(min(d,r)-.010))
    V=[];Q=[]
    for q,f in zip(K,foot):V+=[(-w0,*f),(-w1,*q),(w1,*q),(w0,*f)]
    k=len(K);Q=[(4*j+c,4*j+c+1,4*j+c+5,4*j+c+4) for j in range(k-1) for c in range(3)]+[(3,2,1,0),(4*k-4,4*k-3,4*k-2,4*k-1)];return outward(np.array(V),Q,(0,*np.mean(foot,0)))
def lathe(C,F,axis,m=6,k=4,grow=1.,above=None):
    """a ring of m points pushed along an axis, as wide at k places as the original"""
    S=dense(C,F,16).reshape(-1,3)
    if above is not None:
        S=S[S[:,2]>above-.004]          # what is hidden in the bowl does not count
        if len(S)<30:S=dense(C,F,16).reshape(-1,3)
    c=(S.max(0)+S.min(0))/2;axis=axis/np.linalg.norm(axis);e=np.cross(axis,[0,1.,.01]);e/=np.linalg.norm(e);f=np.cross(axis,e);h=(S-c)@axis;x=np.c_[(S-c)@e,(S-c)@f];z=np.linspace(h.min(),h.max(),31);st=z[1]-z[0];R=[];O=[]
    for y in z:
        q=x[abs(h-y)<st*.9];R.append(np.ptp(q,0)/2 if len(q)>2 else [np.nan]*2);O.append((q.max(0)+q.min(0))/2 if len(q)>2 else [np.nan]*2)
    R=np.array(R);O=np.array(O);g=np.isfinite(R[:,0]);R=np.c_[[np.interp(z,z[g],R[g,a]) for a in(0,1)]].T;O=np.c_[[np.interp(z,z[g],O[g,a]) for a in(0,1)]].T;s=levels(np.c_[R,O],k);foot=c+axis*z[0];V=[]
    for i in s:V+=[c+axis*z[i]+e*(O[i,0]+max(R[i,0],.0025)*np.cos(a))+f*(O[i,1]+max(R[i,1],.0025)*np.sin(a)) for a in (np.arange(m)+.5)*2*np.pi/m]
    n=len(s);Q=[(j*m+a,j*m+(a+1)%m,j*m+m+(a+1)%m,j*m+m+a) for j in range(n-1) for a in range(m)];t=(n-1)*m;Q+=[(t+a,t+a+1,t+a+2,t+a+3) if 0 else (t,t+a+1,t+a+2,t+min(a+3,m-1)) for a in range(0,m-2,2)]+[(0,min(a+3,m-1),a+2,a+1) for a in range(0,m-2,2)]
    V=foot+(np.array(V)-foot)*grow;return V,solid(Q,V-V.mean(0))
def band(C,F,B,T):
    """a bar across the forehead: one strip bent from side to side, its inner edge in the bowl"""
    S=dense(C,F,24).reshape(-1,3);a=np.arctan2(abs(S[:,0]),S[:,1]-CY);t1=np.percentile(a,97);V=[];ts=np.linspace(-t1,t1,9);z=np.polyfit(np.cos(a),S[:,2],1);h=float(np.clip(np.ptp(S[a<.2][:,2]),.007,.012))/2 if (a<.2).any() else .005
    for t in ts:
        m=abs(a-abs(t))<.12;y=np.polyval(z,np.cos(t));u=np.array([[np.sin(t)+1e-5,np.cos(t),1e-5]]);w=float(np.nan_to_num(hit(B,T,np.array([[0,CY,y]]),u)[0],nan=.15));out=max(np.hypot(S[m][:,0],S[m][:,1]-CY).max() if m.any() else 0,w+.008)
        for r,k in((w-.006,-h),(out,-h),(out,h),(w-.006,h)):V.append((r*np.sin(t),CY+r*np.cos(t),y+k))
    n=len(ts);Q=[(4*j+c,4*j+(c+1)%4,4*j+4+(c+1)%4,4*j+4+c) for j in range(n-1) for c in range(4)]+[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)];V=np.array(V);W=[]
    for q in Q:
        c=V[list(q)].mean(0);j=int(np.argmin([np.linalg.norm(V[4*i:4*i+4].mean(0)-c) for i in range(n)]));o=V[4*j:4*j+4].mean(0);W.append(q if np.dot(np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]]),c-o)>0 else q[::-1])
    return V,W
def board(C,F,thick):
    """a crest, plume or feather: the strip with the fewest rungs that still looks like the original"""
    best=(-9,None)
    if len(F)<=130 and solid_thing(F,C) and np.ptp(C[:,0])>.2:                      # a tail that parts in three keeps its own few faces
        parts=itself(C,F);v=np.vstack([p for p,_ in parts]);o=np.cumsum([0]+[len(p) for p,_ in parts]);Q=[tuple(x+a for x in q) for (_,f),a in zip(parts,o) for q in f];best=(1-.0008*len(F)-.06,(v,Q))
    T=[t for t in strands(F,C) if np.ptp(t[0],0).max()>.05]
    if 1<len(T)<8 and max(np.ptp(t[0][:,0]) for t in T)>.03:                                                                # several tails that start in one place: a strip for each
        for k in(4,6):
            try:parts=[ribbon(p,f,k) for p,f in T]
            except Exception:continue
            v=np.vstack([p for p,_ in parts]);o=np.cumsum([0]+[len(p) for p,_ in parts]);Q=[tuple(x+a for x in q) for (_,f),a in zip(parts,o) for q in f];s=same_look(C,F,v,tris(Q))-.0020*len(tris(Q))/2
            if s>best[0]:best=(s,(v,Q))
    for k in(4,5,6,8,10,12):
        for make in(lambda:crest(C,F,k,thick),lambda:ribbon(C,F,k)):
            try:v,Q=make()
            except Exception:continue
            s=same_look(C,F,v,tris(Q))-.0022*len(tris(Q))/2
            if s>best[0]:best=(s,(v,Q))
    return best[1]
COLOUR={};DBG=0
def painted(n):
    """points all over the original with their colour"""
    if n not in COLOUR:
        P,F,U,t=original(n);W=np.random.default_rng(1).dirichlet((1,1,1),60);uv=np.einsum('rk,fkc->frc',W,U[F]).reshape(-1,2);S=np.einsum('rk,fkc->frc',W,P[F]).reshape(-1,3);H,w=t.shape[:2];c=t[np.floor(uv[:,1]*H).astype(int)%H,np.floor(uv[:,0]*w).astype(int)%w].astype(float);k=c[:,3]>110;COLOUR[n]=(cKDTree(S[k]),c[k,:3])
    return COLOUR[n]
def chroma(c):return np.c_[(c+8)/(c.sum(1,keepdims=True)+24)*3,c.sum(1)/765*.5]
def holder(h):
    """the metal at the foot of the crests in the middle, seen in their paint: its outline from the side, or None"""
    from scipy.cluster.vq import kmeans2
    tree,col=painted(h.n);P,Q=h.mesh();T=cKDTree(dense(P,tri(Q),6).reshape(-1,3));M=[];metal=[]
    bowl=[(p,f) for p,f,q in recog_(h.n)['out'] if q==0];S=dense(*bowl[0],8).reshape(-1,3);bowl=chroma(np.median(col[tree.query(S)[1]],0)[None])[0,:3]
    for p,f,q in recog_(h.n)['out']:
        C=h.put(p)[np.unique(f)]
        if q!=3 or abs(C[:,0].max()+C[:,0].min())>.03 or np.ptp(C[:,1:],0).max()<.08:continue
        S=dense(p,f,40).reshape(-1,3);d,i=tree.query(S);S=S[d<.004];c=chroma(col[i[d<.004]])
        if len(S)<200:continue
        S=h.put(S);far=T.query(S)[0];K,m=kmeans2(c,3,seed=1,minit='++');F_=[np.median(far[m==k]) if (m==k).any() else 0 for k in range(3)];crest_=int(np.argmax([F_[k]*((m==k).mean()>.12) for k in range(3)]));away=lambda k,x:np.linalg.norm(K[k,:3]-x)
        yes=[k for k in range(3) if k!=crest_ and (m==k).any() and away(k,K[crest_,:3])>.3 and (F_[k]<.7*F_[crest_] or away(k,bowl)<.4*away(k,K[crest_,:3]) and np.percentile(far[m==k],20)<.03)];M.append(S);metal.append(np.isin(m,yes))
    under=[]                                                                      # a comb of the original's own that carries the crest
    for p,f,q in recog_(h.n)['out']:
        C=h.put(p);e=np.ptp(C[np.unique(f)],0)
        if q==4 and e[0]<.08 and e[1]>.10 and abs(C[np.unique(f)][:,0].mean())<.02:under.append(polygon_of(C,f))
    if not M or not np.hstack(metal).any() and not under:return None
    M=np.vstack(M);metal=np.hstack(metal);o=np.array([-.6,1.2]);x=((M[:,1:]-o)/.003).astype(int);n_=np.zeros((400,400));al=np.zeros((400,400));np.add.at(al,(x[:,1],x[:,0]),1);x=x[metal];np.add.at(n_,(x[:,1],x[:,0]),1);im=((n_>.45*al)&(al>0)).astype(np.uint8);im=cv2.morphologyEx(cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));near=[];cup=np.zeros_like(im)
    for t in tri(Q):cv2.fillPoly(cup,[((P[t][:,1:]-o)/.003).round().astype(np.int32)],1)
    im&=1-cv2.erode(cup,np.ones((5,5),np.uint8))
    for k in cv2.findContours(im,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:
        if len(k)<8 or cv2.contourArea(k)*9e-6<2.5e-4:continue
        q=k[:,0]*.003+o+.0015
        if T.query(np.c_[0*q[:,0],q])[0].min()<.03:near.append(Polygon(q).buffer(.0015))
    near+=under
    if not near:return None
    cr=np.zeros_like(im)                                                          # wherever a crest stands in metal, the metal runs along its whole foot
    for p,f,q in recog_(h.n)['out']:
        C=h.put(p)
        if q==3 and abs(C[np.unique(f)][:,0]).max()<.05:
            for t_ in f:cv2.fillPoly(cr,[((C[t_][:,1:]-o)/.003).round().astype(np.int32)],1)
    foot_=cr&cv2.dilate(cup,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))&(1-cv2.erode(cup,np.ones((7,7),np.uint8)))
    for k in cv2.findContours(foot_,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:
        if cv2.contourArea(k)*9e-6>1e-4:near.append(Polygon(k[:,0]*.003+o+.0015).buffer(.003))
    near=unary_union([g.buffer(.004) for g in near]);near=[near] if near.geom_type=='Polygon' else list(near.geoms)
    g=few_corners(max(near,key=lambda g:g.area),8)
    if DBG:print(h.n+1,g.area,g.bounds)
    if g.is_empty or g.area<2e-4 or np.ptp([q[1] for q in g.exterior.coords])>.40:return None
    g=unary_union([g,affinity.scale(g,.92,.92,origin=(CY,1.66))]).buffer(.002).buffer(-.002);return few_corners(max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g,10)      # down into the bowl
def plate(g,w):
    """an outline seen from the side, as thick as 2 w"""
    c=np.array(g.exterior.coords)[:-1];n=len(c);V=np.array([(s*w,y,z) for s in(-1,1) for y,z in c]);t=mapbox_earcut.triangulate_float64(c,np.array([n],np.uint32)).reshape(-1,3);Q=[(*q,q[-1]) for q in t.tolist()]+[(q[2]+n,q[1]+n,q[0]+n,q[0]+n) for q in t.tolist()]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];return V,solid([q if q[2]!=q[3] else q[:3] for q in Q],V-V.mean(0))
def hide(h):
    """an animal's skin with its head and ears: the original's own few faces, stretched evenly until his head has room under it"""
    o=np.array([0,CY,1.62]);out=[];S=skull();S=S[S[:,2]>1.60];v=S-o;r=np.linalg.norm(v,axis=1);u=v/r[:,None]+[1e-5,0,0];L=[(h.place(p),f) for p,f,q in recog_(h.n)['out']];P,F=joined(L)
    d=hit(P,F,np.broadcast_to(o,u.shape),u);k=float(np.clip(np.nanpercentile((r+GAP)/d,97),1.,1.12))
    L=[(o+(p-o)*k,f) for p,f in L];P,F=joined(L);d=hit(P,F,np.broadcast_to(o,u.shape),u);need=np.nan_to_num((r+GAP-d)[u[:,1]>.6],nan=0);dy=float(np.clip(np.percentile(need,99),0,.05))
    L=[(p+np.c_[0*p[:,0],dy*np.clip((p[:,1]-CY)/.10,0,1),0*p[:,0]],f) for p,f in L]                             # the brow a little further forward
    for p,f in L:out+=[(np.array(v),Q,0) for v,Q in itself(p,f)]
    q=EYES.reshape(-1,3)-[0,.03,0]+[1e-5,0,1e-5]
    for _ in range(15):                                                           # up until his eyes are free
        V=np.vstack([v for v,_,_ in out]);a=np.cumsum([0]+[len(v) for v,_,_ in out]);T=np.vstack([tris(Q)+b for (_,Q,_),b in zip(out,a)])
        if not np.isfinite(hit(V,T,q,np.tile([0,1.,0],(len(q),1)))).any():break
        out=[(v+[0,0,.003],Q,r) for v,Q,r in out]
    return out
def stand(h):
    """[(points, squares, role)]: role 3 the second colour (plumes, feathers, horns), 4 the helmet's (combs, knobs, holders)"""
    R=[(p,f,q) for p,f,q in recog_(h.n)['out'] if q in(3,4)];L=merged([(h.put(p,q==3),f,q) for p,f,q in R]);out=[];centre=np.array([0,CY,1.72]);T=tri(h.mesh()[1]);B=h.mesh()[0]
    middle=lambda w:abs(w['b'][0]+w['b'][3])<.03;slack=np.array([.055,.02,.02]);inside=lambda a,b:middle(b) and (a['b'][:3]>=b['b'][:3]-slack).all() and (a['b'][3:]<=b['b'][3:]+slack).all();has=False;near=cKDTree(dense(B,T,8).reshape(-1,3))
    for i,m in enumerate(L):
        if m['q']==3 and any(k!=i and w['q']==3 and inside(m,w) and (not inside(w,m) or k<i) and max(abs(w['b'][0]),abs(w['b'][3]))<.09 for k,w in enumerate(L)):continue
        C,F,q=m['C'],m['F'],m['q'];u,j=np.unique(F,return_inverse=True);C,F=C[u],j.reshape(-1,3);e=np.ptp(C,0);mid=abs(C[:,0].max()+C[:,0].min())<.03
        if e.max()<.03:continue
        if q==4 and mid and e[0]>.2 and e[2]<.1 and C[:,1].max()>.17:out.append((*band(C,F,B,T),4));continue
        if q==4 and near.query(dense(C,F,8).reshape(-1,3))[0].max()<.016:continue  # only paint on the bowl
        if q==4 and by_hand('tail',h.n):
            A,B_=joined([(p,f) for p,f,_ in pieces(h.n,h.place)]);k=A[B_][:,:,1].min(1)<h.wall-.012
            for v,Q in itself(A,B_[k]):out.append((v,Q,4))
            continue
        if q==4 and mid and e[0]<.14 and e[1]<.13 and h.neck<8 and C[:,2].max()<h.neck+.004:continue      # all of it is the bowl's roof
        if q==4 and mid and e[1]>.13 and e[0]<.08 and not tall(C,F,h):                                # a comb along the middle
            if any(w['q']==3 and middle(w) and np.ptp(w['C'][:,0])<.09 and np.ptp(w['C'][:,1])>.1 for w in L):continue      # it carries a crest: holder() makes it
            X=upper(C,F,h);has=True
            if X is None:continue
            w=max(float(np.percentile(abs(dense(C,F,8).reshape(-1,3)[:,0]),85)),.006);out.append((*comb(X,h,min(w,.022),min(max(.4*w,.004),.014)),4));continue
        if q==4 and mid and e[0]<.14 and e[1]<.13 and e.max()<.32 and (h.neck<8 or e[0]<.09):                # a knob or a spike
            g=BIGGER if e.max()<.13 else 1.;up_=C[F][:,:,2].min(1)>h.neck-.004 if h.neck<8 else np.ones(len(F),bool)
            if up_.sum()>12:                                                      # the original's own piece
                foot=C[F[up_]].reshape(-1,3);foot=np.array([0,foot[:,1].mean(),foot[:,2].min()])
                for v,Q in itself(C,F[up_]):v=foot+(np.asarray(v)-foot)*g;out.append((sink(v,B,T) if h.neck>8 else v-[0,0,.004],Q,4))
                continue
            v,Q=lathe(C,F,np.array([0,0,1.]) if e[2]>.6*e[1] else np.array([0,1.,0]),6,4 if e[2]<.09 else 5,g,h.neck if h.neck<8 else None);out.append((sink(v,B,T) if h.neck>8 else v-[0,0,.004],Q,4));continue
        if not mid and solid_thing(F,C) and e.max()<4.5*np.sort(e)[1]*1. and straight(C):v,Q=lathe(C,F,C[np.linalg.norm(C-centre,axis=1).argmax()]-C.mean(0),8 if e.max()>.15 else 6,5 if e.max()>.15 else 2);out.append((v,Q,q));continue
        if len(F)<=44 and solid_thing(F,C):
            for v,Q in itself(C,F):out.append((v,Q,q))
        else:
            r=board(C,F,1.6 if mid and e[0]<.06 else 1.3)
            if r is None:
                for v,Q in itself(C,F):out.append((v,Q,q))
            else:
                v,Q=r;w=abs(v[:,0])
                if mid and e[0]<.085 and e[1]>.13 and w.max()<.07:v=np.c_[np.sign(v[:,0])*np.clip((THICK if q==3 else 1.)*np.percentile(abs(dense(C,F,8).reshape(-1,3)[:,0]),90),.012,.034),v[:,1:]]                    # an upright crest is as thick everywhere
                out.append((v,Q,q))
    crest_=[v for v,_,q in out if q==3 and abs(v[:,0].max()+v[:,0].min())<.03 and abs(v[:,0]).max()<.04 and np.ptp(v[:,1])>.1]
    foot=lambda v:(lambda S:np.ptp(S[near.query(S)[0]<.03][:,1]) if (near.query(S)[0]<.03).any() else 0)(v if len(v)>60 else np.vstack([v,(v[1:]+v[:-1])/2]))
    if crest_ and not has and (max(foot(v) for v in crest_)>.08 or any(w['q']==4 and middle(w) and np.ptp(w['C'][:,1])>.1 for w in L)):
        g=holder(h)
        if g is not None:out.append((*plate(g,float(min(abs(v[:,0]).max() for v in crest_))+.006),4))
    if by_hand('eye holes',h.n):                                                  # worn pushed up: the eyes of its own face on the front
        P,Q=h.mesh();z=h.R[0][0,2]+.075;E=np.array([(.022,z-.002),(.046,z+.011),(.074,z+.007),(.05,z-.009)]);o=np.c_[E[:,0],0*E[:,0]+CY,E[:,1]];y=CY+hit(P,tri(Q),o,np.tile([0,1.,0],(4,1)))+.0025
        for g in(1,-1):out.append((np.c_[g*E[:,0],y,E[:,1]],[(0,1,2,3)[::-g]],3))
    return touching(out,(B,T))
def touching(L,bowl):
    """nothing hovers: what stands clear of the bowl and of what is on it already goes straight to the nearest spot"""
    S=dense(*bowl,8).reshape(-1,3);out=[]
    for v,Q,q in sorted(L,key=lambda x:(x[2]!=4,x[0][:,2].min())):
        M=dense(v,tris(Q),6).reshape(-1,3);d,i=cKDTree(S).query(M);k=int(d.argmin())
        if .003<d[k]<.06:v=v+(S[i[k]]-M[k])*(1+.004/d[k])
        S=np.vstack([S,dense(v,tris(Q),6).reshape(-1,3)]);out.append((v,Q,q))
    return out
def tall(C,F,h):
    """a comb that stands high above the bowl or bends over is a crest"""
    P,Q=h.mesh();S=dense(C,F,12).reshape(-1,3);d=hit(P,tri(Q),np.tile([1e-4,CY,1.70],(len(S),1)),(lambda u:u/np.linalg.norm(u,axis=1)[:,None])(np.c_[0*S[:,0]+1e-4,S[:,1]-CY,S[:,2]-1.70]));r=np.hypot(S[:,1]-CY,S[:,2]-1.70);return np.nanmax(r-d)>.062
def straight(C):
    X=C-C.mean(0);s=np.linalg.svd(X,full_matrices=False)[1];return s[1]<.62*s[0]
def sink(v,B,T):
    """a knob's foot stands in the bowl"""
    z=v[:,2];f=v[z<z.min()+.004];d=hit(B,T,np.c_[f[:,0]+1e-5,f[:,1]+1e-5,0*f[:,0]+1.2],np.tile([0,0,1.],(len(f),1)))+1.2;d=f[:,2]-d;return v-[0,0,max(float(np.nanmax(d)) if np.isfinite(d).any() else 0,0)+.003]
def upper(C,F,h):
    """the upper edge of a comb from its front to its back, seen from the side; None when it hardly stands out of the bowl"""
    c=side_view(C,F);o=np.array([CY,1.70]);a=np.unwrap(np.arctan2(c[:,1]-o[1],c[:,0]-o[0]));a=np.where(a<-np.pi/2,a+2*np.pi,a);r=np.hypot(*(c-o).T);g=np.arange(-60,240,2)*np.pi/180;b=((a-g[0])/(g[1]-g[0])).round().astype(int);t=np.array([r[b==i].max() if (b==i).any() else np.nan for i in range(len(g))]);k=np.where(np.isfinite(t))[0]
    if len(k)<6:return None
    P,Q=h.mesh();u=np.c_[0*g[k]+1e-4,np.cos(g[k]),np.sin(g[k])];d=hit(P,tri(Q),np.array([1e-4,*o]),u);out=np.nan_to_num(t[k]-d,nan=0)
    if np.percentile(out,80)<.010:return None
    j=np.where(out>.004)[0];k=k[j[0]:j[-1]+1];return np.c_[o[0]+t[k]*np.cos(g[k]),o[1]+t[k]*np.sin(g[k])]
