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
4. Left out: testudo, climb, crew, hide, druid chant and general signal slots; in the spearman pack `attack_mid_high_2` and `react_feint_low`, whose rotations equal `attack_mid_centre_1` and `react_feint_high`.
Taunts: the swordsman plays the axeman's taunts and the spearman the javelinman's `taunt_2` (the user's choice); the other units play their own.
5. Files with identical content inside one unit are kept once.

## Facts found while checking
- LIS idles 02 to 09 exist only in `lis/` and `fs_gladius/lis/`; the spearman skeleton lists 5 idles beyond stand, the zip holds more.
- The three LIS taunt files are one animation; so are the spearman families' taunt and celebrate.
- Archer idles `LID_01_Incidental_idle 05` and `06` are identical.
- Slinger own deaths (`SLG DIE`, `slg_17` to `slg_21`) are not in the packs, so every unit has the same death count.

## Clips with the same rotations
- A byte comparison misses copies whose bytes differ but whose rotations are equal; compare rotations instead.
- Format as decoded (own reading, consistent with file sizes): 1 byte, uint16 frames, uint16 bones, 1 byte, then 8 floats (two quaternions), then frames x 21 quaternions (w, x, y, z order not checked) as little-endian float32; no position data.
- Rotation-identical pairs found, all in units as built before this change: swordsman charge_attack = charge_jump_attack; spearman attack_mid_centre_1 = attack_mid_high_2 and react_feint_high = react_feint_low; two_hander idle_8 = idle_4 and idle_9 = idle_7. The swordsman and pikeman charge_jump_attack and taunts that barely move (0.4 degrees from stand) were also found.
