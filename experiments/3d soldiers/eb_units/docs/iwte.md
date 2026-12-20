# IWTE

- IWTE (version IWTE_v26_08_A) is a Python program; source and task examples at github.com/makanyane/IWTE, folders `task_file_examples/` and `documentation/` (`Task_File_Overview.md`).
- The UI menu entry "RR casmesh,skel,casanim to extract" with Extract File "glb" and Game "rtw" makes a glb of mesh, skeleton and animations; each run writes a task file `iwte_cas_to_extract_*_task.txt` and a reverse `iwte_extract_to_cas_*_task.txt` (see `source/`).
- A task file is plain text, name ending `_task.txt`: `<task_id> name` then `<tag> value` lines; `#` starts a comment; quote paths with spaces; relative paths go downward from the IWTE.exe folder.
- `cas_to_extract` tags used: `cas_mesh_file_full_path_in` (the model .cas), `directory_out`, `extract_file_name_out` (must end .glb), `cas_animation_file_format` (rr), `extract_file_type` (glb), `create_task_file_from_input`, `cas_file_types_in_list` (body), `cas_file_full_path_in_default_list` (the skeleton file), `cas_file_full_path_in_action_list` (the clip .cas files, one per line).
- Several clips in one action list are chained into one long timeline; `extract_to_cas` splits them back by frame ranges. For separate clips run one task per clip.
- `cas_to_extract_directory` makes one file per .cas of a folder (meant for models).
- `multi_list` runs task files in sequence; the list file name must end `_list.txt`.
- A task file can start with IWTE: `IWTE.exe --st path_to_file_task.txt`.
- In Blender glb animation import, untick "Optimize Animation Size" and do not use "group by NLA track".
