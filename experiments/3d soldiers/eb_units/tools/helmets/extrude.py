"""Helmets the way a modeller makes them: the original's own rings (rings_by_hand.py) are laid round his head one above the other. A ring is only moved and scaled as a whole; nothing pushes a single point.
1. Fit: ONE stretch for the whole helmet (width, length, height, forwards) and one amount each for how square it is in front and behind, as his head is; as small as his head lets it be with the same room on all sides.
2. Cup: rings joined by squares; brims, backs and guards are extruded from points of the lowest ring.
3. Crests, combs, masks: strips and sheets of their own that start on the metal.
python3 extrude.py [numbers from 1]  -> c<number - 1>.npz in the work folder, as build.py"""
from build import *
from rings_by_hand import HAND
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize,linprog
import rings as old
SIGHT=.174                                                                       # a guard beside his eyes ends here
ROOM=.005                                                                        # between his skin and the metal
HAT=1.45                                                                         # cartoon look: a brim sticks out this much further
LEAST=.022                                                                       # and nowhere less than this
CROWN_=BP[:,2].max()
UPPER_EAR=.012                                                                   # the tops of his ears reach the brow
def filled(row,closed=True):
    """a row of points in metres; None is taken from the round curve through the others"""
    k=[i for i,p in enumerate(row) if p is not None];P=np.array([row[i] for i in k],float)/1000
    if len(k)==len(row):return P
    if closed:Q=np.vstack([P,(P*[-1,1,1])[-2:0:-1],P[:1]]);u=np.array(k+[2*(len(row)-1)-i for i in k[-2:0:-1]]+[2*(len(row)-1)],float)
    else:Q=np.vstack([P,(P*[-1,1,1])[-2::-1]]);u=np.array(k+[2*(len(row)-1)-i for i in k[-2::-1]],float)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1)**.5)];t=t/t[-1];v=np.interp(range(len(row)),u,t);c=CubicSpline(t,Q,bc_type='periodic' if closed else 'natural')(v);c[k]=P;return c
def grid(rows):
    n=len(rows[0]);return [(n*a+c,n*a+c+1,n*a+n+c+1,n*a+n+c) for a in range(len(rows)-1) for c in range(n-1)]
