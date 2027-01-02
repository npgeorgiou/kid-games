"""EB1 pieces.
1. Helmets: his 100 helmets cut off the EB1 models (source/eb1_helmets_cut.blend), named by their number there (EB1 helmet 19); cultures from the unit maker's helmet of the same units. The unit maker's own helmets are moulded and named otherwise: which cut helmets it lacks is open (he says helmet 19).
2. Shields, torcs, weapons (with the animation type of the unit maker), scabbards and quivers: the unit maker's own, named as it names them.
3. Writes source/eb1_id_map.json: names used for EB1 pieces before -> the names now."""
from common import *
import os,bpy,json,pickle,re,numpy as np
D=json.load(open(EB+'/unit_maker/unit_data.json'))['objects']
KIND={'flat shield':'shield','curved shield':'shield','small shield':'shield','round shield':'shield','torc':'torc','quiver':'quiver','scabbard':'scabbard'}
for k in ['sword','javelin','axe','bow','curved sword','spear','club','two-hander','pike']:KIND[k]='weapon'
arr=lambda o:(np.array(o['points'],float).reshape(-1,3),np.array(o['faces']).reshape(-1,3))
H=[o for o in D if o['kind']=='helmet'];L=[];idmap={}
OLD=json.load(open(EB+'/source/eb1_id_map.json')) if os.path.exists(EB+'/source/eb1_id_map.json') else {}
back={v:k for k,v in OLD.items() if re.fullmatch(r'EB1 helmet \d+',k)}      # the last page named the cut helmets after the unit maker's
bpy.ops.wm.open_mainfile(filepath=EB+'/source/eb1_helmets_cut.blend')
for o in sorted([o for o in bpy.data.objects if o.name.startswith('helmet ')],key=lambda o:int(o['number'])):
    me=o.data;P=np.array([o.matrix_world@v.co for v in me.vertices]);F=[]
    for p in me.polygons:
        v=list(p.vertices);F+=[[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)]
    units=o.name.split(' ',2)[2].rstrip(' +');m=[h for h in H if h['units'].replace(', ',' + ').startswith(units)]
    L.append(dict(id='EB1 helmet %d'%int(o['number']),kind='helmet',wtype=None,P=P,F=np.array(F),cultures=sorted({c for h in m for c in h['cultures']}),units=units,name=o.name,src=[dict(file='source/eb1_helmets_cut.blend',object=o.name)]))
for o in D:
    k=KIND.get(o['kind'])
    if not k:continue
    P,F=arr(o)
    L.append(dict(id='EB1 '+o['name'],kind=k,wtype=o['types'][0] if k=='weapon' else None,P=P,F=F,cultures=o['cultures'],units=o['units'],name=o['name'],src=[dict(file='unit_maker/unit_data.json',object=o['name'],eb1_kind=o['kind'])]))
    if k!='helmet':idmap['EB1 %s %s'%(k,o['name'])]=L[-1]['id']        # the first page named them by kind
for name,old in back.items():idmap[name]=old
for k,v in OLD.items():
    if not re.fullmatch(r'EB1 helmet \d+',k) and k not in idmap:idmap[k]=v
pickle.dump(L,open(W+'eb1_items.pkl','wb'));json.dump(idmap,open(EB+'/source/eb1_id_map.json','w'),indent=0)
import collections;print(collections.Counter(p['kind'] for p in L),'helmets without culture',[p['name'] for p in L if p['kind']=='helmet' and not p['cultures']])
