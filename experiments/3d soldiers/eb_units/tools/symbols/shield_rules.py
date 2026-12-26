"""How each faction and culture lays out a shield, read off its own full shields (the "whole" symbols, drawn after the mod's shield textures).

layouts: how often each layout appears among its full shields (the names in 'from' are those shields):
  centre          one main symbol in the middle, alone or with decorations
  above-below     the main symbol above and below the middle, the lower one mirrored (two moons, laurels)
  pair            the main symbol twice side by side, facing each other (two dolphins, cranes)
  quarters        the main symbol four times, one in each quarter, facing inward (four boars, corner beasts)
  spine           a rib from top to bottom through the boss, decorations mirrored along it (scroll spine)
  ring            a decoration repeated round the middle (rings and rosette, garland)
  big-decoration  one decoration drawn as large as a main symbol (sixteen rays, eight petals)
  bands           the border's pattern laid straight across, above and below the middle (thick bands, zigzag bands)
border: share of its full shields with a border; modes: where the border runs (rim = at the edge, inset = a gap from the edge,
  inner = a ring round the middle).
splits: how its full shields divide the field into two colours (halves = left and right, upper or lower half, quarters).
plate: its full shields with a rib show a metal plate in the middle of it.
"""
R = {}
PLATE = {'Arverni', 'Aedui', 'Pritanoi', 'Lusotannan', 'Rome', 'celtic', 'thracian', 'germanic', 'iberian', 'carthaginian', 'italic'}      # their full shields show the metal plate on the rib
def rule(homes, layouts, border, modes, splits, source):
    for h in homes.split(', '): R[h] = dict(layouts=layouts, border=border, modes=modes, splits=splits, source=source, plate=h in PLATE)

