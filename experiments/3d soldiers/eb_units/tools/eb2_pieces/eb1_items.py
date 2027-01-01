"""EB1 pieces already imported: the 100 cut helmets of his file (world points), and the unit maker's shields, torcs and weapons; cultures from the unit maker's objects."""
from common import *
import bpy,json,pickle,re,numpy as np
D=json.load(open(EB+'/unit_maker/unit_data.json'))['objects']
KIND={'flat shield':'shield','curved shield':'shield','small shield':'shield','round shield':'shield','torc':'torc'}
for k in ['sword','javelin','axe','bow','curved sword','spear','club','two-hander','pike']:KIND[k]='weapon'
L=[]
UC={}
for o in sorted(D,key=lambda o:o['kind']!='helmet'):
    if o['kind']!='helmet' and any(u.strip() in UC for u in re.split(r' \+ |, ',o['units'])):continue
    for u in re.split(r' \+ |, ',o['units']):UC.setdefault(u.strip(),set()).update(o['cultures'])
def cult(units):
    out=set()
    for u in re.split(r' \+ |, ',units.rstrip(' +')):
        u=u.strip();out|=UC.get(u) or next((v for k,v in UC.items() if k.startswith(u) and len(u)>4),set())
    return sorted(out)
bpy.ops.wm.open_mainfile(filepath=EB+'/source/eb1_helmets_cut.blend')
for o in sorted([o for o in bpy.data.objects if o.name.startswith('helmet ')],key=lambda o:int(o['number'])):
    units=o.name.split(' ',2)[2]
    me=o.data;P=np.array([o.matrix_world@v.co for v in me.vertices]);F=[]
    for p in me.polygons:
        v=list(p.vertices);F+=[[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)]
    L.append(dict(id='EB1 helmet %s'%o['number'],kind='helmet',P=P,F=np.array(F),frame='his',cultures=cult(units),units=units,name=o.name,src=[dict(file='helmets - EB 1 cut off from models.blend',object=o.name)]))
for i,o in enumerate(D):
    k=KIND.get(o['kind'])
    if not k:continue
    P=np.array(o['points']).reshape(-1,3);F=np.array(o['faces']).reshape(-1,3)
    L.append(dict(id='EB1 %s %s'%(k,o['name']),kind=k,P=P,F=F,frame='his',cultures=o['cultures'],units=o['units'],name=o['name'],src=[dict(file='unit_maker/unit_data.json',object=o['name'],eb1_kind=o['kind'])]))
pickle.dump(L,open(W+'eb1_items.pkl','wb'))
import collections;print(collections.Counter(p['kind'] for p in L),'helmets without culture',[p['name'] for p in L if not p['cultures']])
