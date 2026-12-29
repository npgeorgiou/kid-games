"""Small makers the builder uses: the mesh, cheek outline, nose guard, metal face, eye openings, bent tip."""
from slices import *
from crests import hit
from ladder import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
import mapbox_earcut
D=np.radians;NOSE,DBG=.007,False
CURLY,LONGER=np.radians(48),1.2                                                    # cartoon look: a curled tip bends this much further and is this much longer
FRZ=EYETOP+.004                                                                  # every helmet's front edge: just above his eyes
class Mesh:
    def __init__(s):s.P=[];s.F=[];s.G=[];s.diag=set()
    def pt(s,p):s.P.append(np.asarray(p,float));return len(s.P)-1
    def tri(s,a,b,c,g):
        if len({a,b,c})==3:s.F.append((a,b,c));s.G.append(g)
    def quad(s,a,b,c,d,g):
        """a b on top, d c below; all diagonals run the same way, mirrored on the other half"""
        P=s.P
        if P[a][0]+P[b][0]+P[c][0]+P[d][0]>=0:s.tri(a,b,c,g);s.tri(a,c,d,g);s.diag.add((min(a,c),max(a,c)))
        else:s.tri(a,b,d,g);s.tri(b,c,d,g);s.diag.add((min(b,d),max(b,d)))
def cheeks_of(o):
    """the right cheek guard rolled out flat (direction round the axis x .13, height): its front side and its back side, both from the top down, and the height where it is cut"""
    R=[(P,F) for P,F,q in o if q==1 and P[:,0].mean()>0]
    if not R:return None
    P=np.vstack([p for p,_ in R]);k=0;F=[]
    for p,f in R:F.append(f+k);k+=len(p)
    U=np.c_[np.arctan2(P[:,0],P[:,1]-CY)*.13,P[:,2]];C=outline(U,np.vstack(F),strap=19)[0];k_=np.exp(-.5*(np.arange(-6,7)/2.2)**2);k_/=k_.sum();C=sum(w*np.roll(C,j,0) for w,j in zip(k_,range(-6,7)));top=C[:,1].max();hi=C[C[:,1]>top-.03];mid=np.median(hi[:,0])
    f=int((C[:,1]-1.2*C[:,0]-9*(C[:,1]<top-.045)).argmax());b=int((C[:,1]+1.2*C[:,0]-9*(C[:,1]<top-.06)).argmax());lo=int((C[:,1]+.25*C[:,0]).argmin())
    n=len(C);way=lambda i,j,d:C[[(i+d*k)%n for k in range((d*(j-i))%n+1)]]
    d=1 if (lo-f)%n<(b-f)%n else -1
    return way(f,lo,d),way(b,lo,-d)
def joined(A,B):
    """two finished meshes as one"""
    k=len(A[0]);dg=[np.asarray(x).reshape(-1,2) for x in(A[4]['diag'],np.asarray(B[4]['diag'])+k if len(B[4]['diag']) else [])];return np.vstack([A[0],B[0]]),np.vstack([A[1],B[1]+k]),np.r_[A[2],B[2]],np.r_[A[3],B[3]+A[3].max()+1],dict(A[4],diag=np.vstack(dg).astype(int))
def grid(R,g=4,closed=False,holes=()):
    """rows of points as squares"""
    M=Mesh();I=[[M.pt(p) for p in r] for r in R]
    for a in range(len(I)-1):
        for c in range(len(I[0])-(not closed)):
            d=(c+1)%len(I[0])
            if (a,c) not in holes:M.quad(I[a][c],I[a][d],I[a+1][d],I[a+1][c],0)
    return M
