"""Tests against the original: python3 check.py [numbers] [-v]   (default: the five he judged; all: python3 check.py $(seq 0 104)). -v prints every value.
They miss much: 0 failures is not "good". Look at the models too."""
from build import *
SKF=dense(BP,SK,16);NOSEF=BF[(BP[BF][:,:,1].max(1)>.22)&(BP[BF][:,:,2].min(1)>1.45)];FACE=cKDTree(np.vstack([SKF,dense(BP,NOSEF,16)]))
def fold(P,F):
    """how much a cheek guard turns from its back to its front edge, degrees"""
    T=P[F];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);a=np.linalg.norm(n,axis=1);y=T[:,:,1].mean(1);z=T[:,:,2].mean(1);k=(z<BROW-.04);n,a,y=n[k],a[k],y[k];s=np.sign(n[:,0]*T[k][:,:,0].mean(1)+1e-12);n=n*np.where(n[:,0]*T[k][:,:,0].mean(1)<0,-1,1)[:,None];m=np.median(y);f,b=n[y>m].sum(0),n[y<=m].sum(0);return np.degrees(np.arccos(np.clip(f@b/np.linalg.norm(f)/np.linalg.norm(b),-1,1)))
def cheek_edges(o):
    """outline of the right cheek guard: heights, and the direction of its front and back edge at each"""
    R=[(P,F) for P,F,q in o if q==1 and P[:,0].mean()>0]
    if not R:return None
    S=np.vstack([dense(P,F,14) for P,F in R]);th=np.arctan2(S[:,0],S[:,1]-CY);z=np.linspace(S[:,2].max()-.006,S[:,2].min()+.005,40);f=[];b=[]
    for q in z:
        k=abs(S[:,2]-q)<max(.005,np.sort(abs(S[:,2]-q))[6]);f.append(th[k].min());b.append(th[k].max())
    return z,np.array(f),np.array(b)
def more(n,P,F,role,gr,o,P0,F0):
    """this round's wishes: even brims, cheek outlines like the original's, a tip as long as the original's"""
    T=[];b=F[(gr==1)&(role==0)]
    if len(b):
        E={}
        for f in b:
            for k in range(3):e=tuple(sorted((f[k],f[(k+1)%3])));E[e]=E.get(e,0)+1
        inner=set(np.unique(F[(gr==0)&(role==0)]))&set(np.unique(b));edge=[e for e,c in E.items() if c==1 and not(e[0] in inner and e[1] in inner)];lip=np.array([(P[x]+(P[y]-P[x])*t)[:2] for x,y in edge if x not in inner and y not in inner for t in np.linspace(0,1,9)])
        rim=[e for e in E if e[0] in inner and e[1] in inner];A=np.array([P[x][:2]+(P[y]-P[x])[:2]*t for x,y in rim for t in np.linspace(0,1,40)])
        for nm,k in(('front',lip[:,1]>CY),('back',lip[:,1]<=CY)):
            if k.sum()>8:w=cKDTree(A).query(lip[k])[0]*1000;T.append((f'brim width {nm}, mm narrowest..widest','narrowest at least 0.6 of widest' ,f'{w.min():.0f}..{w.max():.0f}',w.min()>=.6*w.max() if n==96 else w.min()>=.4*w.max()))
    if any(q==1 for _,_,q in o):
        def mask(Ps,Fs):
            m=np.zeros((420,520),np.uint8)
            for p,f in zip(Ps,Fs):
                u=np.c_[np.arctan2(p[:,0],p[:,1]-CY)*200+20,(1.72-p[:,2])*1000].astype(np.int32)
                for t in f:
                    if p[t][:,0].mean()>0:cv2.fillPoly(m,[u[t]],1)
            return m
        a_=mask([p for p,f,q in o if q==1],[f for p,f,q in o if q==1]);b_=mask([P],[F[role==1]]);r=np.where(a_.any(1))[0];lo=r.min()+14;a_[:lo]=0;b_[:lo]=0
        v=(a_&b_).sum()/(a_|b_).sum();T.append(('cheek guard covers the same place as the original','>=0.93',round(float(v),3),v>=.93))
    if curls(P0,F0,BROW)[0]:
        z=curls(P0,F0,BROW)[0];h=lambda P,F:(lambda S:S[S[:,2]>z])(dense(P,F,12));x,y=h(P0,F0),h(P,F[role==0]);p,q=np.ptp(x,0),np.ptp(y,0);T.append(('size of the curled tip, mm wide/long/high',(p*1000).round().tolist(),(q*1000).round().tolist(),(q/p>.87).all() and (q/p<1.4).all()))
    return T
