"""Compares the marked edges of the original and of ours, helmet by helmet: python3 compare.py [numbers from 1] [-v].
Both are measured the same way, from the finished models, and the original is set on his head by the marks (marks.json: eyes, nose, mouth, chin, ears). In cm:
RIM over the face: height above the eyes in 9 places across, seen from the front.   SLOPE: how much the edge falls from the front to above the ear.   EAR: the highest spot of the edge round the ear, and that his ear is free where the original's is.
BACK: at least as low as the original's on the neck.   FRONT, TOP, SIDE: the outline of the bowl from the front, from above and from the side.   CHEEK: outline, distance to the mouth, joined to the edge.   PEAK, GUARD: how far they stick out, against half as far again as the original's.
CREST: outline from the side.   HEAD: nothing of his head comes through.   EYES: free."""
from build import *
def lowest(P,F,ths,own=None):
    """the lowest line in every direction: (how far out, how high)"""
    S=dense(P,F,18).reshape(-1,3);a=np.arctan2(abs(S[:,0]),S[:,1]-CY);r=np.hypot(S[:,0],S[:,1]-CY);out=[]
    for t in ths:
        m=abs(a-t)<.03;z=S[m,2];k=z<z.min()+.006;out.append((r[m][k].max(),z.min()))
    return np.array(out)
def profile(P,F,t):
    """how far out the outside is at every height, from the lowest edge up"""
    S=dense(P,F,24).reshape(-1,3);a=np.arctan2(abs(S[:,0]),S[:,1]-CY);S=S[abs(a-t)<.035];r=np.hypot(S[:,0],S[:,1]-CY);z=np.arange(S[:,2].min()+.002,S[:,2].max(),.004);return np.array([(r[k].max(),q) for q in z if (k:=abs(S[:,2]-q)<.003).any()])
def outline_(P,F,a,b,lo,k=.004):
    m=np.zeros((220,220),np.uint8)
    for t in P[F]:
        if t[:,2].max()>lo:cv2.fillPoly(m,[np.stack([(t[:,a]+.40)/k,(t[:,b]-(1.35 if b==2 else -.35))/k],1).round().astype(np.int32)],1)
    if b==2:m[:int((lo-1.35)/k)]=0
    cs=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];cv2.drawContours(m,cs,-1,1,-1);return m>0
def off(a,b):
    """how far the outlines are apart: the area between them along the longer one, in cm"""
    c=cv2.findContours((a|b).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];n=max(sum(cv2.arcLength(x,True) for x in c),1);return (a^b).sum()/n*.4
