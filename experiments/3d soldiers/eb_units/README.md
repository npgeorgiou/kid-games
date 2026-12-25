# EB units

Foot-soldier animations from Europa Barbarorum (Rome Total War mod) on one base mesh, for a war game. The game engine (a JS engine) is not chosen yet.

## Pipeline
1. `source/chosen_EB_animations.zip` holds the mod's animation `.cas` files; `source/descr_skeleton.txt` says which file each unit type plays for each action ("slot").
2. `tools/make_unit_packs.py` picks the clips per unit type and writes one IWTE task file per clip, plus the clip folders. The result is `output/units animations to import.zip`.
3. On the PC: unzip to the Desktop, then run `<unit>_list.txt` (or `all_units_list.txt`) as a task file in IWTE (IWTE can also start it with `IWTE.exe --st <path>`). Each clip becomes its own glb (mesh + skeleton + that one clip) in `to_extract/<unit>/`, named `<NNN>_<label>.glb`: the label is the skeleton slot (walk, attack_mid_centre_1) or a fixed death name (die_back_1), NNN is the label's place in one list shared by all units, so every unit lists its clips in the same order.
4. In Blender, `blender/import_animations.py` reads the glb files of one folder and lays them out as strips on one NLA track "All_Animations" of the armature.
5. Then: vary the mesh per unit type (weapons, shield, helmet as separate objects bone-parented to the skeleton), export for the game.

## Weapons and armour from the mod
`tools/accessories/` reads the 147 foot-unit models in `source/foot_unit_models.zip` directly (no IWTE, the mod's high-detail versions) and adds 312 accessories to the user's Blender file.
1. Set `ACC_MODELS` (the unzipped models), `ACC_BLEND` (his file, without the accessories), `ACC_WORK` (a scratch folder); run `1_measure`, `2_worn`, `2b_fit`, `2c_pteryges`, `3_held`, `4_helmets`, `5_build`, `6_finish`, `7_pieces` with Python + bpy. The new file is `units.blend` in the scratch folder.
2. Every weapon and shield is lined up one by one with his own object of the same kind: direction, roll, grip, centre, size.
3. Only the most distinct shapes per culture are kept (`LIMIT` in `3_held.py`). Each object is named after the EB units it comes from (first four, all of them in its `units` property); its cultures are in `cultures`.
   New weapons and helmets are 10% bigger than the user's own ones. `6_finish.py` also runs inside Blender on a file he has already edited. There it also brings in the objects of `new_pieces.blend` (from `7_pieces.py`) when that file lies beside his. Every object except the bodies has no material (Blender's light grey) and auto smooth at 30 degrees; the base pose is taken out of the clips.
4. Helmets are the mod's heads uncut, face included, only scaled evenly; the user cuts them himself.
5. Every new object is hidden and attached to one bone.
- Many shields, axe heads and feathers are flat cards in the mod: their outline was in the texture's transparency.
- Pteryges are only painted in the mod: `2c_pteryges.py` holds every strip of the 12 painted designs and hangs real strips around the base body.
- Shoulder pieces, torcs, chest pieces (skins, harness) and belt straps are loose parts of the mod's bodies; near-copies are one object.
- The user does not want: facial hair, belts, cloaks, body armour, greaves, skirts, cavalry, slingers.

## Shield symbols
`source/faction shields/`: 117 shield designs and 14 emblems of the factions, one folder per faction, whole and face-on with clear corners; `all shields.png` shows them all. Kept for our own shield textures. Made by `tools/faction_shields.py` from the EB Data folder.

## Unit maker
`../unit_maker.html`: choose a type, a faction and the objects allowed in each slot; ten animated soldiers get them at random. Units are kept in the browser and saved to `units.json` with Save file.
- After a change in the Blender file: `unit_maker/export_data.py units.blend`, then `unit_maker/build.py`. Units refer to objects by name; objects that are gone are dropped from them.
- The page shows the materials of the Blender file and Blender's own normals; do not give objects other colours.
- Mixed (the standard animation) plays all idles, taunts and celebrations, each soldier in his own order and pace, blended.
- `unit_maker/template.html` is the page, `unit_maker/unit_data.json` the bones, body, objects and clips (20 pictures a second).

## Game cultures
Hellenic, Celtic, Thracian, Eastern, Germanic, Iberian, Carthaginian, Italic. The game starts in 272 BC. It has no slingers. Textures are our own, not the mod's.
Factions: Makedonia, Epeiros, Koinon Hellenon, Arche Seleukeia, Ptolemaioi, Arverni, Pritanoi, Getai, Pontos, Hayasdan, Sweboz, Lusotannan, Carthage, Rome.

