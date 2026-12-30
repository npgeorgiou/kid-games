"""Helmets the way a modeller makes them: the original's own rings (rings_by_hand.py) are laid round his head one above the other. A ring is only moved and scaled as a whole; nothing pushes a single point.
1. Fit: ONE stretch for the whole helmet (width, length, height, forwards) and one amount each for how square it is in front and behind, as his head is; as small as his head lets it be with the same room on all sides.
2. Cup: rings joined by squares; brims, backs and guards are extruded from points of the lowest ring.
3. Crests, combs, masks: strips and sheets of their own that start on the metal.
python3 extrude.py [numbers from 1]  -> c<number - 1>.npz in the work folder, as build.py"""
from build import *
from rings_by_hand import HAND
FOUND={int(k):v for k,v in json.load(open('rings_found.json')).items()} if os.path.exists('rings_found.json') else {}
def spec(h):
    """what is read off the original: found by draft_rings.py, put right by hand"""
    hand=HAND.get(h,{});found=FOUND.get(h,{});return {**({k:v for k,v in found.items() if k=='neck'} if 'rings' in hand else found),**hand}
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize,linprog
import rings as old
SIGHT=.174                                                                       # a guard beside his eyes ends here
ROOM=.005                                                                        # between his skin and the metal
HAT=1.5                                                                          # cartoon look: a brim sticks out this much further
PEAK=.034                                                                       # a peak or raised rim in front at least this much
LEAST=.024                                                                       # and nowhere less than this
GUARD=1.3                                                                       # and a neck guard this much
CROWN_=BP[:,2].max()
LOOP=.032                                                                       # the tip of a smurf hat comes this much further forward, more and more towards its end
STEEP=.16                                                                       # the lowest ring turns by this much at most
DEEPEST=1.462                                                                   # a back ends above his shoulders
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
        s.h,s.n,s.d=h,h-1,spec(h);d=s.d;s.e=MARKS[s.n]['eyes'];s.R0=[filled(r) for r in d['rings']];s.R0=s.R0[:1]+[s.R0[0]+(s.R0[1]-s.R0[0])*t for t in d.get('ribbon',[])]+s.R0[1:];flat=d['end']=='flat'
        if not flat:
            e=np.array(d['end'],float).reshape(-1,3)/1000;s.top0=e.mean(0)
            if len(e)>1:s.R0.append(np.array([e[0]+(e[1]-e[0])*t for t in(0,0,.25,.5,.75,1,1)]))     # a flat top: the last ring closes along a line in the middle
        if flat:                                                                 # the last ring lies in one plane
            r=s.R0[-1];m=r[:,1:].mean(0);k=np.linalg.svd(r[:,1:]-m)[2][0];r[:,1:]=m+np.outer((r[:,1:]-m)@k,k)
        if flat:r=s.R0[-1];s.top0=np.array([0,(r[0,1]+r[-1,1])/2,(r[0,2]+r[-1,2])/2])
        s.D0=[filled([*r],False) for r in d.get('down',[])]
        for a,c,p in d.get('points',[]):s.D0[a-1][c-1]=np.array(p)/1000
        k=d.get('longer',1)
        if k>1:                                                                  # a tail further out, from its hollow on
            o=s.D0[1][-1,1]
            for r in s.D0[2:]:r[:,1]=o+(r[:,1]-o)*k
        low=np.vstack([s.R0[0]]+([np.array(d['brim'],float)/1000] if 'brim' in d else [])+[x for x in s.D0]);s.low=low[low[:,1]<low[:,1].min()+.03][:,2].min();s.front,s.behind=s.R0[0][0,1],s.R0[0][-1,1]
        s.fit()
    def T(s,P,q=None,lean=True):
        """a point of the original on his head"""
        w,l,y,z,f,b,u=s.q if q is None else q;P=np.asarray(P,float);X,Y,Z=P[...,0]*w,(P[...,1]-.057)*l,EYE+u+(P[...,2]-s.e)*z
        k=1+np.where(Y>0,f,b)*(2*X*Y/np.maximum(X*X+Y*Y,1e-9))**2*np.clip((CROWN_+.20-Z)/.20,0,1);X,Y=X*k,y+Y*k
        if lean:Z=Z-s.drop(s.q if q is None else q)*np.clip((s.front-P[...,1])/(s.front-s.behind),0,1.15)*np.clip((CROWN_-Z)/(CROWN_-EYE),0,1)
        if s.d.get('smurf'):hi=max(s.top0[2],s.R0[-1][:,2].max());t=np.clip((P[...,2]-s.e-.13)/(hi-s.e-.13),0,1);Y=Y+LOOP*s.d['smurf']*t*t*(3-t)/2
        return np.stack([X,Y,Z],-1)
    def drop(s,q):
        """how much lower the back of the lowest ring comes, so that it covers as much of his neck as the original's: the ring turns round its front edge"""
        if s.D0:return 0.
        e=s.e;c=MARKS[s.n]['chin'];z=EYE+q[6]+(s.low-e)*q[3];want=EYE-(e-s.low)/(e-c)*(EYE-CHIN)*.9;return float(np.clip(z-want,0,STEEP*(s.front-s.behind)))
    def cup(s,q=None):
        """points and squares of the left half: rings, top, rows below"""
        R=[s.T(r,q) for r in s.R0];V=np.vstack([*R,s.T(s.top0,q)[None]]);n=len(R);Q=grid(R)+([] if abs(s.R0[-1][:,0]).max()<1e-6 else [(7*n-7+c,7*n-6+c,7*n,7*n) for c in range(6)])
        if s.D0:
            at=s.d['down_at'];up=list(at)
            for r in s.rows_down(q):
                now=list(range(len(V),len(V)+len(r)));V=np.vstack([V,r]);Q+=[(now[c],now[c+1],up[c+1],up[c]) for c in range(len(now)-1)];up=now
        return V,Q
    def rows_down(s,q=None):
        """the rows below the lowest ring in his place, stretched down as his face and neck are longer below the eyes; the last one a little further out where it stands out"""
        q=s.q if q is None else q;D=[s.T(r,q) for r in s.D0]
        if not D or s.d.get('drape'):return D
        top=s.T(s.R0[0],q)[s.d['down_at']];e,c=s.e,MARKS[s.n]['chin'];z0=top[:,2].min();z1=D[-1][:,2].min();want=max(EYE-(e-s.D0[-1][:,2].min())/(e-c)*(EYE-CHIN)*.95,DEEPEST);k=np.clip((z0-want)/max(z0-z1,.01),1.,2.)
        for r in D:r[:,2]=np.minimum(top[:,2],z0)-(np.minimum(top[:,2],z0)-r[:,2])*k
        last,before=D[-1],D[-2] if len(D)>1 else top;v=last[1:]-before[1:];out=np.linalg.norm(last[1:,:2]-[0,CY],axis=1)-np.linalg.norm(before[1:,:2]-[0,CY],axis=1);g=np.where(out>.012,GUARD-1,0)[:,None]*[1,1,0];last[1:]+=v*g;last[-1,0]=0;return D
    def fit(s):
        """the smallest stretch that covers his head, with even room: his skin seen from the middle of his head"""
        K=dense(BP,SK,5);K=K[(K[:,0]>=-1e-6)&(K[:,2]>EYE+.03)|(K[:,0]>=-1e-6)&(K[:,1]<.0)&(K[:,2]>1.50)];K=np.vstack([K[np.unique((K/.012).round(),axis=0,return_index=True)[1]],[p for p in BP[np.unique(SK)] if p[0]>=0 and p[2]>EYE+.03]])
        K[:,0]=np.maximum(K[:,0],.004);o=np.array([1e-4,.057,1.67]);u=K-o;r=np.linalg.norm(u,axis=1);u=u/r[:,None];low=u[:,2]<(.45 if s.d.get('tall') else 2)
        def gap(q):
            V,Q=s.cup(q);d=hit(V,tris(Q),np.broadcast_to(o,u.shape),u);e=V[:7];i=np.argsort(e[:,1]);bare=np.isnan(d)&(K[:,2]>np.interp(K[:,1],e[i,1],e[i,2])+.012);return np.where(bare,r-.03,d)-r
        def bad(q):
            g=gap(q);ok=np.isfinite(g);g=g[ok];m=np.clip(ROOM-g,0,None);w,l,y,z,f,b,_=q
            A=np.array([w,l,z])
            return 1200*m.max()+4e5*(m**2).mean()+5000*(g[low[ok]]**2).mean()+3*A.sum()+(60 if s.d.get('tall') else 12)*((A-A.mean())**2).sum()+400*max(0,1.*(w+l)/2-z)**2+12*(f*f+b*b)+600*(max(0,f-.16)**2+max(0,b-.12)**2)+200*(min(f,0)**2+min(b,0)**2)
        s.q=np.array([1.1,1.1,.057,1.1,0,0,0.]);best=None
        for st in(1.02,1.1,1.18):
            f=lambda p:bad([*p,s.up(p)]);m=minimize(f,[st,st,.057,st,.05,.05],method='Nelder-Mead',options=dict(maxiter=1500,xatol=1e-4,fatol=1e-4,initial_simplex=np.array([[st,st,.057,st,.05,.05]]+[np.array([st,st,.057,st,.05,.05])+np.eye(6)[i]*(.05,.05,.012,.05,.05,.05)[i] for i in range(6)])))
            if best is None or m.fun<best[0]:best=(m.fun,m.x)
        x=best[1].copy()
        for _ in range(25):                                                      # never through the metal: the last bit wider and longer
            g=gap([*x,s.up(x)])
            if np.nanmin(g)>.002:break
            x[:2]*=1.008;x[3]*=1.004
        s.q=np.array([*x,s.up(x)]);s.gap=gap(s.q);s.K=K
    def up(s,p):
        """the edge stays above his painted eyes"""
        if 'mask' in s.d:return 0.
        r=s.T(s.R0[0],[*p,0.]);x=np.linspace(0,.08,9);b=np.array(s.d['brim'][:4])/1000 if 0 in s.d.get('brim_at',[]) and len(s.d['brim'])>1 else None;z=np.interp(x,r[:4,0],r[:4,2])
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
    at=d['brim_at'];foot=V[at];b=H.T(np.array(d['brim'],float)/1000);v=b-foot;w=np.linalg.norm(v[:,:2],axis=1,keepdims=True);b=foot+v*np.hstack([np.maximum(d.get('hat',HAT),np.where(w>.006,(0 if 'hat' in d else LEAST if len(at)==7 else PEAK*np.clip(np.cos(np.arctan2(foot[:,:1],foot[:,1:2]-CY)),0,1))/np.maximum(w,1e-6),1))]*2+[np.ones_like(w)]);b[b[:,0]<.001,0]=0
    ids=list(range(len(V),len(V)+len(b)));return np.vstack([V,b]),Q+[(ids[c],ids[c+1],at[c+1],at[c]) for c in range(len(at)-1) if at[c+1]==at[c]+1]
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
    """a point of an original's face, guard or mask on his: eyes to eyes, nose to nose, mouth to mouth, chin to chin, and forwards from the front of the ear to the front of the mouth"""
    P=np.asarray(P,float);m=MARKS[H.n];z=[m['chin']-.1,m['chin'],m['mouth'],m['nose'],m['eyes'],m['eyes']+.2];k=(LIPS-CHIN)/(m['mouth']-m['chin']);his=[CHIN-.1*k,CHIN,LIPS,NOSE_BASE,EYE,EYE+.2]
    P0,F0,_,_=original(H.n);front=lambda A,B,h:.05+hit(A,B,np.array([[1e-4,.05,h]]),np.array([[0,1.,0]]))[0];a,b=front(P0,F0[:,::-1],m['mouth']),front(BP,HEAD_F,LIPS);a=a if np.isfinite(a) and a>.15 else .21;ear=H.T(np.array([0,.10,m['mouth']]),lean=False)[1]
    return np.stack([P[...,0]*H.q[0],ear+(P[...,1]-.10)*(b-ear)/(a-.10),np.interp(P[...,2],z,his)],-1)
