"""Step 7: writes the pieces that the user's own copy of the file does not have yet (torcs, pteryges, chest pieces, belt straps, extra
shoulder armour) to new_pieces.blend; 6_finish.py, run inside Blender, brings them into his file."""
import os
import bpy
WORK=os.environ['ACC_WORK']
bpy.ops.wm.open_mainfile(filepath=WORK+'/units.blend',use_scripts=False)
new={o for o in bpy.data.objects if o.get('later')}
for o in new:
    o['home'],o['bone']=o.users_collection[0].name,o.parent_bone
    keep=o.matrix_parent_inverse.copy();o.parent=None;o.matrix_parent_inverse=keep
bpy.data.libraries.write(WORK+'/new_pieces.blend',new,compress=True)
print('pieces',len(new))
