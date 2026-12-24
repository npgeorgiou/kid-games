# EB units

Foot-soldier animations from Europa Barbarorum (Rome Total War mod) on one base mesh, for a war game. The game engine (a JS engine) is not chosen yet.

## Pipeline
1. `source/chosen_EB_animations.zip` holds the mod's animation `.cas` files; `source/descr_skeleton.txt` says which file each unit type plays for each action ("slot").
2. `tools/make_unit_packs.py` picks the clips per unit type and writes one IWTE task file per clip, plus the clip folders. The result is `output/units animations to import.zip`.
3. On the PC: unzip to the Desktop, then run `<unit>_list.txt` (or `all_units_list.txt`) as a task file in IWTE (IWTE can also start it with `IWTE.exe --st <path>`). Each clip becomes its own glb (mesh + skeleton + that one clip) in `to_extract/<unit>/`, named `<NNN>_<label>.glb`: the label is the skeleton slot (walk, attack_mid_centre_1) or a fixed death name (die_back_1), NNN is the label's place in one list shared by all units, so every unit lists its clips in the same order.
4. In Blender, `blender/import_animations.py` reads the glb files of one folder and lays them out as strips on one NLA track "All_Animations" of the armature.
5. Then: vary the mesh per unit type (weapons, shield, helmet as separate objects bone-parented to the skeleton), export for the game.

## Weapons and armour from the mod
1. `tools/make_model_packs.py` picks the foot-unit models of the game's cultures from the mod's `Data` folder and writes one IWTE task per model. The result is `output/unit models to import.zip`.
2. On the PC: unzip to the Desktop, then run `<Culture>_list.txt` or `all_models_list.txt` in IWTE. Each model becomes `to_extract/<Culture>/<model>.glb`.
3. Weapons and shields are separate objects in every model; most helmets are part of the body mesh and have to be cut off it.
4. `units.txt` in each culture folder says which units and mod factions use each model.
- 111 models: Hellenic 26, Celtic 26, Eastern 16, Germanic 13, Iberian 11, Carthaginian 10, Thracian 9.
- The mod is the first Europa Barbarorum: it has no Areuakoi, Boii, Bosphoran, Lugiones or Pergamon faction; Casse stands for the Pritanoi.

## Game cultures
Hellenic, Celtic, Thracian, Eastern, Germanic, Iberian, Carthaginian. The game starts in 272 BC. It has no slingers. Textures are our own, not the mod's.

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
- `tools/make_model_packs.py` -- builds the model pack; usage in its header.
- `output/unit models to import.zip` -- the finished model pack, paths set for `c:/users/w34088/desktop/unit models to import`.
- `output/units animations to import.zip` -- the finished packs (8 unit folders, 624 task files, 8 unit lists, `all_units_list.txt`, `_MODEL.cas`, `_SKELETON`), paths set for `c:/users/w34088/desktop/units animations to import`.
- `blender/unit_original.blend` -- the user's first rig and mesh. `blender/unit_nolift.blend` -- the same with leg weights fixed and the pelvis lift removed. `blender/units.blend` -- an older copy of the user's file, before the animations of all 8 types were added. The current one (96 MB) is on his PC; ask him to attach it. It holds BASE BODY.001 (298 triangles), one 16-bone Armature with an NLA track per unit type, weapons, shields and armour in one collection per unit type, each object parented to its bone, a second "base armature", and 3072 unused actions.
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
All 8 types' animations are in the user's current Blender file. The user's next step is running `all_models_list.txt` in IWTE.

## Open
- Final faction list for 272 BC: the user is choosing.
- `ShoulderPads.001` in the user's current Blender file is not attached to a bone.
- Check step and shuffle clips (slots `step_*`, `shuffle_*`); their use in the game is unknown.
- Draw-call merge, engine choice.

## Task list
- Take weapons, shields, helmets and armour from the model glb files into `units.blend`, placed like the objects already there.
- Unit maker screen: choose the animation type and the allowed objects; 5 to 10 animated soldiers get them at random.
- Own textures per faction, with faction colours.