def guard_rows(H):
    """a cheek guard of the original seen from the side: rungs from its front edge to its back edge, from the rim down"""
    d=H.d
    if 'cheek' in d:
        if not d['cheek']:return None
        R=np.array(d['cheek'],float)/1000;return R[:,0],R[:,1]
    L=[(p,f) for p,f,q in old.pieces(H.n,lambda p:p) if q==1 and p[:,0].mean()>.02]
    if not L:return None
    p,f=max(L,key=lambda l:np.ptp(l[0][:,1])*np.ptp(l[0][:,2]));g=unary_union([Polygon(p[t][:,1:]).buffer(2e-4) for t in f]).buffer(.004).buffer(-.008).buffer(.004);g=max(getattr(g,'geoms',[g]),key=lambda a:a.area).simplify(.0035);C=np.array(g.exterior.coords)[:-1]
    n=len(C);C=C if Polygon(C).exterior.is_ccw else C[::-1]                # counter-clockwise: from the top at the front, back over the top, down behind, forwards below
    hi=C[:,1].max();up=np.where(C[:,1]>hi-.035)[0];a=up[np.argmax(C[up,0]+.3*C[up,1])];b=up[np.argmin(C[up,0]-.3*C[up,1])];low=int(np.argmin(C[:,1]-.15*C[:,0]))
    way=lambda i,j,s_:C[[(i+s_*k)%n for k in range((s_*(j-i))%n+1)]]
    fine=lambda X:(lambda l:np.c_[np.interp(np.linspace(0,l[-1],60),l,X[:,0]),np.interp(np.linspace(0,l[-1],60),l,X[:,1])])(np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]);A,B=fine(way(a,low,-1)),fine(way(b,low,1))
    x,y=ladder(A,B,6,lambda u,v:2e-6+1.5e-3*np.maximum(abs(u-v)[...,1]-.03,0)**2+1e-3*np.maximum(.012-np.linalg.norm(u-v,axis=-1),0)**2,False);return x,y
