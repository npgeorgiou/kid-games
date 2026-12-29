"""What stands on a helmet, made of squares.
1. LYING pieces (combs, low crests, feather holders): a blade whose foot follows our bowl and whose height above it is the original's; a bar over the brow the same way, level.
2. STANDING pieces: knobs are turned (rings from bottom to top), boards, tails and plumes are ladders (ladder.py).
3. What touched something in the original touches it here: it is moved there, from the bowl outwards."""
from slices import *
from ladder import crest,outline,ends,sides,ladder,solid
from scipy.spatial import cKDTree
THICK={3:2.,4:1.}                                                                # cartoon look: crests this much thicker
def hit(P,F,o,u):
    """how far from o the surface is in every direction u (nan where it is not), the outermost sheet"""
    a=P[F[:,0]];e1,e2=P[F[:,1]]-a,P[F[:,2]]-a;o=np.broadcast_to(o,u.shape);h=np.cross(u[:,None],e2[None]);det=(h*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);s=o[:,None]-a[None];U=(h*s).sum(2)/det;q=np.cross(s,e1[None]);V=(u[:,None]*q).sum(2)/det;d=(e2[None]*q).sum(2)/det
    d=np.where((U>=-1e-6)&(V>=-1e-6)&(U+V<=1+1e-6)&(d>.01),d,-1).max(1);return np.where(d>0,d,np.nan)
def merged(L):
    """sheets of one thing in the same place become one piece"""
    out=[];area=lambda b:max(b[4]-b[1],.004)*max(b[5]-b[2],.004)
    for C,F,q in sorted(L,key=lambda l:-np.prod(np.ptp(l[0],0)[1:]+.004)):
        b=np.r_[C.min(0),C.max(0)]
        for m in out:
            w=m['b'];lo=np.maximum(b[:3],w[:3]);hi=np.minimum(b[3:],w[3:]);v=np.maximum(hi-lo,0);mid=max(abs(b[0]+b[3]),abs(w[0]+w[3]))<.05
            if m['q']==q and mid and v[1]*v[2]>.55*area(b) and b[3]-b[0]<.16 and w[3]-w[0]<.16:m['F']=np.vstack([m['F'],F+len(m['C'])]);m['C']=np.vstack([m['C'],C]);m['b']=np.r_[np.minimum(b[:3],w[:3]),np.maximum(b[3:],w[3:])];break
        else:out.append(dict(C=C,F=F,q=q,b=b))
    return out
