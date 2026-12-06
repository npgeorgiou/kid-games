# Sounds

The same in every game and on the main page.

- The owner supplies voice and sound files; code provides hooks. Every file goes through `tools/normalize-sounds.php` (-16 LUFS, peaks at most -1.5 dBTP) before it goes into a game, voice included; trim silence first. Each game's tests check that every one of its files is at -16 LUFS.
- Fine-tuning by ear happens only in the game's code: one volume per sound, never by editing the file. A file brought to -16 LUFS later gets its volume changed so it sounds as before.
- Background music plays at the Architects' map music level (their master volume 0.5 x music 0.144 = 0.072) in every game and on the main page, so switching never changes how loud the music is. Button clicks play at one level shared by every game, the Architects' button click (0.5 x 0.512). A game's own music or click level is a copy of that number in its own code, its tests compare it with the Architects' number.
- The main page's music stops when a game opens; the game starts its own.