rule('Makedonia', {'centre': 1, 'big-decoration': 3, 'spine': 1}, .6, ['rim', 'inset', 'inner'], [], 'dark star, laughing gorgon, scalloped edge, sixteen rays, small star, star and tongues')
rule('Epeiros', {'centre': 4, 'ring': 1, 'spine': 1}, .85, ['rim', 'inset'], [], 'Kerberos, flying eagle, four leaves, thunderbolt, wolf head, rings and rosette')
rule('Koinon Hellenon', {'centre': 5, 'spine': 1, 'above-below': 1, 'bands': 1}, .75, ['rim', 'inset'], [], 'bridled horse, cup, dotted edge, eagle and hare, eye, griffin on an oval, hero and sea monster, thick bands')
rule('Arche Seleukeia', {'centre': 3, 'ring': 1}, .75, ['rim', 'inset'], [], 'elephant, gorgon with tongue, rings and rosette, seated Apollo')
rule('Ptolemaioi', {'centre': 2, 'spine': 1}, .35, ['inset'], [], 'octopus, snake disc, standing eagle')
rule('Baktria', {'centre': 1, 'big-decoration': 1, 'ring': 1, 'pair': 2}, .8, ['rim', 'inset', 'inner'], [], 'bull face, six hooked rays, flower carpet, two eye-shapes, two heroes')
rule('Arverni', {'spine': 9, 'centre': 2, 'quarters': 1, 'bands': 2, 'big-decoration': 1}, .15, ['inset'], ['quarters'], 'axe and stars, flowers, four points, frame of scrolls, hourglass, quarters with antlers, rays and arcs, spine and scrolls, spirals, sprouts, sun faces, twigs, waves, zigzag bands, torcs')
rule('Aedui', {'spine': 9, 'quarters': 1, 'pair': 1, 'bands': 3, 'big-decoration': 1, 'centre': 2}, .05, ['inset'], ['halves', 'upper'], 'curled halves, bands, chequer and wheels, cranes, crescents and leaves, crossed bands, curled scrolls, diamond net, four boars, heavy scrolls, scroll frame, scroll spine, scrolled halves, scrolls and dots, six spirals, small scrolls, spirals and chequer, torcs, two triangles, waves and stars')
rule('Pritanoi', {'centre': 2, 'spine': 5, 'ring': 2, 'above-below': 1, 'big-decoration': 1}, .3, ['rim', 'inset'], ['lower'], 'triple whirl, chain of rings, curls and leaves, dogs and wheel, garland, halves and scrolls, little spirals, ring, rings and cross, spiral face, thin scrolls, three wheels')
rule('Getai', {'spine': 5, 'big-decoration': 2, 'centre': 2}, .35, ['inset', 'rim'], [], 'curled star, diamond, diamond and scrolls, four petals, lattice, scrollwork, shell, tendrils, tree of life')
rule('Pontos', {'centre': 2, 'big-decoration': 1, 'ring': 1}, .75, ['rim', 'inset'], [], 'eight petals, standing stag, star rings, lion in a ring')
rule('Hayasdan', {'centre': 1, 'pair': 3, 'big-decoration': 1, 'bands': 1}, .7, ['rim'], [], 'bars, bright star, eagle wings, eagles and rosette, sunrays, two birds and a star')
rule('Pahlava', {'centre': 4}, .9, ['rim', 'inset'], [], 'horned sign, lion griffin, satyr face, zigzag moon, crescent band')
rule('Swêboz', {'big-decoration': 4, 'quarters': 1, 'spine': 2, 'centre': 1}, .4, ['rim', 'inset'], [], 'curl cross, four blades, four scrolls, four serpents, four-point star, framed scrolls, ring wall, spoked wheel')
rule('Lusotannan', {'big-decoration': 3, 'spine': 2}, .25, ['rim'], [], 'feathers, petal wheel, round maze, scroll arms, scrolls and combs')
rule('Carthage', {'centre': 3, 'big-decoration': 2, 'pair': 1}, .7, ['rim', 'inner'], [], 'double axe, half suns, horse head and palm, palm, star and spears, sun star')
rule('Rome', {'above-below': 3, 'quarters': 2, 'centre': 2, 'spine': 2, 'big-decoration': 1}, .2, ['rim', 'inner'], [], 'folded wings, framed quarters, lightning and lions, lion face, scroll lattice, two moons, two rings and moons, wings, wings and bolts, wings and stars, wreath')
rule('Saba', {'centre': 1}, 1, ['rim'], [], 'bull head')
rule('hellenic', {'centre': 14, 'pair': 4, 'ring': 1, 'big-decoration': 3, 'spine': 2, 'quarters': 1, 'bands': 1}, .8, ['rim', 'inset'], [], 'amphora, elephant with riders, hippocamp, moons and lion heads, owl of Athens, big serpent, cock, eight-ray star, four loops, flower rings, four-spoked wheel, Arethusa and dolphins, helmet, lion in a ring, knotwork, lambda, ox skull, pair of serpents, rosette, scorpion in a ring, spokes, springing stag, swooping eagle, three legs, trident with scrolls, trophy cup, two dolphins, two elephants, two serpents, wreath and club, running wave band')
rule('celtic', {'spine': 16, 'quarters': 4, 'big-decoration': 4, 'ring': 1, 'centre': 2, 'bands': 2}, .15, ['inset'], ['halves', 'lower', 'quarters'], 'antlers, big curls, big scrolls, chequer and curls, chequer and rings, chequer and spirals, chequer quarters, circles and dots, cloud scrolls, clover scrolls, curls and four stars, double scrolls, drops, eight wedges, fine scrolls, flowers and shells, fretted edge, hanging drops, key bands and moons, knotted rings, lattice of bars, leaping deer, lightning and moons, lilies, moons and scrolls, patchwork star, plume and halves, quarters and torcs, quarters with bears, quarters with stags, ring of swirls, scroll chain, scroll line, scrolls and rings, serpents and torcs, slim curls, spirals and spine, square curls, star and spirals, swirls and chequer, walls and meander')
rule('thracian', {'spine': 7, 'centre': 3, 'bands': 3, 'quarters': 2, 'big-decoration': 2}, .35, ['rim', 'inset'], ['halves', 'quarters'], 'chequer and deer, curled arms, curls and stars, diamond knot, dots and zigzag, fan of scrolls, four spirals, horned arabesque, club in a wreath, meander edge, palmettes, quarters with eagles, rings of the long shield, star and edge, star tendrils, stripes, zigzag and bands')
rule('eastern', {'centre': 3, 'big-decoration': 3, 'pair': 1, 'bands': 3, 'spine': 1}, .4, ['rim'], [], 'chequer, corner tendrils, eight-point star, lily cross, meander and eggs, petals, scorpion, slender scrolls, star and flowers, two scorpions, woven bands')
rule('germanic', {'quarters': 2, 'spine': 3, 'centre': 1, 'big-decoration': 1, 'bands': 1}, .3, ['inset'], [], 'corner beasts, curled beasts, curls on dark, diamonds, framed diamond, lightning cross, shield knot, studded stripes')
rule('iberian', {'quarters': 3, 'big-decoration': 4, 'centre': 1, 'pair': 1, 'spine': 1, 'ring': 1}, .4, ['rim', 'inner'], [], 'claws, eight-part wheel, four arcs, four moons, horse behind a palm, horses and band, horses and bars, leaf and waves, leaf fans, leaves, two horse heads, wheels and leaves')
rule('carthaginian', {'spine': 1}, 0, [], [], 'crossed horns, wheels and scrolls')
rule('italic', {'centre': 1, 'above-below': 1, 'ring': 1, 'spine': 4}, .4, ['rim', 'inset'], [], 'cross and stars, falcon, laurels, ring of dots, toothed edge, wings and arrows, wings and spear, wings of the centurion')
rule('steppe, Saka Rauka, Sauromatae', {'centre': 1, 'big-decoration': 1}, .9, ['rim'], [], 'griffin, hide and teeth (steppe; Saka Rauka and Sauromatae have no full shields of their own)')
rule('arabian', {'centre': 1}, 1, ['rim'], [], 'corner frame')
rule('african', {'big-decoration': 1, 'bands': 1, 'spine': 1}, .2, ['rim'], [], 'feather cross, slanted stripes, three rings')
rule('indian', {'centre': 4, 'ring': 2, 'pair': 1, 'quarters': 1}, .9, ['rim', 'inset'], [], 'archer with a star, horse in a ring, lace, lotus, medusa, sceptre, two lions, two sphinxes')
