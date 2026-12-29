"""His head out of his Blender file, with his two painted eyes: python3 new_head.py units.blend   (needs bpy). Then build all again.
The eyes are only in the body's fabric picture (blender/bake_fabric.py): where they were painted on the first body, seen through the picture's coordinates, is where they are on this one."""
import bpy,json,os,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));NAME='BASE BODY.001'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(sys.argv[1]));m=bpy.data.objects[NAME].data;m.calc_loop_triangles()
V=np.array([v.co for v in m.vertices],float);F=np.array([t.vertices for t in m.loop_triangles]);W=np.array([d.uv for d in m.uv_layers['Fabric'].data])[np.array([t.loops for t in m.loop_triangles])]
D=json.load(open(HERE+'/../../unit_maker/unit_data.json'))['body'];P=np.array(D['points']).reshape(-1,3);T=np.array(D['faces']).reshape(-1,3);U=np.array(D['uv']).reshape(-1,3,2)
def within(a,b,c,p):
    d=(b-a)[0]*(c-a)[1]-(b-a)[1]*(c-a)[0]
    if abs(d)<1e-14:return None
    q=p-a;w=np.array([0,(q[0]*(c-a)[1]-q[1]*(c-a)[0])/d,((b-a)[0]*q[1]-(b-a)[1]*q[0])/d]);w[0]=1-w.sum();return w if w.min()>-1e-6 else None
def now(x,z):
    first=[(w@P[t][:,1],w@U[i]) for i,t in enumerate(T) for w in[within(*P[t][:,[0,2]],np.array([x,z]))] if w is not None];uv=max(first,key=lambda h:h[0])[1]
    return next(p for i,t in enumerate(F) for w in[within(*W[i],uv)] if w is not None for p in[w@V[t]] if p[2]>1.4)
E=np.array([[now(e,1.635)]+[now(e+.0173*np.sin(a),1.635+.0173*np.cos(a)) for a in np.arange(16)*np.pi/8] for e in(-.075,.075)])
np.savez(HERE+'/data/newbody.npz',V=V,F=F,eyes=E);print(len(V),'points',len(F),'triangles, eyes at',E[:,0].round(3).tolist())
