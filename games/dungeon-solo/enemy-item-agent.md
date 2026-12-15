# Fresh agent: monster families and item effects

Written without seeing `enemy-item-options.md`, from `enemy-item-brief.md`.

## Terms

| Term | Meaning |
|---|---|
| Beside | Up, down, left or right of the tile |
| Kin | A monster of the same family |
| Kin bonus | All bonuses a monster gets from its neighbours, together at most +2 |
| Hit from afar | Damage to a tile the hero did not step on; no strike back |
| From | The library concept the idea started from; "own" is my own idea; every ability's exact shape is mine |

## Families

| Family | Theme | What it does | Boss ability 1 | Boss ability 2 |
|---|---|---|---|---|
| A Arcanists | A choir whose song grows with every singer | Kin beside each other get louder and tougher; one hushes the hero's active | Hush: the hero's active cannot be tapped while beside it (A4) | Echo: when the hero takes damage beside it, it heals a little (A3) |
| B Menders | Sisters who will not let each other fall | Heal, drain and survive; the hero must finish what they start | Stands once: survives its first deadly hit (B3) | Drinks: heals when its strike hurts the hero (B2) |
| C Legion | A levy that is brave only in ranks | Lines and clusters give strength and toughness; a lone one is weak | Shield rank: +1 defence while a kin is beside it (C2) | Avenger: +1 strength after a monster beside it dies (C4) |
| D Bastion | A wall that hurts to break | High defence, one-hit shells, pricks on the way in | Shell: the first hit on it does no damage (D3) | Spikes: the hero loses 1 health when fighting it, even if the hero's defence stops the strike (D4) |
| E Ascendants | Pupils who grow as their teachers fall | Get stronger when kin die and hurt the hero who lingers in line | Heir: +1 strength after a kin beside it dies (E2) | Archer: hero loses 1 health on ending a step in its line, not beside it (E3) |
| F Collision | A wrecking crew that uses the walls of the grid | Punishes the hero for where it stands | Pinner: hero has -1 defence on an edge while in its line (F2) | Rammer: +1 strength while the hero is on an edge (F1) |
| G Thieves | A night market that lives off the hero | Takes gold, borrows strength, profits from a full sidebar | Cutpurse: takes 1 gold when its strike hurts the hero (G1) | Fence: +1 defence while the sidebar is full (G3) |
| H Rotborn | A mire where every death feeds the rest | Deaths hurt the hero or feed neighbours, so kill order matters | Burst: the hero loses 1 health when it dies with a kin beside it (H1) | Feeder: heals when a monster beside it dies (H3) |
| I Reedstalkers | Hunters who surround and wear down | Weaken and bleed the hero standing among them | Snare: hero has -1 strength while beside it (I1) | Leech reed: hero loses 1 health after a step that ends beside it (I2) |
| J Frostborn | Slow cold giants | Sap the hero's strength and mend in the cold | Numb: hero has -1 strength while beside it (J1) | Thaw: heals a little after each step the hero takes away from it (J2) |
| K Devourers | A furnace cult that wants to be fed | Double up from damage and dead kin | Frenzy: strength doubles while it is damaged (K1) | Ash heir: +1 strength for each kin death beside it, up to 2 (K2) |
| L Growers | A living terrace that stands firm | Defence grows where they are planted together; the toughest corners | Terrace: +1 defence for each kin beside it, up to 2 (L1) | Deep root: +1 strength while the hero is in a corner (L4) |

## A Arcanists

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| A1 Candle | +1 strength for each kin beside it, up to 2 | Any of A2-A5 beside it powers it | Hits hardest in a cluster | Kill its neighbours first | Spell Power, stronger abilities |
| A2 Lectern | +1 defence while a kin is beside it | Shelters itself behind A1, A3, A4 or A5 | Hard to break in a cluster | Hit it from afar, or leave it alone once isolated | Attunement |
| A3 Bell | Heals a little when the hero takes damage in a fight beside it | Strikes from A1 and hurts from A5 feed it | Makes a weak hit on it wasted | Kill it in one fight, or kill it first | Repeat triggers |
| A4 Hush | The hero's active cannot be tapped while beside it | Guards A1 and A5 from the active | Forces a choice of where to stand | Step away, or use an item | Silence |
| A5 Ink blot | When it dies, the hero loses 1 health if a kin was beside it | Kin beside it arm it | Punishes clearing a cluster from the middle | Kill the kin around it first | Damage to many |

