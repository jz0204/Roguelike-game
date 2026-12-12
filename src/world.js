import { rooms, bosses, foes, W } from './data.js';
import { Random, fromSeed, dist2, sq } from './math.js';

// Symmetric silhouettes, jittered independently. Keep the centre and southern
// spawn clear, with broad passages that never depend on a particular build.
const formations = [
  [
    [-445, -225],
    [445, -225],
    [-440, 220],
    [440, 220],
  ],
  [
    [-505, 0],
    [505, 0],
    [0, -182],
  ],
  [
    [-362, -149],
    [362, 149],
    [-593, 226],
    [593, -226],
  ],
  [
    [-271, 0],
    [271, 0],
    [-639, -168],
    [639, 168],
  ],
  [
    [-533, -167],
    [533, -167],
    [-307, 184],
    [307, 184],
  ],
  [
    [-613, 0],
    [613, 0],
    [-246, -192],
    [246, -192],
  ],
  [
    [-400, -194],
    [0, -194],
    [400, -194],
    [-530, 212],
    [530, 212],
  ],
];

export function layout(game) {
  const { seed, depth, area, bounds } = game;
  const floor = game.endless ? 'endless' + game.endless.round : depth;
  const rng = new Random(fromSeed(seed + '/' + floor + '/' + area + '/floor'));
  const [l, t, r, b] = bounds,
    cy = (t + b) / 2;
  const props = [];
  const scrim = rooms[area].boss;
  if (!scrim) {
    const form = rng.pick(depth === 1 ? formations.slice(0, 3) : formations);
    const flip = rng.pick([-1, 1]),
      lit = rng.index(3);
    for (const [j, [dx, dy]] of form.entries()) {
      const type = lit === j % 3 && area !== 'ice' ? 'beacon' : 'column';
      props.push({
        x: W / 2 + dx * flip + rng.range(-18, 18),
        y: cy + dy + rng.range(-25, 25),
        r: rng.range(60, 77),
        type,
        solid: true,
        face: rng.index(3),
      });
    }
  }
  const amount = scrim ? 2 : rng.index(3) + 4;
  for (let j = 0; j < amount; j++) {
    const explosive = j === 0 || (depth > 1 && j <= 2);
    const radius = explosive ? 34 : 30;
    for (let attempt = 0; attempt < 80; attempt++) {
      const x = rng.range(l + 65, r - 65),
        y = rng.range(t + 81, b - 98);
      if (scrim && Math.abs(x - W / 2) < 562) continue;
      if (Math.abs(x - W / 2) < 191 && y > cy - 80) continue;
      if (props.some((o) => dist2(o, { x, y }) < sq(radius + o.r + (o.solid ? 114 : 94)))) continue;
      props.push({ x, y, r: radius, type: explosive ? 'prism' : 'urn', hp: explosive ? 19 : 10 });
      break;
    }
  }
  return props;
}

const names = { s: 'skitter', o: 'censer', c: 'cantor', w: 'warden', m: 'moth', i: 'lens' };
const plans = {
  1: ['sso', 'soos'],
  2: ['ossc', 'wsso', 'socoo'],
  4: ['swom', 'ssico', 'moocs', 'scoms'],
  5: ['sicc', 'wosmo', 'oismw', 'scoswm'],
  7: ['sswmc', 'coiws', 'iwmos', 'sowcm', 'sswico'],
  8: ['mowci', 'isswmo', 'ocwiso', 'cimwsc', 'owsiic'],
};
const accents = { rose: 'c', garden: 's', library: 'i', crypt: 'w', thorns: 'm', storm: 'o' };
export function encounter(game) {
  const { seed, depth, area, blessing } = game;
  const rng = new Random(fromSeed(seed + '/' + depth + '/' + area + '/choir'));
  const boss = rooms[area].boss;
  if (boss) return [[{ type: boss }]];
  return plans[depth].map((word, i) => {
    const list = rng.shuffle([...word]);
    if (i && depth > 2 && list.includes('s')) list[list.indexOf('s')] = accents[area];
    return list.map((key, j) => ({
      type: names[key],
      elite: blessing === 'cursed' ? !j : !j && depth >= 7 && i === 2,
    }));
  });
}

export function spawnPoint(g, type) {
  const [l, t, r, b] = g.bounds;
  if (foes[type].boss) return { x: W / 2, y: t + 252 };
  let best = -Infinity,
    spot;
  for (let i = 0; i < 72; i++) {
    const x = g.rng.range(l + 77, r - 77),
      y = g.rng.range(t + 96, b - 82);
    const p = { x, y };
    const score = Math.min(
      dist2(g.player, p) / sq(444),
      ...g.props.filter((o) => !o.dead).map((o) => dist2(o, p) / sq(o.r + 98)),
      ...g.enemies.filter((e) => !e.dead).map((e) => dist2(e, p) / sq(209))
    );
    if (score >= 1) return p;
    if (score > best) {
      best = score;
      spot = p;
    }
  }
  return spot;
}

export function gatesFor(g) {
  const next = g.depth + 1,
    [l, t, r] = g.bounds;
  if (bosses[next]) return [{ area: bosses[next], blessing: 'boss', x: W / 2, y: t + 147 }];
  const rng = new Random(fromSeed(g.seed + g.path.join() + '/gates'));
  const available = ['rose', 'garden', 'library', 'crypt', 'thorns', 'storm'].filter(
    (key) => !g.path.includes(key)
  );
  const first = next === 2 ? rng.shuffle(['rose', 'garden']) : rng.shuffle(available);
  const choices = rng.shuffle([rng.pick(['gold', 'spring', 'grace']), 'cursed']);
  return first.slice(0, 2).map((area, i) => ({
    area,
    blessing: choices[i],
    x: l + (r - l) * (i ? 0.79 : 0.21),
    y: t + 147,
  }));
}
