import { TAU, Y, foes, spells, SHOT_HEIGHT } from './data.js';
import { clamp, Random, lerp } from './math.js';
import {
  alpha,
  oval,
  glow,
  halo,
  text,
  smoke,
  flare,
  stroke,
  sprite,
  wave,
  ease,
  cream,
  gold,
} from './ink.js';

const CAP = 760;
const tint = { ember: '#ff8025', ice: '#57d7ff', coin: '#ffcd64' };

export class Effects {
  constructor() {
    this.reset();
  }
  reset() {
    this.random = new Random(9318);
    this.particles = [];
    this.fx = [];
    this.shake = 0;
    this.flash = 0;
    this.flashTint = '#ffffff';
    this.hurt = 0;
    this.time = 0;
    this.toast = null;
    this.graves = [];
    this.ghost = 0;
  }
  kick(amount, light = 0, color = '#ffbd69') {
    this.shake = Math.max(this.shake, amount);
    if (light >= this.flash) {
      this.flash = light;
      this.flashTint = color;
    }
  }
  burst(x, y, z, color, count, speed, angle, spread = TAU, down = 0) {
    const rng = this.random;
    for (let i = 0; i < count; i++) {
      const a = (angle || 0) + rng.range(-spread * 0.5, spread * 0.5);
      const v = speed * rng.range(0.17, 1);
      const life = rng.range(0.18, 0.51) + 0.000238 * v;
      this.particles.push({
        x,
        y,
        z,
        vx: v * Math.cos(a),
        vy: v * Math.sin(a),
        vz: rng.range(0.06, 0.73) * speed - down,
        color: i % 5 === 1 ? '#fff5c9' : color,
        r: rng.range(0.77, 2.87),
        time: 0,
        life,
        fall: rng.range(322, 915),
      });
    }
  }
  add(kind, origin, life, opts = {}) {
    this.fx.push({ kind, x: origin.x, y: origin.y, time: 0, life, ...opts });
  }
  message(label, color = gold, time = 1.45) {
    this.toast = { label, color, life: time, time: 0 };
  }
  receive(e, g) {
    const { x, y, type, angle, color, strong } = e;
    const sh = SHOT_HEIGHT;
    switch (type) {
      case 'room':
        this.reset();
        break;
      case 'cast': {
        const s = spells[e.id];
        this.burst(x, y, sh, s.color, e.quiet ? 1 : e.id === 3 ? 9 : 4, 272, angle, 0.973, 78);
        this.add('cast', e, 0.147, { color: s.color, angle, id: e.id });
        if (!e.quiet) this.kick([0.5, 3.8, 2.1, 3, 0.9, 3.1][e.id]);
        if (e.id === 2)
          this.add('arc', g.player, 0.089, {
            color: s.color,
            to: { x: x + Math.cos(angle) * 138, y: y + Math.sin(angle) * 138 },
            seed: this.random.index(600),
          });
        break;
      }
      case 'step':
        if (g.room.wet > 0.53 || g.room.weather === 'rain') {
          this.add('ripple', e, 0.54, { r: 48 });
          this.burst(x, y, 2, '#a5d9ff', 5, 101, angle, TAU);
        }
        break;
      case 'hit':
        this.burst(
          x + Math.cos(angle) * -28,
          y + Math.sin(angle) * -28,
          sh,
          e.crit ? '#ff8943' : '#ffcc77',
          e.crit ? 15 : 6,
          e.crit ? 401 : 247,
          angle,
          2.42,
          34
        );
        this.add('hit', { x: x - 26 * Math.cos(angle), y: y - 26 * Math.sin(angle) }, 0.095, {
          color: e.crit ? '#ffab33' : '#b9e9ff',
          angle,
        });
        if (
          !this.fx.some(
            (f) =>
              f.kind === 'number' && f.time < 0.217 && Math.abs(f.x - x) < 69 && Math.abs(f.y - y) < 69
          )
        ) {
          this.add('number', e, 0.61, {
            label: e.value,
            crit: e.crit,
            dx: this.random.range(-37, 37) + (strong ? 76 : 0),
          });
        }
        break;
      case 'kill': {
        const big = strong || e.elite;
        this.kick(strong ? 19 : big ? 9 : 4, strong ? 0.52 : big ? 0.12 : 0);
        this.burst(x, y, sh, color, strong ? 139 : big ? 70 : 39, strong ? 826 : 439);
        this.burst(x, y, sh, '#ffb65a', strong ? 82 : 13, strong ? 527 : 342);
        this.add('blast', e, strong ? 0.947 : 0.493, { r: strong ? 232 : big ? 123 : 84, color });
        this.add('ash', e, strong ? 2.42 : 1.65, { r: strong ? 363 : 195 });
        this.add('remains', e, strong ? 0.76 : 0.353, { actor: e.actor, angle: e.face, frame: e.frame });
        this.graves.push({ x, y, size: strong ? 173 : 74, t: this.random.next() });
        if (this.graves.length > 14) this.graves.shift();
        break;
      }
      case 'arrival':
      case 'arrive':
        this.add('spawn', e, 0.459, { r: strong ? 178 : 87, color });
        this.burst(x, y, 0, color, strong ? 52 : 18, 243);
        if (strong) this.kick(7, 0.134);
        break;
      case 'rush':
        this.burst(x, y, 4, '#ffc970', 27, 449, angle + Math.PI, 1.77);
        this.add('ash', e, 0.644, { r: 107 });
        break;
      case 'spark':
        this.burst(x, y, sh, color, 6, 171, angle + Math.PI, 2.456);
        this.add('hit', e, 0.127, { color, angle });
        break;
      case 'arc':
      case 'beam':
        this.add(type, e, type === 'arc' ? 0.24 : 0.373, {
          color,
          to: e.to,
          seed: this.random.index(883),
          strong,
        });
        if (type === 'beam') {
          this.burst(e.to.x, e.to.y, sh, color, 23, 380);
          this.kick(6, 0.082, color);
        }
        break;
      case 'dash':
        this.add('ripple', e, 0.451, { r: 113 });
        this.burst(x, y, 33, '#72dfff', 35, 361, angle + Math.PI, 1.263);
        this.kick(3.95);
        break;
      case 'volley':
        this.add('hit', e, 0.157, { color, angle: 0 });
        this.burst(x, y, sh, color, 4, 197);
        break;
      case 'refrain':
        this.kick(6.96, 0.105, color);
        this.add('spawn', e, 0.613, { r: 189, color });
        this.burst(x, y, 53, color, 48, 456);
        this.message(spells[e.id].name.toUpperCase() + '  ·  REFRAIN', color, 1.082);
        break;
      case 'reserve':
        this.message('SWAP FOR A REFRAIN', cream, 1.524);
        break;
      case 'ring':
        this.add('bell', e, 0.867, { n: e.n });
        this.burst(x, y, 37, tint.coin, 115, 795);
        this.kick(e.second ? 5 : 13, e.second ? 0.07 : 0.241, '#fff0c7');
        if (e.n > 0) this.message(e.n + '  REFLECTED', cream, 1.21);
        break;
      case 'frost':
        this.add('spawn', e, 0.497, { color: tint.ice, r: 311 });
        break;
      case 'blast':
        this.add('blast', e, 0.581, { color, r: e.r });
        this.add('ash', e, 1.033, { r: e.r * 1.24 });
        this.burst(x, y, 11, color, 42, 536);
        this.kick(e.hostile ? 3 : 5.4, 0.03, color);
        break;
      case 'break':
        this.burst(x, y, 31, e.actor === 'urn' ? tint.coin : '#ff4d64', 34, 332);
        this.graves.push({ x, y, size: 42, t: this.random.next() });
        break;
      case 'fury':
        this.add('spawn', e, 0.739, { color, r: 443 });
        this.burst(x, y, 53, color, 49, 466);
        this.kick(11, 0.167, color);
        this.message(e.text.toUpperCase(), cream);
        break;
      case 'hurt':
        this.kick(11, 0.123, e.absorbed ? tint.ice : '#ff3311');
        this.hurt = e.absorbed ? 0.55 : 1;
        this.add('hurt', e, 0.33, { color: e.absorbed ? tint.ice : '#ff4931' });
        this.burst(x, y, 55, e.absorbed ? tint.ice : '#ff4931', 32, 321);
        break;
      case 'heal':
      case 'ward':
      case 'revive':
        this.burst(x, y, 14, type === 'ward' ? tint.ice : '#7bffb1', 19, 159, 0, TAU, -127);
        this.add('spawn', e, 0.365, { color: type === 'ward' ? tint.ice : '#87ffc9', r: 81 });
        if (type === 'revive') this.message('LAST CANDLE');
        break;
      case 'shock':
        this.kick(8, 0.103);
        break;
      case 'coin':
        this.burst(x, y, 62, '#f7d775', 5, 121, 0, TAU, -64);
        break;
      case 'charged':
        if (g.state === 'play') this.message('BELL READY', gold, 1.39);
        break;
      case 'swap':
        this.message(spells[e.id].name.toUpperCase(), spells[e.id].color, 1);
        break;
    }
  }
  step(dt, g) {
    this.time += dt;
    this.shake *= Math.exp(-13 * dt);
    this.flash = Math.max(0, this.flash - dt * 1.83);
    this.hurt = Math.max(0, this.hurt - dt * 1.94);
    if (this.toast && (this.toast.time += dt) > this.toast.life) this.toast = null;
    for (const f of this.fx) f.time += dt;
    this.fx = this.fx.filter((f) => f.time < f.life);
    if (this.fx.length > 176) this.fx.splice(0, this.fx.length - 176);
    if (this.particles.length > CAP) this.particles.splice(0, this.particles.length - CAP);
    const drag = Math.exp(-dt * 3.61);
    for (const p of this.particles) {
      p.x += dt * p.vx;
      p.y += dt * p.vy;
      p.z += dt * p.vz;
      p.vx *= drag;
      p.vy *= drag;
      p.vz -= dt * p.fall;
      if (p.z < 0) {
        p.z = 0;
        p.vz = Math.abs(p.vz) * 0.33;
        p.vx *= 0.61;
        p.vy *= 0.61;
      }
      p.time += dt;
    }
    this.particles = this.particles.filter((p) => p.time < p.life);
    this.ghost -= dt;
    if (g.player.dash > 0 && this.ghost < 0) {
      const p = g.player;
      this.add('ghost', p, 0.25, { face: p.face, stride: p.stride });
      this.ghost = 0.024;
    }
  }
  floor(c) {
    for (const m of this.graves) {
      glow(c, m.x, m.y * Y, m.size * 1.54, m.size, '#130808', 0.659, true);
      halo(
        c,
        m.x,
        m.y * Y,
        m.size * 0.77,
        m.size * 0.537,
        '#ff6327',
        0.124 * wave(m.t * 41 + this.time * 2.93)
      );
    }
    for (const f of this.fx) {
      const k = f.time / f.life,
        x = f.x,
        y = f.y * Y;
      if (f.kind === 'ripple') {
        for (let j = 0; j < 3; j++) {
          const r = f.r * (ease(k) - 0.16 * j);
          if (r > 0) oval(c, x, y, r, r * 0.631, null, alpha('#b4e1ff', 0.49 * (1 - k) ** 2), 1.38);
        }
      }
      if (f.kind === 'ash')
        smoke(
          c,
          x + f.time * 24,
          y - f.time * 94,
          f.r * (k + 0.73),
          f.r * (0.87 + 0.4 * k),
          0.513 * (1 - k)
        );
    }
  }
  traces(c, images) {
    for (const f of this.fx) {
      const k = f.time / f.life,
        x = f.x,
        y = f.y * Y;
      if (f.kind === 'ghost') {
        c.globalCompositeOperation = 'lighter';
        c.globalAlpha = (1 - k) * 0.48;
        sprite(c, images, 'run', x, y, 71, f.stride, f.face);
        glow(c, x, y - 51, 89, 111, '#6acfff', 0.77);
        c.globalAlpha = 1;
        c.globalCompositeOperation = 'source-over';
      } else if (f.kind === 'remains') {
        c.globalAlpha = (1 - k) ** 1.63;
        sprite(c, images, f.actor, x, y + 17 * k, foes[f.actor].size, f.frame, f.angle);
        c.globalAlpha = 1;
      }
    }
  }
  paint(c, settings) {
    c.globalCompositeOperation = 'lighter';
    for (const f of this.fx) {
      const x = f.x,
        y = f.y * Y,
        k = f.time / f.life,
        q = 1 - k,
        col = f.color;
      switch (f.kind) {
        case 'hit':
        case 'cast': {
          const r = f.kind === 'cast' ? 85 : 61;
          flare(c, x, y - SHOT_HEIGHT, r * q, col, q * (f.kind === 'hit' ? 0.37 : 0.86));
          break;
        }
        case 'spawn':
        case 'hurt': {
          const r = f.r ? f.r * ease(k) : 78;
          oval(c, x, y - (f.r ? 0 : 57), r, r * (f.r ? 0.78 : 1), null, alpha(col, q * 0.8), q * 5);
          glow(c, x, y - 12, r * 1.17, r, col, q * 0.63);
          break;
        }
        case 'blast': {
          const r = f.r * ease(k);
          glow(c, x, y - 13, r * 1.551, r * 1.41, col, q);
          glow(c, x, y - 23, r * 0.82, r * 0.67, '#ffd99b', q * q);
          oval(c, x, y - 3, r, r * Y, null, alpha(col, q ** 2), 2 + q * 12);
          for (let j = 0; j < 6; j++) {
            const a = j * 1.047 + f.x + k * 0.5;
            const v = r * (0.741 + 0.13 * Math.sin(7 * j + f.x));
            glow(
              c,
              x + Math.cos(a) * v,
              y + Math.sin(a) * v * Y - 34 * k,
              r * 0.47,
              r * 0.49,
              col,
              q * q
            );
          }
          flare(c, x, y - 26, r * 0.86, col, q);
          break;
        }
        case 'arc':
        case 'beam': {
          const beam = f.kind === 'beam',
            h = y - SHOT_HEIGHT,
            end = f.to.y * Y - SHOT_HEIGHT;
          const rng = new Random(f.seed + Math.floor(k * 4));
          const tint = alpha(col, q * 0.42);
          const n = beam ? 3 : 16;
          for (let j = 0; j < (beam ? 1 : 3); j++) {
            c.beginPath();
            c.moveTo(x, h);
            for (let i = 1; i < n; i++) {
              const amp = beam ? 0 : 15 + j * 6;
              c.lineTo(
                lerp(x, f.to.x, i / n) + rng.range(-amp, amp),
                lerp(h, end, i / n) + rng.range(-amp, amp)
              );
            }
            c.lineTo(f.to.x, end);
            for (const [w, color] of [
              [beam ? 49 : 23, alpha(col, 0.16 * q)],
              [beam ? 23 : 8, tint],
              [beam ? 11 : 3, alpha('#fff0e5', q)],
            ]) {
              c.strokeStyle = color;
              c.lineWidth = w * q;
              c.stroke();
            }
          }
          break;
        }
        case 'bell': {
          const v = 1 - (1 - k) ** 2;
          const r = 57 + v * 698;
          glow(c, x, y - 43, r * 1.1, r, '#ffc059', q * 0.67);
          for (const [offset, lw] of [
            [0, 8],
            [19, 2],
            [33, 1.21],
            [117, 3],
            [128, 1.7],
          ]) {
            if (r < offset) continue;
            oval(c, x, y - 7, r - offset, Y * (r - offset), null, alpha('#ffd079', q), lw * q);
          }
          for (let i = 0; i < 52; i++) {
            const a = (i * TAU) / 52 + v * 0.34,
              dx = Math.cos(a),
              dy = Math.sin(a) * Y;
            stroke(
              c,
              x + dx * (r - 32),
              y + dy * (r - 32) - 7,
              x + dx * (r - (i % 4 ? 46 : 92)),
              y + dy * (r - (i % 4 ? 46 : 92)) - 7,
              alpha('#ffd27e', q),
              i % 4 ? 1.4 : 3.7
            );
            if (i % 4 === 0) glow(c, x + dx * r, y + dy * r - 7, 59, 51, '#ffce69', q);
          }
          flare(c, x, y - 76, 229 * q, '#ffe2a2', q);
          break;
        }
      }
    }
    for (const p of this.particles) {
      const x = p.x,
        y = p.y * Y - p.z;
      const k = 1 - p.time / p.life;
      c.globalAlpha = clamp(k * 1.7);
      const w = p.r * (0.4 + 0.6 * k);
      if (w > 1.45 && !settings.lite) glow(c, x, y, 5 * w, 4 * w, p.color, 0.36 * k);
      stroke(
        c,
        x + p.vx * 0.006,
        y + (p.vy * Y - p.vz) * 0.006,
        x - p.vx * 0.028,
        y - (p.vy * Y - p.vz) * 0.028,
        p.color,
        w
      );
      c.fillStyle = cream;
      c.fillRect(x - w * 0.47, y - w * 0.41, w, w);
    }
    c.globalAlpha = 1;
    c.globalCompositeOperation = 'source-over';
    if (settings.numbers)
      for (const f of this.fx)
        if (f.kind === 'number') {
          const k = f.time / f.life;
          c.globalAlpha = clamp((1 - k) * 2);
          text(
            c,
            f.label,
            f.x + f.dx,
            f.y * Y - 106 - ease(k) * 64,
            (f.crit ? 31 : 23) * (1 + 0.35 * (1 - k) ** 6),
            f.crit ? '#ffce54' : '#fff5dc'
          );
          c.globalAlpha = 1;
        }
  }
}