## B Menders

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| B1 Salt nurse | Heals a little after each hero step while a kin is beside it | Keeps itself up next to the tough B3 and B4 | Undoes hits from afar | Kill in one fight | Heal every turn |
| B2 Leech sister | Heals when its strike hurts the hero | Kin make the hero soften it first, then it drinks it back | Long fights go its way | Guard item, or high defence | Lifesteal |
| B3 Last stander | Survives its first deadly hit with a little health | B1 heals it back up while the hero is busy | Needs two fights | A hit from afar uses up the stand | Cheat death |
| B4 Mourner | Heals fully when a kin beside it dies | B5 and B3 stand beside it as bait | Wound it last, not first | Kill it before its neighbours | Restore health |
| B5 Brine wife | The hero loses 1 health after ending a step beside it while it is damaged | Its kin's healing keeps the group standing around it longer | A half-finished kill hurts | Finish it at once, or step away | Small repeatable damage |

## C Legion

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| C1 Spearman | +1 strength for each kin beside it, up to 2 | Any kin makes it dangerous | Punishes a late attack on the cluster | Hit the neighbours from afar | Attack gain, Muster |
| C2 Shield bearer | +1 defence while a kin is beside it | Screens C1 and C5 | The cluster is hard to open | Start at the edge of the cluster | Take less damage |
| C3 Rank captain | +1 strength while it and two kin fill a row or column | Three in a line arm it | Makes full lines a threat | Break the line by killing an end | Full Row |
| C4 Sworn brother | +1 strength after a monster beside it dies, up to 2 | Weak kin are its fuel | Wrong kill order makes it worse | Kill it first | Vow, make a unit stronger |
| C5 Drummer | Takes 1 health from the hero when a kin beside it dies | Turns every kin into a cost | Makes clearing the cluster hurt | Kill the drummer first | Rally, own trigger |

## D Bastion

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| D1 Gatepost | +1 defence while a kin is beside it | Walls up with any kin | Low strength gets stuck | Strike its lone neighbours first | Defence gain |
| D2 Mason | Heals a little after each hero step while it has a kin beside it | Repairs itself in the wall | Chipping does not work | One strong fight | Heal every turn |
| D3 Barrel shell | The first hit on it does no damage | Buys time beside D2 | Wastes the first strike | Spend a small hit from afar on it | Absorb one hit |
| D4 Stake | The hero loses 1 health when fighting it, even if the hero's defence stops the strike | Its hurt softens the hero for D5 | Every fight with it costs | Hit it from afar | Strike back, own shape |
| D5 Shield pusher | Strikes with its defence instead of its strength | D3 and D4 stall and soften the hero before the hero gets to it | A wall that hits as hard as it holds | Far hits, or a high defence | Strikes with its defence |

## E Ascendants

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| E1 Sheltered pupil | +1 defence while the hero is not beside it and a kin is | Kin keep it safe from afar | Far hits do little | Step next to it, then strike | Nurture |
| E2 Heir | +1 strength after a kin beside it dies, up to 2 | Takes over the strength of E1, E3, E4 or E5 | Gets worse the longer it waits | Kill it first | Inheritance, grows again |
| E3 Archer | The hero loses 1 health on ending a step in its row or column, not beside it | Stands behind kin that block the way to it | Makes the safe distance unsafe | Far strike, or step beside it | Ranged attack |
| E4 Veteran | +1 strength while it is damaged | Kin's far shots make the hero leave it half done | A weak first hit arms it | Kill in one fight | Grows from surviving |
| E5 Teacher | +1 defence while two kin are beside it | Sits in the middle of E1, E2 and E4 | Hardest in the middle of the grid | Kill one pupil first | Mentors |

## F Collision

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| F1 Rammer | +1 strength while the hero stands on an edge or corner | F2 weakens the same hero there | Edges are dangerous | Fight it from the middle | Position and space |
| F2 Pinner | The hero has -1 defence while on an edge and in its row or column | Makes F1 and F5 hit harder | Pins the hero to the wall | Go to the middle, or kill it | Position, stat loss |
| F3 Wedge | +1 defence while kin stand on two opposite sides of it | Any two kin in a line with it | The centre of a line is tough | Kill an end of the line | Own, from Collision |
| F4 Wrecking ball | The hero loses 1 health when it dies with a kin beside it | Kin next to it make it a bomb | Clearing a crowd hurts | Make it lone first | Deal damage, hits on death |
| F5 Battering pair | +1 strength while a kin is straight behind it, seen from the hero beside it | A kin in line pushes it | The side of approach matters | Come from another side | Collision in line |

