// Shoot from deterministic controller inputs. No per-shot changes to game state.
// A reel is indexed in real elapsed ticks within each room, including hit stop.
import { pathToFileURL } from 'node:url';
import { Run } from '../src/game.js';
import { STEP, Y } from '../src/data.js';
import { Pilot } from '../tools/pilot.mjs';
import { dir, distance } from '../src/math.js';

export const runs = [
  // Seed, kit, route, swap when charged, final bell threshold, difficulty
  ['CHIME1', 0, 1, false, 0],
  ['CHIME3', 1, 1, true, 0],
  ['CHIME5', 2, 1, true, 0],
  ['SUNDOWN', 0, 0, true, 0],
  ['MIRROR', 1, 0, false, 0],
  ['NIGHTFALL', 2, 1, true, 57],
  ['DEEP', 0, 1, true, 67],
  ['AUREOLE', 2, 0, false, 65],
  ['TOLL', 1, 1, false, 65, 'pilgrim'],
  ['PULSE', 1, 1, true, 51, 'eclipse'],
  ['CHIME2', 0, 1, true, 66, 'eclipse'],
  ['RIVER', 2, 0, true, 72, 'eclipse'],
];

function action(pilot, g, swap, threshold) {
  const act = { ...pilot.read(g) },
    p = g.player;
  if (swap && p.chargedSlot === 1 - p.armed && g.state === 'play' && act.fire && p.ready < 0.08)
    act.swap = true;
  if (threshold && g.bossRoom && p.charge >= 100) {
    const count = g.shots.filter((s) => s.enemy).length;
    if (g.depth === 9) act.bell = count >= threshold;
    else if (g.depth === 6) act.bell = count >= Math.min(threshold, 42);
    else act.bell = count >= 27;
  }
  return act;
}

// event() and step() observe the same state that drives the live renderer.
// Capturing the gate choice also records the actual offered gifts and saved game.
export function play(n, { depth = 0, end = 140, event, step, offer, gate, choice, walk = false } = {}) {
  const [seed, kit, route, swap, threshold, mode = 'vigil'] = runs[n];
  const pilot = new Pilot(0.93, route);
  const g = new Run({ seed, mode, kit });
  let tick = 0,
    slot = 0;
  function send(e) {
    if (!depth || depth === g.depth) event?.(g, e, tick * STEP);
  }
  g.sink = send;
  send({ type: 'room', area: g.area });
  while (!['victory', 'defeat'].includes(g.state) && g.time < 900) {
    if (depth && (g.depth > depth || (g.depth === depth && tick * STEP >= end))) return g;
    if (!g.playing || g.state === 'gates') {
      if (g.state === 'offer') {
        if (!depth || g.depth === depth) offer?.(g, slot);
        slot++;
      }
      if (g.state === 'gates') {
        if (!depth || g.depth === depth) gate?.(g);
        if (g.depth === depth && walk) {
          const target =
            g.gates.find((o) => (o.blessing === 'cursed') === (route % 2 === 1)) || g.gates[0];
          const start = tick;
          for (; tick < start + 7 / STEP && g.depth === depth && tick * STEP < end; ) {
            const a = dir(g.player, target),
              move = distance(g.player, target) > 19;
            tick++;
            const dt = g.step(STEP, { x: move ? Math.cos(a) : 0, y: move ? Math.sin(a) : 0, aim: a });
            if (g.depth === depth) step?.(g, tick * STEP, dt, (tick - start) * STEP);
          }
          return g;
        }
        slot = 0;
        tick = 0;
      }
      if (g.state === 'offer' && choice != null && g.depth === depth) g.choose(choice);
      else pilot.decide(g);
      continue;
    }
    tick++;
    const dt = g.step(STEP, action(pilot, g, swap, threshold));
    if (!depth || depth === g.depth) step?.(g, tick * STEP, dt);
  }
  return g;
}

function trace(n, depth) {
  const rows = [],
    stats = [],
    round = (t) => t.toFixed(2);
  let max = 0,
    caught = 0,
    prev = -1;
  const g = play(n, {
    depth,
    event(g, e, t) {
      const p = g.player;
      if (e.type === 'room') {
        stats.push('   ' + g.depth + ' ' + e.area + ' ' + g.weapon.id + ' (' + p.relics.join(' ') + ')');
        max = 0;
      }
      if (e.type === 'ring' && e.n > max) max = e.n;
      if (e.type === 'ring' && e.n > caught) caught = e.n;
      if (e.type === 'cleared') stats[stats.length - 1] += ' ' + round(t) + 's / ' + max;
      if (!depth) return;
      let k = e.type;
      if (e.type === 'warn' && e.strong) k += ' ' + e.action;
      else if (e.type === 'ring') k += ' ' + e.n;
      else if (e.type === 'kill') k += ' ' + e.actor;
      else if (e.type === 'beam' && prev !== t) prev = t;
      else if (e.type === 'wave') k += ' ' + e.wave;
      else if (
        !['dash', 'fury', 'hurt', 'arrive', 'refrain', 'grant', 'state', 'shock', 'reserve'].includes(k)
      )
        return;
      const boss = g.boss;
      const loc = (o) => Math.floor(o.x) + ',' + Math.floor(o.y * Y);
      rows.push(
        [
          round(t).padStart(6),
          k.padEnd(16),
          g.weapon.id,
          'p' + loc(p),
          'e' + (boss ? loc(boss) : g.enemies.length),
          g.shots.length + ' shots',
          p.hp + '+' + p.ward,
        ].join(' ')
      );
    },
    offer(g, id) {
      rows.push('offers ' + id + ' ' + g.offers.map((o) => o.id).join(' '));
    },
    gate(g) {
      rows.push('gates ' + g.gates.map((o) => o.area + ' ' + o.blessing).join(', '));
    },
  });
  console.log(n, runs[n][0], g.state, g.depth, 'max', caught);
  if (depth) console.log(rows.join('\n'));
  console.log(stats.join('\n'));
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (process.argv[2] === undefined) for (const i of runs.keys()) trace(i, 0);
  else trace(Number(process.argv[2]), Number(process.argv[3] || 0));
}
