# Takes the body from build/body_source.glb, copies its better side onto the other so both sides match, rebuilds it as one
# clean smooth shape (voxel fill, smoothing, marching cubes), decimates, writes /tmp/low<N>.npz. Height 3.28, feet on the ground.
import numpy as np,trimesh,scipy.ndimage as ndi,fast_simplification as fs
from skimage import measure
m=trimesh.load('build/body_source.glb',force='mesh')
v=m.vertices.copy();lo,hi=v.min(0),v.max(0);v=(v-[0,lo[1],0])*3.28/(hi[1]-lo[1])
leg=v[v[:,1]<0.3];v[:,0]-=(leg[:,0].min()+leg[:,0].max())/2
side=1 if v[:,0].max()>-v[:,0].min() else -1          # the side with the longer arm
pitch=0.03;vox=trimesh.Trimesh(v,m.faces,process=False).voxelized(pitch).fill()
gx=np.arange(0,2.0,pitch);gy=np.arange(-0.1,3.5,pitch);gz=np.arange(-1.0,1.0,pitch)
X,Y,Z=np.meshgrid(gx,gy,gz,indexing='ij');P=np.stack([side*X.ravel(),Y.ravel(),Z.ravel()],1)
half=vox.is_filled(P).reshape(X.shape).astype(np.float32)
F=np.concatenate([half[:0:-1],half],0)                 # mirror about x=0
F=ndi.gaussian_filter(np.pad(F,3),2.0)[3:-3,3:-3,3:-3]
vv,ff,_,_=measure.marching_cubes(F,0.5,spacing=(pitch,)*3)
vv=vv+[-(len(gx)-1)*pitch,gy[0],gz[0]]
t=trimesh.Trimesh(vv,ff[:,::-1]);trimesh.smoothing.filter_taubin(t,iterations=20)
t.vertices[:,1]-=t.vertices[:,1].min();t.vertices*=3.28/t.vertices[:,1].max()
def save(name,vs,fs_):
    q=trimesh.Trimesh(vs,fs_,process=False);np.savez(f'/tmp/low{name}.npz',v=q.vertices.astype(np.float32),f=q.faces.astype(np.int32),n=q.vertex_normals.astype(np.float32));print(name,len(vs),len(fs_))
for tri in (300,200,120):
    a,b=fs.simplify(t.vertices.astype(np.float32),t.faces.astype(np.int32),target_reduction=1-tri/len(t.faces));save(tri,a,b)
