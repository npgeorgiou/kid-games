# Asking the games and the cards

One tool, `python3 tools/ask.py <question>`, for everything: the eight rank games and the Three Bases library. Without a question it lists them all; `python3 tools/ask.py words` lists the words.

- The **rank games** show how a thing is done with ranks, who does it, and what enemy groups are made of.
- The **card library** shows which abilities belong together: 3,029 real decks. It knows nothing of ranks.
- Answers are short on purpose: name, ranks, tags. `1234>e12*` = works from ranks 1 to 4, reaches enemy ranks 1 and 2, all at once (`a` ally, `x` anyone, `?` not known). Read whole texts only of what looks good: `show`. `--text` and `--more` cost several times as much.

## Which question when

| While designing | Ask |
|---|---|
| **A faction**, first of all | `faction Collision` |
| Which ideas of cards hold it together? | `threes push`, `pairs push stun`, `ideas move` |
| Ground nobody has used? | `rare` |
| **An enemy family** | |
| Families where this is common, one of them whole | `groups summon`, `group iratus "Dwarf Tunnels"` |
| Which jobs does a family need? | `jobs` |
| Who really stands beside whom, in which rank, how many of a kind? | `fights`, `fights Bishop` |
| Who sets up, who profits? | `feeds mark uses_mark --side enemy` |
| **A hero or one enemy** | |
| Who has these things, each by another ability? | `kits push stun --side player` |
| What else fits someone who does this? | `together taunt` |
| Who is like this one? | `twins "Man-at-Arms"` |
| What can it do from each rank? Is it ever stuck? | `ranks Hellion` |
| How would the players beat it? | `beat "Swine Skiver"` |
| **An ability** | |
| How is it done with ranks? | `find pull --kind ability` |
| What is done from there, or to there? | `find --from 1 --on enemy:4 --kind ability` |
| More like this one | `like "Come Hither"` |
| Both things in one character, in games and cards | `combo push stun` |
| What gets better by it? | `profits stun` |
| What works against it? | `counters guard` |
| What must it cost? | `price stun` |
| How strong is usual? | `stats`, `counts` |
| **The other abilities**, from a card already chosen | `around "Repulsor Beast"`, `same_decks "Magneto" "Kraven"`, `cards push` |
| **An item** | `find push --kind item`, `find --who Jester --kind item`, `whens heal --kind item` |
| **A passive or lasting state** | `find thorns --kind passive`, `find stun --kind effect` |
| **A room, the town, the expedition** | `find treasure --kind room`, `find --kind town --game ir`, `find light --kind run` |
| Everything about one thing | `show dd:Hellion` |
| Anything else | `sql "select who,name,rel from thing where rel>1.5 and froms='4'"` |

## Rules of use

- Ask before proposing, and again when the owner has an idea or rejects something. Never patch from the head.
- Look at several games: `--game br` and the like, when all answers are from Darkest Dungeon.
- Take what a thing does to play, not its name or numbers. We have 2 hero ranks against 4: an ability reaching hero ranks 3 and 4 has to be thought again.
- An ability stands alone (`../design.md`): of what `feeds` and `profits` show take marks and the like, never an ability that does nothing without another.
- The abilities of one character come from cards really played together. The commit check asks the library itself; a card without a partner needs `; guess: <why>` at the end of its line.
- How to choose among chains of cards, and what the library cannot tell: `asking-the-library.md`.
- If `faction` brings the wrong characters, correct the words in `factions-in-tags.tsv`.

## What the numbers mean

`price` compares an ability's damage with the usual damage of the same character. `stats` gives low / usual / high. `jobs` and `beat` are worked out from the tags, so a job is a hint, not the game's own word. `fights` are the game's own tables, only for Darkest Dungeon II.

## Gaps

`python3 tools/check_lists.py --short` says how full each list is. A `?` is "not found", never "none": a question with `--from` or `--on` leaves such abilities out.
