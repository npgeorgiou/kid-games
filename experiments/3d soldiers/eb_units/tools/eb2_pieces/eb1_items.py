"""EB1 pieces, exactly the unit maker's pool, named as the unit maker names them, with its cultures and units.
1. Helmets: each of the unit maker's helmets; its shape is his cut helmet of the same units (source/eb1_helmets_cut.blend, matched by units, a tie by the nearest box), else the unit maker's own moulded helmet.
2. Shields, torcs, weapons (with their EB1 kind as type) and quivers: the unit maker's own. EB1 scabbards hold their swords' hilts, so they are not among the pieces.
3. Writes source/eb1_id_map.json: the numbers the cut helmets had before (EB1 helmet 19) -> the unit maker names."""
from common import *
import bpy,json,pickle,re,numpy as np
D=json.load(open(EB+'/unit_maker/unit_data.json'))['objects']
KIND={'flat shield':'shield','curved shield':'shield','small shield':'shield','round shield':'shield','torc':'torc','quiver':'quiver'}
for k in ['sword','javelin','axe','bow','curved sword','spear','club','two-hander','pike']:KIND[k]='weapon'
arr=lambda o:(np.array(o['points'],float).reshape(-1,3),np.array(o['faces']).reshape(-1,3))
bpy.ops.wm.open_mainfile(filepath=EB+'/source/eb1_helmets_cut.blend')
CUT=[]
for o in sorted([o for o in bpy.data.objects if o.name.startswith('helmet ')],key=lambda o:int(o['number'])):
    me=o.data;P=np.array([o.matrix_world@v.co for v in me.vertices]);F=[]
    for p in me.polygons:
        v=list(p.vertices);F+=[[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)]
    CUT.append(dict(number=o['number'],name=o.name,units=o.name.split(' ',2)[2].rstrip(' +'),P=P,F=np.array(F)))
H=[o for o in D if o['kind']=='helmet'];take={}
for c in CUT:
    m=[o for o in H if o['units'].replace(', ',' + ').startswith(c['units'])]
    box=lambda P:np.r_[P.min(0),P.max(0)]
    take.setdefault(min(m,key=lambda o:np.abs(box(arr(o)[0])-box(c['P'])).sum() if o['name'] not in take else 9e9)['name'],c)
L=[];idmap={}
for o in D:
    k='helmet' if o['kind']=='helmet' else KIND.get(o['kind'])
    if not k:continue
    c=take.get(o['name']) if k=='helmet' else None
    P,F=(c['P'],c['F']) if c else arr(o)
    src=[dict(file='unit_maker/unit_data.json',object=o['name'],eb1_kind=o['kind'])]+([dict(file='source/eb1_helmets_cut.blend',object=c['name'])] if c else [])
    L.append(dict(id='EB1 '+o['name'],kind=k,wtype=o['kind'] if k=='weapon' else None,P=P,F=F,cultures=o['cultures'],units=o['units'],name=o['name'],src=src))
    if c:idmap['EB1 helmet %s'%c['number']]=L[-1]['id']
for p in L:
    if p['kind']!='helmet':idmap['EB1 %s %s'%(p['kind'],p['name'])]=p['id']
assert len(take)==len(CUT),'a cut helmet found no unit maker helmet'
pickle.dump(L,open(W+'eb1_items.pkl','wb'));json.dump(idmap,open(EB+'/source/eb1_id_map.json','w'),indent=0)
import collections;print(collections.Counter(p['kind'] for p in L),'helmets from his cut file',len(take),'moulded',[p['name'] for p in L if p['kind']=='helmet' and len(p['src'])==1])
