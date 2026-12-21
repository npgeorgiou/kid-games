'use strict';
// Plays an effect strip (a row of square frames, made by strip.py) once at a point of a page: a CSS sprite animation (steps()), removed when done.
// FX.play(parent, src, frames, x, y, size, ms): parent is positioned; x, y the centre in parent pixels; src a URL or data URI of the strip.
// FX.mark(marks): before an effect, shows who acts and on what: marks is [[element, class], ...]; returns a function that takes the marks off.
const FX = {
  mark(marks) {
    marks.forEach(([e, cls]) => e && e.classList.add(cls));
    return () => marks.forEach(([e, cls]) => e && e.classList.remove(cls));
  },
  play(parent, src, frames, x, y, size, ms = 500) {
    const d = document.createElement('div');
    Object.assign(d.style, {position: 'absolute', left: (x - size / 2) + 'px', top: (y - size / 2) + 'px', width: size + 'px', height: size + 'px', pointerEvents: 'none',
      backgroundImage: 'url("' + src + '")', backgroundSize: (frames * size) + 'px ' + size + 'px', imageRendering: 'pixelated', zIndex: 5});
    parent.append(d);
    d.animate([{backgroundPositionX: '0px'}, {backgroundPositionX: -(frames * size) + 'px'}], {duration: ms, easing: 'steps(' + frames + ')'}).onfinish = () => d.remove();
    return d;
  },
};
if (typeof module !== 'undefined') module.exports = FX;
