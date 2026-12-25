"""Lists the weapons and shields held in the hands of all models and drops near-copies."""
import sys,os,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from cas import load
D=os.environ['ACC_MODELS']+'/'
# models that only give helmets: generals and a few spare foot soldiers; they come after the 147 foot units, whose numbers the other steps use
SPARE=['ebarabian_infantry_noble spearmen_stefan25_high.cas',
       'ebarabian_saba_general_stefan25_high.cas',
       'ebofficer_celtic_general_psycho_high.cas',
       'ebofficer_celtic_lesser_general_psycho_high.cas',
       'ebofficer_eastern_lesser_general_stefan25_high.cas',
       'ebofficer_getai_general_xprime_high.cas',
       'ebofficer_getai_lesser_general_xprime_high.cas',
       'ebofficer_greek_general_spw_high.cas',
       'ebofficer_hellenic_carthage_general_stefan25_high.cas',
       'ebofficer_hellenic_lesser_general_sor_high.cas',
       'ebofficer_lusitanian_general_aymar_high.cas',
       'ebofficer_lusitanian_lesser_general_high.cas',
       'ebofficer_pontos_hayasdan_general_xprime_high.cas',
       'ebofficer_rebel_general_rob_high.cas',
       'ebofficer_roman_early_general_prom_high.cas',
       'ebofficer_roman_lesser_general_prom_high.cas',
       'ebofficer_steppe_general_stefan25_high.cas']
_all={f.lower():f for f in os.listdir(D) if f.lower().endswith('.cas')}
FS=sorted(f for k,f in _all.items() if k not in SPARE)+[_all[k] for k in SPARE if k in _all];FOOT=len(FS)-sum(k in _all for k in SPARE)
def held():
    out=[]
    for i,f in enumerate(FS[:FOOT]):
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
