"""EB1 pieces: one pool with records.
1. Helmets: the 105 helmets of the EB1 models (tools/helmets/data/names.json: his number = its number + 1, the units, the model, the paint). The unit maker has all 105 in that order (the older cut: edges traced on the unrolled head, moulded to his first head); his file source/eb1_helmets_cut.blend has 100 of them cut again (not made, by his word: 29, 48, 49, 85, 104). Each helmet takes his cut if there is one, else the unit maker's; both are named in its sources. source/eb1_helmets.json keeps the table.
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
NAMES=json.load(open(EB+'/tools/helmets/data/names.json'))
bpy.ops.wm.open_mainfile(filepath=EB+'/source/eb1_helmets_cut.blend')
CUT={int(o['number']):o for o in bpy.data.objects if o.name.startswith('helmet ')}
table=[]
for i in range(len(NAMES)):
    n=i+1;units,model,paint=NAMES[str(i)];um=H[i];o=CUT.get(n)
    assert um['units'].replace(', ',' + ').split(' + 1 more')[0][:40]==units[:40],(n,units,um['units'])      # the unit maker keeps the originals' order
    if o:
        me=o.data;P=np.array([o.matrix_world@v.co for v in me.vertices]);F=[]
        for p in me.polygons:
            v=list(p.vertices);F+=[[v[0],v[i],v[i+1]] for i in range(1,len(v)-1)]
        F=np.array(F)
    else:P,F=arr(um)
    src=([dict(file='source/eb1_helmets_cut.blend',object=o.name)] if o else [])+[dict(file='unit_maker/unit_data.json',object=um['name']),dict(file='source/helmet_originals.zip',model=model,paint=paint)]
    L.append(dict(id='EB1 helmet %d'%n,kind='helmet',wtype=None,P=P,F=F,cultures=um['cultures'],units=units,name=(o.name if o else um['name']),src=src))
    table.append(dict(number=n,units=units,cultures=um['cultures'],eb1_model=model,eb1_paint=paint,cut_file=o.name if o else None,unit_maker=um['name'],shape='his cut' if o else 'unit maker'))
    if not o:idmap['EB1 '+um['name']]=L[-1]['id']
json.dump(table,open(EB+'/source/eb1_helmets.json','w'),indent=1,ensure_ascii=False)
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