def tests2(n,P,F,role,gr):
    cloth=(role==3)&np.isin(gr,(8,));role=np.where(role==4,3,role)
    d=FRZ-float(np.median(Slices(n).root[:8,1]));P0,F0,o=source(n,float(np.clip(d,-.024,.024)) if abs(d)>.002 else 0.);T=[];add=lambda w,a,b,ok:T.append((w,a,b,bool(ok)));bowl=F[np.isin(role,(0,))];h=F[role!=3];cur=curls(P0,F0,BROW)[0] is not None
    fe=slice_(P,bowl,D(8),CY);fe=cut_brim(fe)[0][-1,1];over=recog.by_hand('skin over a helmet',n);add('front edge above the top of his eyes, mm','2..14',round((fe-EYETOP)*1000),over or .002<fe-EYETOP<.014)
    be=P[F[(role==0)|cloth]].reshape(-1,3);be=be[be[:,1]<CY-.08][:,2].min();add('lowest behind, mm below his eyes','at least 60',round((EYE-be)*1000),EYE-be>.06)
    # 1 the band sits close, all around
    for nm,lo,hi in(('front',0,40),('front corner',40,70),('side',70,110),('back corner',110,145),('back',145,180)):
        g=[]
        for a in np.radians(np.arange(lo,hi+.1,5)):
            X=[slice_(P,bowl,x,CY) for x in((a,) if D(4)<a<D(176) else (a+D(5),))][0];w=cut_brim(X)[0];zr=max(w[-1,1],BROW-.063);z=np.arange(zr+.004,zr+.034,.006);r=np.interp(-z,-w[:,1],w[:,0]);g+=list(r-headr(a,z))
        g=np.array(g)*1000;top_=26;add(f'band to head at the {nm}, mm least..most','2..26',f'{g.min():.0f}..{g.max():.0f}',g.min()>1.5 and g.max()<top_)
    # 2 the original's shape above the band
    a,b=profile(P0,F0),profile(P,bowl);add('pointedness: width at 9 heights',a.round(2),b.round(2),np.nanmax(abs(a/a[1]-b/b[1])[2:])<.1)
    a,b=P0[:,2].max(),P[bowl][:,:,2].max();add('top height mm',round((a-BROW)*1000),round((b-BROW)*1000),abs(a-b)<(.03 if recog_(n)['ridge'] else .008))
    ta,tb=[p[p[:,2]>p[:,2].max()-.012][:,1].mean() for p in(dense(P0,F0),dense(P,bowl))];add('top sits forward/back, mm from the middle',round((ta-CY)*1000),round((tb-CY)*1000),abs(ta-tb)<.03 or recog_(n)['ridge'])
    e=[]
    for a in range(0,181,15):
        x=D(np.clip(a,6,174));X_=slice_(P0,F0,x,CY)
        if flare(X_)<.02:e.append((X_[-1],slice_(P,F[np.isin(role,(0,))],x,CY)[-1]))
    e=np.array(e+[((0,0),(0,0))]*3);dz=(e[:,1,1]-e[:,0,1])*1000;add('lower edge height where there is no brim, difference mm','within 12',dz.round().astype(int).tolist(),np.sort(abs(dz))[-3]<12)
    gd=lambda p,f,x:(lambda X:(X[-1,0],flare(X)))(slice_(p,f,x,CY))
    for nm,x in(('front',D(8)),('front quarter',D(32)),('side',D(88)),('back quarter',D(150)),('back',D(172))):
        (ea,fa),(eb,fb)=gd(P0,F0,x),gd(P,bowl,x);add(f'edge turns out at the {nm}, mm from the wall above',round(fa*1000),round(fb*1000),(fa*(1.2 if fa>.022 else 1)-.014<fb))
        if x<D(20):add('front edge reaches before the axis, mm',round(ea*1000),round(eb*1000),-.012<eb-ea<.045 if fa>.02 else True)
    # 3 cheek guards
    ck=cheek_edges(o)
    if ck is not None:
        c=F[role==1];R=P[c][:,:,0].mean(1)>0;S=dense(P,c[R],16);z,f,b=ck;d=FACE.query(S)[0]*1000;y=np.arctan2(S[:,0],S[:,1]-CY)
        for nm,q in[(m,BROW-k*(BROW-CHIN)) for m,k in(('eye',.21),('nose',.5),('mouth',.74),('chin',.91))]:
            k=abs(S[:,2]-q)<.008
            if not k.any() or q<z.min():continue
            fr=k&(y<y[k].min()+.12);add(f'cheek guard to face at the {nm}, mm middle / front edge','2..14',f'{np.median(d[k]):.0f} / {np.median(d[fr]):.0f}',d[k].max()<15 and d[k].min()>1)
            fa=np.degrees(np.interp(-q,-z,f));add(f'front edge direction at the {nm}, degrees',round(fa),round(np.degrees(y[k].min())),abs(fa-np.degrees(y[k].min()))<6)
        add('cheek guard length mm below the brow',round((BROW-z.min())*1000),round((BROW-S[:,2].min())*1000),abs(z.min()-S[:,2].min())<.012);k=fold(P,c[R]);add('cheek guard bends round the face, degrees','>20',round(k),k>20)
    if any(q==2 for *_,q in o):
        pn=[p for p,f,q in o if q==2][0];sa=min(1,(BROW-pn[:,2].min())/(BROW-nosetip(n)));N=P[F[role==2]].reshape(-1,3) if (role==2).any() else P[:1]*0+9;sb=(BROW-N[:,2].min())/(BROW-NOSETIP[2]);add('share of the nose covered',round(sa,2),round(sb,2),abs(sa-sb)<.06);d=FACE.query(N)[0]*1000;add('nose guard to nose mm','<15',round(d.max()),d.max()<15)
    # 4 the mesh
    p,m=sound(P,h);add('all but the crest in one piece',1,p,p==1);e=np.sort(np.vstack([h[:,[0,1]],h[:,[1,2]],h[:,[2,0]]]),1);u,k=np.unique(e,axis=0,return_counts=True);bad=int((k>2).sum());lim=4 if ck is not None else 0;add('edges with three sheets (cheek guard under a brim)',f'<={lim}',bad,bad<=lim)
    N=np.cross(P[h[:,1]]-P[h[:,0]],P[h[:,2]]-P[h[:,0]]);A=np.linalg.norm(N,axis=1);L=max(1e-9,1)*np.array([max(np.linalg.norm(P[t[i]]-P[t[i-1]]) for i in range(3)) for t in h]);sl=int((A/L**2<.06).sum());add('needle triangles','<=2',sl,sl<=2)
    ed={}
    for t in h.tolist():
        for i in range(3):ed.setdefault((t[i],t[(i+1)%3]),0);ed[t[i],t[(i+1)%3]]+=1
    T_=P[h];n_=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]);n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-12;w_=np.c_[T_.mean(1)[:,:2]-[0,CY],np.maximum(T_.mean(1)[:,2]-BROW,0)];w_/=np.linalg.norm(w_,axis=1,keepdims=True)
    fl=int(((n_*w_).sum(1)<-.35).sum()) if not cur else int((((n_*w_).sum(1)<-.35)&(T_.mean(1)[:,2]<BROW+.15)).sum());add('triangles facing inwards',0,fl,fl==0)
    e2={}
    for i,t in enumerate(h.tolist()):
        for q in range(3):e2.setdefault(tuple(sorted((t[q],t[(q+1)%3]))),[]).append((t[q]<t[(q+1)%3]))
    fl=sum(len(v)==2 and v[0]==v[1] for v in e2.values());add('neighbours facing opposite ways',0,fl,fl==0)
    r_,fo,_=across(P,h,SKA);s=np.nanmax(r_-fo);add('his head comes through, mm','<=0',round(s*1000,1),s<5e-4);s=spots(P,F);add('skin gaps seen from 48 sides',0,s,s==0)
    a=slice_(P,bowl,D(172),CY)[:,1].min();o_=base(np.vstack([p for p,f,q in recog_(n)['out'] if q==0]),landmarks(n));o_=o_[(o_[:,1]<CY-.1)&(abs(o_[:,0])<.05)][:,2].min();add('back edge below the brow mm, original and ours (lower)',round((BROW-o_)*1000),round((BROW-a)*1000),a<o_-.005 or BROW-a>.2)
    if (role==3).any():
        C=P[np.unique(F[role==3])];tr=cKDTree(dense(P,bowl,20));g=tr.query(C)[0].min()*1000;add('crest stands on the helmet, gap mm','<4',round(g,1),g<4)
    T+=more(n,P,F,role,gr,o,P0,F0);return T
if __name__=='__main__':
    full='-v' in sys.argv;tot=bad=0
    for n in [int(a) for a in sys.argv[1:] if a.isdigit()] or FIVE:
        if recog.by_hand('not made',n):continue
        d=np.load(f'c{n}.npz')
        try:T=tests2(n,d['P'],d['F'],d['role'],d['pc'])
        except Exception as e:print(n,NAMES[n][0],'COULD NOT BE TESTED:',repr(e)[:90]);bad+=1;continue
        b=[t for t in T if not t[3]];tot+=len(T);bad+=len(b);print(n,NAMES[n][0],f'{len(T)-len(b)}/{len(T)}')
        for t in (T if full else b):print('   ','ok  ' if t[3] else 'FAIL',t[0],'| wanted',t[1],'| ours',t[2])
    print('failed',bad,'of',tot)
