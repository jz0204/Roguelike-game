import { W, H, Y, TAU } from './data.js';
import { Random } from './math.js';
import {
  castShadow,
  oval,
  wave,
  smoke,
  stroke,
  glow,
  halo,
  sprite,
  cycle,
  surface,
  alpha,
  vignette,
} from './ink.js';

// Light sources in the painted plates, in design coordinates. The small emitters
// also seed moving cinders, wet-floor reflections and local fog.
const lights = {
  nave: [
    [251, 131],
    [1679, 131],
    [108, 462],
    [1812, 462],
    [102, 938],
    [1828, 938],
    [492, 93],
    [1422, 93],
  ],
  rose: [
    [268, 88],
    [536, 79],
    [1380, 75],
    [1727, 94],
    [151, 472],
    [1788, 486],
    [112, 947],
    [1804, 953],
  ],
  garden: [
    [697, 126],
    [1204, 113],
    [108, 364],
    [1804, 361],
    [201, 988],
    [1723, 974],
    [646, 1009],
    [1316, 1009],
  ],
  foundry: [
    [177, 88],
    [539, 51],
    [831, 68],
    [1090, 68],
    [1379, 77],
    [1755, 86],
    [61, 493],
    [1837, 494],
    [400, 1008],
    [849, 1013],
    [1414, 1019],
  ],
  library: [
    [341, 63],
    [1566, 59],
    [60, 476],
    [1857, 513],
    [195, 854],
    [1739, 842],
    [450, 1021],
    [1461, 1020],
  ],
  crypt: [
    [71, 448],
    [1840, 454],
    [138, 896],
    [1781, 901],
    [637, 85],
    [1292, 89],
  ],
  ice: [
    [637, 107],
    [1272, 106],
    [65, 447],
    [1847, 437],
    [185, 996],
    [1733, 978],
  ],
  thorns: [
    [472, 138],
    [1431, 133],
    [125, 416],
    [1805, 453],
    [114, 892],
    [1800, 889],
    [617, 998],
    [1307, 998],
  ],
  storm: [
    [224, 151],
    [1700, 153],
    [205, 804],
    [1708, 811],
  ],
  spire: [
    [533, 118],
    [966, 12],
    [1343, 97],
    [82, 396],
    [1817, 429],
    [113, 884],
    [1721, 906],
  ],
};

const drops = Array.from({ length: 500 }, (_, i) => {
  const rng = new Random((i + 31) * 1154121);
  return [rng.next(), rng.next(), rng.next(), rng.next()];
});