## Unit types
| Unit | Skeleton type | Override folder |
|---|---|---|
| spearman | fs_spearman | fs_o_f_spearman |
| pikeman | fs_spearman | fs_thp_f_spearman |
| swordsman | fs_swordsman | fs_gladius |
| axeman | fs_swordsman | fs_1h_axeman |
| two_hander | fs_2handed | fs_2h_swordsman |
| javelinman | fs_javelinman | fs_pilum |
| archer | fs_archer | fs_foot_archer |
| slinger | fs_slinger | none |

Triarii (`fs_triari`, a spearman variant) and the standard bearer (`fs_f_bearer`) are not built.

## Clips per unit
- Idles: the unit's own (spearman, pikeman, javelinman 6; slinger 4; archer 9; swordsman, axeman, two_hander 10).
- Deaths: 10 for every unit (six normal, unit's charging death, falling start, falling end, trampled roll).
- Taunts: the unit's own (1 to 3), except the swordsman plays the axeman's three and the spearman plays the javelinman's `taunt_2`. Celebrate: one base file for every unit.
- Everything else the skeleton lists, except testudo, climb, crew, hide, druid chant and general signal slots: 45 to 62 clips. The spearman skips `attack_mid_high_2` and `react_feint_low` because their rotations equal `attack_mid_centre_1` and `react_feint_high`. The pikeman skips `attack_miss_ready`, `attack_miss_hold` and `attack_miss_release` (user's choice).
- Totals: spearman 76, pikeman 74, swordsman 86, axeman 86, two_hander 83, javelinman 80, archer 68, slinger 71.
- Clip name to original mod file, per unit: `slots.txt` inside each unit folder of the output.

## Files
- `source/` -- the uploaded originals: `chosen_EB_animations.zip`, `descr_skeleton.txt`, `_MODEL.cas` (the human mesh taken from a pikeman), `_SKELETON` (its skeleton), two IWTE task files that IWTE wrote for one clip (`iwte_cas_to_extract_task_example.txt`, `iwte_extract_to_cas_task_example.txt`).
- `tools/make_unit_packs.py` -- builds the packs; usage in its header.
- `tools/accessories/` -- cuts the weapons and armour out of the mod's models into the Blender file.
- `source/foot_unit_models.zip` -- the mod's 147 foot-unit models.
- `source/faction shields/`, `tools/faction_shields.py` -- the shield symbols and the script that draws them.
- `output/units animations to import.zip` -- the finished packs (8 unit folders, 624 task files, 8 unit lists, `all_units_list.txt`, `_MODEL.cas`, `_SKELETON`), paths set for `c:/users/w34088/desktop/units animations to import`.
- `blender/unit_original.blend` -- the user's first rig and mesh. `blender/unit_nolift.blend` -- the same with leg weights fixed and the pelvis lift removed. `blender/units.blend` -- an older copy of the user's file, before the animations of all 8 types were added. The current one (97 MB) is on his PC; ask him to attach it. It holds BASE BODY.001 (298 triangles), one 16-bone Armature with an NLA track per unit type, weapons, shields and armour in one collection per unit type, each object parented to its bone, a second "base armature", and 3072 unused actions.
- `blender/reweight_legs.py`, `blender/remove_pelvis_lift.py` -- the two fixes as scripts. `blender/import_animations.py` -- the NLA import script; set `ANIM_FOLDER` first.
- `docs/animation-files.md` -- how the mod's files and `descr_skeleton.txt` work, prefix meanings, family overrides, how clips were chosen.
- `docs/iwte.md` -- IWTE facts and task-file format.
- `docs/rig-notes.md` -- the rig, the fixes, how to bone-parent a weapon.

## Rebuild or change the clips
1. Unzip `source/chosen_EB_animations.zip` into an empty folder.
2. `python3 tools/make_unit_packs.py <that folder> source/descr_skeleton.txt "<out>/units animations to import" "c:/users/w34088/desktop/units animations to import"`.
3. Zip the result into `output/`.
- A new unit type: add a line to `UNITS` (skeleton type, override folder, charging death file).
- Other clips (horse, elephant, siege, testudo, ladders, naval): remove the slot from `SKIPPED_SLOTS` or add a skeleton type; their files are in the zip, nothing was deleted.

## Now
The unit maker works with the user's 19 attached objects and the 312 new ones. He is making units and cutting the helmets out of the heads in Blender.

## Open
- The user's review of the weapons and shields; he cuts the helmets out of the heads himself.
- Check step and shuffle clips (slots `step_*`, `shuffle_*`); their use in the game is unknown.
- Draw-call merge, engine choice.
- The spearman's `stand_to_ready` and `ready_to_stand` clips run the wrong way round: swap their names?

## Task list
- Use the shield symbols on the shields.
- Own textures per faction, with faction colours and transparent edges for the flat shields, axe heads and feathers.
