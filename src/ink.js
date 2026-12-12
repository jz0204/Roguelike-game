import { TAU, W, H } from './data.js';
import { clamp, Random, lerp } from './math.js';
import { atlases } from './atlases.js';

export const gold = '#e7c389',
  cream = '#fff4db',
  dim = '#c2ac88',
  cyan = '#75eaff';
export const alpha = (hex, a) =>
  hex +
  Math.round(clamp(a) * 255)
    .toString(16)
    .padStart(2, '0');
export const wave = (n) => 0.5 - 0.5 * Math.cos(n);
export const cycle = (n) => n - Math.floor(n);
export const ease = (t) => 1 - (1 - clamp(t)) ** 3;
export function surface(w, h, paint) {
  const cv = document.createElement('canvas');
  cv.width = w;
  cv.height = h;
  const ctx = cv.getContext('2d');
  paint?.(ctx, w, h);
  return cv;
}
export function path(c, points, fill, line, w = 1, close = true) {
  c.beginPath();
  c.moveTo(points[0][0], points[0][1]);
  for (let i = 1; i < points.length; i++) c.lineTo(points[i][0], points[i][1]);
  if (close) c.closePath();
  if (fill) {
    c.fillStyle = fill;
    c.fill();
  }
  if (line) {
    c.strokeStyle = line;
    c.lineWidth = w;
    c.stroke();
  }
}
export function stroke(c, x1, y1, x2, y2, color, w = 1) {
  c.lineWidth = w;
  c.strokeStyle = color;
  c.beginPath();
  c.moveTo(x1, y1);
  c.lineTo(x2, y2);
  c.stroke();
}
export function oval(c, x, y, w, h, color, line, lw = 1, a = 0, end = TAU, rotation = 0) {
  c.beginPath();
  c.ellipse(x, y, Math.max(0, w), Math.max(0, h), rotation, a, end);
  if (color) {
    c.fillStyle = color;
    c.fill();
  }
  if (line) {
    c.strokeStyle = line;
    c.lineWidth = lw;
    c.stroke();
  }
}
export function diamond(c, x, y, w, h, fill, line, size = 1) {
  path(
    c,
    [
      [x, y - h],
      [x + w, y],
      [x, y + h],
      [x - w, y],
    ],
    fill,
    line,
    size
  );
}
export function gradient(c, x1, y1, x2, y2, ...stops) {
  const g = c.createLinearGradient(x1, y1, x2, y2);
  stops.forEach((s, i) => g.addColorStop(i / (stops.length - 1), s));
  return g;
}
export function text(
  c,
  txt,
  x,
  y,
  size,
  fill = cream,
  font = 'Barlow',
  space = 0,
  align = 'center',
  shadow = true
) {
  const prev = c.letterSpacing;
  c.letterSpacing = space + 'px';
  c.font = (font === 'Spectral' ? 'italic ' : '') + size + 'px ' + font + ', serif';
  c.textBaseline = 'middle';
  c.textAlign = align;
  x += align === 'center' ? space * 0.5 : align === 'right' ? space : 0;
  if (shadow) {
    c.fillStyle = '#05080ccc';
    c.fillText(txt, x + 1, y + 2);
  }
  c.fillStyle = fill;
  c.fillText(txt, x, y);
  c.letterSpacing = prev;
}
export function ornament(c, x, y, w, color = gold) {
  for (const s of [-1, 1]) {
    stroke(c, x + s * 13, y, x + s * w, y, gradient(c, x, y, x + s * w, y, color, alpha(color, 0)), 1.2);
    diamond(c, x + s * 19, y, 6, 2.5, color);
  }
  diamond(c, x, y, 8, 8, null, color);
  diamond(c, x, y, 4, 4, color);
}
export function emblem(c, x, y, r, color = gold) {
  c.save();
  c.translate(x, y);
  c.scale(r, r);
  oval(c, 0, 0, 0.82, 0.82, null, color, 0.029);
  oval(c, 0, 0, 0.735, 0.735, null, color, 0.011);
  for (let j = 0; j < 24; j++) {
    c.rotate(TAU / 24);
    stroke(c, 0, -0.738, 0, j % 3 === 0 ? -0.98 : -0.86, color, j % 3 === 0 ? 0.022 : 0.012);
    if (j % 6 === 5) diamond(c, 0, -0.812, 0.065, 0.281, color);
  }
  path(
    c,
    [
      [0, -0.757],
      [0.132, -0.208],
      [0.421, -0.484],
      [0.227, -0.063],
      [0.687, 0],
      [0.204, 0.07],
      [0, 0.803],
      [-0.204, 0.07],
      [-0.687, 0],
      [-0.227, -0.063],
      [-0.421, -0.484],
      [-0.132, -0.208],
    ],
    null,
    color,
    0.031
  );
  diamond(c, 0, 0, 0.094, 0.378, color);
  c.restore();
}

// Packed animation sheets are lit in 3D. The projection pivot is the ground at
// the actor's feet, independent of the bounds of the moving cape or wings.
export function sprite(c, images, key, x, y, scale, frame = 0, angle = Math.PI / 2) {
  const [columns, rows, w, zoom, pivot] = atlases[key],
    im = images[key];
  if (!im?.width) return;
  const i = Math.round(cycle(0.25 - angle / TAU) * columns) % columns;
  const j = Math.floor(cycle(frame) * rows);
  const size = scale * zoom;
  c.drawImage(im, w * i, w * j, w, w, x - size * 0.5, y - pivot * scale - size * 0.5, size, size);
}
export function icon(c, images, index, x, y, size) {
  const s = atlases.relics[2];
  c.drawImage(
    images.relics,
    (index % 6) * s,
    Math.floor(index / 6) * s,
    s,
    s,
    x - size * 0.5,
    y - size * 0.5,
    size,
    size
  );
}

