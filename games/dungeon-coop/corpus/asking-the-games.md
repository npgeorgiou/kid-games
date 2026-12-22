# Asking the rank games

Eight games with two lines of ranks, everything in them, one thing a row (`games/`, form in `games/FORMAT.md`). They show how a thing is done **with ranks**; the card library (`asking-the-library.md`) shows **which abilities belong together**. A design uses both, and `../tools/check_sources.py` refuses the commit without both.

Two programs, both run from the game's folder:

- `python3 tools/games.py ...` answers how characters and groups are **built**. Ask it first.
- `python3 tools/search.py ...` finds **single things**, in the games and the card library together.

They ask with the words of `python3 tools/search.py --tags`.

## Which question at which step

| Step | Question | Command |
|---|---|---|
| Start of a faction | Who already fights like this, which sets, groups and items? | `games.py faction Collision` |
| A hero | Which characters have these things, each by another ability? | `games.py kits push stun --side player` |
| A hero's missing ability | What do characters who do this also do? | `games.py together taunt --side player` |
| An ability | How is it done, from which ranks, on whom? | `search.py pull --kind ability --all` |
| An ability for one rank | What do others do from there, or to there? | `search.py --from 1 --on enemy:4 --kind ability` |
| An enemy family | In which groups is this common, and what else do they do? | `games.py groups summon` |
| An enemy family | Show me that whole group | `games.py group iratus "Dwarf Tunnels"` |
| Synergy | Who sets it up and who profits, in one group? | `games.py feeds mark uses_mark --side enemy` |
| The two heroes together | The same, among heroes | `games.py feeds mark uses_mark --side player` |
| A passive, a lasting state | What do the games have? | `search.py thorns --kind passive`, `--kind effect` |
| An item | What items do this? For one hero? | `search.py push --kind item --all`, `search.py --who Jester --kind item` |
| A room | What is met there, with which choices? | `search.py treasure --kind room` |
| Town, expedition, losing | How does each game do it? | `search.py --kind town --game iratus --all`, `search.py --kind run --all` |
| Is this usual? | How many abilities work so, game by game? | `games.py counts` |

`--all` shows every answer, not a few of each game. `search.py ... --full` adds the numbers and the page it comes from.

## How to use the answers

- Take what a thing **does to play**, not its name or its numbers. This game has 2 heroes' ranks against 4, so an ability that reaches "ranks 3 and 4" of the heroes has to be thought again.
- Look at several games before choosing. If all the answers come from Darkest Dungeon, ask again with `--game` for the others.
- An ability must stand alone (`../design.md`, rules for abilities): of what `feeds` shows, take marks and the like, not abilities that do nothing without the other.
- Write the source down while choosing, in the form of `../unit-design.md`; `check_sources.py` looks each one up.
- The factions are said in the games' words in `factions-in-tags.tsv`. If `faction` brings the wrong characters, correct the words there.

## What the lists cannot tell

`python3 tools/search.py --games` says it for each. The main gaps:

| Game | Not found anywhere on the web |
|---|---|
| Darkest Dungeon, Darkest Dungeon II | Nearly nothing missing |
| Iratus | Ranks of the enemies of the later floors |
| Black Reliquary | Abilities of 10 of the 24 heroes, and what most camp skills do |
| Legend of Keepers | Whom the champions' abilities reach |
| Circus Electrique | Ranks of most abilities |
| WARSAW | Ranks of nearly all abilities |
| Vambrace: Cold Soul | Abilities of most enemies |

A `?` is "not found", never "none". So a search with `--from` or `--on` leaves out most of the last three games: ask once without them too.