## G Thieves

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| G1 Cutpurse | Takes 1 gold when its strike hurts the hero | G2 and G5 weaken the hero so more strikes get through | Costs score | Guard item, high defence, hit from afar | Steal from the opponent |
| G2 Mimic | +1 strength while the sidebar holds any item | Borrows from the same items G3 counts | Rich heroes meet a stronger foe | Hit from afar | Copy |
| G3 Fence | +1 defence while the sidebar is full | Makes a full bag slow down G-kills | Punishes hoarding | Use or pick items wisely; hit from afar | Clog the board |
| G4 Lookout | +1 defence while a kin is beside it | Covers G1 and G5 | Guards the thieves' stash | Kill it from the open side | Where units can be placed |
| G5 Pickpocket | The hero has -1 strength while beside it and it has a kin beside it | Works only with a partner | Saps a hero passing through | Kill the partner first | Make a unit weaker |

## H Rotborn

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| H1 Puffball | The hero loses 1 health when it dies with a kin beside it | Kin next to it arm it | Kill order matters | Kill the kin first, or banish it | Disrupt, damage on death |
| H2 Creeper | +1 strength for each kin beside it, up to 2 | The mass makes it strong | A spread of rot is deadly | Thin its neighbours | Spreading |
| H3 Feeder | Heals when a monster beside it dies | H1 and H5 die around it and feed it | Wounding it early is wasted | Kill it first | Gain resources, sacrifice |
| H4 Old mound | +1 defence after a kin beside it dies, up to 2 | Hardens on the others' deaths | The last one standing is the hardest | Kill it before its kin | Grows again and again |
| H5 Sour cap | The hero loses 1 strength when it dies, back after the next fight | Sends the hero weak into H2 or H4 | Spoils a chain of kills | Make the next fight an easy one | Stat loss, Blight |

## I Reedstalkers

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| I1 Snare | The hero has -1 strength while beside it | Softens attacks on I3, I4 and I5 | Makes its neighbourhood a trap | Kill it from afar | Make a unit weaker |
| I2 Leech reed | The hero loses 1 health after a step that ends beside it | Kin make the hero stay close and pay | Wandering nearby bleeds | Kill it early | Damage over time |
| I3 Pack stalker | +1 strength while two or more kin are on the grid | Every kin arms it, anywhere | Punishes leaving many alive | Thin the family | Damage to many, own shape |
| I4 Reed wall | +1 defence while a kin is beside it | Screens I1 and I2 | Keeps the snare alive | Hit from afar | Own |
| I5 Ambusher | +1 strength while the hero is beside at least one other kin | I1 to I4 are its cover | The middle of the pack is lethal | Attack from its open side | Position, own |

## J Frostborn

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| J1 Rime imp | The hero has -1 strength while beside it | Weakens the hero against J3 and J4 | Cold ground | Hit from afar | Strength set lower, attack set to 0 |
| J2 Thawer | Heals a little after each hero step while not beside the hero | Outlasts hits while the hero handles its kin | Unfinished work is lost | Finish it at once | Heal every turn, regeneration |
| J3 Ice giant | +1 strength while at full health | J1 and J5 make the first hit on it weak | The first fight is the worst | Scratch it from afar first | Expensive big units |
| J4 Glacier | +1 defence while a kin is beside it | Wall for J2 and J5 | Slows everything down | Kill the neighbour first | Block that wears off, own shape |
| J5 Blizzard | The hero loses 1 health when it dies, if a kin is beside it | Kin make its death cold | Punishes a cluster kill | Make it lone first | Damage to many |

## K Devourers

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| K1 Kindled | Its strength doubles while it is damaged | Kin around it tempt the hero to hit many | A half kill is very dangerous | Kill in one fight, or guard | Double stats |
| K2 Ash heir | +1 strength after a kin beside it dies, up to 2 | Fed by K3 and K5 | Kill order matters | Kill it first | Sacrifice |
| K3 Fuel child | The hero loses 1 health when it dies beside another kin | Feeds K2 and K4 and bites too | The easy kill is bait | Banish it, or leave it | Sacrifice, death effect |
| K4 Stoker | Heals when a kin beside it dies | Lives on K3 and K5 | Must be killed before them | Kill it first | Sacrifice, heal |
| K5 Furnace hand | +1 strength while kin fill the rest of its row or column | A line of cultists arms it | Lines are hot | Break the line at an end | Row effects |

