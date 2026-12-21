# Corpus: what this game is built from

What is known, not what is decided. Read before designing; how things are made is in `../unit-design.md`. It tells what other games and cards do; a thing found here is in this game only if `../design.md` says so.

| File | What |
|---|---|
| `byzantine-border.md` | The setting: people, songs, armies, beings, Church, underground cities, look, with sources |
| `games.md` | The games with fights in a line: rules, what each one adds |
| `abilities.md` | Hero abilities taken apart: ranks, targets, moving while acting, set-ups and pay-offs |
| `enemies.md` | Enemy jobs, what an enemy does from a wrong rank, groups |
| `rooms-items-town.md` | Things found in rooms, carried items, town |
| `asking-the-library.md` | How to ask the Three Bases library for cards that work together |
| `example-cards.md` | 20 groups of real cards that players put together |
| `cards-in-our-words.md` | The library's words in this game's words, the 12 factions, move-and-act cards, one-ability-per-row cards |
| `../tools/library.py` | Asks the library: `ideas`, `pairs`, `threes`, `around`, `same_decks`, `cards`, `proven` |

The game's rules, against which everything here is read: `../design.md`, "Core mechanics".

## The findings that matter most

1. Ranks are only interesting when they change. In Darkest Dungeon 24 of 135 hero abilities move the user, 20 of them while hitting, and 13 move the enemy.
2. Nobody is ever stuck. 71 of its 72 ordinary monsters have something to do from every rank; the usual form is a strong move from the right rank and a weak one from the wrong rank that steps toward the right one.
3. Pushing an enemy out of its rank is a defence: it does the weak move next. Here a push swaps two enemies, so when one steps home the other is home too.
4. Strong abilities come as set-up and pay-off: mark then hit the marked, weaken then finish, step back then leap forward.
5. With two heroes the cleanest teamwork rule found is Roguebook's: an effect that is better if the other hero acted just before.
6. Iratus is the best teacher for ranks: enemies that hit whoever moves, marks that go away by moving, enemies that work only from the first rank.

## Gaps

- Darkest Dungeon II: a few abilities of Vestal, Flagellant, Crusader and Duelist, and the ranks of the first nine heroes' abilities.
- Iratus: four enemies have empty wiki pages (Conjuress, Elven Ranger, Scout, Spellthief), the Reaper was not found, and the ranks are missing for five minions. Across the Obelisk: the 191 enemies were not read.
- Monster Train 2, Slay the Spire 2, Banners of Ruin, Circus Electrique and Star Renegades: not read.
- Nothing here is tested with the child.
