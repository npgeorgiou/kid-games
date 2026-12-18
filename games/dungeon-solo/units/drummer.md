# drummer

## Feeling
A levy that is brave only in ranks.

## Research
| R | Game | Card | Query | What it does | Gives | Fits |
|---|---|---|---|---|---|---|
| R1 | faeria | Kobold Barracks | both | Adjacent friendly creatures get +2/+0 | strength to touching | Fits |
| R2 | gwent | Commander's Horn | both | Boost 5 adjacent units by 2 | strength to touching | Fits |
| R3 | duelyst | Bonereaper | compare | Provoke; at end of turn 2 damage to enemy minions around it | guard, and hits the enemy from where it stands | Fits, as the guard |
| R4 | faeria | Devouring Plant | together | Taunt; 2 damage to adjacent enemy creatures each turn | guard, and hits the enemy | Fits |
| R5 | duelyst | Earth Sister Taygete | cares | Whenever it takes damage, that much damage to nearby enemies | hits the enemy when it is hit | Fits, 1 to the hero at most |
| R6 | duelyst | Red Synja | cares | Whenever your General takes damage, 7 damage to a random nearby enemy minion | hits the enemy when another is hit | Fits as "when a touching monster is hit" |
| R7 | gwent | Heymaey Protector | cares | Whenever an adjacent unit takes damage, boost self by 1 | grows when a neighbour is hit | Fits |
| R8 | gwent | Yoana | cares | Charge; whenever an adjacent unit takes damage (rest of its text not read) | unknown | unknown |
| R9 | stormbound | Divine Reptiles | cares | After surviving damage, 2-6 damage to a random surrounding unit | hits near it after a hit | Fits |
| R10 | duelyst | Vigilator | both | When built, nearby friendly minions get +3 Health | hearts to touching | Fits |
| R11 | duelyst | Lux Ignis | both | At end of turn restores 2 Health to all nearby friendly minions | hearts to touching, each turn | Fits |
| R12 | gwent | Wagenburg | both | At end of turn gives 1 Armor to adjacent units | toughness to touching, each turn | Armor breaks: monsters have none; as hearts it fits |
| R13 | gwent | Armorer's Workshop | both | Boost 3 adjacent units by 2 and give them 2 Armor | strength and toughness | Armor breaks; two things at once |
| R14 | gwent | Prophet Lebioda | fed | Whenever you play a unit next to it, give it a Shield | absorbs one hit of the touching | Fits as a guard |
| R15 | faeria | Emerald Salamander | both | Gift: 2 damage to adjacent enemy creatures; adjacent friendly +2/+2 | strength and hearts to touching | Fits, one thing only |
| R16 | runeterra | Crimson Pigeon | keyword_lift | Support: deal 1 to the supported ally to give itself +1/+1 | self strength by hurting an ally | unknown |
| R17 | gwent | Bear Witcher Quartermaster | makes | Order: damage an allied unit by 1, then spawn a Witcher Student on this row | damage to an ally | Does not fit: summons |
| R18 | runeterra | Taric | chains | Support: give me and my supported ally Tough this round | toughness to the neighbour ally | Fits as a guard |
| R19 | duelyst | Night Watcher | feeds | Forcefield; whenever any player summons a minion with Rush, exhaust it | absorbs the first damage | Fits as a guard |

## Situation
The kill-order loop: each unit is hard to kill because of another, the first because of the last: Drummer (strength) > Quartermaster (hearts) > Skirmisher (hits back) > Guard (nothing can hit) > Drummer.

## Candidates
| Unit | Candidate | Source | Makes hard | Chosen |
|---|---|---|---|---|
| drummer | Kobold Barracks: touching monsters +2 fists | R1 | Quartermaster | yes |
| drummer | Commander's Horn: boost touching by 2 | R2 | Quartermaster | no |
| drummer | Emerald Salamander: strength and hearts together | R15 | Quartermaster | no |

## Test games
With: hearts lost 35.4, won 62%
Without: hearts lost 36.7, won 79%
Pick differs: 1%
Situation: 20%

## Rule check
| Rule | Verdict | Note |
|---|---|---|
| W1 | ok | not touched by this unit |
| W2 | ok | not touched by this unit |
| W3 | ok | not touched by this unit |
| W4 | ok | not touched by this unit |
| W5 | ok | drawn as fists and hearts, no numerals |
| W6 | ok | not touched by this unit |
| W7 | ok | not touched by this unit |
| W8 | ok | not touched by this unit |
| W9 | ok | not touched by this unit |
| W10 | ok | not touched by this unit |
| W11 | ok | not touched by this unit |
| W12 | ok | not touched by this unit |
| W13 | ok | not touched by this unit |
| W14 | ok | not touched by this unit |
| W15 | ok | not touched by this unit |
| W16 | ok | a skirmisher hits back only for the hero's strike, never for a blast |
| W17 | ok | Drummer, Guard, Skirmisher, Quartermaster and the boss are 5 |
| W18 | ok | not touched by this unit |
| W19 | ok | not touched by this unit |
| W20 | ok | not touched by this unit |
| W21 | ok | not touched by this unit |
| W22 | ok | not touched by this unit |
| W23 | ok | not touched by this unit |
| W24 | ok | not touched by this unit |
| F1 | ok | not touched by this unit |
| F2 | ok | not touched by this unit |
| F3 | ok | not touched by this unit |
| F4 | ok | each ability changes one thing |
| F5 | ok | bonuses stack with no cap, by the owner |
| F6 | ok | not touched by this unit |
| F7 | ok | every trigger is a neighbour or a strike |
| F8 | ok | the skirmisher takes 1 of armor or hearts |
| F9 | ok | not touched by this unit |
| F10 | ok | not touched by this unit |
| F11 | ok | not touched by this unit |
| F12 | ok | Drummer and Quartermaster both only change a number; F12 is not the owner's rule and his loop wins (flagged to him) |

## Owner yes
Owner yes: now build game with all items I said, and run tests for that level we built now with the Legion we agreed
