"""Lists the weapons and shields held in the hands of all models and drops near-copies."""
import sys,os,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from cas import load
D=os.environ['ACC_MODELS']+'/'
FS=sorted(f for f in os.listdir(D) if f.lower().endswith('.cas'))
def held():
    out=[]
    for i,f in enumerate(FS):
        m=load(D+f);k=m.w[7][1]/.659
        for j,o in enumerate(m.meshes):
            if o.rigid is None or m.names[o.rigid] not in('bone_Rhand','bone_Lhand','bone_Lelbow') or 'racelet' in o.name: continue
            P=(np.array(o.p)[:,[0,2,1]]-np.array(m.w[o.rigid])[[0,2,1]])/k
            out.append(dict(i=i,j=j,f=f,name=o.name,bone=m.names[o.rigid],P=P,F=np.array(o.f),uv=np.array(o.uv)))
    return out
def sig(h): return len(h['F']),np.ptp(h['P'],0)
def dedupe(hs,tol=.035,rel=.05):
    keep=[]
    for h in hs:
        n,d=sig(h);dup=None
        for g in keep:
            if g['bone'][-5:]!=h['bone'][-5:]: continue
            n2,d2=g['sg']
            if n==n2 and np.all(np.abs(d-d2)<np.maximum(tol*.5,rel*np.maximum(d,d2))):
                a=np.sort(np.round(h['P']-h['P'].mean(0),3),0);b=np.sort(np.round(g['P']-g['P'].mean(0),3),0)
                if len(a)==len(b) and np.abs(a-b).max()<tol: dup=g;break
        if dup: dup['src'].append(h['i']);dup['worn'].append((h['i'],h['uv'],h['F']))
        else: h['sg']=(n,d);h['src']=[h['i']];h['worn']=[(h['i'],h['uv'],h['F'])];keep.append(h)
    return keep
def cult(i):
    """Culture of model number i; None = one the game does not have."""
    f=FS[i][2:]
    for a,b in(('officer_carthaginian','carthaginian'),('officer_celtic','celtic'),('officer_dracones','thracian'),('officer_hellenic','hellenic'),('officer_officer_germanic','germanic'),('officer_roman','italic'),('african_infantry_ethiopioi','celtic'),('arabian_infantry_modarrain','celtic'),('african_infantry_n','carthaginian'),('african_infantry_maures','carthaginian'),('model_african','carthaginian'),('african',None),('arabian',None),('carthage','carthaginian'),('celtic','celtic'),('goidilic','celtic'),('dacian','thracian'),('eastern','eastern'),('germanic','germanic'),('hellen','hellenic'),('iberian','iberian'),('italic','italic'),('roman','italic'),('steppe',None)):
        if f.startswith(a): return b
