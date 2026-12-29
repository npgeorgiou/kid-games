"""The mod's original heads with their paint, and pictures of triangles. Everything runs in a work folder (env HELMET_WORK, default ~/helmet_work): it is made on first use from data/ and ../../source/helmet_originals.zip."""
import os,sys,re,ctypes,subprocess
import zipfile,shutil
HERE=os.path.dirname(os.path.abspath(__file__));UNITS=os.path.dirname(os.path.dirname(HERE));A=UNITS+'/tools/accessories';WORK=os.environ.get('HELMET_WORK',os.path.expanduser('~/helmet_work'))
if not os.path.exists(WORK+'/models_unit'):
    os.makedirs(WORK,exist_ok=True)
    for z in('foot_unit_models.zip','helmet_originals.zip'):
        with zipfile.ZipFile(UNITS+'/source/'+z) as q:
            for i in q.infolist():
                if i.is_dir():continue
                p=WORK+'/'+(i.filename if z.startswith('helmet') else 'models_unit/'+os.path.basename(i.filename));os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(q.read(i))
for f in os.listdir(HERE+'/data'):
    if f!='lines.json' and not (os.path.exists(WORK+'/'+f) and open(WORK+'/'+f,'rb').read()==open(HERE+'/data/'+f,'rb').read()):shutil.copy(HERE+'/data/'+f,WORK+'/'+f)      # what changed in data/ counts at once
if not os.path.exists(WORK+'/lines.json'):shutil.copy(HERE+'/data/lines.json',WORK+'/lines.json')
os.environ['ACC_MODELS']=WORK+'/models_unit';sys.path[:0]=[HERE,A];os.chdir(WORK)
import numpy as np,cv2
from PIL import Image
import helmet_edges as HE
from lib import FS,D
from cas import load
from comp import comps
src=open(A+'/4_helmets.py').read()
exec(src[src.index('def head(i)'):src.index('def region(i)')])
MOD_HEAD=lambda P:P*1.46+[0,.052,1.663-.735*1.46]
import json
NAMES={int(k):tuple(v) for k,v in json.load(open('names.json')).items()}                       # number: name, model, paint (made by which.py from the mod's tables)
def tex(n):return np.asarray(Image.open(NAMES[n][2]).convert('RGBA')).copy()
def original(n):
    P,F,U=head(NAMES[n][1]);return MOD_HEAD(P),F,U,tex(n)
R=open(A+'/look_helmets.py').read();R=R[R.index("RASTER = r'''")+13:];R=R[:R.index("'''")]
if not os.path.exists('r.so'):open('r.c','w').write(R);subprocess.run('gcc -O3 -shared -fPIC r.c -o r.so -lm',shell=True,check=True)
_C=ctypes.CDLL('./r.so');_p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def vn(P,F):
    k,i=np.unique(P.round(4),axis=0,return_inverse=True);i=i.ravel()[F];T=P[F];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N=np.zeros_like(k)
    for c in range(3):np.add.at(N,i[:,c],n)
    N=N[i];return N/(np.linalg.norm(N,axis=2,keepdims=True)+1e-12)
def soft(P,F,limit=55):
    """smooth shading like Blender's 'auto smooth': faces that meet at more than limit degrees keep a visible crease (the foot of a brim)"""
    k,i=np.unique(P.round(4),axis=0,return_inverse=True);I=i.ravel()[F];T=P[F];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);u=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12);by=[[] for _ in k];N=np.zeros((len(F),3,3));c=np.cos(np.radians(limit))
    for t,f in enumerate(I):
        for v in f:by[v].append(t)
    for t,f in enumerate(I):
        for a,v in enumerate(f):b=np.array(by[v]);b=b[u[b]@u[t]>c];N[t,a]=n[b].sum(0)
    return N/(np.linalg.norm(N,axis=2,keepdims=True)+1e-12)
def shot(items,yaw,pitch=5,S=300,w=.55,c=(0,.05,1.68),wire=0,ss=2):
    """items: points, triangles, uv, paint (or None), colour 0xRRGGBB per triangle or one, corner normals or None"""
    S*=ss;img=np.zeros((S,S,3),np.uint8);img[:]=205;Z=np.full((S,S),-1e9,np.float32);y,q=np.radians([yaw,pitch])
    d=np.array([np.sin(y)*np.cos(q),np.cos(y)*np.cos(q),np.sin(q)]);up=np.array([0,0,1.]);r=np.cross(up,d);r/=np.linalg.norm(r);u=np.cross(d,r);L=d*.75+u*.55+r*.35;L/=np.linalg.norm(L)
    for P,F,uv,paint,col,N in items:
        F=np.asarray(F);T=P[F];N=vn(P,F) if N is None else N
        g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])@d;sg=np.where(g<0,-1,1)[:,None]
        sh=(.35+.7*np.clip((N@L)*sg,0,1)).astype(np.float32).copy();Q=T-np.array(c)
        p=np.stack([S/2+Q@r*S/w,S/2-Q@u*S/w,Q@d*S/w],2).astype(np.float32).copy();fl=np.ascontiguousarray(np.broadcast_to(col,len(F)).astype(np.int32))
        k=np.ascontiguousarray(uv[F].astype(np.float32)) if uv is not None else np.zeros((len(F),3,2),np.float32);paint=None if paint is None else np.ascontiguousarray(paint)
        _C.raster(len(F),_p(p),_p(k),_p(sh),_p(fl),None if paint is None else _p(paint),0 if paint is None else paint.shape[1],0 if paint is None else paint.shape[0],_p(img),_p(Z),S)
        if wire:
            for t in range(len(F)):
                m=p[t].mean(0);xy=np.clip(m[:2].astype(int),0,S-1)
                if m[2]>=Z[xy[1],xy[0]]-S*.01:cv2.polylines(img,[np.round(p[t,:,:2]).astype(int)],True,(20,20,20),1,cv2.LINE_AA)
    return cv2.resize(img,(S//ss,S//ss),interpolation=cv2.INTER_AREA)[:,:,::-1]