def eye_holes(R):
    """a face helmet pushed up: the two openings for the eyes, cut out of the bowl, and the ridge of its nose between them"""
    P,F,role,pc,I=R;P=P.copy();th=np.arctan2(P[:,0],P[:,1]-CY);z0=EYE+.115;hole=lambda g:Polygon([(g*x*.13,z0+y) for x,y in((.09,-.006),(.2,.020),(.44,.022),(.62,.002),(.42,-.022),(.22,-.022))]);both=unary_union([hole(1),hole(-1)]);keep=[];add=[];N=[]
    for k,f in enumerate(F):
        a=np.c_[th[f]*.13,P[f,2]]
        if role[k]!=0 or abs(a[:,0]).max()>.2 or a[:,1].min()>z0+.03 or a[:,1].max()<z0-.03 or not (t:=Polygon(a)).is_valid or t.area<1e-9 or not t.intersects(both):keep.append(k);continue
        g=t.difference(both);M=np.c_[a,np.ones(3)].T
        for p in(g.geoms if hasattr(g,'geoms') else [g]):
            if p.area<1e-7:continue
            c=np.array(p.exterior.coords)[:-1];tri=mapbox_earcut.triangulate_float64(c,np.array([len(c)],dtype=np.uint32)).reshape(-1,3);X=np.linalg.solve(M,np.c_[c,np.ones(len(c))].T).T@P[f]
            for x in tri:
                q=X[x];s_=np.dot(np.cross(q[1]-q[0],q[2]-q[0]),np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]));m=len(P)+len(N);N+=list(q if s_>0 else q[::-1]);add.append(((m,m+1,m+2),pc[k]))
    if add:P=np.vstack([P,N]);F=np.vstack([F[keep],[t for t,_ in add]]);pc=np.r_[pc[keep],[c for _,c in add]];role=np.r_[role[keep],np.zeros(len(add),int)]
    R=P,F,role,pc,I;bowl=F[role==0];from_=lambda z:hit(P,bowl,np.array([[1e-4,CY,z]]),np.array([[0,1.,0]]))[0];zs=np.linspace(z0+.022,z0-.055,4);G=[];ok=True
    for z,h,w in zip(zs,(.0,.014,.018,.012),(.004,.007,.009,.011)):
        r=from_(z);ok&=bool(np.isfinite(r));G.append([[-w,CY+r-.004,z],[0,CY+r+h,z],[w,CY+r-.004,z]])
    if not ok:return R
    M=grid(G);Pn,Fn=np.array(M.P),np.array(M.F);T=Pn[Fn];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);Fn=Fn if n[:,1].sum()>0 else Fn[:,::-1];return joined(R,(Pn,Fn,np.full(len(Fn),4),np.zeros(len(Fn),int),dict(diag=np.array(sorted(M.diag)))))
def mask(fit,kind='face'):
    """a metal face over his own: the original's own face, nose and beard, moved with the helmet, and nowhere nearer to his skin than a few millimetres; open at the eyes"""
    R=fit.R;P=fit.face(R['P']);F=R['face'];ea=np.degrees(np.arctan2(EYES[1][:,0],EYES[1][:,1]-CY));A=D(np.array([0,5,min(ea.min()-2,13),ea.min()-.5,ea.max()+1.5,44,57.]));Zs=[FRZ+.022,EYE+.016,EYE-.016,NOSETIP[2]+.055,NOSETIP[2]+.025,NOSETIP[2],NOSETIP[2]-.022,MOUTHZ,MOUTHZ-.03,CHIN+.006]
    if kind=='beard':Zs+=[CHIN-.03]
    if kind=='mail':Zs=Zs[:6]+[NOSETIP[2]-.012]
    def r(a,z):
        u=np.array([[np.sin(a),np.cos(a),0]]);x=hit(P,F,np.array([0,CY,z]),u)[0];t,h=np.meshgrid(a+np.array([-.05,0,.05])*(a>.05),z+np.array([-.02,-.01,0,.01,.02]));y=np.nanmax(np.r_[0,across(BP,HEAD_F,np.c_[np.sin(t.ravel())*.1,np.cos(t.ravel())*.1+CY,np.clip(h.ravel(),CHIN+.006,9)])[1]]);y=y+.006 if z>CHIN else 0
        return max(np.nan_to_num(x),y) or .14
    G=np.array([[r(a,z) for a in A] for z in Zs])
    if kind!='mail':G[-1]=np.minimum(G[-1],G[-2])
    th=np.r_[-A[:0:-1],A];n=len(A)-1;R=[[[g[abs(j-n)]*np.sin(t),CY+g[abs(j-n)]*np.cos(t),z] for j,t in enumerate(th)] for g,z in zip(G,Zs)]
    M=grid(R,holes={(1,n+3),(1,n-4)});P,F=np.array(M.P),np.array(M.F);T=P[F];v=(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*(T.mean(1)-[0,CY,1.58])).sum();return P,F if v>0 else F[:,::-1],np.full(len(F),4),np.zeros(len(F),int),dict(diag=np.array(sorted(M.diag)))
