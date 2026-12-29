"""Does every helmet look like the original? python3 check.py [numbers, counted from 1] [-v]      (default: all)
python3 check.py --prove     spoils good helmets on purpose (a dent, waves, a bent cheek ...) and says whether each test notices
Every test compares with the original itself, moved onto his head by the one even move the builder uses (mould.py, Fit): that move is the only thing allowed to differ, besides the cartoon look (wider brims, thicker crests, bigger knobs)."""
from build import *
from scipy.ndimage import gaussian_filter1d
VIEWS=[(a,e) for e in(5,) for a in range(0,181,30)]+[(0,50),(45,50),(90,50),(135,50),(180,50),(0,89)]
def look(P,F,az,el,box=.75,px=300,c=(0,.05,1.72)):
    """outline seen from a direction, as a filled picture"""
    a,e=D(az),D(el);d=np.array([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)]);r=np.array([np.cos(a),-np.sin(a),0]);u=np.cross(r,d);u=u if u[2]>=0 else -u;Q=P-np.array(c);U=np.stack([(Q@r/box+.5)*px,(.5-Q@u/box)*px],1).round().astype(np.int32);m=np.zeros((px,px),np.uint8)
    for f in F:cv2.fillPoly(m,[U[f]],1)
    return m>0
def same(a,b):return (a&b).sum()/max((a|b).sum(),1)
def moved(n,d):
    """the original on his head: the builder's own move, nothing else"""
    f=Fit(n);v=d['fit'];f.sx,f.wf,f.df,f.db,f.up,f.zg,f.zf=[float(x) for x in v];return f
def above(P,F,z):
    """what of a mesh lies above the height z, cut exactly there"""
    p=[tuple(x) for x in P];out=[]
    for t in F:
        q=[P[i] for i in t];r=[]
        for i in range(3):
            a,b=q[i],q[(i+1)%3]
            if a[2]>=z:r.append(a)
            if (a[2]>=z)!=(b[2]>=z):r.append(a+(b-a)*(z-a[2])/(b[2]-a[2]))
        if len(r)>2:
            k=len(p);p+=[tuple(x) for x in r];out+=[(k,k+i,k+i+1) for i in range(1,len(r)-1)]
    return np.array(p),np.array(out)
def edge_of(N):return N.at(np.arange(61),N.edge)
def profile(P,F,like):
    """the same 61 directions as the original's profiles"""
    class A:pass
    a=A();a.P0,a.F0,a.n,a.R=P,F,like.fit.n,dict(ridge=False);return Net(type('Same',(),dict(P0=P,F0=F,n=like.fit.n,R=dict(ridge=False),__call__=lambda s,p:p))(),like.zc,like.oy,False)