class Hand:
    def __init__(s,h):
        s.h,s.n,s.d=h,h-1,HAND[h];d=s.d;s.e=MARKS[s.n]['eyes'];s.R0=[filled(r) for r in d['rings']];flat=d['end']=='flat'
        s.top0=s.R0[-1][[0,3,6]].mean(0)*[0,1,1] if flat else np.array(d['end'])/1000
        if flat:r=s.R0[-1];s.top0=np.array([0,(r[0,1]+r[-1,1])/2,(r[0,2]+r[-1,2])/2])
        s.D0=[filled([*r],False) for r in d.get('down',[])]
        for a,c,p in d.get('points',[]):s.D0[a-1][c-1]=np.array(p)/1000
        k=d.get('longer',1)
        if k>1:                                                                  # a tail further out, from its hollow on
            o=s.D0[1][-1,1]
            for r in s.D0[2:]:r[:,1]=o+(r[:,1]-o)*k
        s.fit()
    def T(s,P,q=None):
        w,l,y,z,f,b,u=s.q if q is None else q;P=np.asarray(P,float);X,Y,Z=P[...,0]*w,(P[...,1]-.057)*l,EYE+u+(P[...,2]-s.e)*z
        k=1+np.where(Y>0,f,b)*(2*X*Y/np.maximum(X*X+Y*Y,1e-9))**2*np.clip((CROWN_+.10-Z)/.10,0,1);return np.stack([X*k,y+Y*k,Z],-1)
    def cup(s,q=None):
        """points and squares of the left half: rings, top, rows below"""
        R=[s.T(r,q) for r in s.R0];V=np.vstack([*R,s.T(s.top0,q)[None]]);n=len(R);Q=grid(R)+[(7*n-7+c,7*n-6+c,7*n,7*n) for c in range(6)]
        if s.D0:
            at=s.d['down_at'];up=list(at)
            for r in s.D0:
                now=list(range(len(V),len(V)+len(r)));V=np.vstack([V,s.T(r,q)]);Q+=[(now[c],now[c+1],up[c+1],up[c]) for c in range(len(now)-1)];up=now
        return V,Q
    def fit(s):
        """the smallest stretch that covers his head, with even room: his skin seen from the middle of his head"""
        K=dense(BP,SK,5);K=K[(K[:,0]>=-1e-6)&(K[:,2]>EYE+.03)|(K[:,0]>=-1e-6)&(K[:,1]<.0)&(K[:,2]>1.50)];K=np.vstack([K[np.unique((K/.012).round(),axis=0,return_index=True)[1]],[p for p in BP[np.unique(SK)] if p[0]>=0 and p[2]>EYE+.03]])
        o=np.array([1e-4,.057,1.67]);u=K-o;r=np.linalg.norm(u,axis=1);u=u/r[:,None];low=u[:,2]<(.45 if s.d.get('tall') else 2)
        def gap(q):
            V,Q=s.cup(q);d=hit(V,tris(Q),np.broadcast_to(o,u.shape),u);return d-r
        def bad(q):
            g=gap(q);ok=np.isfinite(g);g=g[ok];m=np.clip(ROOM-g,0,None);w,l,y,z,f,b,_=q
            A=np.array([w,l,z])
            return 1200*m.max()+4e5*(m**2).mean()+5000*(g[low[ok]]**2).mean()+3*A.sum()+(60 if s.d.get('tall') else 12)*((A-A.mean())**2).sum()+12*(f*f+b*b)+200*(min(f,0)**2+min(b,0)**2)
        s.q=np.array([1.1,1.1,.057,1.1,0,0,0.]);best=None
        for st in(1.02,1.1,1.18):
            f=lambda p:bad([*p,s.up(p)]);m=minimize(f,[st,st,.057,st,.05,.05],method='Nelder-Mead',options=dict(maxiter=1500,xatol=1e-4,fatol=1e-4,initial_simplex=np.array([[st,st,.057,st,.05,.05]]+[np.array([st,st,.057,st,.05,.05])+np.eye(6)[i]*(.05,.05,.012,.05,.05,.05)[i] for i in range(6)])))
            if best is None or m.fun<best[0]:best=(m.fun,m.x)
        s.q=np.array([*best[1],s.up(best[1])]);s.gap=gap(s.q);s.K=K
    def up(s,p):
        """the edge stays above his painted eyes"""
        if 'mask' in s.d:return 0.
        r=s.T(s.R0[0],[*p,0.]);x=np.linspace(0,.08,9);b=np.array(s.d['brim'][:4])/1000 if 'brim' in s.d else None;z=np.interp(x,r[:4,0],r[:4,2])
        if b is not None:z=np.minimum(z,np.interp(x,b[:,0]*p[0],EYE+(b[:,2]-s.e)*p[3])-.012)
        return max(0.,EYETOP+.004-z.min())
def outwards(V,Q,c):
    """every square looks away from c"""
    out=[]
    for q in Q:
        u=list(dict.fromkeys(q));a=V[u];n=np.cross(a[1]-a[0],a[2]-a[0]) if len(u)==3 else np.cross(a[2]-a[0],a[3]-a[1]);u=u if n@(a.mean(0)-c(a.mean(0)))>=0 else [u[0],*u[:0:-1]];out.append((*u,u[-1])[:4])
    return out
AXIS_=lambda p:np.array([0,CY,min(p[2],1.68)])
def both(V,Q):
    """with its mirror image; the squares are halved along the same corners"""
    n=len(V);return np.vstack([V,V*[-1,1,1]]),list(Q)+[(q[0]+n,q[3]+n,q[2]+n,q[1]+n) if q[2]!=q[3] else (q[2]+n,q[1]+n,q[0]+n,q[0]+n) for q in Q]
def brim(H,V,Q):
    """one extrusion of the lowest ring outwards"""
    d=H.d
    if 'brim' not in d:return V,Q
    at=d['brim_at'];foot=V[at];b=H.T(np.array(d['brim'],float)/1000);v=b-foot;w=np.linalg.norm(v[:,:2],axis=1,keepdims=True);b=foot+v*np.hstack([np.maximum(HAT,np.where(w>.006,(LEAST if len(at)==7 else 0)/np.maximum(w,1e-6),1))]*2+[np.ones_like(w)]);b[b[:,0]<.001,0]=0
    ids=list(range(len(V),len(V)+len(b)));return np.vstack([V,b]),Q+[(ids[c],ids[c+1],at[c+1],at[c]) for c in range(len(at)-1)]
