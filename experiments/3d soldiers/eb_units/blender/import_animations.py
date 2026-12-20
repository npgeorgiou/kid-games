import bpy
import os
import math

# 1. SET YOUR FOLDER PATH HERE
ANIM_FOLDER = r"C:\Users\W34088\Desktop\test auto import animations"
TARGET_ARMATURE_NAME = "Armature"
TRACK_NAME = "All_Animations"

target_arm = bpy.data.objects.get(TARGET_ARMATURE_NAME)
if not target_arm:
    raise ValueError(f"Armature '{TARGET_ARMATURE_NAME}' not found.")

if not target_arm.animation_data:
    target_arm.animation_data_create()

# Clear any active action so NLA tracks play cleanly
target_arm.animation_data.use_tweak_mode = False
target_arm.animation_data.action = None

# Get or create the single sequential NLA track
track = target_arm.animation_data.nla_tracks.get(TRACK_NAME)
if not track:
    track = target_arm.animation_data.nla_tracks.new()
    track.name = TRACK_NAME

# Start cleanly after any existing strips using math.ceil + 1 frame buffer
next_frame = math.ceil(max((s.frame_end for s in track.strips), default=-1)) + 1

for filename in sorted(os.listdir(ANIM_FOLDER)):
    if not filename.lower().endswith((".glb", ".gltf")):
        continue

    base_name = os.path.splitext(filename)[0]
    filepath = os.path.join(ANIM_FOLDER, filename)

    old_objs = set(bpy.data.objects)
    old_actions = set(bpy.data.actions)

    bpy.ops.import_scene.gltf(filepath=filepath)

    new_objs = set(bpy.data.objects) - old_objs
    new_actions = sorted(set(bpy.data.actions) - old_actions, key=lambda a: a.name)

    for idx, act in enumerate(new_actions):
        if not (act.slots or act.fcurves):
            continue

        clip_name = base_name if len(new_actions) == 1 else f"{base_name}_{idx + 1}"
        act.name = clip_name
        act.use_fake_user = True

        # Strip .location curves so proportions and floor height stay intact
        if hasattr(act, "layers"):
            for layer in act.layers:
                for layer_strip in layer.strips:
                    for bag in layer_strip.channelbags:
                        for fc in [f for f in bag.fcurves if f.data_path.endswith(".location")]:
                            bag.fcurves.remove(fc)
        else:
            for fc in [f for f in act.fcurves if f.data_path.endswith(".location")]:
                act.fcurves.remove(fc)

        # Place strip sequentially with zero overlap
        nla_strip = track.strips.new(clip_name, next_frame, act)
        nla_strip.name = clip_name

        # Bind Blender 5.x Action Slot to the strip
        if hasattr(act, "slots") and len(act.slots) > 0:
            slot = act.slots[0]
            slot.name_display = clip_name
            if hasattr(nla_strip, "action_slot"):
                nla_strip.action_slot = slot

        next_frame = math.ceil(nla_strip.frame_end) + 1

    # Delete imported meshes and armatures
    for obj in new_objs:
        bpy.data.objects.remove(obj, do_unlink=True)

bpy.context.scene.frame_start = 0
bpy.context.scene.frame_end = next_frame
bpy.ops.outliner.orphans_purge(do_recursive=True)

print(f"Imported all animations sequentially up to frame {next_frame}.")