# The cards in this game's words

Library: 8,322 cards of 10 games and their card-to-card lines, plus the owner's 12 factions. Asked with `tools/library.py` and the library's own `ask.py`. Card names are pointers to the source only, never used in the game.

## 1. Its words in this game

| Library word | Here |
|---|---|
| row, lane, column | rank |
| adjacent, supported ally, the one to my right | the friend: in a party of two, the other hero; for enemies, the rank in front or behind |
| surrounding, near, around it (enemies) | the enemies nearest to it: for a hero in front, enemy ranks 1 and 2 |
| facing, opposing | the enemy in the mirrored rank: enemy ranks 1 and 2 only, since the heroes have 2 |
| push, when all places are filled | swaps with whoever stands there |
| a card that works by itself (when, whenever, at round end) | an item; no character has passives |
| ranged, long reach | hits a rank that is not the nearest |
| move, dash, jump | change rank as part of an ability |
| push, pull, move to the other row | change an enemy's rank |
| cannot move, rooted | can neither move nor be moved |
| on play, order | the ability is used |
| round start, round end | the same |
| summon, token | a small body on a free rank. The hero side has 2 places and the enemy side starts with all 4 filled, so there is room only where someone fell |
| terrain, row effect | something left on a rank |
| frost, ice on a row | left on a rank, like terrain; what standing on it does is not decided (not the same as freeze) |
| freeze, stun, dazed | loses its next action |
| attack zero | acts, but its hit does nothing |
| silence, lock | one of its 3 abilities is off |
| card copied, trigger repeated | an ability is done again |
| cost less, play free | does not use up the action |
| draw, hand, deck, discard, resources | nothing; not used |

Pushing and pulling, swapping, something left on the ground, rooting and holding an enemy's strike all have a place here.

## 2. One unit, another ability in each row

The nearest thing in the library to abilities tied to ranks: 61 Gwent units have one ability in front and another at the back, and 97 more have one that works in one row only.

| Front | Back | Example |
|---|---|---|
| Hurt one a lot | Hurt many a little | Milaen |
| Help one a lot | Help many a little | Prince Stennis |
| Hurt an enemy | Help a friend | Vrihedd Officer |
| Hurt now | Hurt over time | Panther |
| Hurt | Switch an ability off | Morenn |
| Hurt | Move someone | Trained Hawk |
| Hurt everyone else | Help everyone else | Yennefer of Vengerberg |
| Switch an ability off | Switch it back on | Aguara |
| Protect self | Bring helpers | Dwarven Chariot |

- Six of them do both at once under a condition (a certain friend in play, a price paid): a clear upgrade.
- A pair of opposites in two rows is learnt as one thing, not two.

## 3. Moving and acting in one card

Combinations found in the library, in ranks. "No" means the question gave no card in the six board and lane games asked.

| Combination | How it is done | Seen in |
|---|---|---|
| Two-step loop | From the front: go back and heal. From the back: go forward and hit | Treant Boar; Battering Ram without the heal |
| Moves by itself every round | At round end changes row and hits, or helps from the other row | Cat Witcher, Gezras of Leyda |
| Charged, then goes | Gathers armour at the back; when full, steps to the front | Ard Feainn Heavy Cavalry |
| Hurt, then goes | When its armour breaks it steps forward and hits the strongest | Redanian Knight |
| Move anyone: foe hurt, friend helped | One ability, two uses | Vrihedd Dragoon, Guerilla Tactics |
| Push and hit; more if alone there | | Making a Bomb |
| Push; more hurt for each one passed | | Cat Witcher Saboteur |
| Push; more hurt for each one already there | | Whale Harpooner |
| Push into something left on the rank | | Wild Hunt Bruiser |
| Pull all to me, then hit all beside me | | Armed Schemers |
| Push a stronger one away before it is fought | | Windmakers |
| Push; if it dies, follow it | | Eloth the Ignited |
| Swap two friends and shield both | | Stand United |
| Swap places and take over what held the other | | Teleporter |
| Throw the near one behind you | | Vice Fist |
| Shoot, and leave smoke behind you: who stands there cannot attack | | Rocket Artillery |
| Move to the front and armour up | | March of Shields |
| Hit and send to the back | | Crypt Builder, Hosting Kin |
| Weak hit and drag to the front | | Vine Grasp |
| Slides along the line each round, pushing or leaving a small body | | Hefty, Rampager, Skeleton Crew |
| Goes to face whoever has no one in front | | Guardian |
| Hurts whoever moves in front of it | | Sentry |
| Taunt and strike back | no card | |
| Swap and shield | no card there; one in Runeterra | |

