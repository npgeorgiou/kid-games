'use strict';
// The units of all families (families/<family>.js, read through ideas.js): id, name, family, text, body and interactions.
const E = require('./engine.js');
const all = E.X();
const load = () => Object.entries(all).map(([id, u]) => ({id, name: u.name, fam: u.fam, text: u.text, note: u.note, body: u.body || {}, interacts: u.interacts || []}));
const BODY = Object.fromEntries(load().filter(u => u.body).map(u => [u.id, u.body]));
module.exports = {load, BODY};
