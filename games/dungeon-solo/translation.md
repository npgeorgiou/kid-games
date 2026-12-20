# The soup's card words in this game

The soups speak of cards, hands, decks and turns; this game has a 3x3 board, a hero on one tile, steps, tiles that work when stepped on, and a refill. This file says what each soup word is here. A unit's text uses the right-hand words only. A word with several rows is a choice for the family's feeling; a word marked **new** needs a tile or rule the game does not have yet, and the owner approves it before it is built.

## The game's parts a card word can become

Hero: fists, hearts, armor, gold, passive item, active item, 3 more item slots, active button (once per use, shrine refills it). Tile: monster (hearts, fists, age), potion, armor, gold, chest, keg, fireball, lightning, dynamite, knife, poison, food, shrine, merchant, torch and the rest of `tiles.md`. Board: touching, row, column, edge, corner, middle, how many tiles of a kind, which tile touches which. Time: a step is one tick; each fist exchange is a tick; the refill after every step; kills counted toward the boss.

## Where cards are kept

| Card word | In this game | Why it fits |
|---|---|---|
| deck, draw pile | the refill pool: the kinds of tile the refill draws from, and their chances | the refill is a random draw from it |
| draw | the refill brings an extra tile now (a second refill), or the hero sees the next tile (**new**: a preview tile) | a card drawn is a tile arriving |
| hand, in_hand_buff | the tiles touching the hero: the ones he can step on next | a hand is what you can play now |
| play_card, activated, keyword_used | the hero steps onto a tile and it works | "play" is use |
| discard | a tile is removed and leaves a hole the refill fills; or the tile is replaced by another kind | a card leaves play |
| create, created | a new tile appears on a chosen tile of the board (a unit puts a tile where it stands or touches) (**new**: tiles other than the refill make tiles) | a card made out of nothing |
| shuffle_into_deck | a tile kind is added to the refill pool (**new**: the pool changes during a level) | the deck gets a card |
| return_to_hand, recalled | a tile is taken off the board and goes back to the pool; the refill fills the hole | the card goes back to where it came from |
| obliterate | a tile removed with nothing coming back to the pool | gone for good |
| choose_card | the hero (not chance) picks which of 2 tiles the refill gives (**new**: pick-one refill) | a choice among cards |
| copy | a tile becomes a copy of a touching tile (stats, ability) | cloning |
| copy_keywords | a tile gets the abilities of the tiles touching it | borrowing abilities |
| countdown_done | a tile that counts steps and then does its thing (fuse bomb, ripening chest, age of a monster) | a timed effect |
| round_end, turn_end | after the hero's step and the refill | the end of a tick |
| round_start, turn_start | when the hero is about to step: the board before his move | the start of a tick |
| shuffled | the refill pool is reordered, or the whole board is re-rolled (Reedstalkers' active) | a re-deal |

## Costs and resources

| Card word | In this game | Why it fits |
|---|---|---|
| mana_gain, resource_gain, base_resource_gain | gold gained, or armor gained, or hearts healed: the family's feeling says which | each is something the hero spends or lives on |
| max_mana_change | an item slot opens or closes (**new**), or the hero's armor stops at 10 and a unit lowers that stop | a bigger or smaller pool |
| cost_change, cost_reduction, free_play | a tile that takes no step (the hero stays put), or an item that costs less gold to buy, or a tile used for free once | cost is steps and gold |
| high_cost | a tile that costs hearts, gold or armor to step on (tomb, merchant) | pay to use |
| heal | hearts of the hero up; or a monster's hearts up | heal is both |
| lifesteal | a monster heals by the hearts it hits for | hit and heal at once |
| cheat_death | a tile or monster that survives one killing blow with 1 heart | the second life |

## Strength, abilities and growth

| Card word | In this game | Why it fits |
|---|---|---|
| stat_change, stat_set | a monster's fists or hearts goes up, down, or is set to a number; the hero's fists, armor or hearts likewise | the three numbers are all there are |
| permanent_growth, grow, level_up | a monster's fists or hearts rise with age (steps it has sat on the board) or with kills | a tile that waits grows |
| temporary_buff | a rise that ends after a number of steps or when the hero steps on a given tile | the same, with an end |
| give_keyword, give_ability, keyword_action | a monster gets an ability of the family (a hook) from another tile | abilities are the keywords |
| remove_keyword | a monster loses its ability; the hero's passive or active is switched off (silence) | the hero's two abilities are items too |
| silence | the hero's passive or active item is off for some steps; silence is nearly standalone in the library, so a unit about it has little to take from the soup and needs the game's own basis | the lab already has a switch for each of the two |
| immunity, negate_damage, damage_reduction, shield | a monster takes no damage from fists, fireballs or knives for a while; or takes less | the damage hooks |
| first_strike | a monster hits before the exchange (the hero loses hearts first) (**new** timing) | order inside the tick |
| excess_damage | a hit's extra beyond the kill carries to the next tile in a line, or to the hero | overkill |
| strike, strikes, attack_now, start_attack | a monster hits the hero when he steps on it, or a fight starts when a tile is touched (**new**: monsters that start a fight) | a fight is a mutual exchange |
| multi_attack, double hit | the monster hits twice in an exchange | two strikes |
| survives_damage | a monster has 1 heart left after a blow | the "last heart" trigger |
| cant, cant_attack | a monster does no damage while a condition holds (frost) | `frost` exists |

## Moving things

| Card word | In this game | Why it fits |
|---|---|---|
| move, forced_movement, moves, moves_onto | a tile moves onto a touching tile, or two tiles swap; tiles otherwise never move, so a mover is a **new** kind of monster | the board is fixed unless a unit moves it |
| swap | two touching tiles trade places (Collision's active) | exists |
| positional, placement_rules | where on the board it stands: edge, corner, middle, row, column | Collision's passive |
| attach, merge_attach, equipped | a tile joins another tile and becomes one with its abilities and numbers (**new**) | a card tucked under another |
| board_clog | monster tiles fill the board, fewer tiles that help | the refill picks monsters more |
| set_terrain | a tile kind is placed under others: a floor that changes what happens on it (**new**: a tile layer) | the board has a ground |
| taunt | the hero must step on this tile before others touching it (**new**: a blocking monster) | forced target |
| immobilize | the hero cannot step on a tile for some steps | the hero's move is limited |

## Killing and dying

| Card word | In this game | Why it fits |
|---|---|---|
| kill, dies, killed, leaves_play, sacrifice | a monster is killed by the hero, by a tile, or by another monster; a monster is given up on purpose by a unit for an effect | the tile is gone and refilled |
| revive | a killed tile comes back once at 1 heart (**new**: the tile returns instead of refilling) | the killed return |
| summon, summoned | a monster tile put on the board where a tile is removed (the refill gives a monster of the family) | summon is a refill of a chosen kind |
| damage, aoe_damage, damaged, ranged | hearts lost by monsters from kegs, fireballs, lightning, knives, dynamite, or a unit's own hit: one tile, a row, a column, all touching | the hurting tiles |
| damage_over_time | poison on a monster or on the hero for some steps | poison exists |
| sacrifice | a monster dies on purpose to pay for another's effect | a cost in monsters |

## Information, theft and tricks

| Card word | In this game | Why it fits |
|---|---|---|
| steal | gold taken from the hero by a monster, or an item taken for the level (**new**: item theft) | gold exists, items too |
| information | the hero sees the next refill tile or a hidden number (**new**) | a preview |
| disruption, hand_disruption, junk_cards | tiles that do nothing but fill the board (a rock, a dead tile) (**new**), or tiles that hurt the hero when touching | clog the hand |
| bounce | a tile is sent back to the pool, as `return_to_hand` | same |
| banish | a tile is removed for some steps and comes back later (**new**) | removed, not dead |
| repeat, repeat_trigger, increase_effect | a tile's effect happens twice, or a number grows each time (Arcanists' passive makes tiles work twice) | exists |
| spell_power | a stat that makes tiles hit harder: the hero's fists or a count of used tiles | the library's own spell power is Strength, Focus and similar stat-raisers |

## What the soup's reactions are here

The reactions of the soups are "B fires when X" and "B counts X". In this game:

| Reaction | In this game |
|---|---|
| fires when played, activated | when the hero steps on a tile, or taps his active |
| fires when turn_end, round_end | after each step and refill |
| fires when summoned, created | when a tile is put on the board by the refill or a unit |
| fires when damaged, survives_damage | when a monster loses hearts and when it keeps 1 |
| fires when dies, killed, leaves_play | when a tile is killed or removed |
| fires when strikes, attacks | when a monster hits the hero or the hero hits it |
| fires when stat_changed, given_keyword | when a number or ability on the board changes |
| fires when drawn, shuffled, discarded, recalled | when the refill brings, reorders, removes or returns a tile |
| fires when countdown_done | when a timer tile finishes |
| fires when moves, moves_onto | when a tile moves (**new**) or the hero steps |
| fires when healed, resource_gained | when the hero or a monster gains hearts, gold or armor |
| counts X of unit | the number of monsters (of a kind, a family, touching, in the row) with that property, now or since the level began |
| counts moves | the steps the hero has taken |
| counts dies, created, summoned, damaged | the kills, new tiles, new monsters and wounds so far |

## New tiles and rules the soup points to

Each of these opens a family. A tile or rule is built only when a unit needs it and the owner says yes.

- **Preview tile / pick-one refill** (draw, choose_card, information): the hero sees or chooses from the next refill.
- **Refill changes** (shuffle_into_deck, create, summon, set_terrain): units put kinds into the pool, or make tiles themselves.
- **Mover monsters** (move, forced_movement, swap): tiles that walk or push; the first tiles that move.
- **Taunt and first strike** (taunt, first_strike, immobilize): which tile the hero must or cannot step on, and who hits first.
- **Attachments and layers** (attach, set_terrain, copy): tiles that carry or copy others.
- **Returning tiles** (revive, banish, return_to_hand): tiles that come back.
- **Thieves' tiles** (steal, information): a tile that takes gold or an item.
- **Timers** (countdown_done, level_up, grow): tiles with an age or a fuse.
- **Slots** (max_mana_change, equipped): item slots opened or closed by tiles.