def drape(H,V):
    """cloth: falls straight from the ring at his jaw and lies on his shoulders"""
    from crests import first_hit
    k=len(H.D0[0]);a=len(V)-3*k;V0=V;B=dense(BP,BF,4);B=B[(B[:,2]>1.35)&(B[:,2]<1.5)&(B[:,0]>=0)&(B[:,1]<.06)];o=np.c_[0*B[:,0]+1e-4,0*B[:,0]+.03,B[:,2]];u=(B-o)*[1,1,0];far=np.linalg.norm(u,axis=1);u/=far[:,None]
    for wide in np.arange(1,1.6,.04):                                            # the lowest row as wide as his shoulders need
        V=V0.copy()
        for c in range(k):
            i,j,l=a+c,a+k+c,a+2*k+c;p=V[l].copy();p[:2]=V[i,:2]+(p[:2]-V[i,:2])*[.62,1.];p[:2]*=wide;q=p.copy();q[2]=1.46;d=first_hit(BP,BF,(q+[1e-4,0,0])[None],np.array([[0,0,-1.]]))[0];z=1.46-d+.010 if np.isfinite(d) and d<.13 else 1.35;p[2]=z;V[l]=p;V[j,:2]=V[i,:2]*.62+p[:2]*.38;V[j,2]=V[i,2]*.42+z*.58
        d=hit(V,tris(H.cup()[1]),o,u)
        if not (d<far+.002).any():break
    return V
def clear(rows,fixed,gap,sideways=False):
    """sheets before his face: every column keeps its line; it is moved and leaned as a whole until his skin is this far behind it. sideways: a cheek guard moves only to the side, so from the side it stays the original's"""
    R=np.array(rows);m,n=R.shape[:2];o=lambda p:np.stack([0*p[:,0]+1e-4,p[:,1] if sideways else np.full(len(p),CY),p[:,2]],1);t=np.arange(fixed,m)
    for _ in range(12):
        S=dense(R.reshape(-1,3),tris(grid(R)),6);k=np.linalg.norm(S[:,None]-R.reshape(-1,3)[None],axis=2).argmin(1);u=(S-o(S))*[1,1,0];r=np.linalg.norm(u,axis=1);u/=r[:,None];need=hit(BP,HEAD_F,o(S)+1e-5,u)+gap-r;most=0;D=[]
        for c in range(n):
            w=np.array([max([x for x in need[k==a*n+c] if np.isfinite(x)],default=-9) for a in t]);z=R[t,c,2]-R[t,c,2].mean()
            x=linprog([1,0],A_ub=-np.c_[np.ones(len(t)),z],b_ub=-w,bounds=[(None,None),(-.6,.6)]).x;D.append(np.clip(x[0]+x[1]*z,-.03,.03)*.7 if (w>-1).sum()>1 else None)
        for c in range(n):
            d=D[c] if D[c] is not None else next(q for q in D[1:]+[0*z] if q is not None);most=max(most,abs(d).max());v=(R[fixed:,c,:2]-[0,CY])*([1,0] if sideways else [1,1]);v/=np.linalg.norm(v,axis=1,keepdims=True);R[fixed:,c,:2]+=v*d[:,None]
        if sideways:R[fixed:,:,0]=np.maximum(R[fixed:,:,0],.92*np.array(rows)[fixed:,:,0])          # never further round his face than the original
        if most<4e-4:break
    return R
def on_face(H,P):
    """a guard of the original in his place: only stretched, from the front of the ear to the front of the mouth"""
    P0,F0,_,_=original(H.n);z=MARKS[H.n]['mouth'];o=np.array([[1e-4,.05,z]]);mouth0=.05+hit(P0,F0[:,::-1],o,np.array([[0,1.,0]]))[0];mouth=.05+hit(BP,HEAD_F,np.array([[1e-4,.05,LIPS]]),np.array([[0,1.,0]]))[0]
    R=H.T(P,[*H.q[:4],0,0,H.q[6]]);ear=H.T(np.array([0,.10,z]))[1];R[...,1]=ear+(P[...,1]-.10)*(mouth-ear)/(mouth0-.10);return R
