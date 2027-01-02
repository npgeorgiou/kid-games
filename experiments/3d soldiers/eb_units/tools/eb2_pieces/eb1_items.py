"""EB1 pieces: one pool with records.
1. Helmets, two sets cut from EB1 heads by different runs, both kept whole: his 100 (source/eb1_helmets_cut.blend, EB1 helmet 19 = his number; model and paint from tools/helmets/data/names.json) and the unit maker's 105 (cut by tools/accessories/4_helmets.py from the models of tools/accessories/lib.py, moulded to his first head; named as the unit maker names them). The two runs did not always take the same model for the same units (his 19, Celtic Officer + Sweboz General, is not the unit maker's helmet of those units, which has three rings on top), so none is dropped as a copy: he cuts the ones alike on the page. source/eb1_helmets.json keeps both lists.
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
NAMES=json.load(open(EB+'/tools/helmets/data/names.json'))
bpy.ops.wm.open_mainfile(filepath=EB+'/source/eb1_helmets_cut.blend')
CUT={int(o['number']):o for o in bpy.data.objects if o.name.startswith('helmet ')}
table=dict(his_cut=[],unit_maker=[])
for n,o in sorted(CUT.items()):
    units,model,paint=NAMES[str(n-1)]
    me=o.data;P=np.array([o.matrix_world@v.co for v in me.vertices]);F=[]
    for p in me.polygons:
        v=list(p.vertices);F+=[[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)]
    cul=sorted({c for h in H if h['units'].replace(', ',' + ').startswith(units[:40]) for c in h['cultures']})
    L.append(dict(id='EB1 helmet %d'%n,kind='helmet',wtype=None,P=P,F=np.array(F),cultures=cul,units=units,name=o.name,src=[dict(file='source/eb1_helmets_cut.blend',object=o.name),dict(file='source/helmet_originals.zip',model=model,paint=paint)]))
    table['his_cut'].append(dict(id=L[-1]['id'],units=units,cultures=cul,eb1_model=model,eb1_paint=paint,object=o.name))
for h in H:
    P,F=arr(h)
    L.append(dict(id='EB1 '+h['name'],kind='helmet',wtype=None,P=P,F=F,cultures=h['cultures'],units=h['units'],name=h['name'],src=[dict(file='unit_maker/unit_data.json',object=h['name'])]))
    table['unit_maker'].append(dict(id=L[-1]['id'],units=h['units'],cultures=h['cultures'],object=h['name'],made_by='tools/accessories/4_helmets.py'))
json.dump(table,open(EB+'/source/eb1_helmets.json','w'),indent=1,ensure_ascii=False)
for o in D:
    k=KIND.get(o['kind'])
    if not k:continue
    P,F=arr(o)
    L.append(dict(id='EB1 '+o['name'],kind=k,wtype=o['types'][0] if k=='weapon' else None,P=P,F=F,cultures=o['cultures'],units=o['units'],name=o['name'],src=[dict(file='unit_maker/unit_data.json',object=o['name'],eb1_kind=o['kind'])]))
    if k!='helmet':idmap['EB1 %s %s'%(k,o['name'])]=L[-1]['id']        # the first page named them by kind
for n,h in ((29,'Early Roman Standard Bearer - helmet 2'),(48,'Hellenic Standard Bearer - helmet 2'),(49,'Herunautoz + Cheruscii Swordsmen + Pictones Neitos - helmet 2'),(85,'Roman Standard Bearer - helmet 2'),(104,'Velites - helmet 2')):idmap['EB1 helmet %d'%n]='EB1 '+h      # the last page gave these unit maker helmets his numbers
UMH={'EB1 '+h['name'] for h in H}
for k,v in OLD.items():       # older names of the other pieces; helmet names are their own ids again
    if not re.fullmatch(r'EB1 helmet \d+',k) and k not in UMH and k not in idmap:idmap[k]=v
pickle.dump(L,open(W+'eb1_items.pkl','wb'));json.dump(idmap,open(EB+'/source/eb1_id_map.json','w'),indent=0)
import collections;print(collections.Counter(p['kind'] for p in L),'helmets without culture',[p['name'] for p in L if p['kind']=='helmet' and not p['cultures']])
