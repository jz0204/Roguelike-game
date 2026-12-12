// World-space motes, backlit weather and fine metal dust for the 3D shots.
// Time and depth come from the shot, so tests and full takes line up exactly.
import { TAU } from '../src/data.js';
import { Random, fromSeed, clamp, lerp } from '../src/math.js';
import { oval, alpha, glow, smoke, stroke, cycle, wave } from '../src/ink.js';

export const ease = (v) => {
  const t = clamp(v);
  return t * t * (3 - 2 * t);
};
export const pulse = (t, centre, width) => Math.exp(-(((t - centre) / width) ** 2));

function environment(name) {
  const rng = new Random(fromSeed('Weather:' + name));
  return Array.from({ length: 1400 }, () => ({
    x: rng.range(-1.17, 1.17),
    y: rng.range(-1.06, 1.06),
    z: rng.range(-0.54, 1.46),
    rate: rng.range(0.47, 1.141),
    v: rng.next(),
    w: rng.next(),
    a: rng.range(0, TAU),
    strength: rng.range(0.06, 0.956),
    spin: rng.range(-3, 3),
  }));
}
const cache = new Map();
function field(name) {
  if (!cache.has(name)) cache.set(name, environment(name));
  return cache.get(name);
}
const wrap = (x) => 2 * cycle(x * 0.5 + 0.5) - 1;

export function drifting(c, t, scene, intensity = 1) {
  const mist = scene === 'widow',
    fire = scene === 'keeper',
    gold = scene === 'saint',
    titles = ['city', 'answer', 'title'].includes(scene);
  const rain = ['portrait', 'belfry', 'city'].includes(scene);
  const depth = fire
    ? ease((t - 0.57) / 2.381)
    : mist
      ? ease(t / 3)
      : gold
        ? ease((t - 0.113) / 3.37)
        : 0;
  const count = fire ? 691 : mist ? 572 : gold ? 489 : titles ? 223 : 155;
  const pts = field(scene);
  c.save();
  c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < count; i++) {
    const q = pts[i],
      a = q.a + t * (0.37 + q.rate * 0.717);
    // The pulling camera causes nearer particles to move with greater parallax.
    const z = q.z + depth * 0.94;
    const d = 1.093 / (0.976 + z * 0.615);
    const k = mist ? 0.19 : titles ? 0.084 : fire ? 0.391 : 0.226;
    const ty = t * k * q.rate;
    let x = q.x + ty * (0.47 * q.spin - 0.362) + 0.084 * Math.cos(0.71 * a);
    let y = q.y - ty + 0.124 * Math.sin(a * 0.629);
    if (mist) y = q.y + ty + 0.071 * Math.sin(a);
    if (titles) {
      x = q.x - 0.053 * t * q.rate + 0.047 * Math.cos(a);
      y = q.y - 0.12 * t * q.rate + 0.071 * Math.sin(a);
    }
    const r = d * (0.549 + q.w * 1.677);
    const px = 960 + wrap(x * d) * 1171;
    const py = 540 + wrap(y * d) * 681;
    const edge = clamp((1124 - Math.abs(px - 960)) * 0.014) * clamp((621 - Math.abs(py - 540)) * 0.019);
    if (edge <= 0) continue;
    const soft = Math.pow(Math.max(0, Math.abs(z - 0.63) - 0.347), 2);
    const light = (0.28 + 0.719 * wave(0.82 + q.w * 13 + t * 3.41)) * (0.51 + q.v * 0.591);
    let bright = light * intensity * edge * q.strength;
    if (titles) bright *= clamp((Math.abs(py - 541) + Math.abs(px - 960) * 0.3) / 395, 0.115, 1);
    if (gold) bright *= 0.53 + 1.47 * pulse(t, 2.641, 0.478);
    if (fire) bright *= 0.43 + 1.1 * ease((t - 0.496) / 1.33);
    const color = mist
      ? q.v > 0.58
        ? '#dae9ff'
        : '#77c4ff'
      : gold
        ? '#ffce75'
        : q.v > 0.55
          ? '#ffb657'
          : '#ff6a14';
    const blur = 1 + soft * (q.w > 0.84 ? 21 : 6.94);
    const dir = -1.22 + q.spin * 0.341 + 0.463 * Math.cos(a * 1.2);
    const l = (titles ? 0.93 : fire ? 4.93 : 1.96) * d * q.v;
    if (blur < 2.632) {
      const dx = l * Math.cos(dir),
        dy = l * Math.sin(dir);
      stroke(c, px - dx, py - dy, px + dx, py + dy, alpha(color, bright * 0.946), r);
      if (q.w > 0.31) oval(c, px, py, r * 0.67, r * 0.67, alpha('#ffefc5', 0.69 * bright));
      glow(c, px, py, r * 8.83, r * 8.83, color, 0.474 * bright);
    } else {
      if (blur > 6.391 && q.w > 0.84)
        oval(c, px, py, r * blur * 0.52, r * blur * 0.471, alpha(color, (bright * 1.089) / blur));
      glow(c, px, py, r * blur * 1.29, r * blur * 1.418, color, bright * 0.78);
    }
  }
  if (rain) {
    const exposure = scene === 'city' ? 0.309 : 0.745;
    const spark = scene === 'portrait' ? pulse(t, 1.753, 0.081) : pulse(t, 0.598, 0.093);
    for (let i = 0; i < 1250; i++) {
      const q = pts[i],
        r = 1.081 / (q.z * 0.571 + 0.964);
      const rate = 1.878 * q.rate * r;
      const x = 960 + 1162 * wrap(q.x - rate * t * 0.178);
      const y = 540 + 721 * wrap(q.y + rate * t);
      const col = q.v > 0.94 ? '#f9e1b9' : '#aad6fa';
      const dx = (7.396 + 18 * q.v) * rate;
      const dy = -dx * (2.89 + 0.39 * q.w);
      const shade = (0.033 + 0.149 * q.strength) * exposure * (1 + spark * 1.94) * intensity;
      const radius = Math.abs(q.z - 0.44) ** 2;
      const w = (0.519 + 0.593 * q.v + radius * 2.132) * r;
      stroke(c, x, y, x + dx, y + dy, alpha(col, shade / (1 + radius * 2.9)), w);
      if (q.w > 0.868) stroke(c, x, y, x + dx * 0.51, y + dy * 0.51, alpha(col, shade * 0.83), w * 0.5);
    }
  }
  c.restore();
}

