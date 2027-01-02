"""Writes the merged EB2 pieces (merge.py) into a Blender file, in his frame (z up, face +y), at EB1 scale; every object says where it comes from."""
from common import *
import bpy,pickle,json,sys
E=pickle.load(open(W+'eb2_merged.pkl','rb'))
bpy.ops.wm.read_factory_settings(use_empty=True)
top=bpy.data.collections.new('EB2 pieces');bpy.context.scene.collection.children.link(top);C={}
for k in ['helmet','shield','torc','weapon','scabbard','quiver']:
    C[k]=bpy.data.collections.new('EB2 '+k+'s');top.children.link(C[k])
for t in ['sword','curved sword','two-hander','spear','pike','javelin','axe','club','bow']:
    C[t]=bpy.data.collections.new('EB2 '+t+'s');C['weapon'].children.link(C[t])
man=[]
for p in E['items']:
    P=p['P'][:,[0,2,1]];F=p['F']
    me=bpy.data.meshes.new(p['id']);me.from_pydata(P.tolist(),[],F[:,::-1].tolist());me.update()
    first=p['src'][0]['units'][0]['unit'];o=bpy.data.objects.new((p['id']+' '+first)[:63],me);C[p.get('wtype') or p['kind']].objects.link(o)
    o['game']='EB2';o['kind']=p['kind'];o['factions']=', '.join(p['factions']);o['cultures']=', '.join(p['cultures']);o['id']=p['id'];o['type']=p.get('wtype') or '';o['animation']=p.get('animation') or '';o['copies']=', '.join(p['copies'])
    o['units']=', '.join(dict.fromkeys(u['unit'] for s in p['src'] for u in s['units']))
    o['sources']=json.dumps(p['src'],ensure_ascii=False)
    for pol in me.polygons:pol.use_smooth=True
    o.hide_set(False)
    man.append(dict(id=p['id'],copies=p['copies'],object=o.name,game='EB2',kind=p['kind'],type=p.get('wtype'),animation=p.get('animation'),factions=p['factions'],cultures=p['cultures'],triangles=len(F),sources=p['src']))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-2])
json.dump(dict(about='EB2 pieces (helmets, shields, torcs, wielded weapons by type, empty scabbards, quivers) of the foot units, no slingers, exact copies merged (copies = the numbers merged in, their sources are in sources), at EB1 scale (x %.4f about the sole, in his frame z up, face +y). Shields of the Other factions are left out. sources = every mesh, group and variant that holds the piece, with the units that use that mesh and their homes; people = the unit\'s own culture (EB2 homes rule); cultures = its units\' people, or the faction\'s culture where they have none.'%E['scale'],items=man),open(sys.argv[-1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(man))