def cheeks(H,V):
    d=H.d
    if 'cheek' not in d:return None
    p=next(p for p,f,q in old.pieces(H.n,lambda p:p) if q==1 and p[:,0].mean()>0);A=np.linalg.lstsq(np.c_[p[:,1:],np.ones(len(p))],p[:,0],rcond=None)[0];rows=[]
    for f,b in d['cheek']:
        f,b=np.array(f)/1000,np.array(b)/1000;row=[]
        for t in(0,.4,1):y,z=f+(b-f)*t;row.append([A@[y,z,1],y,z])
        rows.append(row)
    R=on_face(H,np.array(rows));r=V[:7]
    a=[k for k in range(len(R)) if k==0 or abs(R[k,0,2]-EYE)<.034];c=max(0,(R[a,0,1]-SIGHT).max());z=R[:,0,2];e=z[a].min();c=c*np.clip((z-z.min())/(e-z.min()),0,1)
    R[:,0,1]-=c;R[:,0,0]-=c*A[0]*H.q[0]/H.q[1];R[:,1]=R[:,0]*.6+R[:,2]*.4       # his painted eyes stay free: the front edge leans back, straight as before
    for k in range(3):                                                           # the top of the guard is on the rim itself
        a=np.argsort(r[:,1]);R[0,k]=[np.interp(R[0,k,1],r[a,1],r[a,0]),R[0,k,1],np.interp(R[0,k,1],r[a,1],r[a,2])];R[0,k,:2]=[0,CY]+(R[0,k,:2]-[0,CY])*.985;R[0,k,2]+=.004
    R=clear(R,1,.009,True);return R.reshape(-1,3),[q for q in grid(R)]
def nose(H,V):
    d=H.d.get('nose')
    if not d:return None
    a=V[0];y,z=H.T([0,*np.array(d['low'])/1000])[1:];y=np.interp(z,[1.564,1.643],[.250,.232])+.010;w,v=d['wide'];n1=V[1];on=lambda x:a+(n1-a)*x/n1[0]
    top=[on(0)+[0,.004,.012],on(w)+[0,.004,.012]];m=[[0,(a[1]+y)/2+.004,(a[2]+z)/2],[w*.9,(a[1]+y)/2-.004,(a[2]+z)/2]];low=[[0,y+.004,z-.006],[v,y-.002,z]];R=np.array([top,m,low]);return R.reshape(-1,3),grid(R)
def mask(H,V):
    d=H.d.get('mask')
    if not d:return None
    T=[V[c] if c is not None else V[0]+(V[1]-V[0])*.34 for c in d['at']];R=np.array([T]+[H.T(np.array(r,float)/1000) for r in d['rows']]);R=clear(R,1,.007);R[:,0,0]=0;Q=grid(R);a,c=d['hole'];n=R.shape[1];Q.pop((a+1)*(n-1)+c);V_=R.reshape(-1,3)
    return V_,Q
