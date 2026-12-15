# Builds soldier_base.html and soldier_base_500.glb from the files written by make_base.py (in /tmp).
import numpy as np,base64,json,trimesh
b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
D={}
for t in (1920,1000,500,300):
    z=np.load(f'/tmp/low{t}.npz');D[(f'{t} triangles' if t<1920 else 'Original (1920 triangles)')]=dict(p=b(z['v']),i=b(z['f'].astype(np.uint16)),n=b(z['n']),tris=t)
    if t==500:trimesh.Trimesh(z['v'],z['f'],vertex_normals=z['n'],process=False).export('soldier_base_500.glb')
open('soldier_base.html','w').write(open('build/base_viewer_template.html').read().replace('__DATA__',json.dumps(D)))