CHEEK=.008                                                                       # between his cheek and the guard
def two_planes(H,back,low,top):
    """his cheek is a flat side and a flat front with one bend between them; a guard is a flat sheet before each, so it bends once and has no waves. top: where it hangs from the rim (y, z, x)"""
    K=dense(BP,HEAD_F,8);K=K[(K[:,0]>.03)&(K[:,1]>back-.01)&(K[:,2]>low-.01)&(K[:,2]<top[1]+.01)];A=np.c_[np.ones(len(K)),K[:,1],K[:,2]];s_=K[:,1]<.15;f_=~s_
    side=linprog(A[s_].sum(0) if s_.any() else A.sum(0),A_ub=-A,b_ub=-(K[:,0]+CHEEK),A_eq=[[1,*top[:2]]],b_eq=[max(top[2],(K[:,0]+CHEEK)[abs(K[:,2]-top[1])<.02].max(initial=0))],bounds=[(None,None),(-.12,.35),(-.6,.6)])
    if side.status:side=linprog(A[s_].sum(0),A_ub=-A,b_ub=-(K[:,0]+CHEEK),bounds=[(None,None),(-.12,.35),(-.6,.6)])
    front=linprog(A[f_].sum(0),A_ub=-A,b_ub=-(K[:,0]+CHEEK),bounds=[(None,None),(-3.,-.7),(-.8,.8)]);return side.x,front.x