MOUTHZ=(NOSETIP[2]+CHIN)/2-.005
def nose_guard(M,role,rim,n,Pn,Fn):
    S=dense(Pn,Fn,16);zt2,zb=S[:,2].max(),S[:,2].min();wd=lambda z:np.ptp(S[abs(S[:,2]-z)<.004][:,0])/2 if (abs(S[:,2]-z)<.004).any() else 0;modtip=nosetip(n);c=rim[0];z0=M.P[c][2];share=min(1.,(z0-zb)/max(z0-modtip,.01));line=lambda z:np.interp(-z,[-NOSETOP[2],-NOSEMID[2],-NOSETIP[2]],[NOSETOP[1],NOSEMID[1],NOSETIP[1]])
    r1,l1=rim[1],rim[-1];w=max(wd(min(zt2,z0)-.006)*1.6,.017);ids=[]
    for v in(r1,l1):                                                                # the rim gets a point where the guard begins
        a,b=M.P[c],M.P[v];x=M.pt(a+(b-a)*(w/abs(b[0]-a[0])));ids.append(x)
        for k,fa in enumerate(M.F):
            if c in fa and v in fa and M.G[k]==0 and role[k]==0:M.F[k]=tuple(x if y==v else y for y in fa);M.F.append(tuple(x if y==c else y for y in fa));M.G.append(0);role.append(0);break
    prev=[ids[0],c,ids[1]]
    for q in(.35,.7,1.):
        zz=z0-q*share*(z0-NOSETIP[2]);ww=max(wd(z0-q*(z0-zb)*.97)*1.6,.004);y=line(zz)+NOSE;cur=[M.pt([ww,y,zz]),M.pt([0,y+.004,zz-(.004 if q==1 else 0)]),M.pt([-ww,y,zz])]
        for a in(0,1):M.quad(prev[a+1],prev[a],cur[a],cur[a+1],0)
        role+=[2]*(len(M.F)-len(role));prev=cur
def curlier(R,tip,c0):
    """cartoon look for any curled tip: its middle line bends CURLY further over, a little more towards the end, and is LONGER times longer; every ring turns along with it"""
    C=np.vstack([c0,R.mean(1)*[0,1,1],tip]);d=np.diff(C,axis=0);th=np.unwrap(np.arctan2(d[:,1],d[:,2]));L=np.hypot(d[:,1],d[:,2]);u=np.cumsum(L)-L/2;ex=CURLY*np.sign(d[:,1].sum())*(u/L.sum())**1.2;t2=th+ex
    N=np.vstack([c0,c0+np.cumsum(np.c_[0*L,np.sin(t2)*L,np.cos(t2)*L]*LONGER,axis=0)]);O=[]
    for k,X in enumerate(R):
        a=(ex[k]+ex[k+1])/2;x=X-C[k+1];O.append(N[k+1]+np.c_[x[:,0],x[:,1]*np.cos(a)+x[:,2]*np.sin(a),-x[:,1]*np.sin(a)+x[:,2]*np.cos(a)])
    if DBG:print('  tip turns',np.degrees(th[-1]-th[0]).round(),'now',np.degrees(t2[-1]-t2[0]).round())
    return np.array(O),N[-1]
def nosetip(n):return float(base(np.array([[0,.257,FACE_MARKS[3]+landmarks(n)[0]-FACE_MARKS[0]]]),landmarks(n))[0,2])
