"""Blender (run with: blender -b in.blend -P remove_pelvis_lift.py -- out.blend).
The EB walk lifts bone_pelvis by 0.9 on every key except frame 0 (the rest pose). Subtract 0.9 from
those keys and keep frame 0 at 0.0, so the mesh stays on the floor between rest pose and animation."""
import sys, bpy
out = sys.argv[sys.argv.index("--") + 1]
action = bpy.data.objects["Armature"].animation_data.action
for layer in action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fc in bag.fcurves:
                if fc.data_path != 'pose.bones["bone_pelvis"].location' or fc.array_index != 1:
                    continue
                for k in fc.keyframe_points:
                    if k.co[0] == 0:
                        continue
                    k.co[1] -= 0.9; k.handle_left[1] -= 0.9; k.handle_right[1] -= 0.9
                fc.update()
bpy.ops.wm.save_as_mainfile(filepath=out)