def cheeks(H,V):
    r=guard_rows(H)
    if r is None:return None
    A,B=[on_face(H,np.c_[0*x[:,0],x])[:,1:] for x in r];rim=V[:7];o=np.argsort(rim[:,1]);at=lambda y,k:np.interp(y,rim[o,1],rim[o,k])
    up=A[:,1]>EYE-.034;up[0]=True;c=max(0,(A[up,0]-SIGHT).max());z=A[:,1];e=min(z[up].min(),EYE-.034);A[:,0]-=c*np.clip((z-LIPS)/(e-LIPS),0,1)      # his painted eyes stay free: the front edge leans back down to his mouth
    A[0,1],B[0,1]=at(A[0,0],2)+.004,at(B[0,0],2)+.004;k=(A[1:,1]>A[0,1]-.012);A[1:][k,1]=A[0,1]-.012;k=(B[1:,1]>B[0,1]-.012);B[1:][k,1]=B[0,1]-.012
    s_,f_=two_planes(H,B[:,0].min(),min(A[:,1].min(),B[:,1].min()),(B[0,0],B[0,1],at(B[0,0],0)));x=lambda p:np.minimum(p@s_[1:]+s_[0],p@f_[1:]+f_[0]);rows=[]
    for a,b in zip(A,B):
        d=a-b;num=(s_-f_)@[1,*b];den=(f_-s_)[1:]@d;t=num/den if abs(den)>1e-9 else 9.;t=t if .12<t<.88 else None                    # where the rung crosses the bend
        T_=[1.,t,t/2,0.] if t is not None and t>.45 else [1.,(1+t)/2,t,0.] if t is not None else [1.,.67,.33,0.]
        p=np.array([b+d*q for q in T_]);rows.append(np.c_[np.maximum(x(p),.028),p])
    R=np.array(rows)
    for q in R[0]:w=at(q[1],0)*.985;q[0]=w;q[2]=at(q[1],2)+.004                                      # the top of the guard is on the rim itself
    for _ in range(12):                                                          # the whole sheet a little further out where a corner of his cheek still shows
        S=dense(R.reshape(-1,3),tris(grid(R)),6);S=S[S[:,2]<R[0,:,2].min()-.003];g=S[:,0]-hit(BP,HEAD_F,S*[0,1,1]+[1e-4,0,1e-5],np.tile([1.,0,0],(len(S),1)));g=np.nanmin(g) if np.isfinite(g).any() else 1
        if g>.003:break
        R[1:,:,0]+=.004-g
    return R.reshape(-1,3),grid(R)
