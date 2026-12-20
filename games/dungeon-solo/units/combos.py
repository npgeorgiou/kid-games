"""Written combos: units of one family that work together. Each line: 'A > B: what A does for B (or to the hero with B)'."""
COMBOS = {
'arcanists': """
Bellringer > Retort: each tool makes it hit him twice
Apprentice > Retort: the hit is 2
Backlash > Retort: each tool costs a heart and draws a hit
Counterspell > Retort: a tool on Counterspell is struck back and its neighbour hits him too
Bellringer > Siphon: each tool heals the neighbours twice
Apprentice > Siphon: the heal is 3 instead of 2
Backlash > Siphon: each tool costs the hero a heart and heals the monsters
Counterspell > Siphon: a tool on Counterspell is struck back and heals its neighbours
Lector > Backlash: with the active silenced the hero leans on fireballs and knives, and each costs a heart
Drought > Censor: after the one use of the active there is no refill, and no item bonus either: the hero is left with fists and tools
Drought > Backlash: with no active to come back to, he turns to fireballs and knives, and each costs a heart
Censor > Backlash: no item bonus, so tools are his only edge, and each costs a heart
Censor > Lector: items off and active off: the hero is left with fists and tools
Apprentice > Backlash: each tool costs 2 hearts
Bellringer > Backlash: each tool costs 2 hearts
Bellringer > Counterspell: the strike back happens twice
Scribe > Bellringer: a Scribe that copies Bellringer repeats the triggers of its own touching monsters too
Scribe > Apprentice: a Scribe that copies Apprentice raises the numbers around it too
Counterspell > Backlash: a tool on Counterspell costs a heart and then hurts again
""",
'menders': """
Sister > Brightheart: every heal gives it +1 strength
Sister > Salt: every heal costs the hero 1
Sister > Unyielding: heals it back up from 1 heart
Sister > Drinker: keeps it fed while it hits
Sister > Shared meal: heals what touches it
Tidewatcher > Brightheart: a full heal is a heal
Tidewatcher > Salt: a full heal hurts the hero
Pilgrim > Brightheart: every gold gain heals the wounded and each heal gives +1 strength
Pilgrim > Salt: every gold gain hurts the hero through the heals
Midwife > Brightheart: its death heals the neighbours to full
Midwife > Unyielding: the neighbour at 1 heart is back to full
Drinker > Brightheart: a hit that heals it gives +1 strength to Brightheart
Drinker > Salt: a hit that heals it makes the hero take 1 more
Shared meal > Brightheart: the hero's heal heals it and counts as a heal
Warder > Midwife: Warder saves a neighbour and the neighbour lives to heal others on death
Warder > Drinker: keeps the fed one alive
Unyielding > Drinker: a first deadly hit leaves 1 heart and the next hit heals it back
""",
'legion': """
Gang-up > Rank: more monsters in the lines, more damage from Rank
Rank > Pincer: crowded rows and columns also flank
Rank > Sentry: a crowded row where Sentry also hits
Mass > Rank: a crowd touching one and in lines with the other
Gang-up > Mass: every monster touching a step tile adds to the count that Mass hits with
Mass > Pincer: monsters on both sides make Pincer fire and Mass hit harder
Opportunist > Pursuit: the hero steps in and out of the same tile and is hit both times
Sentry > Gang-up: a step into a row triggers the row and the crowd
Quick > Last stand: it hits first, he kills it, it hits again
Pursuit > Gang-up: stepping away and then onto the next tile is hit twice
Pincer > Skirmisher: the extra damage and the hit for fighting a neighbour add up
Mass > Last stand: its last hit counts the neighbours that are still standing
Sentry > Opportunist: a row step and a neighbour step are each hit
Quick > Skirmisher: the hero is hit when he arrives and again when he hits
Gang-up > Opportunist: one step triggers both
Last stand > Pursuit: a kill, then a step away is hit again
""",
'bastion': """
Guard > Spikes: armored neighbours take long to kill and every hit costs 1
Pillar > Spikes: neighbours of Pillar take the hits and each hit costs 1
Hammer > Spikes: with the armor gone, Spikes hit the hearts
Gatekeeper > Spikes: he must fight what touches him, and every hit costs
Guard > Aegis: armor on touching monsters is Aegis's strength
Guard > Shield pusher: armor is lost before hearts, so its hearts (its strength) stay high
Guard > Thorn: armored Thorn takes longer to kill, hurting the hero with every hit
Guard > Pillar: armor and 1-damage hits make it nearly unkillable
Pillar > Thorn: the hero hits Pillar for 1 and each hit still hurts him
Pillar > Aegis: Pillar's armor counts as strength for Aegis
Hammer > Thorn: the hero's armor is gone so Thorn's 1 damage goes to hearts
Gatekeeper > Hammer: the hero is held next to Hammer and loses his armor
Gatekeeper > Thorn: he cannot step away so he must hit Thorn
Anchor > Gatekeeper: the wall cannot be rearranged by swaps while the hero cannot step out of reach
Bulwark > Guard: tools stop at Bulwark, so armored monsters behind it stay armored
Bulwark > Shield pusher: tools cannot get at its hearts
""",
'ascendants': """
Mantle > Tempered: capped fists and a hit that grows weaker
Cloister > Mantle: fists do 1 less and never more than 3
Ripen > Mantle: Ripen grows while his fists are capped
Penance > Tithe: every kill costs him and the gains he needs feed Tithe
Aerial > Penance: only tools kill Aerial, and a kill costs him
Shrine > Penance: gold gives nothing, and kills cost hearts
Fumes > Penance: poison and kill costs on the same hero
Shrine > Tithe: gold tiles give nothing, so hearts and armor tiles are the only gains left, and each feeds Tithe
Cloister > Tempered: fists lose 1 more against Tempered in its row or column
Cloister > Ripen: the hero's fists do less to a Ripen that grows each time passes
Ripen > Tempered: strong and hard to hurt together
Ripen > Veil: time is on its side and tools do nothing
Veil > Aerial: neither can be touched by fireballs and knives from the hero
""",
'collision': """
Squeeze > Crusher: in the middle he has weak fists and takes 1 each time passes
Eddy > Squeeze: time pushes him to the middle
Knockback > Squeeze: knocked into the middle
Eddy > Cornerstone: time pushes him onto a corner
Pinner > Cornerstone: on a corner his armor is pierced and each hit he makes costs 1
Knockback > Cornerstone: knocked onto a corner
Eddy > Anvil: time moves the hero's tile next to Anvil
Eddy > Crusher: time pushes him into the middle
Eddy > Pinner: time pushes him onto a corner
Eddy > Ambusher: time pushes him onto an edge
Eddy > Crossfire: each swap hurts him 1
Knockback > Anvil: knocked next to Anvil, every hit costs 1 more
Anvil > Crossfire: each swap hurts and every hit hurts more
Knockback > Pinner: the hero is knocked onto a corner where hits go through armor
Knockback > Crusher: knocked into the middle, where his fists are 1 lower
Knockback > Ambusher: knocked onto an edge tile touching Ambusher
Knockback > Crossfire: the knock is a swap and hurts him
Substitution > Crossfire: its swap hurts the hero
Ambusher > Pinner: on an edge corner he takes the Ambusher cost and Pinner's pierce
Crusher > Ambusher: weak fists on the middle tile, and he is pushed to the edge
""",
'thieves': """
Skim > Tollkeeper: less gold from tiles and every step near Tollkeeper costs gold
Skim > Fence: less gold and dearer items
Embezzler > Skim: gold from kills and from gold tiles is both cut
Pickpocket > Skim: the passive cannot make up what Skim takes
Cutpurse > Tollkeeper: an empty purse means he cannot step next to Tollkeeper
Looter > Tollkeeper: a death takes his gold before the next step
Embezzler > Hoarder: kills pay less into a purse that is capped at 3
Hoarder > Fence: gold stops at 3 and items cost 1 more
Fence > Tollkeeper: gold is short for items and steps
Sneak > Cutpurse: the opening hit deals 2 more and starts the gold loss
Mimic > Sneak: fists that decide strength make its first hit hurt
Embezzler > Fence: low gold and high prices
Looter > Embezzler: a kill pays less and the death costs 1
""",
'rotborn': """
Wake > Finisher: less armor, more hearts lost, so Finisher doubles
Bonecrier > Wake: each death costs a heart and an armor
Blight > Finisher: no healing, so his hearts stay below its strength
Blight > Bonecrier: hearts lost on deaths cannot be healed back
Blight > Avenger: deaths hurt him and Blight keeps heals off
Scab > Furnace: a wounded Scab feeds Furnace and hits harder meanwhile
Scab > Finisher: a hit from Scab leaves him low
Frenzy > Wake: a Frenzy at 1 heart dies easily and each death costs armor
Furnace > Primordium: a death that is eaten passes its strength
Furnace > Avenger: a monster eaten at once triggers Avenger's hit
Furnace > Bonecrier: a death costs the hero 1
Furnace > Fuse: Fuse dies when the eaten one dies
Fuse > Avenger: Fuse dies and Avenger hits
Fuse > Bonecrier: its death costs the hero
Avenger > Finisher: the hero's hearts fall below its strength
Bonecrier > Finisher: hearts lost in kills make Finisher hit double
""",
'reedstalkers': """
Burr > Twin: armor 1 less and two hits get through
Burr > Rust: armor goes down on steps and as an aura
Frail > Burr: no armor tiles to win it back
Tangle > Burr: a step near Burr counts twice
Tangle > Poisoner: a step counts as 2 times passing, so poison ticks twice
Twin > Poisoner: two hits, two chances to poison
Twin > Spore: every hit by Twin counts the extra damage
Spore > Twin: both hits are heavier
Rust > Twin: armor is 1 less and two hits get through
Rust > Frail: armor goes down from the hero and from armor tiles
Frail > Rust: the less armor he has the more Rust matters
Rust > Envy: less armor means every hit from Envy costs more
Stinger > Wilt: fists and tools both lose damage
""",
'frostborn': """
Floe > Thaw: a long fight with weak fists while Thaw heals
Floe > Aloof: once Aloof can be hit, the hero's fists are 2 less
Rime > Shatter: no armor when Shatter dies and the hero takes 2
Rime > Numb: no armor and less healing
Rime > Sleeper: Sleeper wakes at strength 6 against a hero with no armor
Frostbound > Sleeper: asleep at strength 0 it cannot be hurt
Frostbound > Titan: Titan at strength 0 cannot be hurt either
Shatter > Aloof: Shatter's death is the death that frees Aloof
Thaw > Slow giant: the giant heals while it sleeps at strength 0
Thaw > Titan: its 9 hearts heal back 1 each time passes
Thaw > Sleeper: a woken Sleeper heals while the hero hesitates
Numb > Thaw: tile healing is lower for the hero while Thaw heals the monsters
""",
'growers': """
Gall > Rooted: a hit on Gall heals Rooted, which takes 1 less
Gall > Mulch: one heal after another
Provoke > Gall: he must hit Provoke, and the heal goes to Gall's neighbour
Gall > Pollen: heals the monster with the most hearts, which Pollen doubles
Mulch > Rooted: heals what the hero just wore down
Mulch > Provoke: heals the monster the hero is forced to hit
Mulch > Pollen: heals the monster with the most hearts, which Pollen doubles
Hive > Snare: the hero cannot swap away from a monster that grows with the crowd
Pollen > Hive: if Hive has the most hearts, its strength doubles
Hive > Zealot: more monsters, more reasons to stay near
Provoke > Rooted: the hero must hit Provoke first, and a Rooted beside it takes 1 less for each neighbour
Provoke > Thicket: tools do nothing near Thicket and the hero must hit Provoke
Provoke > Pollen: a doubled monster touching Provoke cannot be hit
Thicket > Rooted: tools do nothing, fists do 2 less
Snare > Zealot: the hero cannot swap away from Zealot's +2
Snare > Kudzu: he cannot swap out of Kudzu's tile
Pollen > Zealot: the monster with the most hearts is doubled
Pollen > Kudzu: the doubled monster can be Kudzu
Thicket > Snare: tools do nothing and swapping is blocked
""",
}
