// Run from the repository root. With no arguments shoot every gameplay clip,
// e.g. node trailer/capture.mjs wheel leap captures only those scenes.
// A small optional proof render: WIDTH=720 SKIP=10 node trailer/capture.mjs
import { writeFileSync, existsSync } from 'node:fs';
import { play } from './takes.mjs';
import { film, surface, gameImages, folder, number } from './studio.mjs';
import { edit, fps } from './edit.mjs';
import { Renderer } from '../src/render.js';
import { audioCue } from '../src/audio.js';
import { sounds } from '../src/soundmap.js';
import { clamp, lerp } from '../src/math.js';
import { STEP } from '../src/data.js';

const width = Number(process.env.WIDTH || 1920);
const skip = Number(process.env.SKIP || 1);
const production = width === 1920 && skip === 1;
const requested = process.argv.slice(2);
const images = await gameImages();
const log = (v) => Number(v.toFixed(4));
function line(keys, t, inverse = false) {
  const [a, b] = inverse ? [1, 0] : [0, 1];
  const i = Math.max(1, keys.findLastIndex((k) => k[a] <= t) + 1);
  if (i === keys.length) return keys.at(-1)[b];
  const l = keys[i - 1],
    r = keys[i];
  return lerp(l[b], r[b], (t - l[a]) / (r[a] - l[a]));
}

function lens(keys, u) {
  if (!keys) return;
  // Cubic Hermite dolly moves around the characters without cropping into
  // the empty area outside the room (including the roll and impact shake).
  const i = Math.max(
    0,
    Math.min(
      keys.length - 2,
      keys.findLastIndex((k) => k[0] <= u)
    )
  );
  const p = keys[i],
    q = keys[i + 1],
    a = keys[i - 1] || p,
    b = keys[i + 2] || q;
  const h = q[0] - p[0],
    t = clamp((u - p[0]) / h),
    curve = t * t * (3 - 2 * t);
  function v(j) {
    const l = (q[j] - a[j]) / (q[0] - a[0]),
      r = (b[j] - p[j]) / (b[0] - p[0]);
    return lerp(p[j], q[j], curve) + h * t * (1 - t) * ((1 - t) * l - t * r);
  }
  const zoom = v(1),
    angle = v(4);
  const mx = (976 + 540 * Math.abs(angle)) / zoom,
    my = (558 + 960 * Math.abs(angle)) / zoom;
  return { x: clamp(v(2), mx, 1920 - mx), y: clamp(v(3), my, 1080 - my), zoom, angle };
}

function capture(shot) {
  const { take, depth, scene, frames, length, begin, walk, choice } = shot;
  const re = new Renderer(images);
  const dest = folder(production ? scene : 'proof-' + scene);
  const timing = shot.timing || [
    [0, begin],
    [length, begin + length],
  ];
  let frame = 0,
    offset = 0;
  const last = {},
    events = [],
    markers = [];
  const start = performance.now();
  const [cv, c] = surface(width);
  function event(g, e, t) {
    re.event(e, g);
    if (walk && !offset && e.type !== 'gates') return;
    if (walk && e.type === 'gates') offset = t;
    const sec = t - offset;
    if (sec < timing[0][1] || sec >= timing.at(-1)[1]) return;
    const time = line(timing, sec, true);
    const cue = audioCue(e);
    if (!cue) return;
    const [name, vol] = cue;
    if (time - (last[name] ?? -10) < (name === 'hit' ? 0.047 : 0.035)) return;
    last[name] = time;
    const camera = lens(shot.lens, time / length);
    const pan = clamp((((e.x ?? 960) - (camera?.x ?? 960)) * (camera?.zoom ?? 1)) / 1560, -0.75, 0.75);
    const rate =
      (line(timing, Math.min(time + 0.01, length)) - line(timing, Math.max(0, time - 0.01))) /
      (Math.min(time + 0.01, length) - Math.max(0, time - 0.01));
    events.push([log(time + shot.at), name, vol, log(pan), log(rate)]);
  }
  function step(g, t, dt, elapsed) {
    re.step(dt, g);
    if ((walk && elapsed === undefined) || frame >= frames) return;
    const time = elapsed ?? t;
    if (time + STEP * 0.5 < line(timing, frame / fps)) return;
    const cam = lens(shot.lens, frame / (frames - 1));
    const file = dest + '/' + number(frame) + (production ? '.png' : '.jpg');
    if (!process.env.RESUME || !existsSync(file)) {
      c.reset();
      c.scale(width / 1920, width / 1920);
      c.imageSmoothingQuality = process.env.FILTER || 'low';
      re.draw(c, g, { clean: !!cam, flash: true, shake: 0.461, hints: false, numbers: false }, cam);
      writeFileSync(file, production ? cv.toBuffer('image/png') : cv.toBuffer('image/jpeg', 93));
    }
    const p = g.player;
    const point = (o) => [Math.round(o.x), Math.round(o.y * 0.8)];
    markers.push([frame, log(time), point(p), g.boss ? point(g.boss) : null, g.shots.length]);
    // Release native snapshots regularly in long, unattended captures.
    frame += skip;
    if (frame % 12 === 0) global.gc?.();
    if (frame % 30 === 0 && production)
      console.log(scene, frame + '/' + frames, (process.memoryUsage().rss / 1048576).toFixed(0) + ' MB');
  }
  function offer(g) {
    if (!walk) return;
    // A checkpoint gives the DOM capture script exactly the cards and statistics
    // offered in this run immediately before the selection made by choice.
    const save = g.save();
    writeFileSync(film + '/gift.json', JSON.stringify({ save, choice }));
    const [cv, c] = surface();
    re.draw(c, g, { shake: 0, hints: false });
    writeFileSync(film + '/before.png', cv.toBuffer('image/png'));
  }
  play(take, { depth, end: walk ? 120 : timing.at(-1)[1] + 0.01, event, step, choice, offer, walk });
  if (frame < frames) throw Error(scene + ': ran out of footage at frame ' + frame + ' of ' + frames);
  writeFileSync(dest + '/capture.json', JSON.stringify({ shot, events, markers, sounds }, null, 1));
  console.log(scene, frames + ' frames in ' + ((performance.now() - start) / 1000).toFixed(1) + 's');
}

for (const shot of edit)
  if (shot.kind === 'game' && (!requested.length || requested.includes(shot.scene))) capture(shot);
writeFileSync(film + '/edit.json', JSON.stringify(edit, null, 2));
