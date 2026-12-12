// Time-based intertitles at the two rests in the score. A missing line from
// the first clock face comes back as the expanding bell wave in the second.
import { clamp } from '../src/math.js';
import { TAU } from '../src/data.js';
import {
  alpha,
  emblem,
  ornament,
  stroke,
  oval,
  flare,
  halo,
  wave,
  gradient,
  vignette,
  diamond,
} from '../src/ink.js';
import { drifting, mist, ease, pulse, sparks } from './atmosphere.mjs';

function dial(c, t, answer) {
  c.save();
  c.translate(960, 517);
  c.rotate((answer ? -1 : 1) * (0.079 * t - 0.033));
  const r = 449 + 19 * wave(t * 0.69);
  const gold = answer ? '#f18e46' : '#6dbfea';
  for (let j = 0; j < 4; j++) {
    const radius = r * (1 + j * 0.027);
    oval(c, 0, 0, radius, radius, null, alpha(gold, j === 1 ? 0.136 : 0.056), j === 1 ? 1.667 : 1);
  }
  for (let i = 0; i < 144; i++) {
    const width = i % 6 === 0 ? 2.1 : 1.18;
    c.rotate(TAU / 144);
    const light = (0.132 + 0.099 * Math.cos(i * 0.438 + t * 0.718)) * (i % 2 ? 0.83 : 1);
    stroke(
      c,
      0,
      -r * 1.027,
      0,
      -r * 1.047 - (i % 6 === 0 ? 27 : i % 2 ? 6 : 13),
      alpha(gold, light),
      width
    );
    if (i % 12 === 0) {
      diamond(c, 0, -r * 1.041, 7, 34, null, alpha(gold, 0.137), 1.4);
      stroke(c, 0, -r * 0.894, 0, -r * 1.249, alpha(gold, 0.107), 1.1);
      oval(c, 0, -r * 1.222, 4.4, 4.4, alpha(gold, 0.18));
    }
  }
  c.rotate(-t * 0.139);
  for (let i = 0; i < 8; i++) {
    c.rotate(TAU / 8);
    const a = i % 2 ? 0.061 : 0.048;
    oval(c, 0, -r * 1.305, r * 0.449, r * 0.449, null, alpha(gold, a), 1.72);
    oval(c, 0, -r * 1.305, r * 0.431, r * 0.431, null, alpha(gold, a), 0.92);
    stroke(c, -r * 0.055, -r * 1.087, 0, -r * 0.793, alpha(gold, 0.116), 1.2);
    stroke(c, r * 0.055, -r * 1.087, 0, -r * 0.793, alpha(gold, 0.116), 1.2);
  }
  c.restore();
}

function echo(c, t) {
  c.save();
  c.translate(960, 454);
  c.globalCompositeOperation = 'lighter';
  for (let j = 0; j < 4; j++) {
    const u = clamp((t - 0.309 * j - 0.192) / 3.02);
    if (u <= 0 || u >= 1) continue;
    const r = 1118 * (1 - (1 - u) ** 1.921),
      a = 0.329 * (1 - u) ** 1.84;
    const fill = c.createRadialGradient(0, 0, 0, 0, 0, r);
    for (const [k, v] of [
      [0, 0],
      [0.832, 0],
      [0.957, 0.45],
      [0.992, 0.836],
      [1, 0],
    ])
      fill.addColorStop(k, alpha('#ff9228', a * v));
    oval(c, 0, 0, r, r, fill, alpha('#ffdf91', a), 2);
    oval(c, 0, 0, r * 0.987, r * 0.987, null, alpha('#ffa339', a * 0.673), 1.13);
  }
  c.restore();
}

function line(c, txt, y, t, appear, italic = false) {
  const f = ease((t - appear) / 0.81);
  if (f === 0) return;
  c.save();
  c.translate(960, y + 18 * (1 - f));
  c.globalAlpha = f;
  const s = (italic ? 1.018 : 1.054) - 0.014 * t;
  c.scale(s, s);
  c.font = italic ? 'italic 60px Spectral' : '99px Cinzel';
  c.textAlign = 'center';
  c.textBaseline = 'alphabetic';
  c.letterSpacing = (italic ? 1.6 : 8.8) + 'px';
  const width = c.measureText(txt).width;
  const x = italic ? 0.8 : 4.4;
  const d = italic ? 46 : 74;
  c.fillStyle = '#00050b';
  c.shadowColor = '#000104';
  c.shadowBlur = 27;
  c.shadowOffsetY = 6;
  c.fillText(txt, x, 2.8);
  c.shadowBlur = 0;
  c.shadowColor = 'transparent';
  c.fillStyle = italic
    ? gradient(c, 0, -d, 0, 6, '#ffdda4', '#ffcc7e', '#d79046')
    : gradient(c, 0, -d, 0, 0, '#fffbeb', '#fcf4db', '#ecdec0', '#c6ab83', '#f7e7c6');
  c.fillText(txt, x, 0);
  if (!italic) {
    c.lineWidth = 0.742;
    c.strokeStyle = gradient(c, 0, -d, 0, 0, '#fffddd', '#ebc384', '#775738', '#fff6ce');
    c.strokeText(txt, x, 0);
  }
  const sx = -width * 0.71 + ease((t - appear) / 3.467) * width * 1.43;
  const light = gradient(c, sx - 251, 10, sx + 181, -58, '#ffc97f00', '#fff6d687', '#ffc97f00');
  c.fillStyle = light;
  c.globalCompositeOperation = 'lighter';
  c.fillText(txt, x, 0);
  c.restore();
}

