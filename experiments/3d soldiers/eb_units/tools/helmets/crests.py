"""What stands on a helmet. It was moved with the helmet as one piece, so it is already in its place.
1. BODIES (plumes, horns, knobs, solid combs) keep the original's own few triangles.
2. PAINTED SHEETS (feathers, flat crests) become boards with the same outline: several ways are tried, the one that looks most like the original wins.
3. THIN COMBS keep their exact upper edge and stand in our bowl. Cartoon look: crests thicker, knobs bigger."""
from slices import *
from common import weld
import cv2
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
def comb(C,F,B,BF,under=False):
    """a thin comb that lies on the bowl: seen from the side its upper edge is exactly the original's, its foot stands in our bowl"""
    S=dense(C,F,60 if len(F)<60 else 25).reshape(-1,3);o=np.array([0,CY,1.70]);a=np.arctan2(S[:,2]-o[2],S[:,1]-o[1]);a=np.where(a<-np.pi/2,a+2*np.pi,a);r=np.hypot(S[:,2]-o[2],S[:,1]-o[1]);g=np.arange(-50,235,1.)*np.pi/180;b=np.round((a-g[0])/(g[1]-g[0])).astype(int);T=np.array([r[abs(b-i)<=0].max() if (b==i).any() else np.nan for i in range(len(g))]);k=np.where(np.isfinite(T))[0]
    if len(k)<16:return None
    k=np.arange(k[0],k[-1]+1);T=np.interp(k,np.where(np.isfinite(T))[0],T[np.isfinite(T)]);g=g[k];u=np.c_[0*g+1e-4,np.cos(g),np.sin(g)];foot=np.nanmin([hit(B,BF,o+[x,0,0],u) for x in(1e-4,.008)],0);n=np.isfinite(foot);foot=np.interp(g,g[n],foot[n]);
    if np.percentile(T-foot,75)<.012 or under and (T-foot).max()<.05:return 'low'                                    # hardly higher than the bowl: it is the bowl
    T=np.maximum(T,foot+.002)
    if (T-foot).max()>.165:return None                                               # a high one keeps its own body
    X=np.c_[T*np.cos(g),T*np.sin(g)];s=cv2.approxPolyDP((X*1000).astype(np.float32)[:,None],2.,False)[:,0];I=sorted({int(np.linalg.norm(X*1000-q,axis=1).argmin()) for q in s}|set(range(0,len(g),12))|{len(g)-1})
    low=r<np.interp(a,g,(T+foot)/2);wide=lambda m:float(np.clip(np.percentile(abs(S[m,0]),92),.004,.03)) if m.sum()>20 else .005
    w0,w1=max(wide(low),.007),min(wide(~low),.012);P=[];Q=[]
    for i in I:
        for x,rr in((-w0,foot[i]-.012),(-w1,T[i]),(w1,T[i]),(w0,foot[i]-.012)):P.append(o+[x,rr*np.cos(g[i]),rr*np.sin(g[i])])
    for j in range(len(I)-1):Q+=[(4*j+c,4*j+c+1,4*j+c+5,4*j+c+4) for c in range(3)]
    Q+=[(3,2,1,0)];e=4*len(I)-4;Q+=[(e,e+1,e+2,e+3)];P=np.array(P);v=sum(np.dot(np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]]),P[list(q)].mean(0)-o) for q in Q);return P,(Q if v>0 else [q[::-1] for q in Q])
def first_hit(P,F,o,u):
    """how far the nearest sheet is from the points o in the directions u"""
    a=P[F[:,0]];e1,e2=P[F[:,1]]-a,P[F[:,2]]-a;h=np.cross(u[:,None],e2[None]);det=(h*e1).sum(2);det=np.where(abs(det)<1e-12,1e-12,det);s=o[:,None]-a[None];U=(h*s).sum(2)/det;q=np.cross(s,e1[None]);V=(u[:,None]*q).sum(2)/det;d=(e2[None]*q).sum(2)/det
    return np.where((U>=-1e-6)&(V>=-1e-6)&(U+V<=1+1e-6)&(d>.01),d,np.inf).min(1)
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
def flat_view(P,F,ax):
    """what one sees of it along an axis, 2 mm squares"""
    o=[i for i in range(3) if i!=ax];U=((P[:,o]-VIEW0[o])/.002).round().astype(np.int32);m=np.zeros((420,420),np.uint8)
    for f in F:cv2.fillPoly(m,[U[f]],1)
    return m>0
VIEW0=np.array([-.42,-.45,1.35])
def same_look(P,F,Q,G,each=False):
    """how much two things look alike from the front, the side and above: 1 = the same outline. The view that shows most of it counts most"""
    s=w=0;L=[]
    for ax in range(3):
        a,b=flat_view(P,F,ax),flat_view(Q,G,ax);u=(a|b).sum()
        if u:k=float(a.sum())**2;s+=k*(a&b).sum()/u;w+=k;L.append((a&b).sum()/u)
    return L if each else s/max(w,1e-9)
def solid_thing(F,P):
    """a body with an inside (not a painted sheet): hardly any edge has only one triangle"""
    p,f=weld(P,F,1.5e-3);e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);c=np.unique(e,axis=0,return_counts=True)[1];return len(p)>5 and (c==1).mean()<.25 and np.sort(np.ptp(P,0))[0]>.012
tris=lambda Q:np.array([t for c in Q for t in((c[0],c[1],c[2]),(c[0],c[2],c[3])) if len(set(t))==3])
def itself(C,F):
    """the original's own few triangles, every loose part turned outwards"""
    out=[]
    for p,f in strands(F,C):
        t=p[f];v=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*(t.mean(1)-p.mean(0))).sum();out.append((p,[tuple(x if v>=0 else x[::-1])+(int(x[-1 if v>=0 else 0]),) for x in f.tolist()]))
    return out
