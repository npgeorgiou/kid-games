"""Finds the original's own rings: python3 draft_rings.py [numbers from 1] -> data/rings_found.json. A draft: what looks wrong on `show_rings.py` is put right in rings_by_hand.py, which counts before it.
1. A model like this is a top point with rings of points round it: one edge away, two edges away and so on. The top point whose rings lie flattest is the one.
2. Every ring is put on seven columns from front to back.
3. The lowest ring lies on the traced edge (rims.json); where the edge drops behind the ears, rows below it."""
from rings import *
from common import weld
import rings as old,scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from crests import hit
IDEAL=np.radians([0,30,58,90,122,150,180])
def welded(n):
    P,F=recog_(n)['comp'];return weld(np.asarray(P),np.asarray(F),.005)
def edges(V,F):
    e=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);return e
def rim_at(T,y):
    """height of the traced edge at y (its lowest point there), on past its ends"""
    y=np.atleast_1d(y);o=np.argsort(T[:,0],kind='stable');return np.interp(y,T[o,0],T[o,1])
def layers(V,G,seeds,low):
    """the rings round the top (a point, or a row of points along the middle): all points one edge away, two edges away and so on, down to the traced edge"""
    D=dijkstra(G,False,seeds,unweighted=True,min_only=True);R=[]
    for k in range(1,16):
        m=np.where((D==k)&(V[:,0]>-.006))[0];m=m[V[m][:,2]>low(V[m])-.004] if len(m) else m
        if len(m)<3:break
        P=V[m];f=P[abs(P[:,0])<.009]
        if len(f)<2 or np.linalg.norm(np.ptp(f,0))<.02:break
        p,q=f[np.argmax(f[:,1]-.25*f[:,2])],f[np.argmin(f[:,1]-.25*f[:,2])];c=(p+q)/2*[0,1,1];u=(p-q)[1:];u/=np.linalg.norm(u)+1e-9;az=np.arctan2(abs(P[:,0]),(P-c)[:,1:]@u);w=abs((P-c)[:,1:]@[-u[1],u[0]]);extra=len(f)-2;keep=(P[:,0]>.009)|(np.linalg.norm(P-p,axis=1)<1e-6)|(np.linalg.norm(P-q,axis=1)<1e-6);P,az,w=P[keep],az[keep],w[keep];o=np.argsort(az);R.append((P[o],float(w.mean()+.5*w.max()+.02*extra)))
    return R
def rings_of(V,E,low):
    """the top whose rings lie flattest"""
    G=sp.csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(V),)*2);m=np.where((abs(V[:,0])<.009)&(V[:,2]>low(V)+.03))[0];m=m[np.argsort(np.arctan2(V[m][:,2]-1.66,V[m][:,1]-.05))];best=None
    for i in range(len(m)):
        for j in range(i,min(i+8,len(m))):
            a=m[i:j+1];R=layers(V,G,a,low)
            if not R:continue
            L=np.linalg.norm(np.diff(V[a],axis=0),axis=1).sum();reach=(R[-1][0][:,2]-low(R[-1][0])).max();c=np.mean([r[1] for r in R])+.3*max(reach-.05,0)+.05*L+.5*max(V[:,2].max()-V[a][:,2].max()-.02,0)
            if best is None or c<best[0]:best=(c,a,[r[0] for r in R])
    return best
def columns(P,like):
    """the ring's points on the seven columns, by where they stand round the head"""
    m=len(P);c=(P[0,1:]+P[-1,1:])/2;u=(P[0,1:]-P[-1,1:]);u/=np.linalg.norm(u)+1e-9;az=np.arctan2(abs(P[:,0]),(P[:,1:]-c)@u);az[0],az[-1]=0,np.pi
    while m>7:                                                                    # more than seven: the one that bends least goes
        e=[np.linalg.norm(np.cross(P[i+1]-P[i-1],P[i]-P[i-1]))/np.linalg.norm(P[i+1]-P[i-1]) for i in range(1,m-1)];i=int(np.argmin(e))+1;P=np.delete(P,i,0);az=np.delete(az,i);m-=1
    from itertools import combinations
    best=min(combinations(range(1,6),m-2),key=lambda k:((az[1:-1]-like[list(k)])**2).sum()) if m>2 else ();out=[None]*7;out[0],out[6]=P[0],P[-1]
    for k,i in zip(best,range(1,m-1)):out[k]=P[i]
    return out
