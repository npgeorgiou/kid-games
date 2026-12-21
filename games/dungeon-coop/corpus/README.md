# Corpus: what this game is built from

Read before making any hero, enemy, item or room. Each file keeps facts from sources apart from what they mean for this game; lines starting "For us" are Claude's reading, not decided.

| File | What |
|---|---|
| `games.md` | The games with fights in a line: rules, what each one adds |
| `abilities.md` | Hero abilities taken apart: ranks, targets, moving while acting, set-ups and pay-offs |
| `enemies.md` | Enemy jobs, what an enemy does from a wrong rank, groups, bosses |
| `rooms-items-town.md` | Things found in rooms, carried items, town |
| `library-method.md` | How an ability is made from the Three Bases library: start here for every hero and enemy |
| `recipes.md` | 13 hero ideas and 5 enemy groups made from real cards that are played together |
| `three-bases.md` | The library's words in this game's words, the 12 factions, move-and-act cards, one-ability-per-row cards |
| `../tools/library.py` | Asks the library: `ideas`, `pairs`, `threes`, `around`, `cards`, `proven` |

## The rules everything here is read against (owner)

- Based on Darkest Dungeon.
- Two heroes, one per player. A party of two is enough for every mechanic.
- On its turn a hero uses one ability or moves rank freely.
- An ability may also change ranks, of its own team or of the other team, together with its action.
- Every character acts once per round and has 3 abilities tied to ranks. No energy, no stress.

## The findings that matter most

1. Ranks are only interesting when they change. In Darkest Dungeon 24 of 135 hero abilities move the user, 20 of them while hitting, and 13 move the enemy.
2. Nobody is ever stuck. 71 of its 72 ordinary monsters have something to do from every rank; the usual form is a strong move from the right rank and a weak one from the wrong rank that steps toward the right one.
3. Pushing an enemy out of its rank is a defence: it does the weak move next.
4. Strong abilities come as set-up and pay-off: mark then hit the marked, weaken then finish, step back then leap forward.
5. With two heroes the cleanest teamwork rule found is Roguebook's: an effect that is better if the other hero acted just before.
6. A boss is one rule about ranks, not a bigger monster.
7. Hits announced on a rank, not on a hero, turn free moving into a decision.
8. Iratus is the best teacher for ranks: watchers that hit whoever moves, marks that go away by moving, traps and clouds left on a rank, enemies that work only from the first rank.

## Gaps

- Darkest Dungeon II: a few abilities of Vestal, Flagellant, Crusader and Duelist, and the ranks of the first nine heroes' abilities.
- Iratus: four enemies have empty wiki pages (Conjuress, Elven Ranger, Scout, Spellthief), the Reaper was not found, and the ranks are missing for five minions. Across the Obelisk: the 191 enemies were not read.
- Monster Train 2, Slay the Spire 2, Banners of Ruin, Circus Electrique and Star Renegades: not read.
- Nothing here is tested with the child.
