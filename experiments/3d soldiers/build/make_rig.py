# Builds soldier_rig.html: the Bad North body (build/body_source.glb) set on the ground facing -z, plus phalanx_all.glb (skeleton, shield, spear, 15 clips).
import base64,json,numpy as np,trimesh
m=trimesh.load('body_source.glb',force='mesh');v=m.vertices.copy()
s=1.5/(v[:,1].max()-v[:,1].min())
v=np.stack([-(v[:,0]+0.27),v[:,1]-v[:,1].min(),-(v[:,2]-0.2)],1)*s;v[:,1]-=0.55
body=json.dumps(dict(p=[round(float(x),4) for x in v.ravel()],i=[int(x) for x in m.faces.ravel()]))
g=base64.b64encode(open('../phalanx_all.glb','rb').read()).decode()
open('../soldier_rig.html','w').write(open('soldier_rig_template.html').read().replace('__GLB__',g).replace('__BODY__',body))
