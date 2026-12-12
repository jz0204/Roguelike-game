// A controller for stress tests and capture. Uses the same input path as a keyboard.
// No modification to game state, damage, timing or rewards.
import { dir, distance, polar, clamp, segmentDistance } from '../src/math.js';
import { TAU } from '../src/data.js';

export class Pilot {
  constructor(skill = 1, style = 0) {
    this.skill = skill;
    this.style = style;
    this.drift = 0;
    this.timer = 0;
    this.action = {};
    this.change = 0;
    this.stuck = 0;
  }
  read(g) {
    const p = g.player;
    if (this.timer-- > 0) {
      const { x, y, aim, fire } = this.action;
      return { x, y, aim, fire };
    }
    this.timer = Math.round(7 / this.skill);
    let target = g.nearest(p, Infinity, null, true) || g.nearest(p);
    const shots = g.shots.filter((s) => s.enemy && distance(s, p) < 420);
    const threats = [];
    let reflect = 0;
    for (const s of shots) {
      const end = polar(s, s.a, s.speed * 0.29);
      const d = segmentDistance(p.x, p.y, s, end);
      if (d < 44) reflect++;
      threats.push([s, end]);
    }
    const [l, t, r, b] = g.bounds,
      center = { x: (l + r) / 2, y: (t + b) / 2 };
    const dist = target ? distance(p, target) : 500;
    const ideal = [393, 470, 453, 221, 507, 443][g.weapon.id];
    const bias = target
      ? dir(p, target) +
        (Math.floor(g.time * 0.114) % 2 ? -1 : 1) *
          (Math.PI / 2 - clamp((dist - ideal) / 191, -1.34, 1.46))
      : dir(p, center);
    let desired = this.drift,
      best = -Infinity;
    const dashingDanger =
      threats.some(([s, q]) => segmentDistance(p.x, p.y, s, q) < 39) ||
      g.hazards.some(
        (h) =>
          !h.friendly &&
          (h.kind === 'mark'
            ? h.wait < 0.29 && distance(h, p) < h.r + 40
            : Math.abs(distance(h, p) - h.r) < 85)
      );
    const ring =
      p.charge === 100 &&
      ((reflect > 0 && g.shots.filter((s) => s.enemy).length > 5) ||
        g.shots.filter((s) => s.enemy).length >= (g.boss ? 21 : 8) ||
        (dist < 218 && p.ward <= 1) ||
        (dist < 290 && g.enemies.filter((e) => distance(p, e) < 350 && e.spawn <= 0).length >= 2));
    const dash =
      !ring &&
      p.invincible < 0.09 &&
      p.charges > 0 &&
      (dashingDanger ||
        dist < 125 ||
        (this.skill > 0.8 && g.time > this.change + 4.78 && g.enemies.length));
    if (dash) this.change = g.time;
    const travel = dash ? 222 : 108;
    const offset = Math.sin(g.time * 0.47) * 0.175;
    for (let i = 0; i < 18; i++) {
      const a = (i * TAU) / 18 + offset;
      const q = polar(p, a, travel);
      let score = Math.cos(this.drift - a) * 71 + Math.cos(bias - a) * 94;
      const margin = Math.min(q.x - l, r - q.x, q.y - t, b - q.y);
      score += Math.min(140, margin) * 0.32 - Math.max(0, 47 - margin) * 1.54;
      if (!target) score -= distance(q, center) * 0.26;
      for (const c of g.props) {
        if (c.dead || !c.solid) continue;
        const gap = segmentDistance(c.x, c.y, p, q) - c.r;
        if (gap < 50) score -= Math.max(0, 50 - gap) * 4.1;
      }
      if (target && !g.visible(q, target)) score -= 186;
      for (const e of g.enemies) {
        if (e.spawn > 0.63) continue;
        const v = distance(q, e) - e.r;
        score -= Math.max(0, 173 - v) * 1.52;
        if (e.wind > 0 && ['rush', 'beam', 'rays', 'pounce'].includes(e.action)) {
          for (const angle of e.action === 'rays' ? e.rays : [e.lock]) {
            const d = segmentDistance(q.x, q.y, e, polar(e, angle, 1761));
            score -= Math.max(0, 91 - d) * 2.38 * this.skill;
          }
        }
      }
      for (const [s, end] of threats) {
        const d = segmentDistance(q.x, q.y, s, end);
        score -= Math.max(0, 79 - d) * 2 * this.skill;
      }
      for (const h of g.hazards)
        if (h.kind === 'mark' && h.wait < 0.71) score -= Math.max(0, h.r + 55 - distance(h, q)) * 2.4;
      if (score > best) {
        best = score;
        desired = a;
      }
    }
    this.drift = desired;
    const fire = !!target;
    const aim = target ? dir(p, target) : dir(p, center);
    this.action = { x: Math.cos(desired), y: Math.sin(desired), fire, aim, dash, bell: ring };
    return this.action;
  }
  decide(g) {
    const ids = [
      'chord',
      'echo',
      'crown',
      'ward',
      'mask',
      'eye',
      'wisp',
      'star',
      'wick',
      'bloom',
      'heart',
    ];
    if (g.state === 'offer') {
      const best = g.offers.map((o) =>
        o.kind === 'spell'
          ? g.weapon.id === o.id
            ? 800
            : 0
          : ids.includes(o.id)
            ? 1010 - ids.indexOf(o.id) * 38
            : 100
      );
      g.choose(best.indexOf(Math.max(...best)));
    } else if (g.state === 'shop') {
      for (const i of [1, 2, 0]) g.purchase(i);
      g.openGates();
    } else if (g.state === 'gates') {
      const i = g.gates.findIndex((o) => (o.blessing === 'cursed') === (this.style % 2 === 1));
      g.travel(i === -1 ? 0 : i);
    }
  }
}
