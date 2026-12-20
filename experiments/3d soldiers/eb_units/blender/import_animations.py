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

FOOT_BONES = ("bone_Lfoot", "bone_Rfoot")
HIP_BONES = ("bone_LThigh", "bone_RThigh")
PELVIS = "bone_pelvis"

def floor_z(arm_obj):
    """Lowest rest-pose point of mesh weighted to the foot bones, in armature space."""
    inv = arm_obj.matrix_world.inverted()
    zs = []
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or not any(m.type == 'ARMATURE' and m.object == arm_obj for m in ob.modifiers):
            continue
        idx = {g.index for g in ob.vertex_groups if g.name in FOOT_BONES}
        for v in ob.data.vertices:
            if any(g.group in idx and g.weight > 0 for g in v.groups):
                zs.append((inv @ ob.matrix_world @ v.co).z)
    return min(zs) if zs else None

def hip_height(arm_obj, floor):
    b = arm_obj.data.bones
    return sum(b[n].head_local.z for n in HIP_BONES) / len(HIP_BONES) - floor

def up_index(bone):
    # which bone-local location channel points along armature +Z
    m = bone.matrix_local.to_3x3()
    return max(range(3), key=lambda i: abs(m.col[i].z)), m

tgt_floor = floor_z(target_arm)
tgt_hip = hip_height(target_arm, tgt_floor)
tgt_up, tgt_m = up_index(target_arm.data.bones[PELVIS])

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
    src_arm = next((o for o in new_objs if o.type == 'ARMATURE'), None)
    src_stand = None
    if src_arm and PELVIS in src_arm.data.bones and tgt_floor is not None:
        src_floor = floor_z(src_arm)
        if src_floor is not None:
            src_stand = src_arm.data.bones[PELVIS].head_local.z - src_floor
            scale = tgt_hip / hip_height(src_arm, src_floor)
            src_up, src_m = up_index(src_arm.data.bones[PELVIS])

    new_actions = sorted(set(bpy.data.actions) - old_actions, key=lambda a: a.name)

    for a_idx, act in enumerate(new_actions):
        if not (act.slots or act.fcurves):
            continue

        clip_name = base_name if len(new_actions) == 1 else f"{base_name}_{a_idx + 1}"
        act.name = clip_name
        act.use_fake_user = True

        # Keep the pelvis' up-down motion (scaled to the target's leg length, measured
        # from standing height) so both feet land on the floor; strip all other
        # .location curves so proportions stay intact and there is no root motion.
        bags = [bag for layer in act.layers for ls in layer.strips for bag in ls.channelbags] \
            if hasattr(act, "layers") else [act]
        pelvis_path = f'pose.bones["{PELVIS}"].location'
        for bag in bags:
            for fc in [f for f in bag.fcurves if f.data_path.endswith(".location")]:
                if fc.data_path == pelvis_path and fc.array_index == src_up and src_stand:
                    sign = 1.0 if src_m.col[src_up].z > 0 else -1.0
                    tsign = 1.0 if tgt_m.col[tgt_up].z > 0 else -1.0
                    for kp in fc.keyframe_points:
                        if kp.co[1] == 0.0:  # IWTE rest frame
                            continue
                        d = (kp.co[1] * sign - src_stand) * scale * tsign
                        shift = d - kp.co[1]
                        kp.co[1] += shift
                        kp.handle_left[1] += shift
                        kp.handle_right[1] += shift
                    fc.array_index = tgt_up
                    fc.update()
                else:
                    bag.fcurves.remove(fc)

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
