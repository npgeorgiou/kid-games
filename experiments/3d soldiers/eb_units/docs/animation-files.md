# EB animation files

## What a .cas animation holds
- Bone rotations plus root motion; no bone positions. The clip fits any skeleton with the same bone names and rest pose.
- Skeletons cannot get new bones (the mod's `fs_slinger_new` had one extra bone and was replaced by `fs_slinger`).

## descr_skeleton.txt
- 39 skeleton types; each maps slots (stand, idle_N, walk, run, charge, attack_*, die_*, knockback_*, react_*, taunt_N, celebrate, step_*, shuffle_*, testudo_*, crew_*, climb_*, hide) to a `.cas` file.
- It does not say when the game picks an idle, step or shuffle.
- Foot types: fs_swordsman, fs_dagger, fs_javelinman, fs_spearman, fs_2handed, fs_archer, fs_slinger; the `fs_fast_*` types are speed variants.

## File-name prefixes
- LIS swordsman set (its stand idle also serves spearman and javelinman); LID archer and dagger set; LIJ javelin; SPM spear attacks; 2HS two-handed sword; SLG slinger; DIE shared deaths; SG and SM strategy-map characters.

## Zip layout
- Top-level `data/animations/*.cas` are the base files.
- `fs_*` folders override base files of the same name; some are byte-identical copies, many differ (rescaled for that family).
- Override folders: `fs_o_f_spearman` and `fs_thp_f_spearman` (overhand spear and pike, `fs_thp_f_spearman_p` is the phalanx variant and overrides two march clips), `fs_gladius` (swordsman), `fs_1h_axeman` (nine attack clips of the swordsman), `fs_2h_swordsman`, `fs_pilum` (one javelin clip), `fs_foot_archer` (LID 61-63, steps, hide, celebrate), `fs_triari`, `fs_f_bearer`.
- `lis/`, `lij/`, `slg/` folders hold extra idles and a taunt not always referenced by a skeleton.

## How clips were chosen
1. Idles, taunts and everything else: the unit's own skeleton slots, family file first, else base file.
2. Deaths: the same nine files for every unit plus its own charging death, so every unit has 10.
3. Celebrate: the base `LIS 74_06 celeb2.cas` for every unit (the spearman families' own celebrate is the same animation as their taunt).
4. Left out: testudo, climb, crew, hide slots.
5. Files with identical content inside one unit are kept once.

## Facts found while checking
- LIS idles 02 to 09 exist only in `lis/` and `fs_gladius/lis/`; the spearman skeleton lists 5 idles beyond stand, the zip holds more.
- The three LIS taunt files are one animation; so are the spearman families' taunt and celebrate.
- Archer idles `LID_01_Incidental_idle 05` and `06` are identical.
- Slinger own deaths (`SLG DIE`, `slg_17` to `slg_21`) are not in the packs, so every unit has the same death count.
