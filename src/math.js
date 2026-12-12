export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const sq = (x) => x * x;
export const dist2 = (a, b) => sq(a.x - b.x) + sq(a.y - b.y);
export const distance = (a, b) => Math.sqrt(dist2(a, b));
export const dir = (a, b) => Math.atan2(b.y - a.y, b.x - a.x);
export const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
export const lerp = (a, b, w) => a + (b - a) * w;
export const polar = (o, a, r) => ({ x: o.x + Math.cos(a) * r, y: o.y + Math.sin(a) * r });
export const fromSeed = (str) => {
  let n = 2166136261;
  for (const ch of str) n = Math.imul(n ^ ch.charCodeAt(0), 16777619);
  return n >>> 0;
};
export class Random {
  constructor(seed) {
    this.state = seed >>> 0;
  }
  next() {
    this.state = (this.state + 0x6d2b79f5) >>> 0;
    let t = this.state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  range(min, max) {
    return min + this.next() * (max - min);
  }
  index(n) {
    return Math.floor(this.next() * n);
  }
  pick(a) {
    return a[this.index(a.length)];
  }
  shuffle(a) {
    const out = [...a];
    for (let i = out.length - 1; i > 0; --i) {
      const j = this.index(i + 1);
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  }
}

export function segmentDistance(x, y, a, b) {
  const dx = b.x - a.x,
    dy = b.y - a.y;
  const t = clamp(((x - a.x) * dx + (y - a.y) * dy) / (dx * dx + dy * dy || 1));
  return Math.hypot(a.x + dx * t - x, a.y + dy * t - y);
}

// Nearest intersection with the walls or a pillar, used by warnings as well as beams.
export function beamEnd(p, angle, bounds, props) {
  const [l, t, r, b] = bounds,
    x = Math.cos(angle),
    y = Math.sin(angle);
  let best = Math.min(
    x ? ((x > 0 ? r : l) - p.x) / x : Infinity,
    y ? ((y > 0 ? b : t) - p.y) / y : Infinity
  );
  for (const o of props) {
    if (o.dead || !o.solid) continue;
    const a = o.x - p.x,
      h = o.y - p.y,
      proj = a * x + h * y;
    const lateral = o.r ** 2 - (a * y - h * x) ** 2;
    if (proj > 0 && lateral > 0) best = Math.min(best, Math.max(0, proj - Math.sqrt(lateral)));
  }
  return polar(p, angle, best);
}
