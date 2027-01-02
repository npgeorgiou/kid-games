"""The EB1 helmets his 100 lack (data/more.json): his 29 48 49 85 104, and every helmet another paint of a model shows (plume, crest, horns, cheek guards, knob) or a model of none of his 100 carries. python3 more.py  (needs bpy) -> adds them to ../../source/eb1_helmets_cut.blend.
1. CUT, as is: cut.py's own triangles of the original (its data for his number `base`, with this helmet's model and paint), or, for a model cut.py has no data for, the cut of tools/accessories/4_helmets.py helmet() without its moulding. Nothing is moved, bent or redrawn.
2. SCALE and MOVE: one number and a shift. A helmet of a model of his numbers takes the scale and shift of his helmet `base` (the same head), read back from his file (Umeyama similarity fit, ICP). Any other: the original's eyes on his eyes, then the smallest scale (and forward shift) at which the metal covers his head above his eyes.
3. Each object keeps its number, units, cultures, model, paint and how it was made."""
import sys,os,json,pickle
from cut import *
from recognise import by_hand
from scipy.spatial import cKDTree
MORE=json.load(open(HERE+'/data/more.json'))
BLEND=UNITS+'/source/eb1_helmets_cut.blend'
def dense(P,F,k=6):
    A=P[F];w=np.array([(a,b,k-a-b) for a in range(k+1) for b in range(k+1-a)])/k;return np.einsum('wb,tbc->twc',w,A).reshape(-1,3)
def cut_helmets(h):
    """cut.py for his number h['base'], on this helmet's model and paint"""
    n=h['base']-1;u,m,q=NAMES[n];mi=[f.lower() for f in FS].index(h['model'].lower());NAMES[n]=(u,mi,h['paint']);pieces.cache_clear()
    try:
        L=pieces(n);P,F=own_faces(n);tail=bool(by_hand('tail',n))
        return [(np.asarray(P,float),np.asarray(F))]+[(np.asarray(p,float),np.asarray(f)) for p,f,r in L if r in(1,2,3) or r==4 and not tail]
    finally:NAMES[n]=(u,m,q);pieces.cache_clear()
def cut_accessories(h):
    """in a process of its own: 4_helmets.py shares modules with cut.py and gives other triangles after it has run"""
    import subprocess,tempfile
    with tempfile.TemporaryDirectory() as d:
        json.dump(h,open(d+'/h.json','w'));subprocess.run([sys.executable,os.path.abspath(HERE+'/more.py'),'--accessories',d+'/h.json',d+'/out.pkl'],check=True,stdout=subprocess.DEVNULL)
        return pickle.load(open(d+'/out.pkl','rb'))
def accessories_cut(h):
    """4_helmets.py helmet() for this model and paint, without on_head (the moulding); triangles wound outward as that step winds them"""
    src=open(A+'/4_helmets.py').read();ns={'__name__':'more','__file__':A+'/4_helmets.py'};exec(compile(src[:src.index("if __name__ == '__main__':")],'4_helmets.py','exec'),ns)
    mi=[f.lower() for f in FS].index(h['model'].lower());ns['shown']=lambda i,U,F:(h['units'].split(' + '),os.path.abspath(h['paint']))
    P,F,U,_,_=ns['helmet'](mi);P=ns['MOD_HEAD'](P);return [(P,ns['outward'](P,F))]
def fit(Q,P,F,rounds=40):
    """s, t with Q = s*X + t for X on the surface P,F (ICP with Umeyama's closed form, scale and shift only)"""
    T=cKDTree(dense(P,F,6));s,t=1.,np.zeros(3)
    for _ in range(rounds):
        _,k=T.query((Q-t)/s);Y=T.data[k];mq,my=Q.mean(0),Y.mean(0);s=np.sqrt(((Q-mq)**2).sum()/((Y-my)**2).sum());t=mq-s*my
    return s,t
def his_placement(n,mine):
    """scale and shift of his helmet n (from 1) on the original's head"""
    o=mine['helmet %03d'%n];Q=np.array([o.matrix_world@v.co for v in o.data.vertices]);P0,F0=original(n-1)[:2];return fit(Q,P0,F0)
