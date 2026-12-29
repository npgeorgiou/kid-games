"""Builds the helmets: python3 build.py [numbers counted from 0]. How: mould.py (the bowl), here (guards of the face, putting together), crests.py (what stands on it)."""
from mould import *
from parts import *
from crests import extras
BRIM=.5                                                                          # cartoon look: a brim or flared neck guard this much wider than the original's
EYESIDE=np.arctan2(EYES[1][:,0],EYES[1][:,1]-CY).max()+.05                         # the outer end of his eyes, seen from the axis
HEADCORNER=(lambda p:np.arctan2(p[0],p[1]-CY))(spot(.129,.147,1.684))
SKF=dense(BP,SK,10).reshape(-1,3)
def flared(L):
    """a brim: where the line turns outward near its end. Everything beyond that bend goes further out along itself"""
    n=len(L);k=L.shape[1];W=np.zeros(n);B=np.zeros(n,int)
    for i,l in enumerate(L):
        r=np.hypot(l[:,0],l[:,1]-CY);d=np.arctan2(np.gradient(r),-np.gradient(l[:,2])+1e-9);best=0
        for b in range(k//3,k-2):
            if l[b,2]>FRZ+.05:continue
            t=np.median(d[b+1:])-np.median(d[max(b-7,0):b]);w=np.linalg.norm(l[-1]-l[b])
            if t>D(14) and np.median(d[b+1:])>D(12) and w>.008 and t*(w**.3)>best:best=t*(w**.3);B[i]=b;W[i]=w
    run=[];keep=np.zeros(n,bool)                                                    # one brim: a stretch of neighbours; its foot is one even line
    for i in np.where(W>0)[0]:
        if run and i-run[-1][-1]<=4:run[-1].append(i)
        else:run.append([i])
    for q in run:
        if len(q)<4:continue
        I=np.arange(q[0],q[-1]+1);z=np.array([L[i,B[i],2] for i in q]);w=np.ones(len(q));deg=min(3,len(q)//4+1)
        for _ in range(4):f=np.polyfit(q,z,deg,w=w);w=1/(1+(abs(np.polyval(f,q)-z)/.006)**2)
        for i in I:
            b=int(abs(L[i,k//4:k-1,2]-np.polyval(f,i)).argmin())+k//4
            if np.linalg.norm(L[i,-1]-L[i,b])>.006:B[i]=b;W[i]=np.linalg.norm(L[i,-1]-L[i,b]);keep[i]=True
    W=np.where(keep,W,0);out=L.copy();f=np.where(W>0,BRIM*np.clip((.10-W)/.06,0,1),0);f=np.convolve(np.pad(f,3,mode='edge'),np.ones(7)/7,'valid')
    for i in range(n):
        if W[i]>0:b=B[i];out[i,b:]=L[i,b]+(L[i,b:]-L[i,b])*(1+f[i])
    return out,np.where(W>0,B,0)
WRAPPED=[False]
def cheek_sheet(n,fit,o):
    """the right cheek guard: its outline and its own surface, moved with the helmet; then swung about its upper edge like on a hinge until it clears his face, never bent"""
    R=[(P,F) for P,F,q in o if q==1 and P[:,0].mean()>0]
    if not R:return None
    P=np.vstack([p for p,_ in R]);F=[];k=0
    for p,f in R:F.append(f+k);k+=len(p)
    F=np.vstack(F);zt=P[:,2].max();S=dense(P,F,10).reshape(-1,3);nrm=np.array([1.,0,0]);T=P[F];v=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);v=v*np.sign(v[:,:1]+1e-12);v=v.sum(0);v[2]=0;nrm=v/np.linalg.norm(v)
    y=S[S[:,2]<zt-.02];y=y-y.mean(0);WRAPPED[0]=np.ptp(np.percentile(y@np.linalg.svd(y,full_matrices=False)[2][2],(3,97)))>.03 if len(y)>9 else False
    if WRAPPED[0]:return P,F                                                         # one that is bent round the face in the original follows his face instead
    c=np.zeros(3);h_=lambda z:np.clip(zt-z,0,None)                                       # c: the whole sheet out, how far it is swung, and how much wider towards the chin (his jaw is square in front, the mod's is round)
    front=lambda p:np.clip((p[:,1]-CY)/.15,0,1.2)*np.clip(h_(p[:,2])/.05,0,1);move=lambda p:p+nrm*(c[0]+c[1]*h_(p[:,2]))[:,None]+np.c_[p[:,0]*front(p)*c[2],np.zeros((len(p),2))]
    for _ in range(4):
        q=move(S);k=(q[:,2]>CHIN+.004)&(q[:,2]<zt-.012);p=S[k];q=q[k]
        if not len(q):break
        r=np.hypot(q[:,0],q[:,1]-CY);u=np.c_[q[:,0],q[:,1]-CY]/r[:,None];need=headr(np.arctan2(q[:,0],q[:,1]-CY),q[:,2])+GAP-r;k=np.isfinite(need);x=h_(q[k,2]);g=np.maximum(u@nrm[:2],.2)[k];w=(p[:,0]*front(p)*u[:,0])[k]
        L=linprog([1,x.mean(),1.2*(p[k,0]*front(p[k])).mean(),50],A_ub=-np.c_[g,x*g,w,np.ones(len(x))],b_ub=-need[k],bounds=[(-.004-c[0],None),(-.3-c[1],None),(-c[2],None),(0,None)]);c+=L.x[:3]
    return move(P),F
def headr(th,z):
    """how far his skin is from the axis, in direction th at height z"""
    th,z=np.broadcast_arrays(np.atleast_1d(np.asarray(th,float)),np.atleast_1d(np.asarray(z,float)));f=lambda t,h:across(BP,SK,np.c_[np.sin(t)*.1,np.cos(t)*.1+CY,h])[1];r=f(th,np.clip(z,CHIN+.007,9))
    for h in(1.478,1.492):
        k=~np.isfinite(r)&(z<1.5)
        if k.any():r[k]=f(th[k],np.full(k.sum(),h))
    return r
def strays(Y,L,t):
    """how far the lines L stray from the straight pieces between their rows"""
    k=np.linspace(0,1,L.shape[1]);kn=np.c_[np.zeros(len(L)),t,np.ones(len(L))];return max(np.linalg.norm(l-np.stack([np.interp(k,n,y[:,a]) for a in range(3)],1),axis=1).max() for l,y,n in zip(L,Y,kn))
def bowl(n,fit):
    """the net on the bowl: points, squares, and which points are the edge"""
    P=fit(fit.P0);zc=curls(P,fit.F0,BROW)[0];o=[((fit.face if q in(1,2) else fit)(p),f,q) for p,f,q in fit.raw if q];ck=cheek_sheet(n,fit,o);N=Net(fit,zc);m=len(A_);must={0,m-1};ends_=None
    if ck is not None:
        cl=cheeks_of([(*ck,1)]);a=[int(np.clip(N.nearest(max(cl[0][0,0]/.13,EYESIDE)),1,m-6)),int(np.clip(N.nearest(cl[1][0,0]/.13),6,m-4))];ends_=sorted({a[0],max(a[1],a[0]+3)});must|=set(ends_)
    J=None if recog.by_hand('skin',n) else N.jump;e=N.edge.copy();B=e.copy();cloth=recog.by_hand('cloth',n)
    if cloth:B=N.angle_at(np.maximum(fit.line(),N.z[1]+.004-.016*(1-np.cos(N.th))/2));low=np.where(B-e>.03)[0];J=int(low[0]) if len(low) else None;B[:J or 0]=e[:J or 0]
    elif J:                                                                       # the front edge goes on round the back; what hangs below it is a wall of its own
        z=N.z[J-1]-.010*(1-np.cos(N.th-N.th[J-1]));B[J:]=np.maximum(N.angle_at(z)[J:],e[J:])
    if J and ends_ and J not in ends_:
        c=[x for x in ends_ if abs(x-J)<=2]
        for x in c:ends_[ends_.index(x)]=J;must.discard(x)
    if J:must.add(J)
    c=N.nearest(HEADCORNER)                                                         # his forehead is square: a column runs over its corner
    if min(abs(c-x) for x in must)>2:must.add(c)
    U=np.array([even_steps(N.line(i,B[i])) for i in range(m)]);Lw=np.array([even_steps(np.vstack([U[i,-1:],N.line(i,e[i],B[i])])) for i in range(J,m)]) if J else None
    if Lw is not None:Lw,bl=flared(Lw) if not cloth else (Lw,None)
    elif recog.by_hand('skin',n):bl=np.zeros(m,int)
    else:U,bl=flared(U)
    bu=None if J else bl
    K=3 if zc else 4;tu=corner_rows(U,K,bend=bu);Y=on(U,np.c_[np.zeros(m),tu,np.ones(m)]);err=strays
    while err(Y,U,tu)>.0045 and K<9:K+=1;tu=corner_rows(U,K,bend=bu);Y=on(U,np.c_[np.zeros(m),tu,np.ones(m)])
    if J:
        KL=1;tl=corner_rows(Lw,KL,bend=bl)
        while err(on(Lw,np.c_[np.zeros(m-J),tl,np.ones(m-J)]),Lw,tl)>.0045 and KL<3:KL+=1;tl=corner_rows(Lw,KL,bend=bl)
        Yl=on(Lw,np.c_[np.zeros(m-J),tl,np.ones(m-J)])[:,1:];full=np.concatenate([Y,np.vstack([np.repeat(Y[:J,-1:],Yl.shape[1],1),Yl])],1)
    else:full=Y;Yl=None
    Y=np.concatenate([round_smooth(Y[:,:-1],1.2),Y[:,-1:]],1)
    Y[:,-1:]=round_smooth(Y[:,-1:],1.)
    if not J and bl.any():                                                           # the foot of a brim and its edge are even curves
        for k in range(1,Y.shape[1]):
            
            if np.median(Y[:,k,2])<FRZ+.02:
                v=round_smooth(Y[:,k:k+1],2.2)
                if k<Y.shape[1]-1 or np.linalg.norm(v-Y[:,k:k+1],axis=2).max()<.010:Y[:,k:k+1]=v       # an edge with real corners keeps them
    if J:Yl=round_smooth(Yl,1.,True)
    if recog.by_hand('eye holes',n):                                                 # the slot under the nose of a helmet pushed up is closed: its front edge runs straight on
        for i in range(8):
            d=Y[i,-1]-Y[i,-2];low=Y[8,-1,2]
            if Y[i,-1,2]>low and d[2]<-1e-3:Y[i,-1]=Y[i,-1]+d*(low-Y[i,-1,2])/d[2]
    full=Y if not J else np.concatenate([Y,np.vstack([np.repeat(Y[:J,-1:],Yl.shape[1],1),Yl])],1)
    H=best_columns(full,must)
    return dict(N=N,Y=Y,Yl=Yl,J=J,H=H,ck=ck,o=o,zc=zc,P=P,ends=ends_,cloth=cloth)
def neck_guard(fit):
    """where a neck guard bends off from the wall behind: only the wall above it is drawn down, the guard keeps its shape"""
    d,fit.drop=fit.drop,0.;N=Net(fit,curls(fit(fit.P0),fit.F0,BROW)[0]);fit.drop=d;fit.zf+=0 if fit.over or recog.by_hand('skin',fit.n) else float(np.median(N.z[5:12] if N.z[0]<N.z[7]-.02 else N.z[1:6]))-FRZ;I=range(50,61);L=np.array([even_steps(N.line(i,N.edge[i])) for i in I]);b=flared(L)[1]
    if (b>0).sum()>6:fit.zg=max(fit.zb,fit.zf+float(np.median([l[k,2] for l,k in zip(L,b) if k]))-FRZ)
def hide(n,fit):
    """an animal's skin is no bowl: the original's own few triangles, moved as one piece until his head is inside"""
    for tries in range(8):
        if fit.grow(fit(fit.P0),fit.F0,tries==7):break
    B,F=weld(fit(fit.P0),fit.F0,2e-3);I=isl(F);t=B[F];ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);w=np.bincount(I,ar);F=F[w[I]>.15*w.max()]                            # scraps of his hair are no hide
    t=B[F];v=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);c=t.mean(1)-[0,CY,1.6];F=np.where(((v*c).sum(1)>0)[:,None],F,F[:,::-1])
    return extras([(fit(p),f,4) for p,f,q in fit.raw if q in(3,4)],B,F,np.zeros(len(F),int),np.zeros(len(F),int),set(),dict(cols=0,H=np.zeros(1),jump=None,fit=[round(float(v),5) for v in(fit.sx,fit.wf,fit.df,fit.db,fit.up,fit.zg,fit.zf)]))
def sphere(n):
    fit=Fit(n)
    if recog.by_hand('skin',n):return hide(n,fit)
    neck_guard(fit)
    for tries in range(10):
        b=bowl(n,fit);M,rows,low=net(b)
        if fit.grow(np.array(M.P),np.array(M.F),tries==9):break
    H,J,Y,Yl=b['H'],b['J'],b['Y'],b['Yl'];b['more']=0.
    for _ in range(6):                                                               # cheek guards that follow his face stand off it until his square jaw is inside
        M,rows,low=net(b);N=len(rows[0]);rim=rows[-1];role=[0]*len(M.F)
        if b['zc']:tip_of(M,b,rows,N);role=[0]*len(M.F)
        if b['ck'] is None:break
        cheek_guards(M,role,rim,b,N)
        if not b['wrapped']:break
        o=np.array([0,CY,1.62]);S=SKALL[SKALL[:,2]<BROW-.01];v=S-o;r=np.linalg.norm(v,axis=1);h=hit(np.array(M.P),np.array(M.F)[np.array(role)==1],o,v/r[:,None]);lack=np.nanmax(r-h) if np.isfinite(h).any() else 0
        if lack<5e-4:break
        b['more']+=lack+.001
    for Pn,Fn,q in b['o']:
        if q==2:nose_guard(M,role,rim,n,Pn,Fn)
    B,BF_=np.array(M.P),np.array(M.F);gr=np.array(M.G);role=np.array(role);o=b['o']
    if recog.by_hand('skin',n):o=[(P,F,4 if q==3 else q) for P,F,q in o]
    R=extras(o,B,BF_,role,gr,set(M.diag),dict(cols=N,H=D(A_[H]),jump=J,fit=[round(float(v),5) for v in(fit.sx,fit.wf,fit.df,fit.db,fit.up,fit.zg,fit.zf)]))
    if b['cloth']:R[2][:len(gr)][(gr==8)|(role==1)]=3;R[3][:len(gr)][role==1]=8
    k=recog.by_hand('mask',n%1000)
    if k:R=joined(R,mask(fit,k))
    if recog.by_hand('eye holes',n):R=eye_holes(R)
    return R
def net(b):
    """both halves of the bowl from the right half's columns"""
    M=Mesh();H=b['H'];Y=b['Y'];Yl=b['Yl'];J=b['J'];full=[(i,1) for i in H]+[(i,-1) for i in H[-2:0:-1]];N=len(full);ring=lambda Z,o=0:[M.pt(Z[i-o]*[g if 0<i<len(A_)-1 else 0,1,1]) for i,g in full];rows=[]
    if not b['zc']:pole=M.pt(Y[:,0].mean(0)*[0,1,1])
    for k in range(0 if b['zc'] else 1,Y.shape[1]):rows.append(ring(Y[:,k]))
    if not b['zc']:
        for j in range(N):M.tri(pole,rows[0][(j+1)%N],rows[0][j],0)
    for A,B in zip(rows,rows[1:]):
        for j in range(N):M.quad(A[j],A[(j+1)%N],B[(j+1)%N],B[j],0)
    low=rows[-1]
    if J:
        prev=list(rows[-1])
        for k in range(Yl.shape[1]):
            cur=[M.pt(Yl[i-J,k]*[g if i<len(A_)-1 else 0,1,1]) if i>=J else prev[j] for j,(i,g) in enumerate(full)]
            for j in range(N):
                q=(j+1)%N
                if full[j][0]>=J and full[q][0]>=J:M.quad(prev[j],prev[q],cur[q],cur[j],8 if b['cloth'] else 0)
            prev=cur
        low=prev
    return M,rows,low
def cheek_guards(M,role,rim,b,N):
    """hung from the rim: columns as the rim has them, rows down its outline, every point on the original's own sheet"""
    P,F=b['ck'];wrapped=b['wrapped']=WRAPPED[0];cl=cheeks_of([(P,F,1)]);lf,lb=ladder(cl[0],cl[1],6,lambda x,y:4e-4*(x[...,1]-y[...,1])**2+1e-3*np.clip(.02-(y[...,0]-x[...,0]),0,None)**2,False)
    H=b['H'];a,z_=b['ends'][0],b['ends'][-1];I=[i for i in range(len(H)) if a<=H[i]<=z_]
    if len(I)<2:I=[I[0],I[0]+1]
    X_=np.array([M.P[rim[i]] for i in I]);T=np.arctan2(X_[:,0],X_[:,1]-CY);fr=(T-T[0])/(T[-1]-T[0]);SC=dense(P,F,12).reshape(-1,3);tr=cKDTree(np.c_[np.arctan2(SC[:,0],SC[:,1]-CY)*.13,SC[:,2]]);rc=np.hypot(SC[:,0],SC[:,1]-CY)
    def out(t,z):
        x=hit(P,F,np.array([[0,CY,z]]),np.array([[np.sin(t),np.cos(t),0]]))[0]
        x=x if np.isfinite(x) else rc[tr.query([t*.13,z])[1]]
        return max(min(x,headr(t,z)[0]+.016),np.nanmax(headr(np.array([t-.09,t-.04,t,t+.04,t+.09]),z))+GAP)+b['more'] if wrapped else x
    for g in(1,-1):
        prev=[rim[i] if g>0 else rim[(N-i)%N] for i in I];zt=[M.P[v][2] for v in prev]
        cur=[]                                                                      # a narrow step from the edge in to the sheet's own place, so the sheet itself hangs straight
        for v,t,z in zip(prev,T,zt):r=min(out(t,z-.006),np.hypot(M.P[v][0],M.P[v][1]-CY)-.001);cur.append(M.pt([g*r*np.sin(t),CY+r*np.cos(t),z-.006]))
        for c in range(len(I)-1):M.quad(*((prev[c],prev[c+1],cur[c+1],cur[c]) if g>0 else (prev[c+1],prev[c],cur[c],cur[c+1])),2)
        role+=[1]*(len(M.F)-len(role));prev=cur
        for (tf,zf),(tb,zb) in zip(lf[1:]/[.13,1],lb[1:]/[.13,1]):
            tf=max(tf,np.interp(zf,[EYE-.045,EYE-.018],[0,EYESIDE]));tb=max(tb,tf+.06);cur=[]
            for q,f in enumerate(fr):t=tf+(tb-tf)*f;z=min(zf+(zb-zf)*f,zt[q]-.010);r=out(t,z);cur.append(M.pt([g*r*np.sin(t),CY+r*np.cos(t),z]))
            for c in range(len(I)-1):M.quad(*((prev[c],prev[c+1],cur[c+1],cur[c]) if g>0 else (prev[c+1],prev[c],cur[c],cur[c+1])),2)
            role+=[1]*(len(M.F)-len(role));prev=cur
def tip_of(M,b,rows,N):
    """a top that bends over: rings that follow its own bend"""
    H=b['H'];zc=b['zc'];n2=len(H);T0=np.array([M.P[v] for v in rows[0][:n2]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T0,axis=0),axis=1))];Pt,Ft=split(b['P'],b['N'].fit.F0,.012);R_,tp=tube(Pt,Ft,zc,n2,6,l/l[-1]);R_,tp=curlier(R_,tp,np.array([0,(T0[0,1]+T0[-1,1])/2,zc]));full=[(i,1) for i in range(n2)]+[(i,-1) for i in range(n2-2,0,-1)];prev=rows[0]
    for X in R_:
        R=[M.pt([g*X[i,0] if 0<i<n2-1 else 0,X[i,1],X[i,2]]) for i,g in full]
        for j in range(N):M.quad(R[j],R[(j+1)%N],prev[(j+1)%N],prev[j],0)
        prev=R
    tip=M.pt(tp*np.array([0,1,1]))
    for j in range(N):M.tri(tip,prev[(j+1)%N],prev[j],0)
if __name__=='__main__':
    for n in [int(x) for x in sys.argv[1:]] or FIVE:
        try:P,F,role,pc,I=sphere(n)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__);t=[x for x in t if '/helmets/' in x.filename];print('FAIL',n+1,NAMES[n][0][:20],repr(e)[:90],[(x.filename[-9:],x.lineno) for x in t[-3:]],flush=True);continue
        np.savez(f'c{n}.npz',P=P,F=F,role=role,pc=pc,sec=role==3,diag=I['diag'],fit=I['fit'],look=np.array([[a,b,c] for a,b,c in I['look'].values()],dtype=object).astype(str) if I['look'] else np.zeros((0,3),str));print(n+1,NAMES[n][0][:24],'columns',I['cols'],'triangles',int((role!=3).sum()),'jump',I['jump'],'fit',I['fit'],flush=True)