def blade(C,F,q,P0,F0,B,BF,k):
    """k: 1 lengthwise, 0 crosswise. None if it does not lie on the bowl"""
    S=dense(C,F,12).reshape(-1,3);o=np.array([0,CY,1.72]);cr=S[:,1].mean();ph=np.arctan2(S[:,2]-o[2],S[:,k]-(o[k] if k else 0));ph=np.where(ph<-np.pi/2,ph+2*np.pi,ph);r=np.hypot(S[:,2]-o[2],S[:,k]-(o[k] if k else 0))
    a=np.arange(-60,241,4)*np.pi/180;b=np.round((ph-a[0])/(a[1]-a[0])).astype(int);Rc=np.full(len(a),np.nan);Ri=Rc.copy()
    for i in range(len(a)):
        m=abs(b-i)<=0
        if m.any():Rc[i],Ri[i]=np.percentile(r[m],97),r[m].min()
    u=np.zeros((len(a),3));u[:,k]=np.cos(a);u[:,2]=np.sin(a);u[:,1-k]=1e-4;eye=o.copy();eye[1]=o[1] if k else cr
    if not k:eye[0]=0
    sidew=np.eye(3)[1-k];R0=hit(P0,F0,eye,u);R0=np.where(np.isfinite(R0),R0,np.fmax(Ri,np.nanmax([hit(P0,F0,eye+sidew*x,u) for x in(.015,.035)],0)));over=lambda w:np.nanmax([hit(B,BF,eye+sidew*x,w) for x in(1e-4,.015,.03)],0);R1=over(u);ok=np.isfinite(Rc)&np.isfinite(R0)&np.isfinite(R1);n=int(np.isfinite(Rc).sum())
    if ok.sum()<8 or n<8 or ((Ri-R0)[ok]<.02).sum()<.6*n:return None
    i=np.where(ok)[0];run=max(np.split(i,np.where(np.diff(i)>2)[0]+1),key=len);h=np.interp(np.arange(run[0],run[-1]+1),run,(Rc-R0)[run]).clip(.004);A=a[run[0]:run[-1]+1];foot=np.interp(A,a[run],R1[run])
    if h.max()>(.18 if q==4 and np.ptp(S[:,k])>.22 else .16 if q==3 else .1):return None                                                       # a high one keeps its own outline
    h=np.convolve(np.pad(h,1,mode='edge'),[.25,.5,.25],'valid');wide=np.percentile(abs(S[:,1-k]-(0 if k else cr)),90)
    flat=h.max()<.013
    x=(A-A[0])/(A[-1]-A[0]);y=np.polyval(np.polyfit(x,h,3),x);peak=abs(y-h).max()>.016 and h.max()>.12;h=np.maximum(h if peak else y,.004)   # one smooth arc, unless it has a point
    if q==4:h=h*np.where(x>.5,np.cos((x-.5)*np.pi)**1.3,1).clip(0);h=np.maximum(h,.012*np.clip((1-x)/.1,0,1))                       # behind, a comb sinks into the bowl
    m=24;t=np.linspace(A[0],A[-1],m);d=a[1]-a[0]
    if peak:t[abs(t-A[h.argmax()]).argmin()]=A[h.argmax()]
    H=np.interp(t,A,h)
    if q==4 or H[0]<.03:t=np.r_[t[0]-d,t];H=np.r_[0,H]                                  # it grows out of the bowl
    if q!=4 and H[-1]<.03:t=np.r_[t,t[-1]+d];H=np.r_[H,0]
    Rf=np.interp(t,A,foot);uu=np.zeros((len(t),3));uu[:,k]=np.cos(t);uu[:,2]=np.sin(t);R2=over(uu);Rf=np.where(np.isfinite(R2),R2,Rf)
    if not peak and not flat and len(t)>8:                                          # its upper edge is one clean arc whatever the bowl does below it
        m=H>.004;x=(t-t[0])/(t[-1]-t[0]);y=np.polyval(np.polyfit(x[m],(Rf+H)[m],3),x);H=np.where(m,np.maximum(y-Rf,.003),H)
    
    P=[];Q=[]
    def strip(off,H,w0,w1):
        s=len(P)
        for x,rf,hh in zip(uu,Rf,H):
            for g,w,z in((-1,w0,-.014),(-1,w1,hh),(1,w1,hh),(1,w0,-.014)):
                p=eye+x*(rf+z if hh>0 or z<0 else rf-.008);p[1-k]+=g*w+off;P.append(p)
        for j in range(len(H)-1):
            for c in range(3):Q.append((s+4*j+c,s+4*j+c+1,s+4*j+c+5,s+4*j+c+4))
        Q.append((s+3,s+2,s+1,s));e=s+4*len(H)-4;Q.append((e,e+1,e+2,e+3))
    if flat and k and wide>.018:                                                      # a strip laid flat on the bowl: its two edges are ridges
        for g in(1,-1):strip(g*(wide-.006),np.where(H>0,.010,0),.007,.003)
    elif q==4:strip(0,H*(1.15 if k else 1),max(.011,min(wide,.02)),.0025 if k else max(.011,min(wide,.02)))
    else:strip(0,H*1.05,max(wide*THICK[3]*.8,.012),max(wide*THICK[3]*.8,.012))
    P=np.array(P);T=[P[list(c)] for c in Q];c0=eye
    v=sum(np.dot(np.cross(t_[1]-t_[0],t_[2]-t_[0]),t_.mean(0)-c0) for t_ in T);return P,(Q if v>0 else [c[::-1] for c in Q])
