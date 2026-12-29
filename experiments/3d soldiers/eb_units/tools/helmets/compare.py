"""Tests of the finished helmets against the originals: python3 compare.py [numbers from 1] [-v]. Every measure in cm on his head, the original enlarged by one factor and leaned as the cup was (rings.Place).
SIDE, FRONT, TOP: the farthest spot between the two outlines of the bowl.  RIM: every point of our edge against the traced edge, seen from the side; STRAIGHT: a traced straight line is straight.
PRONOUNCED: peak and neck guard half as far out again.  RING: 12 points at most.  CHEEK: outline from the side against the original's, nearer to his face than GAP, joined to the edge.
MASK: closes against the edge, never dents inwards.  CREST: outline.  METAL: there, along the traced line, and broader than the crest.  HEAD, EYES: his head does not show, his eyes do."""
from build import *
from scipy.ndimage import distance_transform_edt as edt
K=.002
def fill(P,F,a,b,keep=None):
    m=np.zeros((420,420),np.uint8)
    for t in P[F]:cv2.fillPoly(m,[np.stack([(t[:,a]+.42)/K,(t[:,b]-(1.36 if b==2 else -.42))/K],1).round().astype(np.int32)],1)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));c=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];cv2.drawContours(m,c,-1,1,-1);return m>0
def apart(a,b):
    """how far the outlines are from each other at their worst spot, and in the mean (cm)"""
    e=lambda m:m&~cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool);x,y=e(a),e(b)
    if not x.any() and not y.any():return 0.,0.
    if not x.any() or not y.any():return 9.,9.
    d=np.r_[edt(~y)[x],edt(~x)[y]]*K*100;return float(np.percentile(d,98)),float(d.mean())