## 4. Acting on the friend

34 Runeterra cards act on the one beside them when they attack. In a party of two the friend is always the target, so nothing has to be chosen.

- Give the friend: strength, defence, first hit, healing by hitting, a shield, cannot be blocked.
- Trade: hurt the friend a little and grow; take all of the friend's hits this round; both get tougher.
- Share: give the friend all my good effects; grow to the friend's strength; the friend grows to mine.
- Pass on: what I gave you, you give on.
- Answers: a friend that got a shield also gets strength; the first time I heal a hurt friend something extra happens.

## 5. The 12 factions

For each: its idea and the parts that exist in this game, from the faction's own lists in `kernel_factions.md`. Parts that happen by themselves (at round end, when hurt, when healed) are for items, or become a condition of a used ability.

**Arcanists.** Abilities make abilities stronger.
- Parts: the next ability is stronger; more if the last action was also a spell; do the friend's ability again; hit many; take the strength of the enemy facing me; send an enemy back.

**Menders.** Do not fall, and healing hurts the enemy.
- Parts: heal the one in front; too much healing becomes armour; my hits heal the most hurt friend; a hit for each heal; survive one deadly hit; bring back; block that wears off.

**Legion.** Strong together.
- With two heroes it counts actions, not bodies: each hit this round, both heroes in neighbouring ranks, each enemy fallen. As enemies it counts bodies.
- Parts: stronger for each attack the side made; attack, then change places with the friend behind; a kill gives another attack; two are bonded: a gain goes to both, a wound is split, the survivor takes the strength; everyone stronger this round.

**Bastion.** You cannot get through, and trying hurts.
- Parts: enemies must hit me; hit with defence instead of strength; whoever is moved in front of me cannot attack; more defence if untouched this round; absorb one hit; push away; switch an ability off; remove for good.

**Ascendants.** Grow in the back, then step forward.
- Parts: grow at round end unless in rank 1; the one in front of me grows; grow after a kill or a survived hit; hit the mirrored rank; leave my gains to the friend when I fall; a hit too strong goes on to the next.
- It is the one faction whose idea is a journey through ranks.

**Collision.** Shoves.
- Parts: push any direction; a push swaps the two, and being swapped may hurt; run forward and push the first in the way; swap; cannot be pushed; something good when I arrive in a new rank.
- With ranks this is the richest one: every push also spoils an enemy's next move.

**Thieves.** Uses what is the enemy's.
- Parts: see the enemy's next move; do a copy of an enemy's ability; stand among the enemies and hit from behind; take an item; fill their ranks with rubbish; send back.

**Rotborn.** The dead stay, and spread.
- Parts: the dead leave a body that holds the rank; a mass spreads into a free rank; a rank gets weaker; eat your own to grow; destroy outright.
- Bodies that hold ranks are already Darkest Dungeon's rule.

**Reedstalkers.** Many small hits, in and out.
- Parts: hit twice; hit many; poison; weaken; slip back after a hit.

**Frostborn.** Freeze, wait, then strike big.
- Parts: an enemy's hit does nothing; hit many; heal each round; saved turns make the next hit bigger; send back.

**Devourers.** Give something up for strength.
- Parts: give up health, the friend's strength doubles; eat a small one; swap; remove for good; bring back; survive one deadly hit.

**Growers.** Stand still and grow.
- Parts: grow while standing still; taunt; root an enemy; hit twice; hit a whole line; hit with defence; stronger beside someone rooted.
- The opposite of moving freely: its cost is the turn it does not move.

## 6. Asking by faction

`threes <faction>` finds groups whose cards all carry the faction's concepts. The concepts are wide, so one group can come up for several factions: the parts in section 5 decide which faction it belongs to.
