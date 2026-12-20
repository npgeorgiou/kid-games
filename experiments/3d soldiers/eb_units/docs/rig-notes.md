# Rig notes

## unit.blend
- Armature "Armature" has 16 deform bones: pelvis, abs, torso, head; Rupperarm, Relbow, Rhand and the left side; RThigh, Rlowerleg, Rfoot and the left side. Bone heads are the joint pivots (hip z=-0.22, knee -0.66, ankle -0.90); tails point up, which is only how they display.
- Meshes: Body_400 (old body with cloak groups), NEW BODY.003 (new body with spear verts and hands), NEW BODY.001 (cloak half); separate objects primary__weapon, secondary__weapon, shield.
- Action "ArmatureAction", frames 0 to 25.2 at 24 fps, quaternion rotations; frame 0 is the rest pose.

## Fixes done
1. Legs bent and hips creased because a few vertex rings had hard weight 1.0 and the legs had no knee geometry: `blender/reweight_legs.py`.
2. The mesh rose in posed frames because every pelvis Y key except frame 0 carried +0.8 to +0.96: `blender/remove_pelvis_lift.py` (frame 0 stays 0.0).
3. Import script failed with "attribute action is read only": the armature was in NLA tweak mode; the script now sets `use_tweak_mode = False` first.
4. Old and new spear differ by a fixed 5.1 degrees in rest direction; both weighted 100 percent to bone_Rhand.

## Bone-parenting a weapon, shield or helmet
1. Select the object, then ctrl-click the armature, enter Pose Mode, make the target bone active (bone_Rhand for a spear).
2. Back to Object Mode, ctrl+P, Bone (under "Armature Deform" the menu shows it).
3. Do it at frame 0 or with the armature in Rest Position; parenting in a posed frame leaves the object away from the hand. To redo it: alt+P, Clear Parent, go to frame 0, parent again.

## Import script behaviour
- `blender/import_animations.py` imports every glb of `ANIM_FOLDER`, names each action after its file, removes `.location` curves (feet stay on the floor, root motion is not used), puts one NLA strip per clip on the track "All_Animations", deletes the imported meshes, and sets the scene end to the last strip.
- One glb per clip; clip names are the file names.

## Draw calls
- Each separate mesh with its own material costs about one draw call per unit instance; merge parts at export if fps needs it. The number of variants costs nothing, only the pieces shown per unit.
