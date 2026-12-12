// Make contact sheets from unmodified runs. Args: take:depth:t1,t2,... or
// take:depth:from-end-interval, all in seconds of real elapsed play time.
import { writeFileSync } from 'node:fs';
import { play } from './takes.mjs';
import { Renderer } from '../src/render.js';
import { surface, gameImages, folder } from './studio.mjs';
import { text } from '../src/ink.js';

const images = await gameImages();
const dest = folder('proofs');
const count = Number(process.env.COLS || 3),
  w = Number(process.env.CELL || 480),
  h = (w * 9) / 16;
for (const label of process.argv.slice(2)) {
  const [n, d, r] = label.split(':'),
    depth = Number(d);
  let times;
  if (r.includes('-')) {
    const [from, to, dt] = r.split('-').map(Number);
    times = Array.from({ length: Math.floor((to - from) / dt + 1.01) }, (_, i) => from + i * dt);
  } else times = r.split(',').map(Number);
  const re = new Renderer(images);
  const [board, c] = surface(w * count, Math.ceil(times.length / count) * (h + 20));
  c.resetTransform();
  c.fillStyle = '#100e0a';
  c.fillRect(0, 0, board.width, board.height);
  let i = 0;
  play(n, {
    depth,
    end: Math.max(...times) + 0.01,
    event: (g, e) => re.event(e, g),
    step(g, t, dt) {
      re.step(dt, g);
      if (i === times.length || t + 1 / 240 < times[i]) return;
      const [cv, ctx] = surface(w);
      re.draw(ctx, g, { clean: true, shake: 0.4 });
      const x = (i % count) * w,
        y = Math.floor(i / count) * (h + 20);
      c.drawImage(cv, x, y);
      const coords = (p) => Math.round(p.x) + ',' + Math.round(p.y * 0.8);
      text(
        c,
        n +
          '·' +
          depth +
          '    ' +
          t.toFixed(2) +
          '   P ' +
          coords(g.player) +
          '   ' +
          (g.boss ? 'B ' + coords(g.boss) : g.enemies.length + ' foes') +
          '   ' +
          g.weapon.id +
          '   ' +
          g.shots.length +
          ' shots',
        x + w / 2,
        y + h + 10,
        14
      );
      i++;
    },
  });
  const file = dest + '/' + n + '-' + d + '-' + parseFloat(r) + '.jpg';
  writeFileSync(file, board.toBuffer('image/jpeg', 93));
  console.log(file);
}