def cover_placement(metal,eye_z,V,EZ):
    """V: his head's points, EZ: the height of his eyes (both from his file). Eyes on his eyes; the smallest scale (and forward shift) at which the metal lies outside his skin above his eyes, by directions from the middle of his head"""
    C=np.array([0,.057,1.66]);H=V[(V[:,2]>EZ+.02)&(np.linalg.norm(V-C,axis=1)<.3)];GAP=.004
    def bins(X):
        d=X-C;r=np.linalg.norm(d,axis=1);th=np.arccos(np.clip(d[:,2]/r,-1,1));ph=np.arctan2(d[:,1],d[:,0]);return np.minimum((th/np.pi*24).astype(int),23)*48+((ph+np.pi)/(2*np.pi)*48).astype(int)%48,r
    hb,hr=bins(H);HR={}
    for b,r in zip(hb,hr):HR[b]=max(HR.get(b,0),r)
    S=np.vstack([dense(p,f,6) for p,f in metal])
    def covers(s,t):
        b,r=bins(S*s+t);R={}
        for k,x in zip(b,r):R[k]=min(R.get(k,9),x)
        ks=[k for k in R if k in HR];return len(ks)>20 and all(R[k]>=HR[k]+GAP for k in ks)
    best=None
    for ty in np.linspace(-.05,.05,21):
        lo,hi=.8,1.8;t=lambda s:np.array([0,ty,EZ-s*eye_z])
        if not covers(hi,t(hi)):continue
        for _ in range(18):
            m=(lo+hi)/2;lo,hi=(lo,m) if covers(m,t(m)) else (m,hi)
        if best is None or hi<best[0]:best=(hi,t(hi))
    return best
if __name__=='__main__' and sys.argv[1:2]==['--accessories']:pickle.dump(accessories_cut(json.load(open(sys.argv[2]))),open(sys.argv[3],'wb'))
elif __name__=='__main__':
    import bpy
    bpy.ops.wm.open_mainfile(filepath=BLEND);mine={o.name[:10]:o for o in bpy.data.objects if o.name.startswith('helmet ')};col=bpy.data.collections['Helmets']
    pts=lambda n:np.array([bpy.data.objects[n].matrix_world@v.co for v in bpy.data.objects[n].data.vertices]);HEAD,EZ=pts('BASE BODY.001'),float(pts('eyes')[:,2].mean())
    EYES={int(k):v['eyes'] for k,v in json.load(open('marks.json')).items()};EYE=float(np.median(list(EYES.values())))
    for h in MORE:
        if 'helmet %03d'%h['number'] in mine:continue
        parts=cut_helmets(h) if h['cut']=='helmets' else cut_accessories(h)
        if h['base'] and 'helmet %03d'%h['base'] in mine:s,t=his_placement(h['base'],mine);how='scale and shift of his helmet %d'%h['base']
        else:
            e=EYES.get(h['base']-1,EYE) if h['base'] else EYE;s,t=cover_placement(parts[:1],e,HEAD,EZ);how='eyes on his eyes (%s), smallest scale that covers his head'%('marked' if h['base'] and h['base']-1 in EYES else 'median of the marked eyes')
        P=np.vstack([p for p,f in parts])*s+t;o=np.cumsum([0]+[len(p) for p,f in parts]);F=np.vstack([f+o[i] for i,(p,f) in enumerate(parts)])
        me=bpy.data.meshes.new('helmet %03d'%h['number']);me.from_pydata(P.tolist(),[],F.tolist());me.update()
        ob=bpy.data.objects.new('helmet %03d %s'%(h['number'],h['units'])[:63],me);col.objects.link(ob)
        ob['number']=str(h['number']);ob['units']=h['units'];ob['cultures']=', '.join(h['cultures']);ob['model']=h['model'];ob['paint']=h['paint'];ob['cut']='tools/helmets/cut.py (data of his %d)'%h['base'] if h['cut']=='helmets' else 'tools/accessories/4_helmets.py helmet(), not moulded';ob['placed']=how;ob['scale']=round(float(s),4)
        print(h['number'],h['units'][:40],len(F),'triangles, scale %.3f'%s,flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND,compress=True)