## L Growers

| Monster | Ability | With the other four | Against the hero | Hero answer | From |
|---|---|---|---|---|---|
| L1 Terrace stone | +1 defence for each kin beside it, up to 2 | Any kin raises it | The planted block is very hard | Peel from the outside | Defence gain, Foundations |
| L2 Thorn guard | The hero loses 1 health after a step that ends beside it while it has a kin beside it | Only planted together | Living hedge hurts to pass | Break the pair | Taunt, own shape |
| L3 Sapling | +1 strength while a kin is beside it | Grows in company | Cheap alone, sharp in a group | Kill it when lone | Attack gain |
| L4 Deep root | +1 strength while the hero is in a corner | Its kin's defence keeps the hero stuck near corners | Corners are unsafe | Fight it from an edge or middle | Can't move, position |
| L5 Elder | +2 defence while kin stand on two sides of it | L1 to L4 are its soil | Nearly unbreakable in the middle | Kill one neighbour first | Double stats, own shape |

## Items

| Id | Kind | Effect | From |
|---|---|---|---|
| P1 | passive | +1 strength | Attack gain |
| P2 | passive | +1 defence | Defence gain |
| P3 | passive | +2 strength while the hero holds no other item | own |
| P4 | passive | +2 defence while every sidebar slot is full | own |
| P5 | passive | +1 strength while health is full | own |
| P6 | passive | Each hit on the hero deals 1 less while health is low | Take less damage |
| P7 | passive | +1 strength on an edge or corner | Position |
| P8 | passive | +1 defence in the middle | Position |
| P9 | passive | A kill heals the hero a little | Heal on kill |
| P10 | passive | A kill from afar pays 1 more gold | Ranged, gain resources, own |
| P11 | passive | A hit from afar does 1 more damage | Damage bonus |
| P12 | passive | Stepping onto a tile that is not a monster heals a little | Heal |
| P13 | passive | Gold tiles pay more | Gain resources |
| P14 | passive | Any healing heals a little more | Heal |
| P15 | passive | +1 strength against a monster already damaged | own |
| P16 | passive | +1 strength against the boss | own |
| P17 | passive | +1 strength once the hero's active has been used | own |
| P18 | passive | +1 defence while the hero's active is still unused | own |
| P19 | passive | +1 defence once any item's active has been used | own |
| P20 | passive | The monster the hero steps onto gets no bonus from its neighbours | Silence, own shape |
| P21 | passive | Monsters cannot lower the hero's strength or defence | Block bad effects |
| P22 | passive | Monsters cannot take the hero's gold | Block bad effects |
| P23 | passive | +1 defence while the hero has plenty of gold | own |
| P24 | passive | A monster that has just arrived in the refill takes 1 damage | Damage when placed |
| U1 | active | Tap any monster: it takes a big hit | Deal damage |
| U2 | active | Hit every monster in the hero's column | Damage to many |
| U3 | active | Hit every monster on the grid a little | Damage to many |
| U4 | active | Tap any monster: it leaves with no death ability and pays no gold | Banish |
| U5 | active | Heal a lot | Restore health |
| U6 | active | Guard: the next strike on the hero does nothing | Shield |
| U7 | active | Guard: the next time health would run out, a little is left | Cheat death |
| U8 | active | Guard: the next loss from a monster's ability does nothing | Block bad effects |
| U9 | active | Tap any tile: the hero steps there | Move to any place |
| U10 | active | Tap a gold or healing tile: the hero gets it from where it stands | Ranged, own shape |
| U11 | active | Tap a monster: it takes damage equal to the hero's defence | Strikes with defence |
| U12 | active | Spend gold: tap a monster and it takes a big hit | Gain and spend resources, own |
| U13 | active | The hero's used active is ready again | Ready again |

## Check 1: every hero has two items that work amazingly with it

