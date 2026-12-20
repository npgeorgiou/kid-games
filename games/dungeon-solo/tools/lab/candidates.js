'use strict';
// The replacement ideas: family, name, the soup line (ability, then the library cards it comes from), the effect|trigger tag for the overlap check, what it emits/reads/blocks for the network page, and a body if the idea is one.
// Hooks are in ideas.js, scene tests in verify2.js.
const C = [];
const add = (fam, name, text, tag, emits, reads, body) => C.push({fam, name, text, tag, emits: emits.split(' ').filter(Boolean), reads: reads.split(' ').filter(Boolean), blocks: [], body});
// ---- Arcanists
add('arcanists', 'Gagger', 'when the hero\'s fist hits it, his passive item does nothing until time has passed 3 times. Silence: Hush, Stoic Protectors.', 'silence_passive|hero_hits_it', '', 'hit');
add('arcanists', 'Reciter', 'when it hits the hero, he takes 1 more. Repeat a trigger: Valhalla, Transcendimp.', 'hero_dmg|hit_hero', 'herodmg', 'hithero');
add('arcanists', 'Stage whisper', 'when the hero steps onto a tile touching it, he takes 1. Silence on arrival: Blinded Mystic, Hush.', 'hero_dmg|step_touch', 'herodmg', 'near');
add('arcanists', 'Annotator', 'each time passes while it touches the hero\'s tile, he loses 1 armor. Disable by touch: Stoic Protectors.', 'armor_down|time_touch', 'heroarmor', 'time');
add('arcanists', 'Redactor', 'while it touches the hero\'s tile, his fists are 1 less. Cross out: Ghost, Hush.', 'fists_down|touch_hero', 'herofists', '');
add('arcanists', 'Margin note', 'each time the hero uses his active item, it gains 1 strength, up to 3. The hero using its active: Syanna, Doctor Mia.', 'str_up|active_used', 'str', 'active');
add('arcanists', 'Hexer', 'when it hits the hero, his active item does nothing until time has passed twice. Silence: Hush, Aguara.', 'silence_active|hit_hero', '', 'hithero');
add('arcanists', 'Chorus', 'its strength doubles once time has passed 4 times since it came. Repeat after a delay: Valhalla.', 'str_double|age', 'str', 'time');
// ---- Ascendants
add('ascendants', 'Giago', 'each time the hero\'s fist hits it and leaves it alive, it gains 2 strength, up to 4. Impervious Giago, Redsteel Minos.', 'str_up|hero_hits_it', 'str', 'hit');
add('ascendants', 'Siege', 'each time it hits the hero it gains 1 strength, up to 3. Siege Engine.', 'str_up|hit_hero', 'str', 'hithero');
add('ascendants', 'Redsteel', 'each time any monster hits the hero for at least 1, it gains 1 strength, up to 3. Redsteel Minos, Lord of Terror.', 'str_up|hero_hurt', 'str', 'hithero');
add('ascendants', 'Lightchaser', 'each time the hero gains hearts or armor, it gains 1 strength, up to 3. Lightchaser, Townsfolk.', 'str_up|hero_gains', 'str', 'heal');
add('ascendants', 'Slayer', 'when the hero kills a monster touching it, it gains 3 strength, up to 3. Shattered Shell (Slay), Bloodfire Wisp.', 'str_up|neighbor_kill', 'str', 'kill');
// ---- Bastion
add('bastion', 'Breaker', 'when it hits the hero, he loses 1 armor more. Thorned Hollow, Enflame.', 'armor_down|hit_hero', 'heroarmor', 'hithero');
add('bastion', 'Tower shield', 'its strength is the hero\'s armor, at least 1. Strikes with its defence: Crucible Warden, Divine Bond.', 'str_from_hero_armor|always', 'str', '');
add('bastion', 'Spiked collar', 'each time the hero\'s fist hits it and leaves it alive, he loses 1 armor. Thorned Hollow, Sharp Quills (Good Fish).', 'armor_down|hero_hits_it', 'heroarmor', 'hit');
add('bastion', 'Shell', 'the first hit on it each time passes does 1 less (at least 1). Crucible Warden (Damage Shield), Prism Barrier.', 'dmg_shield|first_hit', '', 'time');
add('bastion', 'Barrier', 'the first hit on it does nothing. Greenfang Warden (Barrier), Divine Guardian.', 'nullify|first_hit', '', '');
add('bastion', 'Iron maiden', 'it has 2 more strength while the hero has 2 hearts or less. Battle Rager, Silverguard Knight.', 'str_up|hero_low', 'str', '');
// ---- Collision
add('collision', 'Medusa', 'it has 3 more strength while the hero stands in the middle. Medusa.', 'str_up|hero_middle', 'str', '');
add('collision', 'Corner boss', 'it has 2 more strength while the hero stands in a corner. Medusa, Lady Deathstrike.', 'str_up|hero_corner', 'str', '');
add('collision', 'Edge rider', 'when it hits the hero on an edge tile, he loses 1 armor more. Sidewinder Fist, Absorbing Varmints.', 'armor_down|hit_hero_edge', 'heroarmor', 'hithero');
add('collision', 'Pit', 'when the hero steps onto a corner tile, he takes 1. Chaos Elemental, Transia.', 'hero_dmg|step_corner', 'herodmg', 'step');
add('collision', 'Wedge', 'while the hero stands in a corner, his fists are 1 less. Lacerate, Azarai.', 'fists_down|hero_corner', 'herofists', '');
add('collision', 'Boulder', 'each time passes while the hero stands on an edge, it gains 1 strength, up to 3. Envybaer, Sidewinder Fist.', 'str_up|time_hero_edge', 'str', 'time');
add('collision', 'Gauntlet', 'when the hero steps onto the middle tile, he loses 1 armor. Transia, Polarity.', 'armor_down|step_middle', 'heroarmor', 'step');
// ---- Frostborn
add('frostborn', 'Drowser', 'strength 0 until time has passed 3 times since it came, then 6. Lagavulin (Siphon Soul, Strong Atk), Structure.', 'str_up|time_wake', 'str', 'time');
add('frostborn', 'Stun', 'when the hero\'s fist hits it and leaves it alive, his active item does nothing until time has passed twice. Crystallize, Flash Freeze.', 'silence_active|hero_hits_it', '', 'hit');
add('frostborn', 'Hunger', 'each time passes while the hero has 0 armor, he takes 1. Famine, Ice Storm.', 'hero_dmg|time_no_armor', 'herodmg', 'time');
add('frostborn', 'Mammoth', 'a big body: 7 hearts, strength 2. Troll Ravager, Trundle.', 'hearts_big|always', '', '', {life: 7, str: 2});
add('frostborn', 'Juggernaut', 'a heavy hitter: 2 hearts, strength 6. Scarmaiden Reaver, Lagavulin.', 'str_big|always', '', '', {life: 2, str: 6});
add('frostborn', 'Hoarfrost', 'it has 3 more strength while the hero\'s active item is used up. Iceshatter Gauntlet, Cryo-Launcher.', 'str_up|active_spent', 'str', 'active');
add('frostborn', 'Glacier giant', 'strength 5, but 0 for the next 2 times that pass after it hits the hero. Lagavulin, Scarmaiden Reaver.', 'str_cooldown|hit_hero', '', 'hithero', {life: 3, str: 5});
add('frostborn', 'Whiteout', 'it has 1 more strength for every 6 times that have passed since the level began, up to 4. Ice Storm, Yennefer of Vengerberg.', 'str_up|level_clock', 'str', 'time');
add('frostborn', 'Numbing', 'when it hits the hero, he gains no armor until time has passed twice. Crystallize, Emperor Kaios.', 'armor_off|hit_hero', '', 'hithero');
add('frostborn', 'Ice crown', 'it has 2 more strength while the hero has all his armor. Structure, Fading Husk.', 'str_up|hero_armor_full', 'str', '');
// ---- Growers
add('growers', 'Seedling', 'each time passes it gains 1 heart, up to 3 more. Seedling.', 'hearts_up|time', 'hearts', 'time');
add('growers', 'Bramble', 'each time passes while it touches the hero\'s tile, he takes 1. Devouring Plant.', 'hero_dmg|time_touch', 'herodmg', 'time');
add('growers', 'Pavise', 'the monsters directly above and below it have 2 more strength. Sunbond Pavise.', 'str_up|above_below', 'str aura', '');
add('growers', 'Hothouse', 'it has 2 more strength while the hero has all his hearts. Tiki Caretaker, Hamadryad.', 'str_up|hero_full', 'str', '');
// ---- Legion
add('legion', 'Horn', 'the monsters touching it have 2 more strength. Kobold Barracks, Commander\'s Horn.', 'str_up|touch_aura', 'str aura', '');
add('legion', 'Lone wolf', 'it has 3 more strength while no monster touches it. Atlantis.', 'str_up|alone', 'str', '');
add('legion', 'Heymaey', 'each time the hero\'s fist hits a monster touching it, it gains 1 strength, up to 3. Heymaey Protector.', 'str_up|neighbor_hit', 'str', 'hit');
add('legion', 'Remembrance', 'each time any monster dies it gains 1 strength, up to 3. Remembrance, Memories of the Melted.', 'str_up|any_death', 'str', 'death');
add('legion', 'Snowmasons', 'when it dies, each monster touching it gains 2 strength, up to 4. Snowmasons.', 'str_up|own_death_touch', 'str', '');
// ---- Menders
add('menders', 'Suntide', 'each time passes it is healed to full. Suntide Maiden, Moebius.', 'heal_full|time', 'heal', 'time');
add('menders', 'Burrower', 'when the hero\'s fist hits it and leaves it alive, it is healed to full. Sand Burrower.', 'heal_full|hero_hits_it', 'heal', 'hit');
add('menders', 'Pall bearer', 'when the hero kills a monster touching it, it is healed to full. Fountain of Youth, Wish.', 'heal_full|neighbor_kill', 'heal', 'kill');
add('menders', 'Salt sister', 'when it hits the hero, he gets no healing until time has passed 3 times. Broadbacked Protector, Stargazer.', 'heal_off|hit_hero', '', 'hithero');
add('menders', 'Stitch', 'when the hero steps onto a tile touching it, it is healed to full. Haern Caduch, Restore.', 'heal_full|step_touch', 'heal', 'near');
add('menders', 'Bitter herb', 'each time the hero gains hearts, he takes 1. Broadbacked Protector, Take Heart.', 'hero_dmg|hero_heals', 'herodmg', 'heal');
add('menders', 'Lucent beam', 'it has 2 more strength until time has passed once after any monster is healed. Lucent Beam, Lightchaser.', 'str_up|monster_healed', 'str', 'heal');
add('menders', 'Stargazer', 'when it is healed, the hero\'s fists do nothing to it until time passes again. Stargazer.', 'immune|healed', '', 'heal');
// ---- Reedstalkers
add('reedstalkers', 'Fangs', 'when the hero steps onto a tile touching it, he takes 1 each time passes for the next 2 times. Fangs of the Empire.', 'dot|step_touch', 'herodmg', 'near');
add('reedstalkers', 'Weakness', 'when it hits the hero, his fists are 1 less until time has passed twice. Forced Contamination (Melee Weakness), Desert Duel.', 'fists_down|hit_hero', 'herofists', 'hithero');
add('reedstalkers', 'Chiggers', 'when it dies, the hero\'s fists are 1 less until time has passed 3 times. Jotunheim, Blind+.', 'fists_down|own_death', 'herofists', '');
add('collision', 'Chaos', 'when the hero\'s fist hits it and leaves it alive, the hero\'s tile swaps with a tile in his row. Chaos Elemental, Envybaer.', 'swap_hero|hero_hits_it', 'swap', 'hit');
add('collision', 'Slingshot', 'when the hero steps out of a corner, he takes 1. Sidewinder Fist, Transia.', 'hero_dmg|leave_corner', 'herodmg', 'step');
add('arcanists', 'Ghost', 'while it touches the hero\'s tile, his passive item does nothing. Ghost, Isle of Silence.', 'silence_passive|touch_hero', '', '');
// ---- Rotborn
add('rotborn', 'Eater', 'each time a monster touching it dies it gains 1 strength, up to 3. Vran Warrior, She-Troll of Vergen.', 'str_up|neighbor_death', 'str', 'death');
add('rotborn', 'Ursus', 'when the hero\'s fist hits it and leaves it alive, its strength doubles, up to 6 more. Possessed Ursus.', 'str_double|hero_hits_it', 'str', 'hit');
add('rotborn', 'Scavenger', 'its strength is the hearts the hero has lost, at least 1. Wharf Rat, Soul Grimwar.', 'str_from_hero_lost|always', 'str', '');
// ---- Thieves
add('thieves', 'Bandit', 'each time it hits the hero, his fists are 1 less for the rest of the level, up to 2. Rocket and Groot, Pilfered Goods.', 'fists_down|hit_hero_stays', 'herofists', 'hithero');
add('thieves', 'Quiet fingers', 'while it touches the hero\'s tile, his active item does nothing. Hush, Stoic Protectors.', 'silence_active|touch_hero', '', '');
add('thieves', 'Informant', 'each time the hero steps onto a tile touching it, it gains 1 strength, up to 3. Mage Torturer, Scroll Bandit.', 'str_up|step_touch', 'str', 'near');
add('thieves', 'Mugger', 'when it hits the hero, his active item is used up. Pilfered Goods (Nab), Loaded Dice.', 'active_spent|hit_hero', '', 'hithero');
add('thieves', 'Impostor', 'its strength is the hero\'s hearts, at least 1. Iron Lad, Mage Torturer.', 'str_from_hero_hearts|always', 'str', '');
add('thieves', 'Shoplifter', 'when the hero steps onto a tile touching it, his fists are 1 less until time has passed twice. Rocket and Groot, Scroll Bandit.', 'fists_down|step_touch', 'herofists', 'near');
add('thieves', 'Spellbinder', 'each time the hero uses his active item, he loses 1 armor. Archon Spellbinder.', 'armor_down|active_used', 'heroarmor', 'active');
add('thieves', 'Loaded dice', 'its hit goes through armor while the hero has more armor than hearts. Loaded Dice, Curse of Strings.', 'armor_ignore|armor_over_hearts', '', 'hithero');
const id = n => n.toLowerCase().replace(/[ -]/g, '_');
for (const c of C) c.id = id(c.name);
module.exports = C;
