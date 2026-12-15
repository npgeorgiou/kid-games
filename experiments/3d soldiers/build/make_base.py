# Smooth chunky soldier base: one smooth union of simple solids (smin), marching cubes, decimation, normals from the field.
import numpy as np,trimesh,sys
from skimage import measure
import fast_simplification as fs
H=3.28
def smin(a,b,k):
    h=np.clip(0.5+0.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def cone(P,a,b,r1,r2):
    a=np.array(a);b=np.array(b);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1)
    q=a+t[:,None]*ab;return np.linalg.norm(P-q,axis=1)-(r1+(r2-r1)*t)
def ell(P,c,r):
    q=(P-np.array(c))/np.array(r);k0=np.linalg.norm(q,axis=1);k1=np.linalg.norm(q/np.array(r),axis=1)
    return k0*(k0-1)/np.maximum(k1,1e-6)
def field(P):
    P=P.copy();P[:,0]=np.abs(P[:,0])
    leg=cone(P,(.09,.30,0),(.09,.05,0),.078,.058)
    foot=ell(P,(.09,.04,-.03),(.06,.04,.10))
    hip=ell(P,(0,.37,0),(.145,.10,.11))
    torso=cone(P*np.array([1,1,1.1]),(0,.40,0),(0,.62,0),.15,.125)
    neck=cone(P,(0,.66,0),(0,.73,0),.045,.045)
    head=ell(P,(0,.855,0),(.135,.14,.13))
    arm=cone(P,(.15,.62,0),(.33,.38,0),.052,.042)
    hand=ell(P,(.34,.355,0),(.05,.058,.05))
    d=leg
    for s,k in((foot,.03),(hip,.05),(torso,.06),(neck,.025),(head,.025),(arm,.04),(hand,.04)):d=smin(d,s,k)
    return d
def grad(P,e=1e-3):
    g=np.zeros_like(P)
    for i in range(3):
        o=np.zeros(3);o[i]=e;g[:,i]=(field(P+o)-field(P-o))/(2*e)
    return g
if __name__=='__main__':
    pitch=0.006
    gx=np.arange(-.42,.42,pitch);gy=np.arange(-.02,1.0,pitch);gz=np.arange(-.22,.22,pitch)
    X,Y,Z=np.meshgrid(gx,gy,gz,indexing='ij');P=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1)
    F=field(P).reshape(X.shape)
    v,f,_,_=measure.marching_cubes(F,0,spacing=(pitch,)*3);v=v+np.array([gx[0],gy[0],gz[0]])
    m=trimesh.Trimesh(v,f);trimesh.smoothing.filter_taubin(m,iterations=10)
    print('field mesh',len(m.faces),'height',m.vertices[:,1].max()-m.vertices[:,1].min())
    for tri in (300,500,1000):
        vv,ff=fs.simplify(m.vertices.astype(np.float32),m.faces.astype(np.int32),target_reduction=1-tri/len(m.faces))
        vv=vv.astype(np.float64)
        for _ in range(3):
            d=field(vv);g=grad(vv);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9;vv=vv-d[:,None]*g
        n=grad(vv);n/=np.linalg.norm(n,axis=1,keepdims=True)
        vv=vv*H/ (m.vertices[:,1].max()-m.vertices[:,1].min()) ; vv[:,1]-=vv[:,1].min()
        print(tri,len(vv),len(ff))
        np.savez(f'/tmp/low{tri}.npz',v=vv.astype(np.float32),f=ff.astype(np.int32),n=n.astype(np.float32))