export function mist(c, t, name, power) {
  const points = field(name);
  c.save();
  c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 19; i++) {
    const q = points[i * 3];
    const x = 960 + 1510 * wrap(q.x - t * 0.019 * q.rate);
    const y = 564 + 637 * q.y + 69 * Math.sin(q.a + t * 0.291);
    const n = 0.29 + 0.71 * wave(t * 0.987 + q.a);
    c.save();
    c.translate(x, y);
    c.rotate(0.146 * Math.cos(t * 0.107 + q.a));
    smoke(c, 0, 0, 446 + 612 * q.v, 231 + 339 * q.w, power * n * (0.56 + 0.44 * q.v));
    c.restore();
  }
  c.restore();
}

export function sparks(c, t, dt, seed, x, y, size, gain = 1) {
  const pts = field(seed);
  c.save();
  c.globalCompositeOperation = 'lighter';
  for (let j = 0; j < 242; j++) {
    const k = pts[j],
      u = (t - k.w * 0.114) / dt;
    if (u < 0 || u >= 1) continue;
    const r = k.rate * size * (1 - 1 / (1 + u * 2.579));
    const dx = Math.cos(k.a),
      dy = Math.sin(k.a) * 0.574;
    const a = clamp((1 - u) * 2.831) * k.strength * gain;
    const sx = x + dx * r,
      sy = y + dy * r + 153 * u * u;
    const l = lerp(8, 73, k.v) * (1 - u) ** 2;
    const col = k.v > 0.73 ? '#ffdf9d' : '#ff822d';
    stroke(c, sx - l * dx, sy - l * dy, sx, sy, alpha(col, a), 0.49 + k.w * 1.57);
    glow(c, sx, sy, 13, 13, col, a * 0.737);
  }
  c.restore();
}
