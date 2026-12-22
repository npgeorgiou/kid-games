# How these games work

The general idea of the games with fights in a line, across all of them. The real abilities, passives, effects, items, rooms, town and expedition of each game are in `games/`, one list per game; how to ask them is in `asking-the-games.md`. What a game does here is not a rule of ours: the rules are in `../design.md`.

## 1. The games

Only games whose fights are two lines of ranks. Card and grid games are in the Three Bases library.

| Game | Line | Who acts | What it adds |
|---|---|---|---|
| Darkest Dungeon | 4 ranks a side | Each once a round, by speed | Abilities tied to ranks both ways; pushes, pulls; dead bodies hold ranks |
| Darkest Dungeon II | 4 ranks a side | Each once a round, by speed | Effects as tokens spent once; combo token; effects placed on a rank |
| Black Reliquary | 4 ranks a side | Each once a round, by speed | Darkest Dungeon with other heroes, enemies and states |
| Iratus | 4 ranks a side | Each once a round | Watchers that hit whoever moves; aiming at a rank; stances broken by a push |
| Legend of Keepers | 3 places a side: front, middle, back | By speed | Every monster has a passive that serves the one in front or behind it |
| Circus Electrique | 4 places a side | One action each a round, by initiative; one may wait | Most skills work only from some places; a performer whose morale is gone leaves; using an item costs no action |
| WARSAW | 4 ranks deep, each with 2 rows | Sides alternate, as many actions as fighters; the same one may act again | Hitting across the rows is stronger; stamina and ammunition |
| Vambrace: Cold Soul | 4 ranks a side | One action each, by awareness; equal: the one nearer the front | Three reaches: near works from ranks 1-2 on 1-2 and hits harder; middle from anywhere on 1-2; far from anywhere on anyone |

## 2. A fight

- Two lines face each other, 3 or 4 a side; rank 1 is nearest the enemy. Each acts once a round, by speed.
- An ability names the ranks it works from and the ranks it reaches. Moving is an action of its own and swaps with whoever stands there.
- Lasting effects are few and the same for everyone: loses a turn, hurts each round, takes more, guarded, hits back, cannot be picked.
- Darkest Dungeon leaves a body in the rank for a while; in this game the gap closes at once.

## 3. Counted over the games

Fight abilities whose ranks are known, in percent: the four games with 4 ranks and enough known ranks, Darkest Dungeon / Darkest Dungeon II / Black Reliquary / Iratus. Fresh numbers, and the other games: `python3 tools/games.py counts`.

| | Player's side (585 abilities) | Enemies (1,350) |
|---|---|---|
| Work from all 4 ranks | 31 / 39 / 43 / 32 | 71 / 51 / 34 / 37 |
| Work from 3 ranks | 25 / 26 / 17 / 25 | 10 / 8 / 22 / 23 |
| Work from 2 ranks | 39 / 32 / 36 / 42 | 15 / 32 / 37 / 31 |
| Work from one rank only | 5 / 3 / 4 / 1 | 4 / 10 / 7 / 9 |
| Hit several at once | 22 / 13 / 14 / 23 | 25 / 27 / 20 / 28 |
| Also move the user | 17 / 11 / 11 / 25 | 19 / 17 / 21 / 37 |
| Also move someone else | 10 / 12 / 9 / 15 | 13 / 12 / 9 / 11 |
| Help the own side or the user | 27 / 28 / 20 / 28 | 18 / 19 / 30 / 30 |
| Stun | 10 / 9 / 10 / 7 | 11 / 6 / 6 / 11 |