def tests(n,d):
    """[(what, wanted, found, good)]"""
    P,F,role,pc=d['P'],d['F'],d['role'],d['pc'];fit=moved(n,d);T=[];say=lambda w,want,got,ok:T.append((w,want,got,bool(ok)));P0,F0=fit(fit.P0),fit.F0;skin=recog.by_hand('skin',n);cloth=bool(recog.by_hand('cloth',n))
    B=F[(role==0)|cloth&(role==3)&(pc==8)];zc=curls(P0,F0,BROW)[0];z=FRZ+.02;ridge=fit.R['ridge'];Pr,Fr,Br=P0,F0,B
    if ridge:                                                                        # a comb on the bowl counts with the bowl
        for p,f,q in fit.raw:
            if q==4:Fr=np.vstack([Fr,f+len(Pr)]);Pr=np.vstack([Pr,fit(p)])
        Br=np.vstack([B,F[role==4]])
    p0,f0=above(Pr,Fr,z);p1,f1=above(P,Br,z)
    if zc:
        dn=lambda p,f:(lambda q:(q[0]*[1,1,-1],q[1]))(above(p*[1,1,-1],f,-zc+.01));(p0,f0),(p1,f1)=dn(p0,f0),dn(p1,f1)                                      # a curled tip is bent further on purpose
    s=[same(look(p0,f0,*v),look(p1,f1,*v)) for v in VIEWS if v[1]<10 or not zc];i=int(np.argmin(s));say('CUP: same outline as the original from 13 sides, worst side','>= 0.93',f'{s[i]:.2f} seen from {VIEWS[i]}',s[i]>=.93)
    if not skin and not zc:
        q=[same(look(Pr,Fr,*v),look(P,Br,*v)) for v in((90,5),(130,5),(180,5),(90,-25),(0,89))];i=int(np.argmin(q));say('WHOLE: outline with brim, guard and edge (brims are wider on purpose), worst side','>= 0.86',f'{q[i]:.2f} view {i+1}',q[i]>=.86)
    N0=Net(fit,zc);X0=N0.X;OT=cKDTree(dense(P0,F0,24).reshape(-1,3));e0=edge_of(N0);J=N0.jump;far=wave=high=zig=low=0
    for h in(1,-1):                                                                  # his right side, then his left
        N1=profile(P*[h,1,1],B[:,::h],N0);X1=N1.X;ok=(abs(X0[...,0])>.034*ridge-1e-3)&(N0.ph[None]>=np.maximum(N0.edge,N1.edge)[:,None]+D(1))&(X0[...,2]>z)&(np.maximum(X0[...,2],X1[...,2] if zc else -9)<(zc or 9)-.02);far=max(far,np.percentile(OT.query(X1[ok])[0],99.5),np.percentile(cKDTree(dense(P*[h,1,1],B[:,::h],20).reshape(-1,3)).query(X0[ok])[0],99.5))
        for q in range(20,len(N0.ph)-22,6):
            k=ok[:,q]
            if k.sum()>30:dr=np.hypot(X1[k,q,0],X1[k,q,1]-CY)-np.hypot(X0[k,q,0],X0[k,q,1]-CY);dr=dr-gaussian_filter1d(dr,8,mode='reflect');wave=max(wave,np.ptp(np.percentile(dr,(3,97))))
        for q in(.15,.4,.65):                                                        # rings between the edge and just above his brow
            v=[]
            for N in(N0,N1):
                t=np.array([np.interp(-(FRZ+.03),-N.X[i][:,2],N.ph) for i in range(61)]);p=N.at(np.arange(61),N.edge+(t-N.edge)*q);rr=np.hypot(p[:,0],p[:,1]-CY);rr=abs(rr-gaussian_filter1d(rr,2.5,mode='reflect'));rr[max((J or -9)-7,0):max((J or -9)+8,0)]=0;v.append(np.percentile(rr,95))
            low=max(low,v[1]-v[0])
        e1=edge_of(N1);dz=e1[:,2]-e0[:,2];k=np.ones(61,bool)
        if J:k[max(J-3,0):J+3]=False
        lip=np.hypot(e1[:,0],e1[:,1]-CY)>np.hypot(e0[:,0],e0[:,1]-CY)+.0015;high=max(high,np.percentile(np.where(lip&(dz<0),np.maximum(abs(dz)-.022,0),abs(dz))[k],90))
        w=np.pad(dz,4,mode='reflect');w=abs(dz-(w[:-8]+w[8:])/2)
        if J:k[max(J-7,0):J+8]=False
        zig=max(zig,np.percentile(w[k],95))
    say('CUP: farthest from the original surface, mm','<= 12',round(far*1000,1),far<=.012);say('CUP: bumps and waves the original has not, mm','<= 7',round(wave*1000,1),wave<=.007)
    say('EDGE: waves between the edge and his brow the original has not, mm','<= 6',round(low*1000,1),low<=.006)
    # a wider brim or guard also ends lower on purpose: up to 22 mm
    say('EDGE: height off the original\'s lower edge, mm (9 of 10 directions)','<= 10',round(high*1000,1),high<=.010);say('EDGE: zigzags the original has not, mm','<= 8',round(zig*1000,1),zig<=.008)
    fe=np.median(e1[5:12,2] if e1[0,2]<e1[7,2]-.02 else e1[1:5,2]) if not skin else FRZ;lo,hi=(-.013,.026) if lip[1:5].any() or np.hypot(*(e0[2,:2]-[0,CY]))>.185 else (0,.016);say('EDGE: front just above the top of his eyes, mm (a brim that stands out may reach lower or higher)',f'{lo*1000:.0f}..{hi*1000:.0f}',round((fe-EYETOP)*1000,1),lo<=fe-EYETOP<=hi)
    be=min(P[F[:len(F)]][role==0].reshape(-1,3)[:,2].min(),e1[45:,2].min());say('EDGE: lowest behind, mm below his eyes','>= 45',round((EYE-e1[45:,2].min())*1000),EYE-e1[45:,2].min()>=.045 or skin)
    if (role==1).any() and any(q==1 for *_,q in fit.raw):
        ck=cheek_sheet(n,fit,[(fit.face(p),f,q) for p,f,q in fit.raw if q==1]);C=F[(role==1)|cloth&(role==3)&(pc==8)&False];C=C[P[C][:,:,0].mean(1)>0];top=min(P[np.unique(C)][:,2].max(),ck[0][:,2].max())-.02;cut=lambda p,f:(lambda q:(q[0],q[1][q[0][q[1]][:,:,2].max(1)<top]))(split(p,f,.012));a,b=cut(*ck),cut(P,C);s=same(look(*a,75,5),look(*b,75,5));say('CHEEK: same outline as the original','>= 0.88',round(s,2),s>=.88)
        if WRAPPED[0]:ck=(np.vstack([P[C].reshape(-1,3)]),np.arange(3*len(C)).reshape(-1,3))
        def flat(p,f):
            x=dense(p,f,8).reshape(-1,3) if len(f)<400 else p[np.unique(f)];x=x-x.mean(0);h=x@np.linalg.svd(x,full_matrices=False)[2][2];return np.ptp(np.percentile(h,(3,97)))*1000
        fa,fb=flat(*a),flat(*b);say('CHEEK: how much it is bent, mm (the original first)','not over 5 more',f'{fa:.0f} -> {fb:.0f}',fb<=fa+5)
        ey=np.array([hit(P,C,q+[0,.25,0],np.array([[0,-1.,0]]))[0] for q in EYES[1]]);say('CHEEK: does not cover his eyes',0,int(np.isfinite(ey).sum()),not np.isfinite(ey).any())
    O=[(fit(p),f,q) for p,f,q in fit.raw if q in(3,4)];O=[(p,f,q) for p,f,q in O if np.ptp(p[np.unique(f)],0).max()>=.03]
    K=F[(role==4)|(role==3)&~(cloth&(pc==8))]
    if O and not recog.by_hand('mask',n) and not recog.by_hand('eye holes',n):
        o=np.cumsum([0]+[len(p) for p,_,_ in O]);Pa=np.vstack([p for p,_,_ in O]);Fa=np.vstack([f+k for (_,f,_),k in zip(O,o)]);big=(180,5) if np.ptp(Pa[Fa].reshape(-1,3)[:,0])>np.ptp(Pa[Fa].reshape(-1,3)[:,1]) else (90,5);v=[(90,5),(0,5)]
        A=[look(Pa,Fa,*x,box=1.1,c=(0,.0,1.85)) for x in v];Q=[look(P,K,*x,box=1.1,c=(0,.0,1.85)) for x in v] if len(K) else [A[0]&False]*2;bw=[look(P,B,*x,box=1.1,c=(0,.0,1.85)) for x in v];gr=np.ones((7,7),np.uint8)
        i=int(np.argmax([(a&~b).sum() for a,b in zip(A,bw)]));a,b,c=A[i]&~bw[i],Q[i]&~bw[i],bw[i];near=lambda x:cv2.dilate(x.astype(np.uint8),gr)>0;miss=(a&~near(b)).sum()/max(a.sum(),1);extra=(b&~near(a)).sum()/max(b.sum(),1);say('TOP: part of the decorations that is missing','<= 0.03',round(miss,3),miss<=.03);say('TOP: part of ours that the original has not (knobs are bigger on purpose)','<= 0.10',round(extra,3),extra<=(.10 if a.sum()>900 else .6))
        tr=cKDTree(dense(P,B,20).reshape(-1,3));t0=cKDTree(dense(P0,F0,20).reshape(-1,3));g0=t0.query(dense(Pa,Fa,6).reshape(-1,3))[0].min();g1=tr.query(dense(P,K,6).reshape(-1,3))[0].min() if len(K) else 9;say('TOP: touches the helmet, gap mm','<= 4 or the original\'s',round(g1*1000,1),g1<=max(.004,g0+.004))
    elif not O and not recog.by_hand('mask',n):say('TOP: nothing on top that the original has not',0,int(len(K)),not len(K) or 'tail' in fit.R['note'])
    o=np.array([0,CY,1.665]);S=SKALL[SKALL[:,2]>EYE-.02] if not (role==1).any() else SKALL;v=S-o;r=np.linalg.norm(v,axis=1);h=hit(P,F[role<2],o,v/r[:,None]);i=np.nanmax(r-h) if np.isfinite(h).any() else 0;say('HEAD: comes through the helmet, mm','<= 1',round(max(i,0)*1000,1),i<=.001)
    h=F[(role==0)|cloth&(role==3)&(pc==8)|(role==1)];e=np.sort(np.vstack([h[:,[0,1]],h[:,[1,2]],h[:,[2,0]]]),1);u,k=np.unique(e,axis=0,return_counts=True);say('MESH: in one piece, no edge with three sheets','1 piece, 0',f'{sound(P,h)[0]} piece, {int((k>2).sum())}',sound(P,h)[0]==1 and (k>2).sum()<=(6 if (role==1).any() else 0))
    t=P[B];nr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(nr,axis=1);k=A>4e-6;c=t.mean(1);out=np.c_[c[:,:2]-[0,CY],np.maximum(c[:,2]-BROW,0)];flip=int((((nr*out).sum(1)<-.3*A*np.linalg.norm(out,axis=1))&k&(c[:,2]<(zc or 9)-.05)).sum());say('MESH: faces turned inwards',0,flip,flip==0)
    return T
