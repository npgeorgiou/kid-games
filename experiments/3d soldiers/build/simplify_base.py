import numpy as np,trimesh,scipy.ndimage as ndi,scipy.sparse as sp
from skimage import measure
import fast_simplification as fs
sc=trimesh.load('cartoon_base_mesh.glb')
name=[k for k in sc.geometry if k.startswith('Body')][0]
T=sc.graph.get(sc.graph.nodes_geometry[[sc.graph[n][1] for n in sc.graph.nodes_geometry].index(name)])[0]
m=sc.geometry[name].copy();m.apply_transform(T);m.merge_vertices(digits_vertex=5)
V=m.vertices.copy();F=m.faces.copy()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# thinner arms: scale about the arm axis
ARM=0.6
for s in (1,-1):
    a=np.array([s*0.8,2.62,0.0]);b=np.array([s*1.75,1.74,0.0]);ab=b-a
    P=V-a;t=(P@ab)/(ab@ab);q=a+np.outer(np.clip(t,0,1),ab);d=np.linalg.norm(V-q,axis=1)
    w=ss(0.0,0.3,t)*(1-ss(0.5,0.75,d))*(s*V[:,0]>0);f=1-(1-ARM)*w
    V=np.where((w>0)[:,None],q+(V-q)*f[:,None],V)
m=trimesh.Trimesh(V,F,process=False)
pitch=0.025
vox=m.voxelized(pitch).fill()
M=vox.matrix.astype(np.float32);org=vox.transform[:3,3]  # voxel (i,j,k) centre = org + pitch*(i,j,k)
pad=12;M=np.pad(M,pad);org=org-pad*pitch
gx=org[0]+pitch*np.arange(M.shape[0]);gy=org[1]+pitch*np.arange(M.shape[1])
X,Y=np.meshgrid(gx,gy,indexing='ij')
def blur(s):return ndi.gaussian_filter(M,s/pitch)
base=blur(0.05)
head=ss(2.75,2.9,Y)[:,:,None];hand=(ss(1.5,1.7,np.abs(X))*(Y<2.4))[:,:,None];foot=(1-ss(0.3,0.45,Y))[:,:,None]
fld=base+(blur(0.12)-base)*head+(blur(0.06)-base)*foot
Z=gz=org[2]+pitch*np.arange(M.shape[2]);Zg=Z[None,None,:]
cutx=(np.abs(X)>1.66)[:,:,None]&(Y<2.3)[:,:,None]
fld=np.where(cutx,0,fld)
fld=np.where((Y<0.27)[:,:,None],0,fld)
for sg in (1,-1):
    a=np.array([sg*1.5,1.93,0.0]);b=np.array([sg*2.05,1.45,0.0]);ab=b-a
    PX=X[:,:,None]-a[0];PY=Y[:,:,None]-a[1];PZ=Zg-a[2]
    t=np.clip((PX*ab[0]+PY*ab[1])/(ab@ab),0,1);d=np.sqrt((PX-ab[0]*t)**2+(PY-ab[1]*t)**2+PZ**2)
    r=0.17-0.07*t;cap=np.clip(0.5+(r-d)/(pitch*2),0,1)
    fld=np.maximum(fld,cap)
for sg in (1,-1):
    a=np.array([sg*0.42,0.3,-0.27]);b=np.array([sg*0.42,0.2,-0.45]);ab=b-a
    PX=X[:,:,None]-a[0];PY=Y[:,:,None]-a[1];PZ=Zg-a[2]
    t=np.clip((PX*ab[0]+PY*ab[1]+PZ*ab[2])/(ab@ab),0,1);d=np.sqrt((PX-ab[0]*t)**2+(PY-ab[1]*t)**2+(PZ-ab[2]*t)**2)
    cap=np.clip(0.5+(0.17-d)/(pitch*2),0,1);cap=np.where((Y<0.06)[:,:,None],0,cap);fld=np.maximum(fld,cap)
fld=ndi.gaussian_filter(fld,2.0)
vv,ff,_,_=measure.marching_cubes(fld,0.5,spacing=(pitch,pitch,pitch))
vv=vv+org
mm=trimesh.Trimesh(vv,ff,process=True)
trimesh.smoothing.filter_taubin(mm,iterations=30)
print('remeshed',len(mm.vertices),len(mm.faces),'bounds',mm.vertices.min(0).round(2),mm.vertices.max(0).round(2))
mm.export('/tmp/cleaned.glb')
for tri in (300,500,1000):
    v,f=fs.simplify(mm.vertices.astype(np.float32),mm.faces.astype(np.int32),target_reduction=1-tri/len(mm.faces))
    print(tri,len(v),len(f));trimesh.Trimesh(v,f,process=False).export(f'/tmp/low{tri}.glb');np.savez(f'/tmp/low{tri}.npz',v=v,f=f)

np.savez('/tmp/raw.npz',v=m.vertices.astype(np.float32),f=m.faces.astype(np.int32))
