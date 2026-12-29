"""Builds the helmets: python3 build.py [numbers, counted from 0] -> c<number>.npz in the work folder.
P points, F triangles, role (0 bowl with peak and guard, 1 cheek guards, 2 nose guard and mask, 3 what takes the second colour, 4 combs, knobs and holders), pc = which part, sec = second colour, diag = the diagonals of the squares."""
from standing import *
def both(V,Q):
    """a part of his left side and its mirror image"""
    n=len(V);return np.vstack([V,V*[-1,1,1]]),list(Q)+[tuple(x+n for x in(q[::-1] if q[2]!=q[3] else (q[2],q[1],q[0],q[0]))) for q in Q]
def helmet(n):
    """[(points, squares, role)]"""
    h=Helmet(n)
    if by_hand('skin',n):return h,hide(h)
    L=[(*h.mesh(),0)]
    for f,role in((cheek,1),(nose_guard,2),(mask,2)):
        r=f(h)
        if r:L.append((*(both(*r)),role))
    return h,L+stand(h)
def segments(*L):
    """lines as pairs of points"""
    return np.vstack([np.stack([l[:-1],l[1:]],1).reshape(-1,3) for l in L if len(l)>1])
def face_lines(P,F,z,eye,ear):
    """eyes, nose, mouth, chin and ears as marks on a head, with the lines between them. z: heights; eye: how far the eyes are from the middle; ear: (forwards, height) of its middle"""
    def on(x,h):
        r=hit(P,F,np.array([[1e-4+x,CY,h+1e-5]]),np.array([[0,1.,0]]))[0];return np.array([x,CY+np.nan_to_num(r,nan=.15)+.004,h])
    side=lambda s,y,h:np.array([s*(np.nan_to_num(hit(P,F,np.array([[1e-4,y,h+1e-5]]),np.array([[1.,0,0]]))[0],nan=.125)+.005),y,h]);cross=lambda c,u,v,r:[np.array([c-r*u,c+r*u]),np.array([c-r*v,c+r*v])];X,Y,Z=np.eye(3);nose,mouth,chin=[on(0,z[k]) for k in('nose','mouth','chin')];L=[[nose,mouth],[mouth,chin],[on(-.03,z['mouth']),mouth],[mouth,on(.03,z['mouth'])]]+cross(nose,X,Z,.008)+cross(chin,X,Z,.008)
    for s in(-1,1):
        e=on(s*eye,z['eyes']);a=side(s,*ear);t=np.linspace(0,2*np.pi,13);L+=cross(e,X,Z,.012)+[[e,nose],[e,side(s,(e[1]+a[1])/2,(e[2]+a[2])/2),a],[side(s,ear[0]+.022*np.sin(q),ear[1]+.038*np.cos(q)) for q in t]]
    return segments([on(-eye,z['eyes']),nose],*[np.array(l) for l in L])
def rim_of(P,F):
    """the outline of a sheet"""
    e={}
    for t in F:
        for a,c in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):e.setdefault(tuple(sorted((a,c))),[]).append(1)
    q=np.array([k for k,v in e.items() if len(v)==1]);return P[q].reshape(-1,3) if len(q) else np.zeros((0,3))
def marks(h,L):
    """the marks of both models: (face lines, edge lines) of the original in its own place, and of ours"""
    m=MARKS[h.n];P0,F0,_,_=original(h.n);pl=h.place;two=lambda l:[l,l*[-1,1,1]];out_=lambda l,d=.003:l+np.c_[l[:,:2]-[0,CY],0*l[:,0]]*d/.14
    f0=face_lines(P0,F0,m,.045,m.get('ear',[.0657,m['eyes']-.042]));f1=face_lines(BP,HEAD_F,dict(eyes=EYE,nose=NOSE_BASE,mouth=LIPS,chin=CHIN),EYES[1][0,0],(np.mean(EAR['y']),np.mean(EAR['z'])))
    e0=[*two(out_(h.mark0))];e1=[*two(out_(h.rows()[2]))];c0=[rim_of(p,f) for p,f,q in recog_(h.n)['out'] if q==1]+[rim_of(P0,recog.parts(P0,F0)[k]) for k in[by_hand('mask part',h.n)] if k is not None];c1=[rim_of(V,tris(Q)) for V,Q,q in L if q in(1,2)];mid=[np.array([h.place.leaning(r[0]) for r in h.R]+[h.place.leaning(h.top)]+[h.place.leaning(r[-1]) for r in h.R[::-1]])*1.0+[0,0,.002]];e0.append(h.middle0+[0,0,.002]);e1+=mid
    if h.n in METAL and h.n not in by_hand('crest across',h.n,True):e0.append(np.c_[0*METAL[h.n][0][:,0]+.03,METAL[h.n][0]]);V=next(V for V,Q,q in L[::-1] if q==4);e1.append(V[2::4])
    return f0,np.vstack([segments(*e0),*c0]),f1,np.vstack([segments(*e1),*c1])
def save(n):
    h,L=helmet(n);P=[];F=[];role=[];pc=[];diag=set();o=0
    for k,(V,Q,q) in enumerate(L):
        Q=[tuple(int(x) for x in t) if len(t)==4 else(*map(int,t),int(t[-1])) for t in Q];t=tri(np.array(Q));P.append(V);F.append(t+o);role+=[q]*len(t);pc+=[k]*len(t);diag|={tuple(sorted((t_[0]+o,t_[2]+o))) for t_ in Q if len(set(t_))==4};o+=len(V)
    role=np.array(role);m=marks(h,L) if hasattr(h,'rim') else [np.zeros((0,3))]*4;np.savez(f'c{n}.npz',size=h.place.size,my=h.place.my,m0=m[0],m1=m[1],m2=m[2],m3=m[3],P=np.vstack(P),F=np.vstack(F),role=role,pc=np.array(pc),sec=role==3,diag=np.array(sorted(diag)));return h,len(role)
if __name__=='__main__':
    for n in [int(x) for x in sys.argv[1:]]:
        try:h,k=save(n);print(n+1,NAMES[n][0][:24],'triangles',k,flush=True)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__)[-1];print('FAIL',n+1,NAMES[n][0][:20],repr(e)[:90],t.filename[-12:],t.lineno,flush=True)