def board(C,F,k,thick):
    """something flat: its exact outline, k rungs, as thick as the original (cartoon look: thicker)"""
    return [crest(C,F,k,thick)]
def made(C,F,q,centre):
    """a body of its own (plume, horn, comb, knob) keeps the original's few triangles: nothing can look more like it. A painted sheet becomes a board with the same outline: the way that looks most like it wins, and more squares are only taken when they gain something"""
    e=np.ptp(C,0);mid=abs(C[:,0].mean())<.012;T=THICK[q] if mid else 1.35;s=1.
    if solid_thing(F,C):G=itself(C,F);nm='itself'
    elif q==4 and C[:,1].max()<CY-.02 and e[2]>.06 and C[:,2].max()>BROW:G=itself(C,F);nm='tail'                 # the hanging tip of a cap
    else:
        best=(-9,None,'',0)
        ways=[('board %d'%k,lambda k=k:board(C,F,k,1.)) for k in((6,8,11,15,20) if e.max()>.15 else (4,6,8,11,15,20))]+[('ribbon %d'%k,lambda k=k:[ribbon(C,F,k)]) for k in(6,9)]+[('strands',lambda:[ribbon(p,f,8) for p,f in strands(F,C) if np.ptp(p,0).max()>.05]),('itself',lambda:itself(C,F))]
        for nm,f in ways:
            try:G=f()
            except Exception:continue
            if not G:continue
            o=0;Ps=[];Fs=[]
            for v,Q in G:Ps.append(v);Fs.append(tris(Q)+o);o+=len(v)
            s=same_look(C,F,np.vstack(Ps),np.vstack(Fs));n=len(np.vstack(Fs));c=s-.00012*n-(.12+(n>90) if nm=='itself' else 0)
            if c>best[0]:best=(c,G,nm,s)
        if e.max()<1.7*e.min() and e.max()<.13:G=[turned(C,F,centre,4,8,False)];best=(1,G,'turned',1.)                 # a tuft or ball
        G,nm,s=best[1:]
    if e[0]<.06 and mid and e[1:].max()>.13:                                       # thin and in the middle: a crest, made thicker for the cartoon look
        G=[(np.c_[v[:,0]*(T if q==3 else 1.),v[:,1:]],Q) for v,Q in G]
    elif mid and e.max()<.13:foot=np.array([0,C[:,1].mean(),C[:,2].min()]);G=[(foot+(v-foot)*BIGGER,Q) for v,Q in G]     # knobs and spikes: bigger, from their foot up
    return G,nm,s
def sunk(G,B,BF):
    """a knob that was made bigger goes down until its whole foot is in the bowl"""
    V=np.vstack([v for v,_ in G]);z=V[:,2];f=V[z<z.min()+.12*np.ptp(z)+.004];h=hit(B,BF,f*[1,1,0]+[0,0,1.2],np.tile([0,0,1.],(len(f),1)))+1.2;d=np.nanmax(f[:,2]-h)+.002 if np.isfinite(h).any() else 0
    return [(v-[0,0,max(d,0)],Q) for v,Q in G]
LOOK={};DBG=False
def extras(o,B,BF,role,gr,dg,info):
    """everything that stands on the bowl was moved with it, so it already stands where it stood"""
    PP=[B];FF=[BF];off=len(B);centre=np.array([0,CY,1.72]);LOOK.clear()
    L=merged([(P,F,q) for P,F,q in o if q in(3,4)]);inside=lambda a,b:(a['b'][:3]>=b['b'][:3]-.012).all() and (a['b'][3:]<=b['b'][3:]+.012).all()
    for i,m in enumerate(L):
        if m['q']==3 and any(k!=i and w['q']==3 and inside(m,w) and (not inside(w,m) or k<i) and max(abs(w['b'][0]),abs(w['b'][3]))<.09 for k,w in enumerate(L)):continue     # sheets and caps of a crest that is there already
        C,F,q=m['C'],m['F'],m['q']
        if np.ptp(C,0).max()<.03:continue                                            # a splinter of paint
        u,i=np.unique(F,return_inverse=True);C,F=C[u],i.reshape(-1,3);G=comb(C,F,B,BF[role[:len(BF)]==0],any(w['q']==3 and max(abs(w['b'][0]),abs(w['b'][3]))<.06 and w['b'][4]-w['b'][1]>.2 for w in L)) if q==4 and abs(C[:,0].mean())<.012 and np.ptp(C[:,1])>.13 and np.ptp(C[:,0])<.08 and not solid_thing(F,C) else None;
        if isinstance(G,str):continue
        G,nm,s=([G],'comb',1.) if G else made(C,F,q,centre);G=sunk(G,B,BF[role[:len(BF)]==0]) if abs(C[:,0].mean())<.012 and np.ptp(C,0).max()<.13 and np.ptp(C[:,2])>.02 else G;LOOK[len(LOOK)]=(nm,s,q);DBG and print('  ',q,len(F),np.ptp(C,0).round(3),nm,round(s,2))
        for V,Q in G:T=tris(Q);dg|={tuple(sorted((c[0]+off,c[2]+off))) for c in Q if len(set(c))==4};PP.append(V);FF.append(T+off);off+=len(V);role=np.r_[role,np.full(len(T),q)];gr=np.r_[gr,np.full(len(T),gr.max()+1)]
    return np.vstack(PP),np.vstack(FF),role,gr,dict(info,diag=np.array(sorted(dg)),look=dict(LOOK))