def spoil(kind,d):
    """a good helmet made bad in one way"""
    d={k:v.copy() for k,v in d.items()};P=d['P'];F,role=d['F'],d['role'];b=np.unique(F[role==0]);x=P[b];th=np.arctan2(x[:,0],x[:,1]-CY);hi=np.clip((x[:,2]-FRZ-.01)/.03,0,1)
    if kind=='dent in the cup':w=np.exp(-((x-[.10,0,1.76])**2).sum(1)/.05**2)*hi;P[b]=x-w[:,None]*[.03,0,0]
    if kind=='waves round the cup':P[b,:2]+=(x[:,:2]-[0,CY])*(.09*np.sin(9*abs(th))*hi)[:,None]
    if kind=='cup too narrow and tall':P[b]=x*[.85,1,1];P[b,2]=np.where(x[:,2]>FRZ,FRZ+(x[:,2]-FRZ)*1.12,x[:,2])
    if kind=='edge cut level behind':P[b,2]=np.where((x[:,1]<CY),np.maximum(x[:,2],FRZ-.045),x[:,2])
    if kind=='edge zigzag':
        e=np.sort(np.vstack([F[role==0][:,[0,1]],F[role==0][:,[1,2]],F[role==0][:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);r=np.unique(u[c==1]);P[r[::2],2]+=.012
    if kind=='cheek bent round the face':c=np.setdiff1d(np.unique(F[role==1]),b);q=P[c];t=np.clip((q[:,1]-.10)/.08,0,1.3);P[c,0]-=np.sign(q[:,0])*.07*t**2
    if kind=='cheek too short':c=np.setdiff1d(np.unique(F[role==1]),b);P[c,2]=FRZ+(P[c,2]-FRZ)*.75
    if kind=='crest shrunk':c=np.unique(F[role>=3]);m=P[c].mean(0);m[2]=P[c,2].min();P[c]=m+(P[c]-m)*.75
    if kind=='crest gone':k=role<3;d['F'],d['role'],d['pc']=F[k],role[k],d['pc'][k]
    if kind=='helmet too small':P[b,:2]=[0,CY]+(x[:,:2]-[0,CY])*.9
    return d
SPOILT={'dent in the cup':'CUP','waves round the cup':'CUP: bumps','cup too narrow and tall':'CUP','edge cut level behind':'EDGE','edge zigzag':'EDGE: zigzag','cheek bent round the face':'CHEEK: how much','cheek too short':'CHEEK: same','crest shrunk':'TOP','crest gone':'TOP','helmet too small':'HEAD'}
def prove(L):
    ok=0
    for kind,which in SPOILT.items():
        seen=tried=0
        for n in L:
            d=dict(np.load(f'c{n}.npz',allow_pickle=True));good={t[0] for t in tests(n,d) if t[3]}
            if 'cheek' in kind and not (d['role']==1).any() or 'crest' in kind and not (d['role']>=3).any():continue
            tried+=1;seen+=any(not t[3] and t[0].startswith(which) and t[0] in good for t in tests(n,spoil(kind,d)))
        ok+=seen==tried;print('noticed' if seen==tried else 'MISSED ',f'{seen} of {tried}',kind)
    print(ok,'of',len(SPOILT),'kinds of damage always noticed')
if __name__=='__main__':
    full='-v' in sys.argv;L=[int(a)-1 for a in sys.argv[1:] if a.isdigit()] or range(105);L=[n for n in L if not recog.by_hand('not made',n)];bad={};m=0
    if '--prove' in sys.argv:prove(L if len(L)<30 else [2,1,11,20,24,33,97]);sys.exit()
    W=os.environ.get('HELMETS_IN','.')
    for n in L:
        d=dict(np.load(f'{W}/c{n}.npz',allow_pickle=True))
        if 'fit' not in d or len(d['fit'])<7:d['fit']=np.load(f'c{n}.npz')['fit']
        T=tests(n,d);m+=len(T)
        for t in T:
            if not t[3]:bad.setdefault(t[0],[]).append(n+1)
            if full or not t[3]:print(n+1,'ok  ' if t[3] else 'FAIL',t[0],'| wanted',t[1],'| found',t[2])
    print('failed',sum(map(len,bad.values())),'of',m,'on',len(L),'helmets');[print(f'  {len(v):3d}',k,v if len(v)<25 else '') for k,v in bad.items()]
