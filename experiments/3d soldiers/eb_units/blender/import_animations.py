import bpy
import os
import math

ANIM_FOLDER = r"C:\Users\W34088\Desktop\test auto import animations"
TARGET_ARMATURE_NAME = "Armature"

target_arm = bpy.data.objects.get(TARGET_ARMATURE_NAME)
if not target_arm:
    raise ValueError(f"Armature '{TARGET_ARMATURE_NAME}' not found.")

if not target_arm.animation_data:
    target_arm.animation_data_create()

target_arm.animation_data.use_tweak_mode = False
target_arm.animation_data.action = None

# Clear any leftover pose so channels the clips don't key (location) stay at rest
for pb in target_arm.pose.bones:
    pb.location = (0.0, 0.0, 0.0)
    pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
    pb.rotation_euler = (0.0, 0.0, 0.0)
    pb.rotation_axis_angle = (0.0, 0.0, 1.0, 0.0)
    pb.scale = (1.0, 1.0, 1.0)

# Build full queue of (group_name, base_name, filepath) up front
queue = []
for group_name in sorted(os.listdir(ANIM_FOLDER)):
    group_path = os.path.join(ANIM_FOLDER, group_name)
    if not os.path.isdir(group_path):
        continue
    for root, _, files in os.walk(group_path):
        for filename in sorted(files):
            if filename.lower().endswith((".glb", ".gltf")):
                base_name = f"{group_name}_{os.path.splitext(filename)[0]}"
                queue.append((group_name, base_name, os.path.join(root, filename)))

total_files = len(queue)
state = {
    "index": 0,
    "max_end": bpy.context.scene.frame_end,
    "orig_undo": bpy.context.preferences.edit.use_global_undo,
}

bpy.context.preferences.edit.use_global_undo = False

def import_next():
    idx = state["index"]
    if idx >= total_files:
        bpy.context.preferences.edit.use_global_undo = state["orig_undo"]
        bpy.context.scene.frame_start = 0
        bpy.context.scene.frame_end = state["max_end"]
        bpy.context.workspace.status_text_set(None)
        print(f"Done! Imported all {total_files} files up to frame {state['max_end']}.")
        return None

    group_name, base_name, filepath = queue[idx]
    bpy.context.workspace.status_text_set(f"Importing [{idx + 1}/{total_files}]: {base_name}")

    track = target_arm.animation_data.nla_tracks.get(group_name)
    if not track:
        track = target_arm.animation_data.nla_tracks.new()
        track.name = group_name

    next_frame = math.ceil(max((s.frame_end for s in track.strips), default=-1)) + 1

    old_objs = set(bpy.data.objects)
    old_actions = set(bpy.data.actions)
    old_meshes = set(bpy.data.meshes)
    old_arms = set(bpy.data.armatures)
    old_mats = set(bpy.data.materials)
    old_imgs = set(bpy.data.images)

    bpy.ops.import_scene.gltf(filepath=filepath)

    new_objs = set(bpy.data.objects) - old_objs
    new_actions = sorted(set(bpy.data.actions) - old_actions, key=lambda a: a.name)

    for a_idx, act in enumerate(new_actions):
        if not (act.slots or act.fcurves):
            continue

        clip_name = base_name if len(new_actions) == 1 else f"{base_name}_{a_idx + 1}"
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

        nla_strip = track.strips.new(clip_name, next_frame, act)
        nla_strip.name = clip_name

        if hasattr(act, "slots") and len(act.slots) > 0:
            slot = act.slots[0]
            slot.name_display = clip_name
            if hasattr(nla_strip, "action_slot"):
                nla_strip.action_slot = slot

        next_frame = math.ceil(nla_strip.frame_end) + 1
        state["max_end"] = max(state["max_end"], next_frame)

    for obj in new_objs:
        bpy.data.objects.remove(obj, do_unlink=True)
    for m in set(bpy.data.meshes) - old_meshes:
        bpy.data.meshes.remove(m)
    for a in set(bpy.data.armatures) - old_arms:
        bpy.data.armatures.remove(a)
    for mat in set(bpy.data.materials) - old_mats:
        bpy.data.materials.remove(mat)
    for img in set(bpy.data.images) - old_imgs:
        bpy.data.images.remove(img)

    state["index"] += 1
    return 0.01

bpy.app.timers.register(import_next)