def bar(C,F,P0,F0,B,BF):
    """a level bar round the brow: it stands out from the bowl as far as the original's"""
    S=dense(C,F,12).reshape(-1,3);th=np.arctan2(S[:,0],S[:,1]-CY);r=np.hypot(S[:,0],S[:,1]-CY);m=np.percentile(abs(th),97);t=np.linspace(-m,m,11);P=[];Q=[]
    for a in t:
        k=abs(th-a)<.12
        if not k.any():return None
        s=S[k];o=s[r[k]>=np.percentile(r[k],85)];i=s[r[k]<=np.percentile(r[k],25)];zo,zi=o[:,2].mean(),i[:,2].mean();u=np.array([[np.sin(a),np.cos(a),0]]);x0=hit(P0,F0,np.array([0,CY,zi]),u)[0];x1=hit(B,BF,np.array([0,CY,zi]),u)[0]
        if not np.isfinite(x0+x1):return None
        out=np.maximum(np.hypot(o[:,0],o[:,1]-CY).mean()-x0,.012).clip(0,.045)*1.25*(.55 if abs(a)>.99*m else 1)
        for rr,z in((x1-.004,zi+.005),(x1+out,zo+.004),(x1+out,zo-.005),(x1-.004,zi-.006)):P.append([rr*np.sin(a),CY+rr*np.cos(a),z])
    for j in range(len(t)-1):
        for c in range(3):Q.append((4*j+c,4*j+c+1,4*j+c+5,4*j+c+4))
    Q+=[(3,2,1,0),(4*len(t)-4,4*len(t)-3,4*len(t)-2,4*len(t)-1)];P=np.array(P);v=sum(np.dot(np.cross(P[c[1]]-P[c[0]],P[c[2]]-P[c[0]]),P[list(c)].mean(0)-[0,CY,P[:,2].mean()]) for c in Q);return P,(Q if v>0 else [c[::-1] for c in Q])
BIGGER=1.5                                                                       # knobs, spikes and short horns: this much bigger than the original's
def turned(C,F,centre,k=5,m=8,grow=True):
    """a knob, spike, tuft or short horn: rings along its axis (upright in the middle, outwards at the side), set where its outline bends"""
    S=dense(C,F,14).reshape(-1,3);c=S.mean(0);mid=abs(c[0])<.03;ax=np.array([0,0,1.]) if mid else (c-centre)/np.linalg.norm(c-centre);e=np.cross(ax,[0,1.,0]);e/=np.linalg.norm(e);f=np.cross(ax,e);h=(S-c)@ax;x=np.c_[(S-c)@e,(S-c)@f];z=np.linspace(h.min(),h.max(),25);st=z[1]-z[0];R=[];O=[]
    for y in z:
        q=x[abs(h-y)<st*.8]
        R.append(np.ptp(q,0).max()/2 if len(q) else np.nan);O.append((q.max(0)+q.min(0))/2 if len(q) else [np.nan]*2)
    R=np.array(R);O=np.array(O);g=np.isfinite(R);R=np.interp(z,z[g],R[g]);O=np.c_[[np.interp(z,z[g],O[g,a]) for a in(0,1)]].T;E=np.full((25,25),9.)
    for i in range(25):
        for j in range(i+1,25):E[i,j]=((R[i:j+1]-np.linspace(R[i],R[j],j-i+1))**2).sum()+1e-7
    V=np.full(25,9.);V[0]=0;bk=[]
    for _ in range(k+1):T=V[:,None]+E;bk.append(T.argmin(0));V=T.min(0)
    s=[24]
    for q in bk[::-1]:s.append(int(q[s[-1]]))
    s=sorted(set(s));V=[];Q=[];foot=c+ax*z[0]
    for i in s:V+=[c+ax*z[i]+e*(O[i,0]+max(R[i],.003)*np.cos(a))+f*(O[i,1]+max(R[i],.003)*np.sin(a)) for a in np.arange(m)*2*np.pi/m]
    n=len(s)
    for j in range(n-1):Q+=[(j*m+a,j*m+(a+1)%m,j*m+m+(a+1)%m,j*m+m+a) for a in range(m)]
    t=(n-1)*m;Q+=[tuple(t+x for x in(0,a,a+1,a+2)) for a in range(1,m-2,2)]+[(0,a+2,a+1,a) for a in range(1,m-2,2)];V=foot+(np.array(V)-foot)*(1 if R.max()>.036 or not grow else BIGGER if mid else 1.3);return V,solid(Q,V-V.mean(0))
def strands(F,P):
    from common import isl,weld
    p,f=weld(P,F,1e-3);I=isl(f);return [(lambda u,i:(p[u],i.reshape(-1,3)))(*np.unique(f[I==v],return_inverse=True)) for v in range(I.max()+1)]
