// Validate the browser data at the storage boundary. A bad preference should
// never cost the player their unlocked vows or prevent a fresh run.
import { FINAL, kits, modes, rooms, spells, foes, itemById } from './data.js';
import { curses } from './endless.js';
import { VERSION } from './game.js';
import { clamp } from './math.js';

const prefix = 'bellworn:1:';
export function read(key) {
  try {
    return JSON.parse(localStorage.getItem(prefix + key));
  } catch {
    return null;
  }
}
export function write(key, value) {
  try {
    if (value == null) localStorage.removeItem(prefix + key);
    else localStorage.setItem(prefix + key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

const count = (n) => (Number.isSafeInteger(n) && n > 0 ? n : 0);
const own = (table, key) => typeof key === 'string' && Object.hasOwn(table, key);
export function records(saved) {
  const profile = { bestiary: {}, encounters: {}, discovered: {} };
  for (const name of ['runs', 'kills', 'wins', 'caught', 'best', 'streak'])
    profile[name] = count(saved?.[name]);
  profile.best = Math.min(FINAL, profile.best);
  if (Number.isFinite(saved?.bestTime) && saved.bestTime > 0) profile.bestTime = saved.bestTime;
  for (const [id, foe] of Object.entries(foes)) {
    const killed = count(saved?.bestiary?.[id]);
    if (killed) profile.bestiary[id] = killed;
    if (foe.boss && (killed || saved?.encounters?.[id] === true)) profile.encounters[id] = true;
  }
  for (const id of Object.keys(itemById))
    if (saved?.discovered?.[id] === true) profile.discovered[id] = true;
  return profile;
}

export function preferences(profile, motion, saved) {
  const prefs = {
    mode: 'vigil',
    kit: 0,
    hints: true,
    flash: motion,
    cinema: motion,
    shake: motion ? 0.52 : 0,
    lite: false,
    sound: 0.79,
    music: 0.57,
    numbers: false,
    assist: true,
    mute: false,
  };
  if (!saved) return prefs;
  if (own(modes, saved.mode)) prefs.mode = saved.mode;
  if (Number.isInteger(saved.kit) && kits[saved.kit]?.test(profile)) prefs.kit = saved.kit;
  for (const key of Object.keys(prefs)) {
    if (typeof prefs[key] === 'boolean' && typeof saved[key] === 'boolean') prefs[key] = saved[key];
  }
  for (const key of ['sound', 'music', 'shake'])
    if (Number.isFinite(saved[key])) prefs[key] = clamp(saved[key]);
  return prefs;
}

const states = ['play', 'clear', 'offer', 'shop', 'gates', 'rite'];
const point = (o) => Number.isFinite(o?.x) && Number.isFinite(o?.y);
const lists = [
  'path',
  'bounds',
  'gates',
  'waves',
  'offers',
  'shop',
  'props',
  'enemies',
  'shots',
  'hazards',
  'drops',
];
const validSpell = (id) => Number.isInteger(id) && !!spells[id];
const validItem = (o) =>
  o?.kind === 'heal' ||
  (o?.kind === 'relic' && own(itemById, o.id)) ||
  (o?.kind === 'spell' && validSpell(o.id));
export function resumable(g) {
  if (
    !g ||
    g.version !== VERSION ||
    !states.includes(g.state) ||
    !own(rooms, g.area) ||
    !own(modes, g.mode)
  )
    return false;
  if (
    !Number.isInteger(g.kit) ||
    !kits[g.kit] ||
    !Number.isInteger(g.depth) ||
    g.depth < 1 ||
    g.depth > FINAL
  )
    return false;
  if (
    !Number.isInteger(g.rng?.state) ||
    !Number.isInteger(g.loot?.state) ||
    !Number.isFinite(g.time) ||
    typeof g.seed !== 'string'
  )
    return false;
  if (
    !lists.every((key) => Array.isArray(g[key])) ||
    g.bounds.length !== 4 ||
    !g.bounds.every(Number.isFinite)
  )
    return false;
  const p = g.player;
  if (!point(p) || !Number.isFinite(p.hp) || p.hp <= 0 || ![0, 1].includes(p.armed)) return false;
  if (
    !Array.isArray(p.arsenal) ||
    p.arsenal.length !== 2 ||
    !p.arsenal.every((w) => validSpell(w?.id) && [1, 2, 3].includes(w.level))
  )
    return false;
  if (!Array.isArray(p.relics) || !p.relics.every((key) => own(itemById, key))) return false;
  if (
    !g.waves.every((w) => Array.isArray(w) && w.every((o) => own(foes, o?.type))) ||
    !g.enemies.every((e) => point(e) && own(foes, e.type))
  )
    return false;
  if (
    !g.shop.every(validItem) ||
    !g.offers.every(validItem) ||
    !g.gates.every((o) => point(o) && own(rooms, o.area))
  )
    return false;
  if (
    (g.state === 'shop' && !g.shop.length) ||
    (g.state === 'offer' && !g.offers.length) ||
    (g.state === 'gates' && !g.gates.length)
  )
    return false;
  const e = g.endless;
  if (g.state === 'rite' && !e) return false;
  if (
    e &&
    (!own(curses, e.curse) || !own(rooms, e.next) || !rooms[e.next].boss || !Array.isArray(e.queue))
  )
    return false;
  return true;
}
