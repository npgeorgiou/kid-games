# Rule check of the 110 monster ideas (step 6 of docs/design-rules.md)

Verdict per rule: ok, or the units that break it. `W` = lines of `WARNINGS.md` in order, `F` = family rules of `enemy-item-options.md`.

| Rule | Verdict |
|---|---|
| W1 tile wording | ok |
| W2 step up, down, left, right; refilled at once | ok |
| W3 hero never levels up; gold buys at next level | ok |
| W4 only mechanics from Three Bases | ok: every unit names its cards or links |
| W5 no numerals shown | ok: numbers are in the design only, not on screen |
| W6 hero passive item and active item help each other | ok: heroes are set |
| W7 tiles never move, no marks | ok: swaps only |
| W8 simple game, nothing used later by choice | ok |
| W9 an item is a passive bonus | ok: the hero's passive item and active are his two items (always held, 3 more slots empty on level 1); Censor switches both off |
| W10 refilled tile is fresh: no remains, no summons | ok |
| W11 a hero item is never "when the hero steps onto a tile" | ok: only monsters use steps |
| W12 hero stats 0 to 10; armor only from a Guard | ok: only Guard gives a monster armor |
| W13 hero item changes one stat, health or gold | ok |
| W14 hero stats stop at 10, monsters stack | ok |
| W15 nobody knows the next refilled tile | ok after Shove was reworded |
| W16 a hit not stepped on is not struck back | ok: Counterspell, Retort and Last stand were taken out; no new unit hits the hero back from a tile he did not step on |
| W17 family of 3 plus boss, units work together; no repeating trigger from the active | ok: no unit waits for the active except Lector, which switches it off; pairs and bosses not yet checked |
| W18 no "next fight" bonuses | ok after Stunner and Ensnare were replaced |
| W19 a free kill beats a first deadly hit, nothing else | ok |
| W20 hero drawn only on his tile | ok |
| W21 every monster has one trick that changes a rule | open for the owner: these new ideas only make strength depend on something (Giago, Siege, Redsteel, Lightchaser, Iron maiden, Tower shield, Corner boss, Boulder, Hoarfrost, Whiteout, Ice crown, Hothouse, Pavise, Horn, Lone wolf, Remembrance, Chorus, Scavenger, Impostor, Informant); the rest change what the hero can do |
| W22 in every family the order of killing matters | ok in 8 families; Legion, Ascendants, Thieves need a pick that has a kill order (Grudge, Siege, Embezzler) |
| W23 every hero changes which tile is the good one | not about monsters |
| W24 no rule needs a tile touching both the hero and the monster he attacks | ok |
| F1 order of the family text | ok |
| F2 team of 3 that help each other | pairs not yet checked |
| F3 hero rules hold for tiles | ok |
| F4 an ability changes a tile's stat, the hero's stat or health, or the hero's passive item or active | ok: Fence, Wilt, Bulwark and the gold units were taken out (gold has no use, there is no shop, tools are not on the list); every new unit changes a tile's strength or hearts, or the hero's hearts, armor, fists, passive or active |
| F5 stats 0 to 10 | ok |
| F6 the active is never a repeating trigger | ok: the active is one use per level (a shrine gives it back), and no unit waits for it |
| F7 a trigger the child can see | ok after Fuse, Rising, Wasting and Slow giant were replaced |
| F8 stat takers are auras; losses never come back | ok |
| F9 one tool answers a monster; two work by neighbours | pick-time check |
| F10 boss: passive only, works with the remaining units | not yet made |
| F11 death and coming back | ok: nobody returns |
| F12 no same ability in essence | ok by `units/overlap.py`: no two units share both the effect and the trigger, in a family or across families; units that share only the effect are listed by the script (hero damage, free hits, gold loss, strength to 0, doubled strength) and are told apart by their trigger |
| Against the hero (table column: against the hero and with the team) | ok: every unit hurts him, weakens him, takes from him or makes his fight harder; none heals a monster for free except Siphon, Mulch, Sister, Midwife, Thaw, which each cost him something else in the family |

## Lab round (tools/lab)

The 110 ideas were rule-checked, solo-tested on all 10 heroes, and the failing ones replaced by new ideas (each with library rows named in its soup line, an effect|trigger tag in `overlap.py`, and a scene test in `tools/lab/verify2.js`). The rules above hold for the units now in the soup files, with the W21 note. Taken out by the rules: Counterspell, Retort, Last stand (W16), Fence, Wilt, Bulwark (F4), Numb (W4). Taken out by the solo test: no harm to the hero, too strong alone, or helps him. Method, thresholds and every verdict: `lab-results.json`, shown on `units-network.html`.