export function atmosphere(c, time, weather, lite = false, menu = false) {
  const rain = weather === 'rain',
    leaves = weather === 'leaves' || weather === 'petals';
  const snow = weather === 'snow',
    flame = weather === 'sparks' || menu;
  if (rain) {
    for (let layer = 0; layer < (lite ? 2 : 4); layer++) {
      const rate = 1271 + layer * 536,
        slope = menu ? -0.359 : 0.24;
      const length = 16 + layer * 13;
      c.beginPath();
      for (let i = layer * 111; i < layer * 111 + (layer === 3 ? 42 : 104); i++) {
        const [u, v, l, s] = drops[i];
        const y = cycle(v + (time * rate * (0.8 + l * 0.23)) / 1260) * 1260 - 111;
        const x = cycle(u + time * (0.037 + s * 0.059)) * 2600 - 349 + y * slope;
        const h = length * (0.36 + 0.78 * l);
        c.moveTo(x, y);
        c.lineTo(x + h * slope, y + h);
      }
      c.strokeStyle = ['#d1e5ff2a', '#cbdfff2e', '#bbd8ff27', '#d5e8ff33'][layer];
      c.lineWidth = [0.82, 1.13, 1.42, 1.95][layer];
      c.stroke();
    }
    if (!lite && !menu) {
      for (let j = 0; j < 32; j++) {
        const [u, v, l, s] = drops[j + 103];
        const p = cycle(s + time * 2.63),
          r = 1 + p * (5 + l * 12);
        oval(
          c,
          147 + u * 1611,
          158 + v * 818,
          r,
          r * 0.481,
          null,
          alpha('#cdf3ff', 0.31 * (1 - p)),
          1.32
        );
      }
    }
  }
  c.globalCompositeOperation = leaves ? 'source-over' : 'lighter';
  const n = (menu ? 139 : flame ? 143 : leaves ? 70 : snow ? 200 : 64) * (lite ? 0.45 : 1);
  for (let j = 0; j < n; j++) {
    const [u, v, l, s] = drops[j + 45];
    const t = time * (0.41 + 0.76 * s),
      a = t * 2.19 + l * 135;
    const x =
      cycle(u + t * (menu ? -0.115 : leaves ? 0.078 : 0.026) + Math.sin(a * 0.211) * 0.033) * 2092 - 86;
    const y = cycle(v + t * (leaves ? 0.114 : snow ? 0.081 : flame ? -0.12 : -0.032)) * 1248 - 88;
    const scale = (0.35 + 1.7 * l * l) * (menu ? 1.07 : 1);
    if (leaves) {
      const warm = weather === 'petals' || u > 0.32;
      c.globalAlpha = 0.38 + 0.6 * s;
      oval(
        c,
        x,
        y,
        scale * 4.6,
        scale * (0.47 + 2.1 * Math.abs(Math.sin(a))),
        warm ? '#9a1311' : '#f1a12b',
        warm ? '#ed5821' : '#ffe582',
        0.64,
        0,
        TAU,
        a * 0.92
      );
    } else {
      const col = flame ? '#ff7d30' : snow ? '#addfff' : weather === 'mist' ? '#55ffc5' : '#ffdd95';
      c.globalAlpha = (0.32 + 0.68 * wave(a)) * (menu || snow || flame ? 0.96 : 0.68);
      if (!lite && l > 0.56) glow(c, x, y, scale * 7, scale * 7, col, 0.47);
      if (flame) stroke(c, x, y, x + (menu ? -5 : 2) * l, y - l * 5, col, scale * 1.25);
      c.fillStyle = flame ? '#ffbd69' : col;
      c.fillRect(x, y, scale * 1.55, scale * 1.23);
    }
  }
  c.globalAlpha = 1;
  if (!lite && (menu || snow || weather === 'mist' || rain)) {
    for (let i = 0; i < 6; i++) {
      const x = cycle(i * 0.6719 + time * (0.0136 + i * 0.0009)) * 2730 - 405;
      const y = menu ? 800 + 172 * Math.sin(i * 0.81 + time * 0.1) : 176 + 825 * (i % 2);
      smoke(c, x, y, 640, 249, (menu ? 0.32 : 0.217) + 0.056 * Math.cos(i + time * 0.31));
    }
  }
  c.globalCompositeOperation = 'source-over';
}

export function lightning(c, t, menu = false) {
  const v = cycle(t / 11.33) * 11.33;
  const k = Math.max(
    0,
    1 - Math.abs(v - 3.4) * 9,
    1 - Math.abs(v - 3.61) * 5,
    1 - Math.abs(v - 10.41) * 7
  );
  if (!k) return;
  c.globalCompositeOperation = 'lighter';
  glow(c, menu ? 1140 : 871, 20, 1488, 975, '#b5dbff', k * 0.32, true);
  c.globalCompositeOperation = 'source-over';
}

