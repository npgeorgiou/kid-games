# Takes the body from build/body_source.glb (one smooth shape with head), puts its feet on the ground at height 3.28, decimates, writes /tmp/low<N>.npz
import numpy as np,trimesh,fast_simplification as fs
m=trimesh.load('build/body_source.glb',force='mesh')
v=m.vertices.copy();lo,hi=v.min(0),v.max(0);s=3.28/(hi[1]-lo[1])
v=(v-np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]))*s
f=m.faces
def save(name,v,f):
    t=trimesh.Trimesh(v,f,process=False);np.savez(f'/tmp/low{name}.npz',v=t.vertices.astype(np.float32),f=t.faces.astype(np.int32),n=t.vertex_normals.astype(np.float32));print(name,len(v),len(f))
save(1920,v,f)
for tri in (1000,500,300):
    vv,ff=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=1-tri/len(f));save(tri,vv,ff)