def nose(H,V):
    """a strip from the middle of the front edge straight down to the tip of his nose"""
    d=H.d.get('nose')
    if d is None and 'mask' not in H.d and any(q==2 for p,f,q in old.pieces(H.n,lambda p:p)):d=dict(wide=(.017,.012))
    if not d:return None
    z=NOSE_BASE+.016;y=np.interp(z,[1.564,1.643],[.250,.232])+.010;w,v=d['wide'];n1=V[1];a=V[0];on=lambda x:a+(n1-a)*x/n1[0]
    top=[on(0)+[0,.004,.012],on(w)+[0,.003,.012]];b=np.array([0,max(a[1],np.interp(EYE,[1.564,1.643],[.250,.232])+.008)+.004,min(EYE+.004,a[2]-.02)]);m=[b,b+[w,-.007,0]];low=[[0,y+.004,z-.006],[v,y-.003,z]];R=np.array([top,m,low]);return R.reshape(-1,3),grid(R)
class Like:
    """another original's marks, for a mask that is as on that one"""
    def __init__(s,H,h):s.n,s.q,s.T=h-1,H.q,H.T
def mask(H,V):
    """a sheet before his face, rows from the edge down, bulging outwards; a slit before each eye"""
    d=H.d.get('mask')
    if not d:return None
    as_=d.get('like',H.h);rows=HAND[as_]['mask']['rows'];T=[V[c] if c is not None else V[0]+(V[1]-V[0])*.34 for c in d['at']];T[0]=T[0]+[0,.002,0];R=np.array([T]+[on_face(Like(H,as_),np.array(r,float)/1000) for r in rows]);R=clear(R,1,.007);R[:,0,0]=0;Q=grid(R);a,c=d['hole'];n=R.shape[1];Q.pop((a+1)*(n-1)+c);return R.reshape(-1,3),Q
def mail(H,V):
    """ringmail that hangs from under the edge all round, with a round hole before each eye"""
    if not H.d.get('mail'):return None
    r=V[:7];a=np.arctan2(r[:,0],r[:,1]-CY);a[0],a[-1]=0,np.pi
    def at(t):                                                                   # the spot on the edge in that direction
        i=int(np.clip(np.searchsorted(a,t)-1,0,5));p,q=r[i]-[0,CY,0],r[i+1]-[0,CY,0];n=np.array([np.cos(t),-np.sin(t)]);u=np.clip((p[:2]@n)/((p-q)[:2]@n+1e-12),0,1);return r[i]+(r[i+1]-r[i])*u
    e=[np.arctan2(x,.19-CY) for x in(.034,.090)];A=[0,*e,*np.radians([55,72,96,122,150,180])];low=lambda t:LIPS+.030-.030*np.clip((t-1.)/1.2,0,1);R=[]
    for k in range(5):                                                           # two rows inside the metal, one above its edge and one below, then round each eye, then the lower edge
        row=[]
        for t in A:p=at(t);top=p[2]-.005;b=low(t);m=(min(EYE+.015,top-.004),EYE-.021) if t<1.2 else (top-(top-b)*.3,top-(top-b)*.65);z=(top+.018,top,*m,b)[k];v=p[:2]-[0,CY];v=v/np.linalg.norm(v);w=p[:2]+v*(-.003,-.003,.002,.006,.012)[k];row.append([*w,z])
        R.append(row)
    R=clear(np.array(R),2,.007);R[:,[0,-1],0]=0;n=len(A);Q=grid(R);Q.pop(2*(n-1)+1);P=R.reshape(-1,3);c=[2*n+1,2*n+2,3*n+2,3*n+1];m=P[c].mean(0);new=[]      # corners of the square before his eye, then a round of 8 in it
    for k in range(4):
        for t in(.25,.75):p=P[c[k]]*(1-t)+P[c[(k+1)%4]]*t;new.append(m+(p-m)*.86)
    o=len(P);P=np.vstack([P,new]);Q+=[(c[k],c[(k+1)%4],o+2*k+1,o+2*k) for k in range(4)]+[(c[k],o+2*k,o+(2*k-1)%8,o+(2*k-1)%8) for k in range(4)];return P,Q
