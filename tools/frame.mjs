import { createRequire } from 'node:module';
import { writeFileSync, readdirSync } from 'node:fs';
import { Run } from '../src/game.js';
import { Renderer } from '../src/render.js';
import { Pilot } from './pilot.mjs';
const { createCanvas, loadImage, GlobalFonts } = createRequire(import.meta.url)('@napi-rs/canvas');
global.document = { createElement: () => createCanvas(1, 1) };
for (const name of ['Cinzel', 'Barlow-SemiBold', 'Spectral-Italic'])
  GlobalFonts.registerFromPath('assets/fonts/' + name + '.ttf', name.split('-')[0]);
const images = {};
for (const file of readdirSync('assets/art')) {
  images[file.split('.')[0]] = await loadImage('assets/art/' + file);
}
const renderer = new Renderer(images);
const g = new Run({ seed: 'CHIME1', sink: (e) => renderer.event(e, gRef) });
var gRef = g;
const ai = new Pilot(0.8, 1);
const cv = createCanvas(1920, 1080);
const ctx = cv.getContext('2d');
const picks = process.argv.slice(2);

for (let i = 0; i < 120 * 500 && picks.length; i++) {
  if (g.state === 'victory' || g.state === 'defeat') break;
  const id = g.depth + '-' + Math.round(g.roomTime * 10);
  if (picks.includes(id) || picks.includes(g.area + '-' + g.state)) {
    console.log('draw', g.area, id, g.state, g.enemies.length, g.shots.length);
    renderer.draw(ctx, g, { numbers: true, hints: true });
    writeFileSync('/tmp/bell/views/screen-' + id + '.jpg', cv.toBuffer('image/jpeg', 95));
    for (const a of [id, g.area + '-' + g.state])
      if (picks.includes(a)) picks.splice(picks.indexOf(a), 1);
  }
  if (!g.playing || g.state === 'gates') {
    ai.decide(g);
    continue;
  }
  const dt = g.step(1 / 120, ai.read(g));
  renderer.step(dt, g);
}
if (picks.length) console.log('Unseen', picks);