def thinned(R,end,most=6):
    """rings that change nothing go: a ring within 6 mm of the straight way between its neighbours"""
    R=[r for r in R]
    while len(R)>2:
        e=[]
        for i in range(1,len(R)):
            up=R[i+1] if i+1<len(R) else np.repeat(end.reshape(-1,3).mean(0)[None],7,0);a,b,c=R[i-1],up,R[i];d=b-a;t=np.clip(((c-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1);e.append(np.linalg.norm(a+t[:,None]*d-c,axis=1).max())
        i=int(np.argmin(e))
        if e[i]>.006 and len(R)<=most:break
        R.pop(i+1)
    return R
def run_out(k,b,r0):
    """a peak or a guard ends in a point one column further on"""
    k=list(k);b=[np.array(x) for x in b]
    for c in range(1,6):
        if c not in k and (c-1 in k or c+1 in k):b[c]=r0[c]+(r0[c]-[0,.057,r0[c][2]])*.03;k.append(-c)
    k=sorted(abs(c) for c in k);return k,np.array([b[c] for c in k])
def edge(h,H,un,R1,O):
    """the lowest ring, the brim and the rows below, from the traced edge. R1: the ring above; O: the original's surface"""
    T=RIMS[h-1];size=H.place.size;lip,foot=[np.array([[r*np.sin(t)/size,*un(CY+r*np.cos(t),z)] for t,(r,z) in zip(H.fine,L)]) for L in(H.lip,H.foot)];on=H.on.astype(bool);c0=.057
    az=np.arctan2(R1[:,0],R1[:,1]-c0);az[0],az[-1]=0,np.pi;A=np.radians(np.arange(37)*5.);at=lambda L,a:np.stack([np.interp(a,A,L[:,k]) for k in range(3)],-1);lip[[0,-1],0]=foot[[0,-1],0]=0
    def wide(y,z):
        x=np.nan_to_num(hit(*O,np.array([[1e-4,y,z]]),np.array([[1.,0,0]]))[0],nan=0);return x
    d=np.diff(T,axis=0);steep=np.where((d[:,1]<-.012)&(-d[:,1]>.75*abs(d[:,0])))[0];step=None
    if len(steep):
        i=steep[0];j=i
        while j+1<len(d) and -d[j+1,1]>.6*abs(d[j+1,0]):j+=1
        if T[i,1]-T[j+1,1]>.045:step=(i,j+1)
    if by_hand('hat',h-1):                                                         # a hat: the traced line is where its brim leaves the cup
        for t,a_ in enumerate(A):
            for _ in range(5):z=np.interp(foot[t,1],T[::-1,0],T[::-1,1])+.004;w=np.nan_to_num(hit(*O,np.array([[1e-4,c0,z+.008]]),np.array([[np.sin(a_)+1e-5,np.cos(a_),0]]))[0],nan=.14);foot[t]=[w*np.sin(a_),c0+w*np.cos(a_),z]
        on[:]=True
    flared=lambda a:bool(on[int(round(np.degrees(a)/5))]);out={}
    # feet lie on one straight line in front and one behind
    for part in(np.arange(37)<19,np.arange(37)>=18):
        k=np.where(on&part)[0]
        if len(k)>3:p=np.polyfit(foot[k,1],foot[k,2],1);foot[k,2]=np.polyval(p,foot[k,1])
    if step is None:
        r0=np.array([at(foot,a) if flared(a) else at(lip,a) for a in az]);back=[c for c in range(7) if flared(az[c])];b=np.array([at(lip,a) for a in az])
        # a brim that begins or ends between two columns runs out there
        out['rings0']=r0
        if back:out['brim_at'],out['brim']=run_out(back,b,r0)
        return out
    i,j=step;ys,za=T[i];yb,zb=T[j];x=max(wide(ys,za+.004),wide(ys,za+.02),.06);a=np.arctan2(x,ys-c0);inner=[c for c in range(1,6)];c=int(min(inner,key=lambda k:abs(az[k]-a)));az2=az.copy();az2[c]=a
    for k in range(c+1,6):az2[k]=max(az2[k],a+(np.pi-a)*(k-c)/(6-c)*.8)
    for k in range(1,c):az2[k]=min(az2[k],a*k/c*1.15) if az2[k]>=a else az2[k]
    slope=np.clip((T[0,1]-za)/max(T[0,0]-ys,.02),.0,.22);line=lambda y:za+slope*(y-ys);r0=[]
    for k,t in enumerate(az2):
        if k<c:r0.append(at(foot,t) if flared(t) else at(lip,t))
        elif k==c:r0.append(np.array([x,ys,za]))
        else:
            ft=at(foot,t) if flared(t) else None
            y=c0+.14*np.cos(t)
            for _ in range(4):
                z=line(y);r=np.nan_to_num(hit(*O,np.array([[1e-4,c0,z]]),np.array([[np.sin(t)+1e-5,np.cos(t),0]]))[0],nan=.14);y=c0+r*np.cos(t)
            q=np.array([r*np.sin(t),y,z]);r0.append(ft if ft is not None and ft[2]>z-.022 else q)
    r0=np.array(r0);r0[[0,-1],0]=0;out['rings0']=r0;front=[k for k in range(c) if flared(az2[k])]
    if front:out['brim_at'],out['brim']=run_out(front,[at(lip,t) for t in az2],r0)
    # below the ear the edge is on the original's own lower outline; the columns behind it share what is left up to the middle of the back
    k=np.where(np.diff(np.r_[9,lip[:,1]])<0)[0];tb=float(np.interp(-yb,-lip[k,1],A[k]));tb=min(max(tb,a),np.radians(165))
    for i_,k in enumerate(range(c+1,6)):
        if az2[k]<tb+(np.pi-tb)*.25*(i_+1):az2[k]=tb+(np.pi-tb)*(i_+1)/(6-c)
    xb=at(lip,tb)[0]
    cols=list(range(c,7));low=[np.array([max(min(wide(yb,zb+.006),xb*1.1),xb),yb,zb])]+[at(lip,az2[k]) for k in cols[1:]];rows=[];feet=[at(foot,az2[k]) if flared(az2[k]) else None for k in cols[1:]]
    if any(f is not None and np.linalg.norm(f-r0[k])>.03 for f,k in zip(feet,cols[1:])):
        m=[(r0[c]+low[0])/2];m[0][0]=max(wide(m[0][1],m[0][2]),m[0][0]);rows.append(np.array(m+[f if f is not None else (r0[k]+q)/2 for f,k,q in zip(feet,cols[1:],low[1:])]))
    elif za-zb>.09:                                                               # a deep back gets a row half way down
        m=[]
        for k,q in zip(cols,low):
            p=(r0[k]+q)/2
            if 0<p[0]:u=p[:2]-[0,c0];r=np.linalg.norm(u);p[:2]=[0,c0]+u/r*max(np.nan_to_num(hit(*O,np.array([[1e-4,c0,p[2]]]),np.array([[u[0]/r+1e-5,u[1]/r,0]]))[0],nan=0),r)
            m.append(p)
        rows.append(np.array(m))
    rows.append(np.array(low));rows=[r*np.r_[[1]*3] for r in rows]
    for r in rows:r[-1,0]=0
    out['down_at']=cols;out['down']=rows;return out
def draft(h):
    n=h-1;V,F=welded(n);E=edges(V,F);T=RIMS[n];a,b=T[0],T[-1];low=lambda v:np.interp(v[:,1],[b[0],a[0]],[b[1],a[1]])+.012;_,a,R=rings_of(V,E,low);end=V[a][[0,-1]]*[0,1,1];end=end if len(a)>1 else end[:1];R=R[::-1]
    from extrude import filled
    C=[];like=IDEAL
    for P in R:c=columns(P.copy(),like);c[0][0]=c[6][0]=0;C.append(filled([None if p is None else p*1000 for p in c]))
    line=lambda y:np.interp(y,[T[-1,0],T[0,0]],[min(T[-1,1],T[0,1]) if abs(T[-1,1]-T[0,1])<.09 else T[0,1]-.09,T[0,1]])
    while len(C)>1 and (C[0][:,2]-line(C[0][:,1])).min()<.030:C.pop(0)            # a ring that touches the edge is the edge
    H=old.Helmet(n);un=lambda y,z:((y-MID-H.place.dy)/H.place.size+MOD_MID+H.place.my,(z-EYE)/H.place.size+H.place.e);r=recog_(n)['comp'];O=joined([(p,f) for p,f,q in recog_(n)['out'] if q==0]+[r]);C=thinned(C,end)
    e=edge(h,H,un,C[0],O)
    while len(C)>1 and (C[0][:,2]-e['rings0'][:,2]).min()<.018:C.pop(0);e=edge(h,H,un,C[0],O)       # a ring that touches the edge is the edge
    mm=lambda A:(np.asarray(A)*1000).round().astype(int).tolist();d=dict(rings=[mm(e['rings0'])]+[mm(c) for c in C],end=mm(end) if len(end)>1 else mm(end[0]),neck=float(un(0,H.neck)[1]) if H.neck<8 else 9.)
    for k in('brim','down'):
        if k in e:d[k]=[mm(x) for x in e[k]];d[k+'_at']=[int(x) for x in e[k+'_at']]
    return d
if __name__=='__main__':
    f=HERE+'/data/rings_found.json';D=json.load(open(f)) if os.path.exists(f) else {};L=[int(x) for x in sys.argv[1:]] or [n+1 for n in sorted(MARKS) if n not in by_hand('not made',n,True) and n not in(103,104)]
    for h in L:
        try:D[str(h)]=draft(h);print(h,len(D[str(h)]['rings']),'brim' if 'brim' in D[str(h)] else '','down' if 'down' in D[str(h)] else '',end='; ',flush=True)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__)[-1];print('FAIL',h,repr(e)[:80],t.filename[-14:],t.lineno,flush=True)
    json.dump(D,open(f,'w'),separators=(',',':'))
