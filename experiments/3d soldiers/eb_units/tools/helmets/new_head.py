"""His head out of his Blender file, with his two eyes (blender/eyes.json): python3 new_head.py units.blend   (needs bpy). Then build all again."""
import bpy,json,os,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));NAME='BASE BODY.001'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1]));m=bpy.data.objects[NAME].data;m.calc_loop_triangles()
V=np.array([v.co for v in m.vertices],float);F=np.array([t.vertices for t in m.loop_triangles]);E=json.load(open(HERE+'/../../blender/eyes.json'))
def face(x,z):
    """the foremost point of his body at x, z"""
    hits=[]
    for t in F:
        M=np.vstack([V[t][:,[0,2]].T,np.ones(3)])
        if abs(np.linalg.det(M))>1e-12:
            w=np.linalg.solve(M,[x,z,1])
            if w.min()>-1e-6:hits.append(w@V[t])
    return max(hits,key=lambda p:p[1])
eyes=np.array([[face(s*E['side'],E['height'])]+[face(s*E['side']+E['radius']*np.sin(a),E['height']+E['radius']*np.cos(a)) for a in np.arange(16)*np.pi/8] for s in(-1,1)])
np.savez(HERE+'/data/newbody.npz',V=V,F=F,eyes=eyes);print(len(V),'points',len(F),'triangles, eyes at',eyes[:,0].round(3).tolist())
