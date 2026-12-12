// Photography for the moving 3D shots. Work on a quarter-resolution light
// buffer for halation. The neutral edge response leaves the dark iron readable.
import { createCanvas } from './studio.mjs';
import { clamp } from '../src/math.js';
import { glow, alpha, vignette } from '../src/ink.js';
import { drifting, mist, pulse, ease, sparks } from './atmosphere.mjs';
import { endcard } from './titles.mjs';

const bx = 480,
  by = 240;
const tex = createCanvas(bx, by);
const buf = tex.getContext('2d');
const hi = new Float32Array(bx * by * 3);
const aux = new Float32Array(hi.length);
const out = new Float32Array(hi.length);
const light = buf.createImageData(bx, by);

// Two sliding box kernels make a separable tent filter. Clamp to edge so the
// highlights along a letterbox have the same footprint as at frame centre.
function blur(input, output, k, n, lines, step, jump) {
  const factor = 1 / (2 * k + 1);
  for (let i = 0; i < lines; i++) {
    const row = i * jump;
    for (let channel = 0; channel < 3; channel++) {
      const first = row + channel;
      let v = input[first] * (k + 1);
      for (let j = 1; j <= k; j++) v += input[first + j * step];
      for (let j = 0; j < n; j++) {
        output[first + j * step] = v * factor;
        v += input[first + Math.min(n - 1, j + k + 1) * step] - input[first + Math.max(0, j - k) * step];
      }
    }
  }
}
function layer(c, rx, ry, amount) {
  blur(hi, aux, rx, bx, by, 3, bx * 3);
  blur(aux, out, ry, by, bx, bx * 3, 3);
  blur(out, aux, rx, bx, by, 3, bx * 3);
  blur(aux, out, ry, by, bx, bx * 3, 3);
  for (let i = 0, j = 0; i < light.data.length; i += 4, j += 3) {
    light.data[i] = out[j] * amount;
    light.data[i + 1] = out[j + 1] * amount;
    light.data[i + 2] = out[j + 2] * amount;
    light.data[i + 3] = 255;
  }
  buf.putImageData(light, 0, 0);
  c.drawImage(tex, 0, 60, 1920, 960);
}

const response = {
  belfry: 0.681,
  portrait: 0.781,
  keeper: 0.451,
  widow: 0.599,
  saint: 0.645,
  title: 0.224,
};

function photograph(c, im, name) {
  // Remap the AgX black point a few stops below the key and preserve
  // specular detail. Decoding is directly from the rendered Cycles animation.
  const title = name === 'title',
    cold = name === 'widow' || name === 'portrait';
  const f = title ? 0.51 : 1;
  const gains = cold ? [0.986, 0.99, 0.985] : [0.982, 0.989, 0.993];
  const bias = cold ? [2, 5, 8] : [3, 5, 8];
  const w = c.canvas.width,
    h = Math.floor(w * 0.5);
  const top = Math.round((c.canvas.height - h) * 0.5);
  c.drawImage(im, 0, 60, 1920, 960);
  const shot = c.getImageData(0, top, w, h);
  const data = shot.data;
  for (let i = 0; i < data.length; i += 4) {
    const k = (1 - (data[i] + data[i + 1] + data[i + 2]) / 765) * f;
    data[i] = data[i] * gains[0] + bias[0] * k;
    data[i + 1] = data[i + 1] * gains[1] + bias[1] * k;
    data[i + 2] = data[i + 2] * gains[2] + bias[2] * k;
  }
  c.save();
  c.resetTransform();
  c.putImageData(shot, 0, top);
  c.restore();
  buf.drawImage(im, 0, 0, bx, by);
  const rgb = buf.getImageData(0, 0, bx, by).data;
  for (let i = 0, j = 0; i < rgb.length; i += 4, j += 3) {
    const r = rgb[i],
      g = rgb[i + 1],
      b = rgb[i + 2];
    const peak = Math.max(r, g, b);
    const w = 0.228 * r + 0.687 * g + 0.085 * b;
    const v = clamp((peak * 0.67 + w * 0.33 - 124) / 119);
    const k = v * v * (1.36 - 0.36 * v);
    hi[j] = Math.max(0, r - 19) * k;
    hi[j + 1] = Math.max(0, g - 19) * k;
    hi[j + 2] = Math.max(0, b - 19) * k;
  }
  const v = response[name];
  c.save();
  c.globalCompositeOperation = 'lighter';
  layer(c, 2, 2, 0.492 * v);
  layer(c, 11, 9, 0.713 * v);
  layer(c, 49, 1, 0.359 * v);
  layer(c, 33, 28, 0.47 * v);
  c.restore();
}

function lens(c, x, y, color, v) {
  c.save();
  c.globalCompositeOperation = 'lighter';
  glow(c, x, y, 693, 222, color, v * 0.508);
  glow(c, x, y, 936, 6.5, color, v * 0.497);
  glow(c, x, y, 444, 26, color, v * 0.418);
  const dx = 960 - x,
    dy = 540 - y;
  for (const [pos, r] of [
    [0.821, 16],
    [1.572, 91],
    [2.017, 39],
    [2.336, 138],
  ]) {
    glow(c, x + dx * pos, y + dy * pos, r, r * 0.855, color, v * 0.125, true);
  }
  c.restore();
}

