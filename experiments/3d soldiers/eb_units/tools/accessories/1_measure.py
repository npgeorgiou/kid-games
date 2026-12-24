"""Step 1: measures the user's own accessories and base body in his Blender file (rest pose) into ref.json."""
import bpy,json,os
bpy.ops.wm.open_mainfile(filepath=os.environ['ACC_BLEND'],use_scripts=False)
arm=bpy.data.objects['Armature']; print('arm',[list(map(lambda x:round(x,4),r)) for r in arm.matrix_world], arm.data.pose_position, bpy.context.scene.frame_current)
for b in arm.data.bones: print(b.name,b.parent and b.parent.name,[round(x,4) for x in arm.matrix_world@b.head_local],[round(x,3) for x in b.tail_local-b.head_local])
R={}
for o in bpy.data.objects:
  if o.type=='MESH' and (o.parent_type=='BONE' or 'BODY' in o.name):
    # rest-pose world: bone rest * parent inverse
    from mathutils import Matrix
    if o.parent_type=='BONE':
      b=arm.data.bones[o.parent_bone]; rest=arm.matrix_world@b.matrix_local@Matrix.Translation((0,b.length,0))@o.matrix_parent_inverse@o.matrix_basis
    else: rest=o.matrix_world
    vs=[list(rest@v.co) for v in o.data.vertices]
    R[o.name]=dict(bone=o.parent_bone,v=vs,raw=[list(v.co) for v in o.data.vertices],uv=[list(l.uv) for l in o.data.uv_layers[0].data] if o.data.uv_layers else [],loops=[l.vertex_index for l in o.data.loops],polys=[list(p.vertices) for p in o.data.polygons],mats=[m.name for m in o.data.materials if m],basis=[list(r) for r in o.matrix_basis])
    print(o.name,o.parent_bone,len(vs),[[round(f(v[i] for v in vs),2) for f in (min,max)] for i in range(3)],'users',[c.name for c in o.users_collection],'basis',[round(x,2) for x in o.matrix_basis.to_translation()],[round(x,2) for x in o.matrix_basis.to_euler()],[round(x,2) for x in o.matrix_basis.to_scale()])
json.dump(R,open(os.environ['ACC_WORK']+'/ref.json','w'))
