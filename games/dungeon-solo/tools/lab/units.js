'use strict';
// The 110 monster ideas of the soup files: family, name, and the body the soup text itself gives (the rest use the shared body in config.json).
const fs = require('fs'), path = require('path');
const UNITS_DIR = path.join(__dirname, '..', '..', 'units');
// bodies the text of the idea states: strength 7 (Slow giant), 6 when awake (Sleeper), 5 (Fuse), 8/8 (Floe), 9/9 (Titan), 6 (Rime), never hits (Pillar), 0 until woken (Sleeper)
const BODY = {slow_giant: {str: 7}, sleeper: {str: 0}, fuse: {str: 5}, floe: {life: 8, str: 8}, titan: {life: 9, str: 9}, rime: {str: 6}, pillar: {str: 0}};
for (const c of require('./candidates.js')) if (c.body) BODY[c.id] = c.body;
const id = name => name.toLowerCase().replace(/ /g, '_').replace(/-/g, '_');
function load() {
  const out = [];
  for (const f of fs.readdirSync(UNITS_DIR).filter(f => f.endsWith('-soup.md')).sort()) {
    const fam = f.slice(0, -8), txt = fs.readFileSync(path.join(UNITS_DIR, f), 'utf8').split('Ten units')[1];
    for (const line of txt.split('\n')) {
      const m = line.match(/^- ([^:]+): (.*)/); if (!m) continue;
      out.push({id: id(m[1]), name: m[1], fam, text: m[2], body: BODY[id(m[1])] || {}});
    }
  }
  return out;
}
module.exports = {load, id, BODY};