def strip(H,d,V,Q):
    """a crest: rungs along the original's outline, made round, a closed box"""
    r=np.array(d['rungs'],float);x=d.get('x',0)/1000*H.q[0];o=H.T(np.c_[0*r[:,0],r[:,0:2]/1000])[:,1:]
    if 'on_cup' in d:                                                            # a low comb on the cup: its foot is the cup's own surface
        W=np.vstack([V,V*[-1,1,1]]);F=np.vstack([tris(Q),tris(Q)+len(V)]);c=H.T(np.array([0,.06,1.74]));i=[]
        for p in o:q=np.array([x,*c[1:]]);u=np.array([0,*(p-c[1:])]);u/=np.linalg.norm(u);i.append((q+u*np.nan_to_num(hit(W,F,q[None],u[None]))[0])[1:])
        i=np.array(i);m=i-c[1:];m/=np.linalg.norm(m,axis=1,keepdims=True);k=np.ones(len(o));k[[0,-1]]=.45;o=i+m*d['on_cup']*k[:,None];i=i-m*.006
    else:
        i=H.T(np.c_[0*r[:,0],r[:,2:4]/1000])[:,1:];o=i+(o-i)*d.get('raise_',1)
        if d.get('sink'):m=i-o;m/=np.linalg.norm(m,axis=1,keepdims=True);i=i+m*d['sink']
    if H.d.get('drape'):                                                         # hair on cloth lies on it where the cloth was laid down
        n=len(H.D0[0]);B=V[[6]+[len(V)-1-n*k for k in range(len(H.D0)-1,-1,-1)]];m=i[:,1]<B[0,2];th=np.linalg.norm(o-i,axis=1).min();z=B[0,2]+(i[m,1]-B[0,2])*(B[-1,2]+.012-B[0,2])/(i[m,1].min()-B[0,2]);y=np.interp(z,B[::-1,2],B[::-1,1]);i[m]=np.c_[y+.004,z];o[m]=np.c_[y-.016,z]
    w=r[:,4:]/1000*d.get('wide',1);t=np.arange(len(r));u=np.linspace(0,len(r)-1,2*len(r)-1) if len(r)<9 and 'on_cup' not in d and d['role']==3 else t.astype(float);ev=lambda a:CubicSpline(t,a,bc_type='natural')(u)
    o,i,w=ev(o),ev(i),ev(w);P=[]
    for a,b,(p,q) in zip(o,i,w):P+=[[x-q,*b],[x-p,*a],[x+p,*a],[x+q,*b]]
    n=len(o);P=np.array(P);S=[(4*k+a,4*k+4+a,4*k+4+(a+1)%4,4*k+(a+1)%4) for k in range(n-1) for a in range(4)];mid=P.reshape(n,4,3).mean(1);out=[]
    for k,q in enumerate(S):s=k//4;out+=outwards(P,[q],lambda _:(mid[s]+mid[s+1])/2)
    out+=outwards(P,[(0,1,2,3)],lambda _:mid[1])+outwards(P,[tuple(range(4*n-4,4*n))],lambda _:mid[-2]);return P,out
def helmet(h):
    H=Hand(h);V,Q=H.cup()
    if H.d.get('drape'):V=drape(H,V)
    H.V=V;C=brim(H,V,Q);L=[]
    for r,role in((C,0),(cheeks(H,V),1),(nose(H,V),2),(mask(H,V),2)):
        if r:P,q=r;q=outwards(P,q,AXIS_);L.append((*both(P,q),role))
    for d in H.d.get('strips',[]):
        P,q=strip(H,d,V,Q);L.append((P,q,d['role']))
        if d.get('x'):L.append((P*[-1,1,1],[(x[0],*x[:0:-1]) for x in q],d['role']))
    return H,L
def lines(H,T):
    """the rings, as marks"""
    two=lambda l:[l,l*[-1,1,1]];L=[]
    for r in H.R0:L+=two(T(r)*[1.012,1,1]+[0,0,.001])
    for r in H.D0:L+=two(T(r)*[1.012,1,1])
    return segments(*L)
def save(h):
    H,L=helmet(h);P=[];F=[];role=[];pc=[];diag=set();o=0
    for k,(V,Q,q) in enumerate(L):
        t=tris(Q);P.append(V);F.append(t+o);role+=[q]*len(t);pc+=[k]*len(t);diag|={tuple(sorted((a[0]+o,a[2]+o))) for a in Q if len(set(a))==4};o+=len(V)
    m=MARKS[H.n];P0,F0,_,_=original(H.n);ear=(np.mean(EAR['y']),np.mean(EAR['z'])+UPPER_EAR);role=np.array(role)
    np.savez(f'c{H.n}.npz',rings=True,size=H.q[0],my=0,P=np.vstack(P),F=np.vstack(F),role=role,pc=np.array(pc),sec=role==3,diag=np.array(sorted(diag)),m0=face_lines(P0,F0,m,.045,m.get('ear',[.0657,m['eyes']-.042])),m1=lines(H,lambda p:p),m2=face_lines(BP,HEAD_F,dict(eyes=EYE,nose=NOSE_BASE,mouth=LIPS,chin=CHIN),EYES[1][0,0],ear),m3=lines(H,H.T));return H
if __name__=='__main__':
    for h in [int(x) for x in sys.argv[1:]] or HAND:H=save(h);g=H.gap[np.isfinite(H.gap)];print(h,'width length forwards height up',H.q.round(3),'gap mm min/mean/max',(g.min()*1000).round(1),(g.mean()*1000).round(1),(g.max()*1000).round(1),flush=True)