def ribbon(C,F,k):
    """a plume or tail that is wide: a ladder where it is seen from its edge, as wide at every rung as the original"""
    c=C.mean(0);best=None;e=np.ptp(C,0)
    for ax in(0,1):
        o=[i for i in range(3) if i!=ax];U=C[:,o]-c[o];X,m,lo=outline(U,F)
        a=m.sum()*(1 if ax==0 or e[0]>e[1] else 3)                                 # seen from the side, unless it lies across
        if best is None or a<best[0]:best=(a,ax,o,U,X,m,lo)
    _,ax,o,U,X,m,lo=best;i,j=ends(m,lo,X);A,B=sides(X,i,j);a,b=ladder(A,B,k,lambda x,y:3e-4*((x-y)**2).sum(-1));S=dense(C,F,14).reshape(-1,3);T=cKDTree(S[:,o]-c[o]);V=[]
    for x,y in zip(a,b):
        w=[];mid=[]
        for q in(x,(x+y)/2,y):
            g=S[T.query(q,k=60)[1]][:,ax];w.append((np.percentile(g,97)-np.percentile(g,3))/2);mid.append((np.percentile(g,97)+np.percentile(g,3))/2)
        d=(y-x)/(np.linalg.norm(y-x)+1e-9);y,x=(y+d*max(0,.022-np.linalg.norm(y-x))/2,x-d*max(0,.022-np.linalg.norm(y-x))/2)
        for p,ww,mm in((x,w[0],mid[0]),((x+y)/2,max(w),mid[1]),(y,w[2],mid[2])):
            for g in(1,-1):v=np.zeros(3);v[o]=c[o]+p;v[ax]=mm+g*max(ww,.004);V.append(v)
    V=np.array(V);loop=[0,1,3,5,4,2];caps=[(0,1,3,2),(2,3,5,4)];Q=caps+[(6*t+x,6*t+6+x,6*t+6+y,6*t+y) for t in range(k) for x,y in zip(loop,loop[1:]+loop[:1])]+[tuple(6*k+v for v in q[::-1]) for q in caps];return V,solid(Q,V-c)
def standing(C,F,q,centre,root,grow=True):
    e=np.ptp(C,0);s=np.sort(e);mid=abs(C[:,0].mean())<.01
    if s[2]<.17 and s[2]<1.7*s[0]+.02 and s[0]>.03:return [turned(C,F,centre,grow=grow)]
    if mid and e[0]>.1 and e[1]<.05 and .15<e[2]<.35 and e[0]>.5*e[2]:V,Q=turned(C,F,centre,7,8,False);y=V[:,1].mean();return [(np.c_[V[:,0],y+(V[:,1]-y)*.55,V[:,2]],Q)]      # an ornament on a flat card gets a body
    k=10 if s[2]>.4 or q==4 and s[2]>.12 else 9 if s[0]<.1 and s[1]>.12 and not mid else 6 if s[2]>.25 else 4 if s[2]>.15 or mid else 2
    if s[0]>.15 or s[0]>.12 and mid and e[0]<e[1:].min():                                                                 # wide: one plume, or several strands
        L=[(p,f) for p,f in strands(F,C) if np.ptp(p,0).max()>.06]
        if len(L)==1 and s[0]>.25:                                                   # strands that spring from one root: cut there, each made alone
            far=np.linalg.norm(C-root,axis=1)[F].max(1)
            for cut in(.13,.17,.2,.24,.28):
                M=[(p,f) for p,f in strands(F[far>cut],C) if np.ptp(p,0).max()>.12]
                if len(M)<3:continue
                w=lambda x:np.arctan2(x[...,0]-root[0],np.maximum(root[1]-x[...,1],.02));near=np.abs(w(C[F].mean(1))[:,None]-np.array([w(p.mean(0)) for p,_ in M])[None]).argmin(1);near=np.where(far>cut,-1,near);G=[]
                for j,(p,f) in enumerate(M):o=np.vstack([p[f],C[F[near==j]]]);u,i=np.unique(o.reshape(-1,3).round(5),axis=0,return_inverse=True);G.append(ribbon(u,i.reshape(-1,3),8))
                return G
        if len(L)==1 and e[0]>.4:x=C[F][:,:,0].mean(1);L=[(lambda u,i:(C[u],i.reshape(-1,3)))(*np.unique(F[m],return_inverse=True)) for m in(x>0,x<=0)]
        mirror=len(L)==2 and np.linalg.norm(L[0][0].mean(0)*[-1,1,1]-L[1][0].mean(0))<.02;G=[ribbon(p,f,8 if np.ptp(p,0).max()>.25 else 4) for p,f in (L[:1] if mirror else L)]
        return G+[(G[0][0]*[-1,1,1],[tuple(x[::-1]) for x in G[0][1]])] if mirror else G
    try:
        thin=np.ptp(C[:,0] if e[0]<=1.15*e[1] else C[:,1])<.06;return [crest(C,F,k,(THICK[q] if q==3 else 1.4) if mid and thin else 1.35 if mid and q==3 else 1.)]
    except ValueError:return [ribbon(C,F,k)]
