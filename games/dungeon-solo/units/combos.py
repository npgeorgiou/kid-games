"""Written combos: units of one family that work together. Each line: 'A > B: what A does for B (or to the hero with B)'."""
COMBOS = {
'arcanists': """
Lector > Backlash: with the active silenced the hero leans on fireballs and knives, and each costs a heart
Censor > Backlash: no item bonus, so tools are his only edge, and each costs a heart
Censor > Lector: items off and active off: the hero is left with fists and tools
""",
'menders': """
Sister > Unyielding: heals it back up from 1 heart
""",
'legion': """
Gang-up > Rank: more monsters in the lines, more damage from Rank
Rank > Sentry: a crowded row where Sentry also hits
Opportunist > Pursuit: the hero steps in and out of the same tile and is hit both times
Sentry > Gang-up: a step into a row triggers the row and the crowd
Pursuit > Gang-up: stepping away and then onto the next tile is hit twice
Sentry > Opportunist: a row step and a neighbour step are each hit
Gang-up > Opportunist: one step triggers both
""",
'bastion': """
Guard > Spikes: armored neighbours take long to kill and every hit costs 1
Hammer > Spikes: with the armor gone, Spikes hit the hearts
Guard > Thorn: armored Thorn takes longer to kill, hurting the hero with every hit
Hammer > Thorn: the hero's armor is gone so Thorn's 1 damage goes to hearts
""",
'ascendants': """
Cloister > Mantle: fists do 1 less and never more than 3
Ripen > Mantle: Ripen grows while his fists are capped
Cloister > Ripen: the hero's fists do less to a Ripen that grows each time passes
Ripen > Veil: time is on its side and tools do nothing
""",
'collision': """
""",
'thieves': """
Mimic > Sneak: fists that decide strength make its first hit hurt
""",
'rotborn': """
Bonecrier > Wake: each death costs a heart and an armor
Scab > Furnace: a wounded Scab feeds Furnace and hits harder meanwhile
Frenzy > Wake: a Frenzy at 1 heart dies easily and each death costs armor
Furnace > Primordium: a death that is eaten passes its strength
Furnace > Avenger: a monster eaten at once triggers Avenger's hit
Furnace > Bonecrier: a death costs the hero 1
""",
'reedstalkers': """
Burr > Twin: armor 1 less and two hits get through
Burr > Rust: armor goes down on steps and as an aura
Frail > Burr: no armor tiles to win it back
Twin > Poisoner: two hits, two chances to poison
Rust > Twin: armor is 1 less and two hits get through
Rust > Frail: armor goes down from the hero and from armor tiles
Frail > Rust: the less armor he has the more Rust matters
Rust > Envy: less armor means every hit from Envy costs more
""",
'frostborn': """
""",
'growers': """
Hive > Zealot: more monsters, more reasons to stay near
Thicket > Rooted: tools do nothing, fists do 2 less
""",
}