def compare(n):
    """[(what, difference in cm, allowed)]"""
    d=np.load(f'c{n}.npz');P,F,role=d['P'],d['F'],d['role'];h=Helmet(n);R=[];out=lambda k,v,lim:R.append((k,round(float(v),1),lim));B=F[role==0]
    if by_hand('skin',n):return R
    T=FINE;E=lowest(P,B,T);O=np.c_[h.lip[:,0],h.lip[:,1]];masked=bool(by_hand('mask',n));up=bool(by_hand('pushed up',n))
    if not masked and not up:
        x=np.linspace(0,.115,9);f=lambda L:(lambda q,w:np.interp(x,np.maximum.accumulate(q[:26]),w[:26]))(L[:,0]*np.sin(T),L[:,1]);a,b=f(O),f(E);lift=max(0,EYETOP+.004-a[(x>.036)&(x<.086)].min());a=a+lift if lift>.002 else a;out('RIM over the face',100*np.median(abs(a-b)),.8);out('RIM shape from the front',100*abs((a-a.mean())-(b-b.mean())).max(),1.6);out('RIM curve',100*((a[0]-a[-1])-(b[0]-b[-1])),1.5)
    free=O[(T>1.3)&(T<1.75)][:,1].min()>EAR['z'][1]-.02
    if free:
        j=(T>1.3)&(T<1.68);out('EAR covered',100*max(0,EAR['z'][1]-.012-E[j,1].min()),.5)
    out('BACK too high',100*max(0,E[T>2.7][:,1].mean()-max(O[T>2.7][:,1].mean(),1.475)),1.0)
    lo=BROW+.02;Pb,Fb=h.P,h.F
    for k,a,b in(('FRONT outline',0,2),('SIDE outline',1,2),('TOP outline',0,1)):
        if k!='TOP outline':Pc=Pb.copy()
        q=lambda P_,F_:outline_(P_[:, :],F_[P_[F_][:,:,2].min(1)>lo-.03] if k=='TOP outline' else F_,a,b,lo)
        c0=q(Pb,Fb);H=q(BP,SK);out(k,off(c0|H if k=='TOP outline' else c0,q(P,B)|(H if k=='TOP outline' else 0)),.9)
    for k,m in(('PEAK',T<.2),('GUARD',T>2.9)):
        o=h.out[m].mean()
        if o>.012:
            z0=h.lip[m,1].mean();w=(1+BRIM*np.clip((.10-o)/.06,0,1))*o;r=[]
            for t in T[m]:X=profile(P,B,t);i=hollow(X,X[:,0])[1];r.append(X[0,0]-X[i,0] if i else 0)
            out(k+' too short',100*max(0,w-np.median(r)),1.2)
    if any(q==1 for _,_,q in recog_(n)['out']) and not masked:
        if not (role==1).any():out('CHEEK guard missing',9,0)
        else:
            pl=Place(n,True);L=[(pl(p),f) for p,f,q in recog_(n)['out'] if q==1];Po,Fo=joined(L);so,sn=dense(Po,Fo,10).reshape(-1,3),dense(P,F[role==1],10).reshape(-1,3);m=lambda S:abs(S[abs(S[:,2]-LIPS)<.02][:,0]).min() if (abs(S[:,2]-LIPS)<.02).any() else np.nan
            a,b=m(so),m(sn);out('CHEEK to the mouth',100*abs(np.nan_to_num(max(a,.027)-b)),1.3);out('CHEEK foot',100*abs(so[:,2].min()-sn[:,2].min()),1.5);g=cKDTree(dense(P,B,16).reshape(-1,3));top=sn[sn[:,2]>sn[:,2].max()-.004];V=P[np.unique(F[role==1])];e=np.interp(np.arctan2(abs(V[:,0]),V[:,1]-CY),h.th,h.inner[:,2]);out('CHEEK off the edge',100*g.query(V[V[:,2]>e])[0].max() if (V[:,2]>e).any() else 9,.6)
            hi=np.nanmin([BROW,h.inner[:,2].min()+.2]);a,b=outline_(np.c_[Po[:,0],Po[:,1:]],Fo,1,2,1.40),outline_(P,F[role==1],1,2,1.40);z=int((h.inner[(h.th>.6)&(h.th<1.2)][:,2].mean()-.01-1.35)/.004);a[z:]=0;b[z:]=0;out('CHEEK outline',off(a,b),1.0)
    c0=[(h.put(p),f) for p,f,q in recog_(n)['out'] if q==3];c1=F[role>=3]
    if c0:
        if not len(c1):out('CREST missing',9,0)
        else:Po,Fo=joined(c0);S=[off(outline_(Po,Fo,a,2,1.4),outline_(P,F[role==3],a,2,1.4)) if (role==3).any() else 9 for a in(1,0)];out('CREST outline',min(S),1.0)
    q=EYES.reshape(-1,3);blind=np.isfinite(hit(P,F,q-[0,.03,0]+[1e-5,0,1e-5],np.tile([0,1.,0],(len(q),1)))).mean();out('EYES covered',9*blind,1.2)
    S=skull();S=S[S[:,2]>BROW+.012];o_=np.array([0,CY,1.68]);u=S-o_;r=np.linalg.norm(u,axis=1);dd=hit(P,B,np.broadcast_to(o_,u.shape),u/r[:,None]+[1e-5,0,0]);out('HEAD through',100*np.nanpercentile(np.where(np.isfinite(dd),r-dd,-1),99.5),.15);return R
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x[0]!='-'];L=[int(x)-1 for x in a] or [n for n in range(105) if not by_hand('not made',n)];by={};k=0
    from multiprocessing import Pool
    with Pool(2) as p:Z=p.map(compare,L,2)
    for n,R in zip(L,Z):
        for w,v,lim in R:
            k+=1
            if v>lim or w=='RIM curve' and abs(v)>lim:by.setdefault(w,[]).append(f'{n+1}:{v}')
            elif '-v' in sys.argv:print(n+1,w,v)
    for w,v in by.items():print('DIFFERS',w,len(v),'|',' '.join(v))
    print(sum(map(len,by.values())),'of',k,'measures differ on',len({x.split(":")[0] for v in by.values() for x in v}),'of',len(L),'helmets')
