// Render each shot into its own lossless RGB clip. A retake does not
// invalidate the remaining scenes. FFmpeg is the only external encoder.
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, renameSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { film, number, folder, surface, loadImage } from './studio.mjs';
import { edit, fps } from './edit.mjs';
import { grade, finish } from './grade.mjs';
import { story } from './titles.mjs';

const argv = process.argv.slice(2);
const proof = argv.includes('--proof');
const requested = argv.filter((s) => !s.startsWith('--'));
const width = proof ? Number(process.env.WIDTH || 1280) : 1920;
const dir = folder(proof ? 'grade-tests' : 'negatives');
const samples = {
  belfry: [0, 30, 60, 90],
  portrait: [0, 45, 70, 84],
  keeper: [0, 30, 60, 90],
  widow: [0, 30, 60, 90],
  saint: [0, 40, 80, 120],
  title: [41, 125, 209],
  city: [67],
  answer: [76],
};
const frame = (scene, i) => resolve(film, scene, number(i) + '.png');
function negative(scene, i) {
  if (!proof || (scene !== 'title' && existsSync(frame(scene, i)))) return frame(scene, i);
  // Optional paths for early angle/lighting proofs, independent of production.
  const test = scene === 'title' ? 'type2' : scene === 'saint' ? 'studio3' : 'studio';
  return resolve(film, '..', test, scene, number(i) + '.png');
}

function encoder(name, raw = true) {
  const destination = resolve(dir, name + '.mkv'),
    temporary = resolve(dir, name + '-incomplete.mkv');
  const paths = raw
    ? ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', String(fps), '-i', 'pipe:0']
    : ['-framerate', String(fps), '-threads', '2', '-i', resolve(film, name, '%04d.png')];
  const child = spawn(
    'ffmpeg',
    [
      '-hide_banner',
      '-v',
      'error',
      '-nostdin',
      '-y',
      ...paths,
      '-an',
      '-c:v',
      'libx264rgb',
      '-threads',
      '2',
      '-preset',
      'ultrafast',
      '-pix_fmt',
      'rgb24',
      '-qp',
      '0',
      '-g',
      '30',
      temporary,
    ],
    { stdio: [raw ? 'pipe' : 'ignore', 'ignore', 'inherit'] }
  );
  const closed = once(child, 'close');
  return {
    async write(bytes) {
      if (!child.stdin.write(bytes)) await once(child.stdin, 'drain');
    },
    async close() {
      if (raw) child.stdin.end();
      const [status] = await closed;
      if (status !== 0) throw Error(name + ' failed encoding with ' + status);
      renameSync(temporary, destination);
    },
  };
}

async function develop(shot) {
  const { scene, frames, kind, length } = shot;
  const start = performance.now();
  const isModel = kind === 'model' || scene === 'title';
  const raw = kind === 'browser' || (kind === 'game' && !['tide', 'vortex', 'leap'].includes(scene));
  if (proof && raw) return;
  if (!proof && argv.includes('--resume') && existsSync(resolve(dir, scene + '.mkv'))) return;
  if (!proof && (kind === 'game' || kind === 'browser')) {
    for (let i = 0; i < frames; i++)
      if (!existsSync(frame(scene, i))) throw Error('Missing ' + frame(scene, i));
  }
  console.log('Processing', scene, frames, 'frames');
  const target = proof ? null : encoder(scene, !raw);
  if (!raw) {
    const [cv, c] = surface(width);
    const indices = proof ? samples[scene] || [Math.floor(frames / 2)] : [...Array(frames).keys()];
    for (const i of indices) {
      c.reset();
      c.scale(width / 1920, width / 1920);
      c.fillStyle = '#000';
      c.fillRect(0, 0, 1920, 1080);
      const t = i / fps;
      if (scene === 'city' || scene === 'answer') story(c, scene, t);
      else if (scene !== 'title' || t > 0.75) {
        const src = negative(scene, i);
        const im = await loadImage(src);
        if (isModel) grade(c, scene, t, im);
        else c.drawImage(im, 0, 0, 1920, 1080);
      }
      finish(c, scene, t, length, isModel);
      if (proof)
        writeFileSync(resolve(dir, scene + '-' + number(i) + '.jpg'), cv.toBuffer('image/jpeg', 96));
      // Make a copy before the encoder can put backpressure on its stdin.
      else await target.write(Buffer.from(cv.data()));
      if (i % 8 === 0) global.gc?.();
      if (i % 60 === 59)
        console.log(scene, i + 1, Math.round(process.memoryUsage().rss / 1048576) + ' MiB');
    }
  }
  if (target) await target.close();
  console.log('Developed', scene, ((performance.now() - start) / 1000).toFixed(1) + 's');
}
for (const shot of edit) if (!requested.length || requested.includes(shot.scene)) await develop(shot);
