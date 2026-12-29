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
def save(n):
    h,L=helmet(n);P=[];F=[];role=[];pc=[];diag=set();o=0
    for k,(V,Q,q) in enumerate(L):
        Q=[tuple(int(x) for x in t) if len(t)==4 else(*map(int,t),int(t[-1])) for t in Q];t=tri(np.array(Q));P.append(V);F.append(t+o);role+=[q]*len(t);pc+=[k]*len(t);diag|={tuple(sorted((t_[0]+o,t_[2]+o))) for t_ in Q if len(set(t_))==4};o+=len(V)
    role=np.array(role);np.savez(f'c{n}.npz',P=np.vstack(P),F=np.vstack(F),role=role,pc=np.array(pc),sec=role==3,diag=np.array(sorted(diag)));return h,len(role)
if __name__=='__main__':
    for n in [int(x) for x in sys.argv[1:]]:
        try:h,k=save(n);print(n+1,NAMES[n][0][:24],'triangles',k,flush=True)
        except Exception as e:
            import traceback;t=traceback.extract_tb(e.__traceback__)[-1];print('FAIL',n+1,NAMES[n][0][:20],repr(e)[:90],t.filename[-12:],t.lineno,flush=True)
