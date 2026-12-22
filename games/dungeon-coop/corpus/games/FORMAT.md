# The form of the game lists

One file per game, `<game>.tsv`: `darkest_dungeon`, `darkest_dungeon_2`, `iratus`, `black_reliquary`, `legend_of_keepers`, `circus_electrique`, `warsaw`, `vambrace_cold_soul`. Only games whose fights are two lines of ranks. Checked by `python3 tools/check_lists.py`.

Top of a file, each on a line of its own:

    # <Game name>
    # source: <address>                     one line per source
    # have: <what> <n> of <m>, <address of the list that gives m>     one line per kind of thing: heroes, enemies, items ...
    # missing: <what>, <why>                only when something could not be found anywhere

Then the header line and the rows, 12 columns with a tab between. Never an empty cell: `-` = does not apply, `?` = applies but not found. Never guess: `?` is right, a guess is wrong.

| Column | Holds |
|---|---|
| kind | `character` `ability` `passive` `effect` `item` `room` `town` `run` |
| side | `player` = the side the human plays (also when they are monsters), `enemy`, `any` |
| group | enemy family or area; item type (trinket, combat item, potion ...); room type; else `-` |
| who | the character that has it, or the one an item is only for; else `-` |
| name | the name in the game |
| from | ranks it works from, 1 = nearest the other side: `12`, `1234`, `4`; `-` or `?` |
| on | whom it reaches: `enemy:12` `ally:1234` `self` `anyone:1234` `rank:3` (a place, not a person), two with `+`: `enemy:12+self`. "enemy" = the other side of whoever uses it. `-` or `?` for the ranks: `enemy:?` |
| targets | `one`, `all` (every rank in "on" at once), `2` or `3` (that many at once), `4` (four or more, not all), `random`, `-`, `?` |
| does | what happens, in plain words, at most 30 words, the most important first. No game words that need explaining |
| numbers | the numbers as the game gives them, first level, separated by `; `: `damage 4-8; stun 100%; 3 rounds; cooldown 2`. Else `-` |
| tags | from the list below, separated by a space, at least one for ability, passive, effect and item. Else `-` |
| source | short address of the page: `darkestdungeon.wiki.gg/wiki/Hellion` |

## What each kind is

- `character`: every hero, minion, monster and boss, one row. does = how it plays, in a sentence. numbers = `life 26; speed 7; damage 6-11; dodge 5; armour 0`, first level, and `size 2` when it fills more than one rank.
- `ability`: everything used on a turn, one row each, first level. An upgrade that changes what it does (not only its numbers) is said in "does" after `Better:`.
- `passive`: what a character has all the time; quirks, traits, talents.
- `effect`: every lasting state (stun, bleed, mark, token ...): what it does, how it ends, whether it adds up.
- `item`: everything worn, carried or used up. A set: `Set with <item>:` in "does".
- `room`: everything found or met outside a fight: objects, events, traps, kinds of rooms, with each choice and its result.
- `town`: every building or place between expeditions, what it does, what its upgrades give.
- `run`: rules of the whole: turn order, moving, bodies, dying, length and shape of an expedition, choosing the way, supplies, light or cold, resting, rewards, losing, difficulty.

Only what a source says stands in a row: nothing worked out, matched by likeness or taken over from another game. What no source says is `?`.

## Tags

A tag says what the thing does or cares about.

| Tags | Meaning |
|---|---|
| hit strong_hit many | hurts; hurts much more than its other abilities; more than one at once |
| push pull swap shuffle move_ally | changes others' ranks |
| step_forward step_back | the user changes rank |
| stun sleep later sooner extra_action hold | loses a turn; until hit; acts later; acts sooner; acts again; cannot move |
| bleed blight burn frost | hurts or harms over time, by kind |
| mark uses_mark | marks a target; does more on a marked one |
| guard taunt riposte thorns | takes a friend's hits; must be hit; hits back; whoever hits is hurt |
| hide reveal | cannot be picked; undoes it |
| block armour dodge | stops or halves a hit; every hit smaller; may avoid it |
| ignore_defence break_defence | goes through; removes it |
| heal heal_over_time cure survive revive drain | heal; over rounds; removes harm; survives a deadly hit; brings back; heals by hurting |
| strengthen weaken vulnerable blind | hits harder; softer; takes more; misses more |
| fear calm | harms or restores nerve, morale, stress |
| remove_good remove_bad steal copy | good states off; bad states off; taken over; copied |
| summon transform eat_ally execute body | brings another; becomes another; uses up a friend; kills a weak one outright; needs, makes or clears a body |
| self_harm stance windup cooldown limited_uses cost | hurts its user; a kept posture; happens next turn; waits; few times; paid with something |
| rank_effect trap | lies on a place; waits for someone |
| rank_condition ally_condition hurt_condition kill_condition first_last | depends on the rank; on friends; on how hurt; on a kill; on acting first or last |
| disease control flee | gives an illness; makes others act against their own side; leaves the fight or makes others leave |
| resist luck loot light travel | resists harm; critical hits; more loot; light or cold; for the way, not the fight |

A row whose "does" is `?` has the tag `-`.

A tag that is really missing: write the row with the nearest tag and tell it in your report; do not invent one.
