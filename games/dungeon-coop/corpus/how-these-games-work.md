# How these games work

The general idea of the games with fights in a line, across all of them. The real abilities, passives, effects, items, rooms, town and expedition of each game are in `games/`, one list per game; search them together with the card library with `../tools/search.py`. What a game does here is not a rule of ours: the rules are in `../design.md`.

## 1. The games

| Game | Line | Who acts | What it adds |
|---|---|---|---|
| Darkest Dungeon | 4 ranks a side | Each once a round, by speed | Abilities tied to ranks both ways; pushes, pulls; dead bodies hold ranks |
| Darkest Dungeon II | 4 ranks a side | Each once a round, by speed | Effects as tokens spent once; combo token; effects placed on a rank |
| Roguebook | 2 heroes, front and back | Players' turn, then enemies | Two heroes; the front one takes the hits; playing moves you |
| Shogun Showdown | One line of 4 to 12 cells, enemies on both sides | One step each | Every attack is a shape on a line; enemies hit each other |
| Iratus | 4 ranks a side | Each once a round | Watchers that hit whoever moves; aiming at a rank; stances broken by a push |
| Legend of Keepers | 3 monsters: front, middle, back | By speed | Every monster has a passive that serves the one in front or behind it |
| Across the Obelisk | Party of 4, online co-op for 2 to 4 | By speed | One rule per hero that everything feeds; effects that feed each other |
| Black Reliquary | 4 ranks a side | Each once a round | Darkest Dungeon with other enemies |
| Wildfrost | 2 rows, front unit is hit | Each unit has a countdown | Everyone shows when it will act |
| Monster Train | A column of units on a floor, front unit is hit | Units fight front to front | Front and back as targets; move a unit to front or back |
| Gwent | Front row and back row | One card each | One unit, a different ability in each row |
| Inscryption | 4 lanes facing each other | Side by side | Enemies that slide along the line; hits to left and right of the facing cell |
| Into the Breach | Grid | Enemies show attacks, players act, attacks land | Pushing an attacker so its shown attack hits something else |

Monster Train, Gwent, Inscryption and Into the Breach are in the card library, not in `games/`. `python3 tools/search.py --games` says how full each list is and what is missing.

## 2. A fight

- Two lines face each other, 3 or 4 a side; rank 1 is nearest the enemy. Each acts once a round, by speed.
- An ability names the ranks it works from and the ranks it reaches. Moving is an action of its own and swaps with whoever stands there.
- Lasting effects are few and the same for everyone: loses a turn, hurts each round, takes more, guarded, hits back, cannot be picked.
- Darkest Dungeon leaves a body in the rank for a while; in this game the gap closes at once.

## 3. Where abilities work from (Darkest Dungeon, 135 hero abilities)

| Usable from | Abilities |
|---|---|
| all 4 ranks | 42 |
| 3 ranks | 36 |
| 2 ranks | 50 |
| 1 rank | 7 |

- Front pair (24) and back pair (20) are the commonest two-rank forms; the middle pair is rare (6).
- Only a few signature abilities want one single rank, always rank 1.
- Heroes differ in how many ranks they are good in. Rooted: the Leper has 7 abilities in rank 1 and 1 in rank 4; the Arbalest has 2 in rank 1 and 7 in rank 4. Free: the Occultist has 5 or 6 everywhere.

## 4. What an ability hits

One target chosen among several ranks is by far the commonest. Hitting two or more at once always costs strength. Shapes: any one; front two choose one; front two together; back two together; middle two together; front three together; everyone; only the farthest; only the nearest.

## 5. Moving and acting in one ability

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
| Swap with the target; pass through; both recoil | Shogun Showdown | Shapes Darkest Dungeon does not have |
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

- Better if the other hero acted just before (Roguebook).
- One puts a token on an enemy, the other spends it (DD II, marks in DD).
- Whoever hits this enemy is healed (Across the Obelisk).
- Guard, and the guarded friend hits harder (Man-at-Arms).
- One hero's move carries the other: in a line of two, moving forward pushes the friend back.
- A fallen hero is brought back by the other (Roguebook).

## 8. Enemies

- Two or three moves each (2.5 on average), of different kinds.
- Every rank has a move: 71 of 72. 32 of the 72 use all their moves from any rank; the other 40 care about where they stand.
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

Extras that change any enemy (Shogun Showdown): cannot be moved; hits twice; gains a shield after each hurt; explodes; leaves a small one behind.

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

720 trinkets read. Most are a small number up and another down; those cannot be shown to the child. The ideas that can:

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

- Darkest Dungeon: a coach with new heroes, a guild that improves abilities, a smith that improves weapon and armour, a wagon that sells trinkets, a healer, rest houses, a memorial. Buildings are improved with things brought back from expeditions, and each looks better as it grows.
- Iratus: buildings are improved with parts won in fights, and minions are put to work in them.
- Shogun Showdown and Wildfrost: no town to manage; what is won unlocks new things for the next try.

## 12. The expedition, and losing

- Darkest Dungeon and Roguebook both let the players choose the way: a map of rooms with the kind of room shown (fight, treasure, rest, unknown).
- Most show a branching map and let the player pick the next stop by its kind.
- Losing: Darkest Dungeon and Iratus lose the fallen for good; Roguebook, Shogun Showdown and Wildfrost start the whole try again with something new unlocked.