def extras(o,P0,F0,B,BF,role,gr,dg,moved,info):
    PP=[B];FF=[BF];off=len(B);centre=np.array([0,CY,1.72]);bowl=BF[role==0];old=[dense(P0,F0,10).reshape(-1,3)];new=[dense(B,bowl,14).reshape(-1,3)];L=merged([(P,F,q) for P,F,q in o if q in(3,4)])
    t0=cKDTree(old[0])
    for m in L:m['d']=t0.query(dense(m['C'],m['F'],6).reshape(-1,3))[0].min()
    for m in sorted(L,key=lambda m:(m['q']==3,m['d'])):
        C,F,q=m['C'],m['F'],m['q'];e=np.ptp(C,0);C1=moved(C);G=None
        if e.max()<.03:continue                                                      # a splinter of paint
        if e[0]>.2 and e[1]>.12 and e[2]<.14 and C[:,1].max()>CY+.12:G=bar(C1*[1,1,1],F,P0*1.,F0,B,bowl);G=[G] if G else None
        elif abs(C[:,0].mean())<.012 and e[1]>.12 and e[0]<.14:G=blade(C,F,q,P0,F0,B,bowl,1);G=[G] if G else None
        elif abs(C[:,0].mean())<.012 and e[0]>.15 and e[1]<.12 and q==4:G=blade(C,F,q,P0,F0,B,bowl,0);G=[G] if G else None
        lying=G is not None
        So=dense(C,F,8).reshape(-1,3);dd=[cKDTree(x).query(So)[0].min() for x in old];near=int(np.argmin(dd))
        if not lying:
            d_=t0.query(C)[0][F].max(1);Fk=F[d_>.013] if e.max()<.13 and (d_>.013).sum()>.35*len(F) else F       # the foot plate of a knob lies in the bowl
            u,i=np.unique(Fk,return_inverse=True);grow=not any(np.ptp(x['C'][:,1])>.4 and cKDTree(x['C']).query(C)[0].min()<.03 for x in L if x is not m)
            G=standing(C1[u],i.reshape(-1,3),q,centre,dense(C1,F,8).reshape(-1,3)[cKDTree(old[near]).query(So)[0].argmin()],grow)
        if not lying and dd[near]<.03:                                                # it stood on something: put it there again
            V=np.vstack([v for v,_ in G]);T=np.vstack(new);S=np.vstack([dense(v,np.array([t for c in Q for t in((c[0],c[1],c[2]),(c[0],c[2],c[3]))]),6).reshape(-1,3) for v,Q in G])
            for _ in range(2):
                d,i=cKDTree(new[near]).query(S);j=d.argmin()
                if d[j]<.002:break
                w=new[near][i[j]]-S[j];S=S+w;G=[(v+w,Q) for v,Q in G]
            w=centre-S[j];w=w/np.linalg.norm(w)*.004;G=[(v+w,Q) for v,Q in G]
        old.append(So)
        ns=[]
        for V,Q in G:
            T=np.array([t for c in Q for t in((c[0],c[1],c[2]),(c[0],c[2],c[3])) if len(set(t))==3]);dg|={tuple(sorted((c[0]+off,c[2]+off))) for c in Q if len(set(c))==4};PP.append(V);FF.append(T+off);off+=len(V);role=np.r_[role,np.full(len(T),q)];gr=np.r_[gr,np.full(len(T),gr.max()+1)];ns.append(dense(V,T,8).reshape(-1,3))
        new.append(np.vstack(ns))
    return np.vstack(PP),np.vstack(FF),role,gr,dict(info,diag=np.array(sorted(dg)))
