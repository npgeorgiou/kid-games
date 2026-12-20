# Rule check of the 110 monster ideas (step 6 of docs/design-rules.md)

Verdict per rule: ok, or the units that break it. `W` = lines of `WARNINGS.md` in order, `F` = family rules of `enemy-item-options.md`.

| Rule | Verdict |
|---|---|
| W1 tile wording | ok |
| W2 step up, down, left, right; refilled at once | ok |
| W3 hero never levels up; gold buys at next level | ok |
| W4 only mechanics from Three Bases | ok: every unit names its cards or links |
| W5 no numerals shown | ok: numbers are in the design only, not on screen |
| W6 hero passive and active help each other | ok: heroes are set |
| W7 tiles never move, no marks | ok: swaps only |
| W8 simple game, nothing used later by choice | ok |
| W9 an item is a passive bonus | ok: Censor and Fence only act on items |
| W10 refilled tile is fresh: no remains, no summons | ok |
| W11 a hero ability is never "when the hero steps onto a tile" | ok: only monsters use steps |
| W12 hero stats 0 to 10; armor only from a Guard | ok: only Guard gives a monster armor |
| W13 hero ability changes one stat, health or gold | ok |
| W14 hero stats stop at 10, monsters stack | ok |
| W15 nobody knows the next refilled tile | ok after Shove was reworded |
| W16 a hit not stepped on is not struck back | ok |
| W17 family of 3 plus boss, units work together; no repeating trigger from the active | ok: no unit waits for the active except Lector, which switches it off; pairs and bosses not yet checked |
| W18 no "next fight" bonuses | ok after Stunner and Ensnare were replaced |
| W19 a free kill beats a first deadly hit, nothing else | ok |
| W20 hero drawn only on his tile | ok |
| W21 every monster has one trick that changes a rule | ok: every unit changes what the hero or the board can do; the only strength-counting ones are Mass, Zealot, Pollen, Brightheart and Frenzy, which also change who hits or when |
| W22 in every family the order of killing matters | ok in 8 families; Legion, Ascendants, Thieves need a pick that has a kill order (Grudge, Siege, Embezzler) |
| W23 every hero changes which tile is the good one | not about monsters |
| W24 no rule needs a tile touching both the hero and the monster he attacks | ok |
| F1 order of the family text | ok |
| F2 team of 3 that help each other | pairs not yet checked |
| F3 hero rules hold for tiles | ok |
| F4 an ability changes a tile's stat, the hero's stat or health, or the hero's passive or active | open: all Thieves gold units, Censor, Fence, Wilt, Bulwark, Veil act on gold, items or tools, which F4 does not list |
| F5 stats 0 to 10 | ok |
| F6 the active is never a repeating trigger | ok: the active is one use per level (a shrine gives it back), and no unit waits for it |
| F7 a trigger the child can see | ok after Fuse, Rising, Wasting and Slow giant were replaced |
| F8 stat takers are auras; losses never come back | ok |
| F9 one tool answers a monster; two work by neighbours | pick-time check |
| F10 boss: passive only, works with the remaining units | not yet made |
| F11 death and coming back | ok: nobody returns |
| F12 no same ability in essence | ok by `units/overlap.py`: no two units share both the effect and the trigger, in a family or across families; units that share only the effect are listed by the script (hero damage, free hits, gold loss, strength to 0, doubled strength) and are told apart by their trigger |
| Against the hero (table column: against the hero and with the team) | ok: every unit hurts him, weakens him, takes from him or makes his fight harder; none heals a monster for free except Siphon, Mulch, Sister, Midwife, Thaw, which each cost him something else in the family |
