# Filling the gaps of the lists from the games' own data files

Only from data files, never from videos (owner). None of these files is on GitHub (searched by their names). Only if the owner brings them up himself: he connects the folder `steamapps/common` in the Claude desktop app ("Add folder"), or attaches a zip of the folder named here. Read only the text files, with a script, on a copy; never the whole files into the chat. Paths are inside the game's own folder.

| Game | Files | What they fill | Sure? |
|---|---|---|---|
| Iratus | `Iratus_Data/StreamingAssets/DB/`: `enemies/` (`_ai`, `_balance`, `_system` for each enemy), `monsters/`, `units*.json`, `buffs.json`, `lang/english/` (`enemies abilities.json`, `minions abilities.json`), `difficulties/` (`mapBattles_N.json`: the real fights) | Ranks and numbers of the later enemies; who stands with whom | File list seen: gogdb.org/manifest/e122f8b072c7cba9d9847bdd1112be88 |
| WARSAW | `Warsaw_Data/StreamingAssets/`: `Characters.json`, and in its folders `Skills.json`, `Combatants.json`, `InventoryItems.json`, `Codex.json`, `Static.json` | Nearly everything missing | File list seen: gogdb.org/manifest/e15538417eb0c4d2a1aad6849e97f180 |
| Black Reliquary | `heroes/<name>/<name>.info.darkest` and `raid/camping/`, in the folder `Black Reliquary` | The 10 heroes, camp skills | Same form as Darkest Dungeon, whose mod it is; list of files not seen |
| Vambrace: Cold Soul | `VambraceColdSoul_Data/StreamingAssets/IcenaireDB.db` (SQLite) | Enemy abilities and ranks | Named by a player on the wiki's Talk:Random_Events; not seen |
| Legend of Keepers | `LegendOfKeepers_Data/`: `resources.assets`, `sharedassets*.assets`, `level*`, and `Managed/` | Whom abilities reach | No loose text files; to be unpacked with UnityPy (pip); may fail |
| Circus Electrique | Unknown | Ranks of most abilities | No list of its files found; look into the folder |

How: write a builder per game that turns the files into rows of `FORMAT.md` and replaces only what is `?` or wrong; then `python3 tools/check_lists.py --short` and `python3 tools/ask.py test`. Real fights go beside `../fights-darkest-dungeon-2.tsv`, in the same form. Delete this file when nothing is left in it.
