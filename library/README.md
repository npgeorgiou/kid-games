# Library page

The start page: `index.html` at the top of the repo, one file that works on its own. It shows the icon of every done game in a grid that fits any screen. A tap downloads that game from the repo on GitHub (`main`) and opens it in the same tab, so it needs internet.

- `src/index.html`: the page's source. It lists the done games (see Status in `docs/design-rules.md`).
- `icons/<game>.webp`: one 512 px icon per game, including games that are not done yet.
- `sounds/music.mp3`: the page's background music (the owner's file, at the sounds' common loudness, `tools/normalize-sounds.php`), looping as loud as the Architects' map music; opening a game stops it.
- `build.py`: writes `index.html` with the icons, the music and each game's size (for the download bar) built into it, so it is one file. Run `python3 library/build.py` after every change to the page or to a game.
- `tools/test_library.py`: the check. Run `python3 library/tools/test_library.py` after the build.

To add a game when it is done, add its line to `src/index.html` and its name to `DONE_GAMES` in the test, then build and run the check.