def on_front(V,Q,P):
    """points (x, z) laid on the front of the cup"""
    W=np.vstack([V,V*[-1,1,1]]);F=np.vstack([tris(Q),tris(Q)+len(V)]);o=np.c_[P[:,0]+1e-4,0*P[:,0]+CY,P[:,1]];return np.c_[P[:,0],CY+hit(W,F,o,np.tile([0,1.,0],(len(P),1))),P[:,1]]
def face(H,V,Q):
    """a face on a helmet that is worn pushed up: a raised rim round each eye and a raised nose"""
    z=lambda p:np.c_[p[:,0]*H.q[0],H.T(np.c_[0*p[:,0],0*p[:,0]+.18,p[:,1]])[:,2]];E=z(np.array([(17,1766),(30,1781),(50,1786),(68,1778),(74,1768),(56,1760),(34,1758)])/1000);m=E.mean(0);O=m+(E-m)*1.42;a,b=on_front(V,Q,E),on_front(V,Q,O);up=np.array([0,.009,.003]);n=len(E)
    P=np.vstack([b-up*.4,b+up*.8,a+up,a-up*.6]);q=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)];L=[]
    q=outwards(P,q,lambda c:np.array([c[0],CY,c[2]]));L.append((*both(P,q),4))
    zs=np.array([1802,1775,1735,1690])/1000;w=np.array([5,8,11,15])/1000;h_=[.004,.014,.020,.024];l=on_front(V,Q,z(np.c_[w,zs]));c=on_front(V,Q,z(np.c_[0*w+.0005,zs]));P=np.array([p for i in range(4) for p in(l[i]-[0,.004,0],[0,c[i,1]+h_[i],c[i,2]+.002])]);q=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)]+[(6,7,7,6)][:0]
    L.append((*both(P,outwards(P,q,lambda c_:np.array([0,CY,c_[2]]))),4));return L
def box(o,i,wide,ax):
    """a closed strip between an outer and an inner line, so wide along the axis ax"""
    e=np.eye(3)[ax];P=np.array([p for a,b in zip(o,i) for p in(b-e*wide,a-e*wide,a+e*wide,b+e*wide)]);n=len(o);S=[(4*k+a,4*k+4+a,4*k+4+(a+1)%4,4*k+(a+1)%4) for k in range(n-1) for a in range(4)];mid=P.reshape(n,4,3).mean(1);out=[]
    for k,q in enumerate(S):s_=k//4;out+=outwards(P,[q],lambda _:(mid[s_]+mid[s_+1])/2)
    return P,out+outwards(P,[(0,1,2,3)],lambda _:mid[1])+outwards(P,[tuple(range(4*n-4,4*n))],lambda _:mid[-2])
def arch(H,V,Q):
    """a raised band from side to side over the cup, in which feathers stand"""
    y=float(H.T([0,H.d['arch']/1000,H.e+.15])[1]);c=np.array([1e-5,y,1.70]);W=np.vstack([V,V*[-1,1,1]]);F=np.vstack([tris(Q),tris(Q)+len(V)]);t=np.radians(np.linspace(-66,66,11));u=np.c_[np.sin(t),0*t,np.cos(t)];d=hit(W,F,np.broadcast_to(c,u.shape),u);k=np.r_[.35,np.ones(9),.35];return box(c+u*(d+.020*k)[:,None],c+u*(d-.007)[:,None],.011,1)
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
class AsBefore:
    """this helmet as standing.py wants to see one"""
    def __init__(s,H,V,Q):
        s.n=H.n;s.V,s.Q=both(V,Q);s.Q=np.array([(*q,q[-1])[:4] for q in s.Q]);n=H.d.get('neck',9.);s.neck=float(H.T([0,.05,n])[2]) if n<8 else 9.;s.H=H;s.edge=V[:7]
    def put(s,P,rigid=False):return s.H.T(P)
    def mesh(s):return s.V,s.Q
    def rows(s):return None,None,s.edge
