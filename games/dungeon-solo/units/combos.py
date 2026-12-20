"""Written combos: units of one family that work together. Each line: 'A > B: what A does for B (or to the hero with B)'."""
COMBOS = {
'arcanists': """
Lector > Backlash: with the active silenced the hero leans on fireballs and knives, and each costs a heart
Drought > Censor: after the one use of the active there is no refill, and no item bonus either: the hero is left with fists and tools
Drought > Backlash: with no active to come back to, he turns to fireballs and knives, and each costs a heart
Censor > Backlash: no item bonus, so tools are his only edge, and each costs a heart
Censor > Lector: items off and active off: the hero is left with fists and tools
Apprentice > Backlash: each tool costs 2 hearts
Bellringer > Backlash: each tool costs 2 hearts
Bellringer > Counterspell: the strike back happens twice
Bellringer > Prism: the opposite monster is hit twice
Scribe > Bellringer: a Scribe that copies Bellringer repeats the triggers of its own touching monsters too
Scribe > Apprentice: a Scribe that copies Apprentice raises the numbers around it too
Prism > Counterspell: a tool that lands on the opposite side hits Counterspell and is struck back
Counterspell > Backlash: a tool on Counterspell costs a heart and then hurts again
Quiet > Apprentice: Quiet switches off the ability of what it touches, so keep it away from Apprentice and Bellringer; it is the answer to a Scribe copy
Quiet > Scribe: a Scribe touching Quiet has nothing to copy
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
Gang-up > Mass: every monster touching a step tile adds to the count that Mass hits with
Mass > Pincer: monsters on both sides make Pincer fire and Mass hit harder
Opportunist > Pursuit: the hero steps in and out of the same tile and is hit both times
Sentry > Gang-up: a step into a row triggers the row and the crowd
Quick > Last stand: it hits first, he kills it, it hits again
Skirmisher > Recruit: the hero hits Recruit, it loses its full hearts and starts to hit
Recruit > Pincer: Recruit does not hit at full hearts, but standing opposite another monster it still makes the fight cost 1 more
Pursuit > Gang-up: stepping away and then onto the next tile is hit twice
Pincer > Skirmisher: the extra damage and the hit for fighting a neighbour add up
Mass > Last stand: its last hit counts the neighbours that are still standing
Sentry > Opportunist: a row step and a neighbour step are each hit
Quick > Skirmisher: the hero is hit when he arrives and again when he hits
Gang-up > Opportunist: one step triggers both
Last stand > Pursuit: a kill, then a step away is hit again
""",
'bastion': """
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
Anchor > Crumble: Crumble cannot be swapped away before its third hit
Bulwark > Guard: tools stop at Bulwark, so armored monsters behind it stay armored
Bulwark > Shield pusher: tools cannot get at its hearts
""",
'ascendants': """
Shrine > Idol: gold tiles give nothing, so gold comes only from kills and Idol pays 3 more
Shrine > Granary: gold only comes from kills, Granary pays 1 more
Drift > Granary: moves it off the edge so it pays more
Drift > Fumes: one step triggers both
Veil > Aerial: neither can be touched by fireballs and knives from the hero
Aerial > Overflow: the hero must kill with tools, and a big tool hit spills over
Overflow > Tempered: the spill lands on the monster opposite
Tempered > Overflow: each hit does less damage so fewer spills reach it
Sealed > Tempered: no monster can silence or change Tempered
Sealed > Veil: its ability cannot be silenced or copied
Idol > Granary: kills pay more at both
""",
'collision': """
Knockback > Pinner: the hero is knocked onto a corner where hits go through armor
Knockback > Crusher: knocked into the middle, where his fists are 1 lower
Knockback > Ambusher: knocked onto an edge tile touching Ambusher
Knockback > Crossfire: the knock is a swap and hurts him
Substitution > Crossfire: its swap hurts the hero
Pulverize > Wrecker: the friendly hit can kill Wrecker, whose death hits the neighbours
Substitution > Pulverize: after the swap, the monster opposite is a different one
Exchange > Knockback: a strong neighbour gets its strength
Polarity > Exchange: strength and hearts swap, then strength passes on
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
Furnace > Primordium: a death that is eaten passes its strength
Furnace > Famished: the first death wakes Famished
Furnace > Avenger: a monster eaten at once triggers Avenger's hit
Furnace > Dirge: a death costs the neighbours 1 heart
Furnace > Bonecrier: a death costs the hero 1
Furnace > Fuse: Fuse dies when the eaten one dies
Cannibal > Furnace: Cannibal leaves a 1-heart monster that Furnace eats
Cannibal > Frenzy: hearts lost take Frenzy to 1 and double its strength
Dirge > Frenzy: Dirge leaves its neighbours at 1 heart
Dirge > Furnace: 1-heart neighbours are food
Fuse > Avenger: Fuse dies and Avenger hits
Fuse > Bonecrier: its death costs the hero
Avenger > Finisher: the hero's hearts fall below its strength
Bonecrier > Finisher: hearts lost in kills make Finisher hit double
""",
'reedstalkers': """
Tangle > Poisoner: a step counts as 2 times passing, so poison ticks twice
Twin > Poisoner: two hits, two chances to poison
Twin > Spore: every hit by Twin counts the extra damage
Spore > Twin: both hits are heavier
Rust > Twin: armor is 1 less and two hits get through
Rust > Frail: armor goes down from the hero and from armor tiles
Frail > Rust: the less armor he has the more Rust matters
Stinger > Brittle: lower fists, but each hit on Brittle is doubled
Wilt > Brittle: tools are 1 lower but still double on Brittle
Rust > Envy: less armor means every hit from Envy costs more
Stinger > Wilt: fists and tools both lose damage
""",
'frostborn': """
Frostbound > Sleeper: asleep at strength 0 it cannot be hurt
Frostbound > Titan: Titan at strength 0 cannot be hurt either
Shatter > Aloof: Shatter's death is the death that frees Aloof
Ice shell > Aloof: a tool kills Aloof outright once it can be hit
Thaw > Cracking: Cracking heals back to full hearts, but its lost strength does not come back
Thaw > Slow giant: the giant heals while it sleeps at strength 0
Thaw > Titan: its 9 hearts heal back 1 each time passes
Thaw > Sleeper: a woken Sleeper heals while the hero hesitates
Numb > Thaw: tile healing is lower for the hero while Thaw heals the monsters
Ice shell > Thaw: tools kill it before Thaw can heal
""",
'growers': """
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
Fixed > Pollen: Pollen cannot double a Fixed monster
Pollen > Zealot: the monster with the most hearts is doubled
Pollen > Kudzu: the doubled monster can be Kudzu
Thicket > Snare: tools do nothing and swapping is blocked
""",
}