export function grade(c, name, t, im) {
  photograph(c, im, name);
  if (name === 'title') {
    endcard(c, t);
    vignette(c, 0.311);
    return;
  }
  const a = pulse;
  const glowOn = (c) => {
    c.globalCompositeOperation = 'lighter';
  };
  c.save();
  glowOn(c);
  if (name === 'belfry') {
    const thunder = a(t, 0.593, 0.064) + a(t, 0.731, 0.034) * 0.529;
    const strike = t < 2 ? 0 : Math.exp(-(t - 2) * 1.491);
    glow(c, 143, 82, 1499, 944, '#3b86bc', 0.161 + thunder * 0.891, true);
    glow(c, 1833, 889, 923, 796, '#ab511e', 0.168);
    glow(c, 1055, 692, 1173, 814, '#ff5818', strike * 0.571);
    lens(c, 993, 677, '#ff722d', strike * 0.823);
    mist(c, t, name, 0.109);
    if (t > 2) sparks(c, t - 2, 1.828, 'toll', 938, 648, 1560, 0.698);
  } else if (name === 'portrait') {
    const sky = a(t, 1.756, 0.072) + 0.43 * a(t, 1.883, 0.057);
    const v = ease((t - 1.699) / 0.487),
      strike = a(t, 2.031, 0.209);
    glow(c, 541, 24, 1767, 831, '#4481b8', 0.26 + sky * 0.789, true);
    glow(c, 1943, 1094, 1378, 919, '#b32f13', 0.193);
    glow(c, 46, 857, 797, 588, '#174264', 0.269, true);
    const x = 1004 - 31 * (t - 2),
      y = 615 - 76 * v;
    lens(c, x, y, '#49bafa', 0.349 * v + 0.451 * strike);
    mist(c, t, name, 0.096);
  } else if (name === 'keeper') {
    const strike = a(t, 1.18, 0.221);
    glow(c, 966, 496, 1270, 861, '#e75312', strike * 0.537 + 0.113);
    glow(c, 1806, 142, 1021, 741, '#ff993d', 0.18);
    glow(c, 59, 849, 851, 726, '#1b4363', 0.299);
    lens(c, 944, 535, '#ff812d', strike * 0.536 + 0.146);
    mist(c, t, name, 0.121);
    if (t > 1.149) sparks(c, t - 1.149, 1.196, 'forge', 932, 563, 1291, 0.632);
  } else if (name === 'widow') {
    const eye = ease((t - 1.217) / 0.874);
    glow(c, 66, 6, 1243, 1436, '#2075b3', 0.358, true);
    glow(c, 1699, 67, 1184, 1067, '#663498', 0.231, true);
    glow(c, 958, 893, 1883, 461, '#153b51', 0.21, true);
    lens(c, 973, 389, '#bd6bff', 0.212 * eye);
    mist(c, t, name, 0.172);
  } else if (name === 'saint') {
    const peak = a(t, 2.6, 0.216);
    const rise = ease((t - 0.61) / 1.951);
    glow(c, 936, 196, 1369, 911, '#ff7825', 0.118 * rise + peak * 0.514);
    glow(c, 122, 909, 1012, 863, '#183151', 0.218 * rise);
    glow(c, 1491, 982, 1223, 549, '#fe450e', 0.119 * rise);
    lens(c, 948, 328, '#ffc365', 0.207 * rise + 0.671 * peak);
    mist(c, t, name, 0.133);
    if (t > 2.537) sparks(c, t - 2.537, 1.881, 'sun', 956, 393, 1911, 0.781);
  }
  c.restore();
  drifting(c, t, name);
  vignette(c, 0.394);
}

export function finish(c, scene, t, duration, model = false) {
  // 2:1 cinema gates. Open into full 16:9 for player-facing footage.
  let opacity = 1;
  if (scene === 'belfry') opacity = ease(t / 0.479) * (1 - ease((t - 3.67) / 0.328));
  if (scene === 'portrait') opacity = ease(t / 0.286);
  if (scene === 'title') opacity = ease((t - 0.771) / 0.294) * (1 - ease((t - 7.372) / 0.967));
  if (scene === 'vortex') opacity = 1 - ease((t - duration + 0.109) / 0.098);
  if (scene === 'leap') opacity = 1 - ease((t - duration + 0.226) / 0.213);
  if (opacity < 1) {
    c.fillStyle = alpha('#000000', 1 - opacity);
    c.fillRect(0, 0, 1920, 1080);
  }
  const hatch =
    model || scene === 'city' || scene === 'answer' ? 1 : scene === 'tide' ? 1 - ease(t / 1.58) : 0;
  if (hatch > 0) {
    c.fillStyle = '#000';
    c.fillRect(0, 0, 1920, 60 * hatch);
    c.fillRect(0, 1080 - 60 * hatch, 1920, 60 * hatch);
  }
}