- Of the two-rank forms, the front pair and the back pair are the usual ones; the middle pair is rare.
- Abilities of one ordinary fighter: a hero has 4 to 12 to choose from (Legend of Keepers' monsters 2), an enemy 2 or 3.
- Legend of Keepers and Vambrace hardly use the user's own rank: abilities work from anywhere, or by reach. Their interest is in whom they reach and who stands beside whom.

What one character often has together, more than chance, in at least four of the eight games:

| Player's side | Enemies |
|---|---|
| Heal and curing; hiding from hits (dodge) and stepping back | Healing and strengthening friends; curing with both |
| Stepping forward on one ability, back on another | Marking and using marks; marking and stepping back |
| Hurting itself and calming or frightening | Pushing and stunning |
| Taking good states away and stepping forward | Making the target act later and take more |
| Shuffling and stunning | Healing itself when hurt |

For one thing: `python3 tools/games.py together <word>`.

## 4. What an ability hits

One target chosen among several ranks is by far the commonest. Hitting two or more at once always costs strength. Shapes: any one; front two choose one; front two together; back two together; middle two together; front three together; everyone; only the farthest; only the nearest.

## 5. Moving and acting in one ability

Examples from Darkest Dungeon I and II; the other games' own: `python3 tools/search.py step_forward --kind ability --all`, and the same with `step_back`, `push`, `pull`, `swap`, `move_ally`.

| Shape | Seen in | What it does to play |
|---|---|---|
| Leap forward and hit hard | Grave Robber, from the back | Strong once, then stands in the wrong place |
| Hit and fall back | Highwayman, front rank only | Strong shot that leaves the front |
| Hide and fall back, next hit stronger | Grave Robber | Closes the loop with the leap |
| Step forward and answer hits | Highwayman, Man-at-Arms | Goes where the hits are, on purpose |
| Step forward, push the enemy back, stun | Man-at-Arms, Duelist | One rank won, one enemy misplaced |
| Hit from the back row, step forward | Crusader | Walks a slow hero home while useful |
| Dance: play from the back, jump to the front, big finish, back again | Jester | Each earlier ability makes the finish bigger |
| Most abilities move the user | Shieldbreaker, Duelist | A hero that is never still |
| Pull a back enemy to the front | Occultist, Bounty Hunter | The back enemy loses its best move and is in reach |
| Push the front enemy back | Leper, Bounty Hunter, Arbalest | The front enemy loses its best move |
| Shuffle | Plague Doctor | Breaks the enemy order, result unknown |
| Move a friend and help it | DD II Jester: friend forward and stronger, or back and protected | Two players' places change at once |
| Pull and hold: rooted, cannot move or be moved | DD II Hellion, Leper | Moving is denied to both sides |

## 6. Set-up and pay-off

| Set-up | Pay-off |
|---|---|
| Mark an enemy | Hits marked enemies much harder; each marked shot is another hero's |
| Stun | More damage to a stunned enemy |
| Blight | More damage to a blighted enemy |
| Burn | More damage to a burning enemy; damage passes to the one behind it |
| Hide | Next hit stronger, or cannot be guarded against |
| Play support | Final big hit grows with each earlier ability, then is weak for the rest of the fight |
| Take hits (mark self, taunt) | Answers each hit |
| Get tired from a big hit | One ability turns tiredness into damage |
| Save power, at a risk | Abilities that work only with power saved |
| Protect a friend | The guard is tougher; guarded friends hit harder |
| Bad effects on a friend | Take them on yourself; you are stronger when hurt |
| Poison on an enemy | Turn all of it into one hit now |
| Block on yourself | Spend it to root or stun the target (DD II Man-at-Arms) |

## 7. Two heroes together

- One puts a token on an enemy, the other spends it (DD II, marks in DD).
- Guard, and the guarded friend hits harder (Man-at-Arms).
- One hero's move carries the other: in a line of two, moving forward pushes the friend back.

## 8. Enemies

- Two or three abilities each, of different kinds, in all the games.
- Darkest Dungeon, ordinary monsters: every rank has a move, 71 of 72. 32 of the 72 use all their moves from any rank; the other 40 care about where they stand.
- The commonest rank form: strong move from home, weak move from the wrong rank that steps one rank home. Seen in at least 19 moves. Front fighters stumble forward; shooters shoot and step back; a few leap far at once.

| Job | What it does | Home | Beaten by |
|---|---|---|---|
| Bruiser | Hits one of the nearest hard | Front | Push back |
| Sweeper | Hits both front ranks | Front | Push back |
| Shooter | Hits the back heroes, harder if marked | Back | Pull forward |
| Marker | Marks a hero for the others | Back | Kill first, or break the pair |
| Guard | Takes a friend's hits, tougher meanwhile | Front | Stun it, or a hit that ignores guards |
| Drummer | Makes friends stronger or faster, hurts little | Back | Reach it early |
| Healer | Heals or strengthens a friend | Back | Reach it early |
| Puller | Pulls the back hero to the front | Any | Move back, root |
| Pusher | Pushes the front hero to the back | Front | Move forward again |
| Shuffler | Changes the heroes' order | Any | Heroes good in many ranks |
| Slower | Stuns or roots | Any | The free hero covers |
| Poisoner | Hurt over some rounds | Any | Heal, or finish it first |
| Splitter | Makes another of itself; two together may become a big one | Any | Hit all at once, or finish fast |
| Raiser | Brings a dead friend back | Back | Kill it first, or clear the body |
| Changer | Weak until it feeds or is hurt, then another, angrier one | Any | Finish before it changes |
| Bomb | Explodes on death or after a count | Front | Push it among its friends |
| Thief | Takes something and runs back | Any | Stop it before it leaves |
| Charger | Backs off one round, runs at everyone the next | Back | The wind-up is the warning |

Against 2 heroes in 2 places, puller, pusher and shuffler do the same thing: the heroes swap. They are one job in this game.

What goes together in a group; real groups with it: `python3 tools/games.py groups <word>`, and one whole group: `python3 tools/games.py group <game> "<group>"`.

- Marker and shooter: harmless apart, dangerous together.
- Guard in front of a drummer or healer: the guard says where not to hit.
- Puller and sweeper: the back hero is dragged into the sweep.
- Splitter and drummer: more bodies, each stronger.
- Raiser and bruisers: the order of killing is the puzzle.
- Pusher and poisoner: the heroes lose actions walking home while the poison works.

### Enemies that are one clear rule about ranks (Iratus)

| Enemy | Rule | What the player learns |
|---|---|---|
| Firethrower | Can attack only from the first rank; elsewhere he only walks forward and hardens | Keep him back |
| Demolition Expert | Walks to the front, then blows up the two on his left next turn | Push him back among his friends |
| Musketeer | Marks one: every musketeer hits it doubly until it moves | Move |
| Guard | Hits whoever moves | Stand still, or break his stance |
| Conscript | Winds up; next turn hits double | Interrupt him |
| Shield Maiden, Swordsman | Take a friend's hits; the Swordsman hits back | Do not hit that one |
| Doomsayer | Blesses a friend: when it dies the others are healed | Choose who falls first |
| Dwarven Warrior | Hardens at the back, then spends all armour in one hit | Do not leave him alone |
| Berserker | Stronger with every scare; then hits anyone, friends too | Finish him fast |
| Trader | When a friend is hit, it is cured and faster | Hit all at once |
| Ataman | Eats a weak friend to be whole again | Do not leave friends half dead |
| Mad Mage | Hits everyone but himself | Pull him forward; or let him |
| Keymaster, Inventor (bosses) | Refill the empty ranks with helpers | Hit the boss, or leave the helpers alive |

## 9. Rooms

| Game | What is met between fights |
|---|---|
| Darkest Dungeon, Black Reliquary | Objects standing in rooms and corridors, some of them only in one region; traps; an object may hide an enemy |
| Darkest Dungeon II | Stops on a forking road, each with a choice; a changed rule and a goal for each region |
| Iratus | Events with a choice, different ones on each floor |
| Legend of Keepers | Events between raids; traps and spells the player sets in his own rooms |
| Circus Electrique | Kinds of places on a street map; small games to win |
| WARSAW, Vambrace | Events with a choice in the streets, some with a price for either answer |

79 objects in Darkest Dungeon. Empty-handed, their outcomes split about evenly into good (83) and bad (86), with 44 that do nothing. For 45 of the 79, a certain item gives a better or a sure result.

| Kind | Object | Empty-handed | With the right item |
|---|---|---|---|
| Locked | Chest, cabinet, sarcophagus | Loot or a trap; some only trap | Key: more, safe. Shovel: opens, may break |
| Buried | Grave | Hurts | Shovel: treasure |
| Drink | Fountain, barrel, pool | Heals, calms or poisons | Holy water or herbs: always good |
| Food | Table, cart, carcass | Food or illness | Herbs: more food, safe |
| Holy | Altar, confession box | Stronger for the next fights, or a scare | Holy water: stronger still |
| Books | Shelf, scrolls | Shows rooms ahead, a new habit, or a scare | Some should not be burnt |
| Living | Spider web, old tree, giant oyster | Loot or a bite | Bandage, antidote or shovel: safe loot |
| Clothes | Suit of armour | Tougher for a while | |
| Nest | Cocoons | A fight | Torch: burns it, no fight |
| Dare | Shambler's altar | Nothing | Torch: calls a hard fight with a great prize |

Rules seen: the object looks like what it does; one item, one clear use on several objects; a dangerous thing also looks dangerous; the dare is always the player's choice.

## 10. Items

| Game | Kinds | What they mostly are |
|---|---|---|
| Darkest Dungeon, Black Reliquary | Trinkets worn; supplies used in rooms | More than half of them: one number up, another down |
| Darkest Dungeon II | Trinkets; combat items; things for the inn and for the coach | A tenth put something up and something down; many change what a state does |
| Iratus | Worn by the minion, some only by one kind; used once in a battle; potions; the master's own | Few have a bad side; many serve the whole squad |
| Legend of Keepers | Things that serve the whole dungeon | Over a quarter: stronger if something is true of a friend or his kind |
| Circus Electrique | Gadgets and things used up, without spending the action | One clear effect each |
| WARSAW | Weapons that give the ability itself | What you carry is what you can do |
| Vambrace | Relics, some for one class; things to use only at camp | Healing and loot |

720 trinkets of Darkest Dungeon read. A small number up and another down cannot be shown to the child. The ideas that can:

| Idea | Seen as |
|---|---|
| A reason to stand somewhere | 92 trinkets work only in a named rank: strong in rank 1, sharp-eyed or protected in rank 4, stronger in 2 and 4 but exposed in 1 and 3 |
| Does something when you hit | Pushes or pulls the target one rank; adds bleed; marks; heals a little; raises the other kind of attack |
| Does something when you are hit | Hits back; calms; the attacker is moved after a dodge |
| Does something when you kill | Next answer is a sure hit; the friend gets stronger and faster |
| Does something when you help | The healed friend is also cured; everyone else heals a little |
| Better when hurt, or when unhurt | Stronger below half; stronger only at full health |
| Better first, better last | Hits harder when acting first, or last |
| Better guard | Longer guard; tougher while guarding |
| Two halves of a set | A third effect only when both are worn |
| Uses up | Heals each turn a fixed number of times |

Combat items in DD II: one per hero, used once at the start of the turn without spending the action.

## 11. Town

| Game | Between expeditions |
|---|---|
| Darkest Dungeon | Coach with new heroes, guild that improves abilities, smith, wagon that sells, healer, rest houses, memorial. Improved with things brought back, and each looks better as it grows |
| Darkest Dungeon II | An inn after each region: rest, buy, better abilities; an altar where candles open new things for later runs |
| Black Reliquary | The same on an airship; extra rooms bought once give lasting bonuses |
| Iratus | Buildings improved with parts won in fights; minions put to work in them |
| Legend of Keepers | Weeks to spend: rest, training, a task, each for some monsters |
| Circus Electrique | The circus itself: a show every day; who performs cannot fight that day |
| WARSAW | A hideout: the wounded rest, a trader, repairs, recruits, a memorial; the city's districts fall if left alone |
| Vambrace | A town to walk in, with people to talk to |

## 12. The expedition, and losing

- The way: rooms on a map (Darkest Dungeon, Black Reliquary, Iratus), a forking road (Darkest Dungeon II), streets (Circus Electrique, WARSAW, Vambrace). The next stop's kind is shown or can be scouted. Several have no turning back: Iratus, Circus Electrique.
- What runs out on the way: light (both Darkest Dungeons, Black Reliquary): dark is more dangerous and, except in II, richer; steps (WARSAW).
- Resting: a camp once in a while, where a meal and a few helps are chosen (Darkest Dungeon, Black Reliquary, Vambrace); an inn (Darkest Dungeon II).
- Losing: the fallen are gone for good in most. Circus Electrique lets the fight be started again. A lost group loses the loot; in Darkest Dungeon the worn trinkets can be won back from a monster that took them. Fleeing is allowed in most, at a price.
- Reward: Legend of Keepers shows three after each raid, pick one.

All of it for one game: `python3 tools/search.py --kind run --game iratus --all`; the same with `town` and `room`.