const cache = new Map();
function glowTex(col, soft) {
  const key = col + (soft ? 'b' : 'a');
  if (!cache.has(key))
    cache.set(
      key,
      surface(160, 160, (c) => {
        const g = c.createRadialGradient(80, 80, 0, 80, 80, 80);
        for (const [k, v] of soft
          ? [
              [0, 1],
              [0.32, 0.69],
              [0.61, 0.29],
              [0.87, 0.042],
              [1, 0],
            ]
          : [
              [0, 1],
              [0.055, 0.885],
              [0.158, 0.52],
              [0.33, 0.238],
              [0.61, 0.071],
              [0.83, 0.015],
              [1, 0],
            ]) {
          g.addColorStop(k, alpha(col, v));
        }
        c.fillStyle = g;
        c.fillRect(0, 0, 160, 160);
      })
    );
  return cache.get(key);
}
export function glow(c, x, y, w, h, col, a = 1, soft = false) {
  if (a <= 0 || w <= 0 || h <= 0) return;
  const prev = c.globalAlpha;
  c.globalAlpha = prev * clamp(a);
  c.drawImage(glowTex(col, soft), x - w, y - h, w * 2, h * 2);
  c.globalAlpha = prev;
}
export function halo(c, x, y, w, h, col, a = 1, soft = false) {
  const prev = c.globalCompositeOperation;
  c.globalCompositeOperation = 'lighter';
  glow(c, x, y, w, h, col, a, soft);
  c.globalCompositeOperation = prev;
}
export function flare(c, x, y, r, color, power = 1) {
  const prev = c.globalCompositeOperation;
  c.globalCompositeOperation = 'lighter';
  glow(c, x, y, r, r, color, power);
  glow(c, x, y, r * 1.87, r * 0.062, color, power * 0.76);
  glow(c, x, y, r * 0.222, r * 0.236, '#fff5d2', power);
  c.globalCompositeOperation = prev;
}

let fog;
export function smoke(c, x, y, w, h, a) {
  if (!fog) {
    const rng = new Random(95879);
    // Multi-octave turbulence; tile a small density field into soft curls.
    fog = surface(256, 256, (ctx, n) => {
      const image = ctx.createImageData(n, n),
        data = image.data;
      const values = new Float32Array(n * n);
      for (let octave = 0; octave < 6; octave++) {
        const size = 3 << octave,
          scale = size / n,
          amp = 0.68 ** octave;
        const m = Float32Array.from({ length: (size + 1) ** 2 }, () => rng.next() - 0.5);
        for (let j = 0; j < n; j++) {
          const y = j * scale,
            iy = Math.floor(y),
            fy = y - iy,
            v = fy * fy * (3 - 2 * fy);
          for (let i = 0; i < n; i++) {
            const x = i * scale,
              ix = Math.floor(x),
              fx = x - ix,
              u = fx * fx * (3 - 2 * fx);
            const k = iy * (size + 1) + ix;
            values[j * n + i] +=
              amp * lerp(lerp(m[k], m[k + 1], u), lerp(m[k + size + 1], m[k + size + 2], u), v);
          }
        }
      }
      for (let i = 0; i < n * n; i++) {
        const d = Math.hypot((i % n) / n - 0.5, Math.floor(i / n) / n - 0.5);
        data[4 * i] = 174;
        data[4 * i + 1] = 193;
        data[4 * i + 2] = 213;
        data[4 * i + 3] = Math.floor(255 * clamp((0.42 + values[i]) * 1.17) * clamp(1 - d * 2) ** 1.36);
      }
      ctx.putImageData(image, 0, 0);
    });
  }
  const prev = c.globalAlpha;
  c.globalAlpha = clamp(a) * prev;
  c.drawImage(fog, x - w, y - h, w * 2, h * 2);
  c.globalAlpha = prev;
}

export function vignette(c, strength = 0.65) {
  const g = c.createRadialGradient(W / 2, H * 0.48, 233, W / 2, H * 0.48, W * 0.582);
  g.addColorStop(0, '#00040b00');
  g.addColorStop(0.55, alpha('#03070b', 0.24 * strength));
  g.addColorStop(1, alpha('#000306', strength));
  c.fillStyle = g;
  c.fillRect(0, 0, W, H);
}

// A small secondary sheet of projected silhouettes gives every animation frame
// a corresponding moving floor shadow without filtering full sprites per frame.
export function makeShadow(im) {
  return surface(Math.round(im.width * 0.31), Math.round(im.height * 0.31), (ctx, w, h) => {
    ctx.drawImage(im, 0, 0, w, h);
    ctx.globalCompositeOperation = 'source-in';
    ctx.fillStyle = '#020511';
    ctx.fillRect(0, 0, w, h);
  });
}
export function castShadow(
  c,
  images,
  key,
  x,
  y,
  scale,
  frame,
  angle = 1.57,
  tilt = 0.56,
  strength = 0.41
) {
  const [columns, rows, , zoom, pivot] = atlases[key],
    im = images[key];
  if (!im?.width) return;
  const i = Math.round(cycle(0.25 - angle / TAU) * columns) % columns,
    j = Math.floor(cycle(frame) * rows);
  const sheet = im.shadow ?? (im.shadow = makeShadow(im));
  const sx = sheet.width / columns,
    sy = sheet.height / rows;
  const size = scale * zoom;
  c.save();
  c.translate(x, y);
  c.transform(1, 0, -tilt, -0.43, 0, 0);
  c.globalAlpha = strength;
  c.drawImage(sheet, sx * i, sy * j, sx, sy, -size * 0.5, -pivot * scale - size * 0.5, size, size);
  c.restore();
}
