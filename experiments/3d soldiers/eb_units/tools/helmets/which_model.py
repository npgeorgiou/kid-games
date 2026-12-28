"""Which model and which paint each of the 105 helmets comes from, read from the mod's own tables -> which.json (name, model, all its paints). data/names.json was made from it: the first paint, except 3 Akontistai and 48 Herunautoz, whose first paint shows hair."""
import os,re,sys,json,collections
from originals import *
import paint,helmet_edges as HE
from lib import FS
src=open(A+'/paint.py').read();a=src.index('@functools.lru_cache(None)\ndef tables');b=src.index('def wearers')
s=src[a:b].replace("q = disk.get(k + '.dds') or disk.get(k)","q = p.strip()")
ns=dict(vars(paint));exec(s,ns);T=ns['tables']()
D=json.load(open(A+'/../../unit_maker/unit_data.json'));H=[o for o in D['objects'] if o['kind']=='helmet'];mine=sorted(set(HE.EDGE)|set(HE.PARTS));out={};used=set()
for n,h in enumerate(H):
    U=[u.strip() for u in re.split(r',\s*',h['units'])];best=[]
    for i in mine:
        for us,q in T.get(FS[i].lower(),[]):
            c=len(set(us)&set(U)); 
            if c:best.append((-c,i,q))
    best.sort();out[n]=(h['name'].split(' - ')[0],sorted({b[1] for b in best}),best[0][2] if best else None);used|=set(b[1] for b in best)
from scipy.spatial import cKDTree
R={}
for n,h in enumerate(H):
    ix=out[n][1];P=np.array(h['points']).reshape(-1,3)
    if len(ix)>1:
        c=[]
        for i in ix:
            Q=head(i)[0]*1.46+[0,.052,1.663-.735*1.46];q=P-P.mean(0);c.append(cKDTree(Q-Q.mean(0)).query(q)[0].mean()+abs(np.ptp(P,0)-np.ptp(Q,0)).sum()*.1)
        k=int(np.argmin(c));print(n,h['name'][:40],ix,np.round(c,4))
    else:k=0
    i=ix[k];U=set(re.split(r',\s*',h['units']));q=[q for us,q in T[FS[i].lower()] if set(us)&U];R[n]=(out[n][0],i,sorted(set(q)))
json.dump(R,open('which.json','w'));print(len(R),'helmets from',len({v[1] for v in R.values()}),'models')
