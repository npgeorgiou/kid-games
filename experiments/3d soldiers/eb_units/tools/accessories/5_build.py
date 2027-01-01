"""Step 5: adds the pieces to a copy of the user's Blender file, hidden, each attached to its bone; triangles marked 'second' (arrows, plumes) keep that mark as a face attribute."""
import os
import bpy,pickle,collections,sys,json,numpy as np
from mathutils import Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.environ['ACC_BLEND'],use_scripts=False)
print(bpy.app.version_string,bpy.data.version)
from lib import FS;from units import cultures,FACTION,CULTURES;from shape import stick
import re
import bmesh
for ob in bpy.data.objects:                                                       # his shields lose their spare javelins too: the unit maker puts the soldier's own behind the shield
    if ob.type=='MESH' and 'shield' in ob.name.lower():
        bm=bmesh.new();bm.from_mesh(ob.data);root={}
        find=lambda k:k if root.setdefault(k,k)==k else find(root[k])
        for v in bm.verts: root[find(v.index)]=find(('at',)+tuple(round(x,4) for x in v.co))
        for e in bm.edges: root[find(e.verts[0].index)]=find(e.verts[1].index)
        part=collections.defaultdict(list)
        for v in bm.verts: part[find(v.index)].append(v)
        gone=[v for vs in part.values() if stick([tuple(v.co) for v in vs]) for v in vs]
        if gone: bmesh.ops.delete(bm,geom=gone,context='VERTS');bm.to_mesh(ob.data);print('spare javelins off',ob.name,len(gone))
        bm.free()
FLIP=True
O=[o for f in('worn_fit','held','heads','pteryges','armour') for o in pickle.load(open(os.environ['ACC_WORK']+'/'+f+'.pkl','rb'))]
GAME={f.replace('ê','e') for f in FACTION}|{'rebels'}
def in_game(o):
    """Only the game's peoples: units without one of its cultures go, a standard keeps only the game's factions; a piece with nothing left goes."""
    o['units']=[u for u in o['units'] if set(cultures([u]))&{*CULTURES,'african'}]      # the African units' things stay, under no culture
    m=re.fullmatch(r'(.*) \((.*)\)',o.get('what',''))
    if m:
        of=[f for f in m[2].split(' and ') if f.replace('ê','e') in GAME]
        if not of: return False
        o['what']=f"{m[1]} ({' and '.join(of)})"
    o['cult']=[c for f,c in FACTION.items() if f.replace('ê','e') in o.get('what','').replace('ê','e')] or [c for c in cultures(o['units']) if c in CULTURES]     # a standard names its faction
    return bool(o['units'] and o['cult'])
O=[o for o in O if in_game(o)]
for o in O:
    if o.get('kind')=='swordC': o['cat']='curved sword'
arm=bpy.data.objects['Armature'];base=bpy.data.collections['base unit']
before={o.name:(o.parent_bone,[tuple(r) for r in o.matrix_basis]) for o in bpy.data.objects}
n=collections.Counter();vl=bpy.context.view_layer;new=[]
cat_std=lambda o:o['cat']=='standard'
def coll(name):
    c=bpy.data.collections.get(name)
    if not c: c=bpy.data.collections.new(name);base.children.link(c)
    return c
for o in sorted(O,key=lambda o:(o['cat'],o['cult'][0])):
    cat,cu=o['cat'],o['cult'][0] if len(o['cult'])<3 or 'mode' in o or cat_std(o) else 'common'
    k=cat.split(' left')[0].split(' right')[0]
    n[cat,cu]+=1
    nm=f"{cat} {cu} {n[cat,cu]:02d}"
    ok=[len(set(map(int,f)))==3 for f in o['F']];F=[tuple(int(x) for x in f[::-1]) for f,k in zip(o['F'],ok) if k]
    me=bpy.data.meshes.new(nm);me.from_pydata([tuple(map(float,p)) for p in o['P']],[],F)
    uv=me.uv_layers.new(name='UVMap')
    for l in me.loops: u,v=o['uv'][l.vertex_index];uv.data[l.index].uv=(float(u),float(1-v) if FLIP else float(v))
    if 'second' in o: me.attributes.new('second','BOOLEAN','FACE').data.foreach_set('value',[bool(x) for x,k in zip(o['second'],ok) if k])
    if 'side' in o: me.attributes.new('side','INT','FACE').data.foreach_set('value',[int(x) for x,k in zip(o['side'],ok) if k])      # a shield's outer (1) and inner (-1) side, its edge (3), boss (2) and grip (0)
    me.validate();me.update()
    ob=bpy.data.objects.new(nm,me);coll(o['coll']).objects.link(ob)
    b=arm.data.bones[o['bone']];ob.vertex_groups.new(name=o['bone']).add(list(range(len(me.vertices))),1.0,'REPLACE')
    ob.parent=arm;ob.parent_type='BONE';ob.parent_bone=o['bone']
    ob.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()
    ob['cultures']=', '.join(o['cult']);ob['eb_models']=', '.join(FS[i][:-4] for i in o['src'])
    if 'frame' in o: ob['frame']=[float(x) for x in np.ravel(o['frame'])]                                       # where a shield sits: its middle on the inner side, right, up, out
    if 'types' in o: ob['types']=', '.join(o['types'])
    ob['kind'],ob['units'],ob['what']=cat,', '.join(o['units']),o.get('what',cat)
    new.append(ob)
vl.update()
for ob in new: ob.hide_set(True);ob.hide_render=True
for k,v in before.items():
    o=bpy.data.objects[k];assert (o.parent_bone,[tuple(r) for r in o.matrix_basis])==v
print('added',len(new),'to',len({c.name for o in new for c in o.users_collection}),'collections; actions',len(bpy.data.actions),'objects',len(bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=os.environ['ACC_WORK']+'/units.blend',compress=True)