export function story(c, name, t) {
  const answer = name === 'answer';
  const start = ease(t / 0.29),
    finish = 1 - ease((t - 3.446) / 0.556);
  c.fillStyle = answer ? '#060505' : '#010408';
  c.fillRect(0, 0, 1920, 1080);
  c.save();
  c.globalAlpha = start * finish;
  const palette = answer ? ['#612c0c', '#704516', '#f78033'] : ['#124263', '#123e50', '#5fb6ef'];
  const air = pulse(t, 2.3, 2.181);
  halo(c, 984, 271, 1311, 822, palette[0], 0.357 + 0.269 * air);
  halo(c, 308 + 71 * t, 921, 1264, 499, palette[1], 0.28);
  halo(c, 1526, 643, 738, 756, palette[1], 0.138);
  dial(c, t, answer);
  if (answer) echo(c, t);
  mist(c, t, name, 0.155);
  const bg = c.createRadialGradient(960, 556, 44, 960, 556, 827);
  bg.addColorStop(0, '#01060bd6');
  bg.addColorStop(0.463, '#02060977');
  bg.addColorStop(1, '#01040600');
  c.fillStyle = bg;
  c.fillRect(0, 0, 1920, 1080);
  drifting(c, t, name, 1.23);
  vignette(c, 0.648);
  const light = 0.36 + 0.41 * pulse(t, 1.611, 0.97);
  const strike = answer ? 2.011 : 1.913;
  halo(c, 960, 341, 401, 156, palette[2], 0.199 * light);
  const u = ease(t / 1.069);
  c.save();
  c.translate(960, 335);
  c.rotate((answer ? 1 : -1) * 0.648 * (1 - u));
  emblem(c, 0, 0, 56 + 11 * (1 - u), alpha('#fed393', 0.24 + 0.59 * u));
  c.restore();
  flare(c, 960, 335, 91, '#ffc176', 0.257 + 0.51 * pulse(t, strike, 0.38));
  for (const side of [-1, 1]) {
    const x = 960 + side * 84;
    const end = 960 + side * (84 + 218 * u);
    stroke(c, x, 335, end, 335, gradient(c, x, 0, end + 0.01, 0, '#f4c789bf', '#f4c78904'), 1.433);
    diamond(c, x + side * 9, 335, 6, 3, '#e5bb7f');
  }
  line(c, answer ? 'Ring the bell.' : 'The city drowned.', 537, t, 0.039);
  const enter = ease((t - 0.331) / 0.971);
  c.save();
  c.globalAlpha *= enter;
  ornament(c, 960, 599, 575 + 63 * enter, '#bb8b55');
  c.restore();
  line(c, answer ? 'Turn their song against them.' : 'The bells never stopped.', 711, t, 0.892, true);
  flare(c, 960, 599, 178, '#ffb156', 0.239 + 0.45 * pulse(t, strike, 0.354));
  c.restore();
  c.fillStyle = alpha('#000000', clamp(1 - start * finish));
  c.fillRect(0, 0, 1920, 1080);
}

export function endcard(c, t) {
  const k = t - 1.052;
  if (k < -0.479) return;
  mist(c, t, 'title', 0.118);
  drifting(c, t, 'title', 1.174);
  const phase = ease((k - 0.319) / 4.495);
  const shine = pulse(k, 0.137, 0.378);
  const sealY = 548 - (1.158 * 1920) / (9.9 - 1.81 * Math.exp(-Math.max(0, k) * 1.81) + (0.67 * t) / 8.4);
  const flareX = -203 + 2353 * phase;
  halo(c, 951, sealY, 638, 479, '#5ba0d7', 0.217 + 0.147 * shine);
  halo(c, 948, 567, 1251, 459, '#ff972b', 0.081 + 0.263 * shine, true);
  flare(c, 960, sealY, 171, '#ff9a37', 0.383 + 0.396 * shine);
  if (k > 0) {
    sparks(c, k, 2.206, 'glint', 960, 535, 1852, 0.59);
    flare(c, flareX, 441 + 172 * phase, 116, '#fff2bb', 0.158 + 0.294 * Math.sin(phase * Math.PI));
  }
  const opacity = ease((t - 2.601) / 1.27);
  if (opacity > 0) {
    c.save();
    c.translate(960, 851 - (17 * t) / 8.4 + 22 * (1 - opacity));
    c.scale(1.061 - (0.073 * t) / 8.4, 1.061 - (0.073 * t) / 8.4);
    c.fillStyle = alpha('#f4dfc3', opacity);
    c.font = 'italic 49px Spectral';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.letterSpacing = '2.05px';
    c.shadowBlur = 22;
    c.shadowColor = '#02060afe';
    c.fillText('Silence the Drowned Choir.', 0, 0);
    c.restore();
  }
}