def compare(n):
    d=np.load(f'c{n}.npz');P,F,role,pc=d['P'],d['F'],d['role'],d['pc'];R=[];out=lambda k,v,lim:R.append((k,round(float(v),2),lim))
    if by_hand('skin',n):return R
    h=Helmet(n);lean=h.place.leaning;B=F[role==0];rim=h.rows()[2]
    # the bowl above its lowest ring, where nothing is pronounced; what a comb, knob or crest covers is not looked at
    lo=h.R[0][:,2].max()+(.035 if by_hand('hat',n) else .004);old=lean(h.S.P);cut=lambda m:(lambda q:(q.__setitem__(slice(0,int((lo-1.36)/K)),False),q)[1])(m.copy());Fo=h.S.F[(h.S.P[h.S.F][:,:,2].min(1)<h.neck)];nx=np.cross(*(h.S.P[Fo][:,1:]-h.S.P[Fo][:,:1]).transpose(1,0,2));Fo=Fo[~((abs(h.S.P[Fo][:,:,0]).max(1)<.035)&(abs(nx[:,0])>.7*np.linalg.norm(nx,axis=1)))]      # its comb is a part of its own
    if h.bent is None and not by_hand('tail',n):
        for k,a in(('SIDE',1),('FRONT',0)):own=~cv2.dilate(fill(P,F[role>=3],a,2).astype(np.uint8),np.ones((13,13),np.uint8)).astype(bool) if (role>=3).any() else True;w,m=apart(cut(fill(old,Fo,a,2))&own,cut(fill(P,B,a,2))&own);w,m=(0,0) if own is not True and cut(fill(P,B,a,2)&own).sum()<300 else (w,m);out(k+' worst spot',w,1.7 if by_hand('pushed up',n) or h.neck<8 else 1.3);out(k+' mean',m,.45)
        th=np.radians(np.arange(0,181,10.));z=lo+.012;ring=lambda V,G:(lambda q:np.array([(q@np.array([np.sin(t),np.cos(t)])).max() for t in th]))(np.vstack([np.abs(cut_through(V,G,np.array([CY,z]),np.array([1.,0.])))*[1,0]+cut_through(V,G,np.array([CY,z]),np.array([1.,0.]))*[0,1]]));e=100*abs(ring(old,Fo)-ring(P,B));out('TOP worst spot',e.max(),1.5);out('TOP mean',e.mean(),.7)
    # the edge
    T=lean(np.c_[0*h.trace[:,0],h.trace])[:,1:];sg=[(a,b) for a,b in zip(T[:-1],T[1:])];far=lambda p:min(np.linalg.norm(p-(a+np.clip((p-a)@(b-a)/((b-a)@(b-a)),-9 if i==0 else 0,9 if i==len(sg)-1 else 1)*(b-a))) for i,(a,b) in enumerate(sg));inner=lean(h.rim)
    inner=np.array([p for p,c_ in zip(inner,h.col) if not(c_ in(0,1,2) and h.flared[c_])] or inner[-1:])
    if not by_hand('hat',n):out('RIM off the traced edge',100*max(far(p[1:]) for p in inner),.6)
    D=dense(old,h.S.F,30).reshape(-1,3);D=D[(abs(D[:,0])<.012)&(D[:,1]>CY)];tz=T[0,1]+(D[:,1]-T[0,0])*(T[0,1]-T[1,1])/(T[0,0]-T[1,0]);D=D[abs(D[:,2]-tz)<.022]
    if len(D) and not by_hand('hat',n):out('PEAK missing',100*max(0,D[:,1].max()-rim[0,1]),.5)
    if len(T)==2 and not h.flared.any():x,z=rim[:,1],rim[:,2];out('STRAIGHT edge',100*abs(z-np.polyval(np.polyfit(x,z,1),x)).max(),.35)
    base,feet,_=h.rows()
    for k,i in(('PEAK',0),('NECK GUARD',len(rim)-1)):
        c=h.col[i]
        if h.flared[c]:v,w=np.linalg.norm(rim[i]-feet[c]),np.linalg.norm(lean(h.rim)[i]-feet[c]);out(k+' not pronounced',max(0,(1.28 if w<.10 else 1.1)-v/max(w,1e-6)),.01)
    out('RING points',max(2*len(r)-2 for r in h.R),12);out('CUP faces',(role==0).sum(),240)
    if (role==1).any():
        g,Po,Fo_,own=half_poly(h);c=np.array(g.exterior.coords);V=down_face(h,h.place(np.c_[0*c[:,0],c]));a=Polygon(V[:,1:]).buffer(0);G=P[F[(role==1)]];G=G[G[:,:,0].mean(1)>0];b=unary_union([Polygon(t[:,1:]).buffer(1e-4) for t in G]);out('CHEEK outline (share that differs)',a.symmetric_difference(b).area/a.area,.24)
        S=dense(BP,SK,14);S=S[(S[:,0]>.03)&(S[:,2]>CHIN)&(S[:,1]>0)];q=dense(P,F[role==1],8).reshape(-1,3);out('CHEEK in his face',100*max(0,.002-cKDTree(S).query(q)[0].min()),.21);top=q[q[:,2]>q[:,2].max()-.012];out('CHEEK off the edge',100*cKDTree(dense(P,B,16).reshape(-1,3)).query(top)[0].min(),.5)
    if by_hand('mask',n):
        M=P[F[role==2]];Vm=P[np.unique(F[role==2])];up_=Vm[Vm[:,2]>=Vm[:,2].max()-.03];out('MASK open at the edge',100*cKDTree(dense(P,B,16).reshape(-1,3)).query(up_)[0].max(),1.2);bad=0
        for z in np.arange(Vm[:,2].min()+.01,EYE-.02,.01):
            q=cut_through(P,F[role==2],np.array([CY,z]),np.array([1.,0.]));q=q[q[:,1]>.03]
            if len(q)>4:
                H=ConvexHull(q);e=H.equations;bad=max(bad,-(q@e[:,:2].T+e[:,2]).max(1).min())
        out('MASK dents inwards',100*bad,.4)
    c0=[(h.put(p,True),f) for p,f,q in recog_(n)['out'] if q==3];c1=F[role==3]
    if c0 and h.bent is None:
        if not len(c1):out('CREST missing',9,0)
        else:Po,Fo_=joined(c0);out('CREST outline mean',min(apart(fill(Po,Fo_,a,2),fill(P,c1,a,2))[1] for a in(1,0)),.55)
    if n in METAL:
        V=[P[np.unique(F[(pc==k)])] for k in np.unique(pc[role==4])];ax=1 if n in by_hand('crest across',n,True) else 0;m=max(V,key=lambda v:np.ptp(v[:,1-ax]));w=[P[np.unique(F[pc==k])] for k in np.unique(pc[role==3])];w=max(w,key=lambda v:np.ptp(v[:,1-ax]));out('METAL of the crest missing',0 if np.ptp(m[:,1-ax])>.12 or n==1 and len(m)>20 else 9,0);thick=lambda v:np.ptp(v[abs(v[:,2]-np.median(m[:,2]))<.06][:,ax]) if (abs(v[:,2]-np.median(m[:,2]))<.06).any() else 0;out('METAL narrower than the crest',100*max(0,thick(w)+.006-thick(m)) if ax==0 else 0,.1)
        L=lean(np.c_[0*METAL[n][0][:,0],METAL[n][0]]) if ax==0 else None
        if ax==0:out('METAL off the traced line',100*np.median(cKDTree(dense(P,F[(pc==[k for k in np.unique(pc[role==4]) if np.ptp(P[np.unique(F[pc==k])][:,1])==np.ptp(m[:,1])][0])],10).reshape(-1,3)[:,1:]).query(L[:,1:])[0]),.6)
    q=EYES.reshape(-1,3);blind=np.isfinite(hit(P,F,q-[0,.03,0]+[1e-5,0,1e-5],np.tile([0,1.,0],(len(q),1)))).mean();out('EYES covered (share)',blind,.13)
    S=dense(BP,SK,10);S=S[S[:,2]>rim[:,2].max()+.012];o=np.array([1e-4,CY,1.66]);u=S-o;r=np.linalg.norm(u,axis=1);dd=hit(P,B,np.broadcast_to(o,u.shape),u/r[:,None]);out('HEAD shows (share)',(np.nan_to_num(r-dd,nan=1.)>.001).mean(),.012);return R
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x[0]!='-'];L=[int(x)-1 for x in a] or [n for n in range(105) if not by_hand('not made',n)];by={};k=0
    from multiprocessing import Pool
    with Pool(2) as p:Z=p.map(compare,L,2)
    for n,R in zip(L,Z):
        for w,v,lim in R:
            k+=1
            if v>lim:by.setdefault(w,[]).append(f'{n+1}:{v}')
            elif '-v' in sys.argv:print(n+1,w,v)
    for w,v in by.items():print('FAIL',w,len(v),'|',' '.join(v))
    print(sum(map(len,by.values())),'of',k,'tests failed on',len({x.split(":")[0] for v in by.values() for x in v}),'of',len(L),'helmets')