def standing_(H,V,Q):
    """crests, plumes, combs and knobs as before, on the new cup; no: the kinds left out"""
    from standing import stand
    no=H.d.get('no',[]);L=[[np.array(p),q,k] for p,q,k in stand(AsBefore(H,V,Q)) if k not in no and not(k==3 and len(p)==4)];rods=[]
    for x in L:                                                                  # the metal that holds a feather beside the middle: thicker
        p,_,k=x;m=p.mean(0);a=np.linalg.svd(p-m,full_matrices=False)[2][0];l=np.ptp((p-m)@a);w=np.linalg.norm((p-m)-((p-m)@a)[:,None]*a,axis=1).max()
        if k==4 and abs(m[0])>.045 and np.ptp(p,0).max()<.14 and l>1.6*w:
            a=a if a[2]>0 else -a;t=((p-m)@a)[:,None]*a;x[0]=m+t+((p-m)-t)*max(ROD/w,1.6);rods.append((x[0],m+a*l/2))
    for x in L:                                                                  # and the feather comes out of its end
        p,_,k=x;same=[r for r in rods if r[1][0]*p[:,0].mean()>0]
        if k==3 and abs(p[:,0].mean())>.045 and same:e=min((r[1] for r in same),key=lambda e:np.linalg.norm(p-e,axis=1).min());o=np.linalg.norm(p-e,axis=1);f=p[np.argsort(p[:,2])[:4]].mean(0);x[0]=p+(e-f)*[1,1,1]-[0,0,.012]
    if 'arch' in H.d:P,q=arch(H,V,Q);L.append((P,q,4))
    return [tuple(x) for x in L]
class Skin:
    """an animal's skin with its head: the original's own piece, evenly on his head, a little narrower and shorter as it hangs close"""
    def __init__(s,n):s.n=n;s.e=MARKS[n]['eyes'];s.q=np.array([1.,.9,CY,1.,0,0,0])
    def put(s,P,rigid=False):P=np.asarray(P,float);return np.stack([P[...,0],CY+.004+(P[...,1]-.05)*.9,EYE+(P[...,2]-s.e)],-1)
ROD=.011                                                                        # an antenna is at least this thick
def helmet(h):
    if by_hand('skin',h-1):H=Skin(h-1);return H,hide(H)
    H=Hand(h);V,Q=H.cup()
    if H.d.get('drape'):V=drape(H,V)
    H.V=V;C=brim(H,V,Q);L=[]
    for r,role in((C,0),(cheeks(H,V),1),(nose(H,V),2),(mask(H,V),2),(mail(H,V),2)):
        if r:P,q=r;q=outwards(P,q,AXIS_);L.append((*both(P,q),role))
    if H.d.get('face'):L+=face(H,V,Q)
    if 'strips' not in H.d or H.d.get('stand'):L+=standing_(H,V,Q)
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
        t=tris(Q);a=V[t];t=t[np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>1e-8];P.append(V);F.append(t+o);role+=[q]*len(t);pc+=[k]*len(t);diag|={tuple(sorted((a[0]+o,a[2]+o))) for a in Q if len(set(a))==4};o+=len(V)
    m=MARKS[H.n];P0,F0,_,_=original(H.n);ear=(np.mean(EAR['y']),np.mean(EAR['z'])+UPPER_EAR);role=np.array(role)
    np.savez(f'c{H.n}.npz',rings=True,size=H.q[0],my=0,P=np.vstack(P),F=np.vstack(F),role=role,pc=np.array(pc),sec=role==3,diag=np.array(sorted(diag)),m0=face_lines(P0,F0,m,.045,m.get('ear',[.0657,m['eyes']-.042])),m1=lines(H,lambda p:p) if hasattr(H,'R0') else np.zeros((0,3)),m2=face_lines(BP,HEAD_F,dict(eyes=EYE,nose=NOSE_BASE,mouth=LIPS,chin=CHIN),EYES[1][0,0],ear),m3=lines(H,H.T) if hasattr(H,'R0') else np.zeros((0,3)));return H
if __name__=='__main__':
    for h in [int(x) for x in sys.argv[1:]] or sorted({*FOUND,*HAND,105}):
        try:H=save(h);print(h,*H.q[:4].round(2),end='; ',flush=True)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__)[-1];print('FAIL',h,repr(e)[:90],t.filename[-12:],t.lineno,flush=True)