export class Scenery {
  constructor(images) {
    this.images = images;
  }
  plate(c, g, settings) {
    if (this.key !== g.area || this.lite !== settings.lite) {
      this.key = g.area;
      this.lite = settings.lite;
      this.background = surface(W, H, (ctx) => {
        ctx.drawImage(this.images[g.area], 0, 0, W, H);
        // Reserve contrast for emissive magic, while keeping the arena readable.
        ctx.fillStyle = ['ice', 'garden', 'rose', 'spire'].includes(g.area) ? '#02091436' : '#03081724';
        ctx.fillRect(0, 0, W, H);
        vignette(ctx, 0.445);
      });
    }
    c.drawImage(this.background, 0, 0);
    const t = g.roomTime;
    const col =
      g.area === 'crypt'
        ? '#25ffcf'
        : g.area === 'ice'
          ? '#8cb8ff'
          : g.area === 'thorns'
            ? '#ff6240'
            : '#ff9335';
    const embers = g.area !== 'ice';
    c.globalCompositeOperation = 'lighter';
    for (const [x, y] of lights[g.area]) {
      const a =
        0.58 +
        0.19 * Math.sin(t * 15.15 + x) +
        0.071 * Math.sin(y - t * 32) +
        0.092 * Math.sin(t * 7 + x * 33);
      const radius = 102 + 47 * a;
      glow(c, x, y, radius, radius * 0.786, col, a * 0.74);
      if (!settings.lite) {
        glow(c, x, y + 92, 74, 224, col, a * 0.162, true);
        if (embers)
          for (let j = 0; j < 5; j++) {
            const dy = cycle(t * (0.64 + 0.39 * wave(j + x)) + j * 0.539) * 111;
            const dx = Math.sin(t * 1.36 + j * 63 + x) * 23 + dy * 0.15;
            c.fillStyle = alpha(col, 1 - dy / 111);
            c.fillRect(x + dx, y - dy, 1.8, 2.37);
          }
      }
    }
    c.globalCompositeOperation = 'source-over';
    if (['rain', 'snow'].includes(g.room.weather) && settings.flash !== false) lightning(c, t);
  }
  shadow(c, x, y, r, fly = false) {
    glow(c, x + 12, y + 6, r * 2.18, r * 1.05, '#000206', fly ? 0.33 : 0.64, true);
    glow(c, x, y, r * 1.29, r * 0.584, '#010104', fly ? 0.31 : 0.85, true);
  }
  propGround(c, o, g) {
    const x = o.x,
      y = o.y * Y,
      r = o.r;
    if (o.solid || o.dead) {
      c.globalAlpha = 0.78;
      sprite(c, this.images, 'rubble', x, y, r * 1.081, 0, o.x);
      c.globalAlpha = 1;
    }
    if (o.dead) return;
    this.shadow(c, x, y, r);
    castShadow(
      c,
      this.images,
      o.type,
      x,
      y,
      r * (o.type === 'urn' ? 2.056 : o.type === 'prism' ? 1.749 : 1),
      0,
      o.face || 0,
      (x - 837) * 0.00079,
      0.48
    );
    if (o.type === 'prism') {
      halo(c, x, y, 131, 89, '#ff1d47', 0.378 + 0.132 * Math.sin(5 * g.roomTime + x));
      oval(c, x, y, r * 1.21, r * 0.954, null, '#ff8584aa', 1.48);
    } else if (o.type === 'beacon') {
      halo(c, x, y, 247, 188, '#ff8431', 0.229 + 0.054 * Math.sin(17 * g.roomTime + x), true);
    }
  }
  prop(c, o, g, lite) {
    const x = o.x,
      y = o.y * Y,
      r = o.r,
      t = g.roomTime,
      j = x + t * 15;
    const obscures = (object, margin) =>
      object.y < o.y && o.y - object.y < r * 2.15 + margin && Math.abs(x - object.x) < r + 64;
    const behind =
      obscures(g.player, 84) || (g.state === 'gates' && g.gates.some((gate) => obscures(gate, 30)));
    c.globalAlpha = behind ? 0.4 : 1;
    sprite(
      c,
      this.images,
      o.type,
      x,
      y,
      r * (o.type === 'urn' ? 2.056 : o.type === 'prism' ? 1.749 : 1),
      0,
      o.face || 0
    );
    if (o.solid) {
      glow(c, x, y - r, 1.13 * r, 1.33 * r, '#101721', 0.241, true);
    }
    if (o.type === 'beacon') {
      const h = y - r * 1.251;
      halo(c, x, h - 7, 143, 148, '#ff6d11', 0.52 + 0.186 * wave(j));
      c.globalCompositeOperation = 'lighter';
      for (let i = 0; i < (lite ? 5 : 24); i++) {
        const p = cycle(i * 0.4314 + t * (1.242 + wave(x + i)));
        const dx = Math.sin(i * 1.41 + x + t * 0.66) * 27 + Math.sin(p * 4) * 7;
        const dy = p * (34 + 49 * wave(x + i));
        glow(c, x + dx, h - dy, 19 - 17 * p, 36 - 25 * p, i % 3 ? '#ff5812' : '#ffcc46', 0.71 * (1 - p));
      }
      c.globalCompositeOperation = 'source-over';
    } else if (o.type === 'prism') {
      halo(c, x, y - r * 1.29, 75, 83, '#ff285a', 0.427 + 0.211 * wave(j * 0.42));
    }
    c.globalAlpha = 1;
  }
}