| Hero | Item and why | Item and why |
|---|---|---|
| Arcanists | U1: the hero's active lets the big hit be used again | U5: a second big heal in one level |
| Menders | P9: every kill heals, so every kill hurts the neighbours | P12: gold and healing steps hurt the neighbours too |
| Legion | U3: softens the whole grid for a long row of kills | P15: damaged monsters die in one step and keep the row going |
| Bastion | P2: defence is also the damage on the active | P8: the middle adds to the same defence |
| Ascendants | P11: the far strike bites harder | P10: the far kill pays |
| Collision | P7: stacks with the edge bonus | P1: more strength, so the shove hurts two tiles more |
| Thieves | P23: the extra gold turns into defence | U12: the extra gold turns into a kill |
| Rotborn | U5: pays back the health the active costs | P6: makes low health safe enough to spend |
| Reedstalkers | P11: every tile in the row sweep takes more | P15: finishes what the sweep started |
| Frostborn | P5: the healing keeps health full, so strength stays up | P14: the small heal at each step gets bigger |
| Devourers | P6: lets the hero stay low and strong | U7: makes a very low, very strong hero safe for one mistake |
| Growers | P2: it is doubled by the active | P8: adds to the defence that gets doubled, when in the middle |

## Check 2: every family has two items against it

| Family | Item and why | Item and why |
|---|---|---|
| Arcanists | P20: no kin bonus on the one fought | U4: removes the hush or the ink blot cleanly |
| Menders | U1: a big hit ends a healer before it mends | P15: finishes the damaged ones |
| Legion | P20: ranks give nothing | U2: hits a whole column of the ranks |
| Bastion | P11: chips the shell and the stake from afar | P20: the wall loses its neighbour defence |
| Ascendants | U1: kills the heir before its teachers fall | U8: stops the archer's arrow once |
| Collision | P8: the middle is safe from the rammer and pinner | P21: the pinner cannot lower defence |
| Thieves | P22: no gold lost | P3: a near empty sidebar gives strength and never wakes the fence |
| Rotborn | U4: banishes a puffball or feeder with no death effect | U8: stops one burst |
| Reedstalkers | P21: the snare cannot weaken | U3: thins the pack from afar |
| Frostborn | P21: the cold cannot weaken | P24: a thawing or full-health arrival starts hurt |
| Devourers | U4: removes the fuel without feeding the others | U6: blocks the doubled strike |
| Growers | P20: the planted block loses its defence | U1: opens the block from any side |

## Check 3: every part of the game has an item

| Part of the game | Items |
|---|---|
| Killing | P9, P15 |
| Killing from afar | P10, P11, U1, U2, U3, U11 |
| Moving | P12, U9, U10 |
| Standing on an edge or corner | P7 |
| Standing in the middle | P8 |
| Using an item | P19 |
| Using the hero's active | P17, P18, U13 |
| Having no other items | P3 |
| Full sidebar | P4 |
| Full health | P5 |
| Low health | P6, U7 |
| Health running out | U7 |
| Gold | P13, P22, P23, U12 |
| Healing tiles | P12, P14, U10 |
| Gold tiles | P13, U10 |
| Refill | P24, U4 |
| Boss | P16, U1, U11 |
| Damaged monsters | P15 |
| Monster neighbour bonuses | P20 |
| Monster abilities that take from the hero | P21, P22, U8 |
| Death abilities | U4 |
| Strength and defence | P1, P2 |
| Item tiles | P12 (counts as a tile that is not a monster) |

## Ideas and questions that need a new rule

| Idea or question | Why it needs a rule |
|---|---|
| Does the hero move onto a monster that survives the fight? | Refill, kin deaths, "beside" and "ends a step" all depend on it |
| Does a banished tile (U4) count towards the boss? | It leaves without being killed |
| Kin abilities when the boss has them | The boss is alone of its kind, so "a kin beside it" may need to read "any monster beside it" |
| U11 using a doubled defence (Growers) | The double is for the next fight, and U11 is not a fight |
| An item that lowers a monster's strength for the rest of its life | A lasting change on a tile looks like a mark |
| A monster that gives its neighbours a bonus | An ability may change only its own tile or the hero |
| A monster that gets stronger for each step it has survived | It only grows and needs a counter on the tile |
| A monster that swaps places with a neighbour | Tiles never move |
| Remains that stay after a death and keep the family's line | No remains |
| A lookout that shows the next tile | Nobody knows the next tile |
| An item that strikes twice | Nothing strikes twice |
