// CPU canvas backend for the release film. Game rendering stays on the
// same Canvas 2D methods and source assets as the browser.
import { createRequire } from 'node:module';
import { mkdirSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

export const root = fileURLToPath(new URL('../', import.meta.url));
export const film = resolve(process.env.BELL_FILM || '/tmp/bell/film');
export const { createCanvas, loadImage, GlobalFonts } = createRequire(import.meta.url)('@napi-rs/canvas');
global.document = { createElement: () => createCanvas(1, 1) };
for (const name of ['Cinzel', 'Barlow-SemiBold', 'Spectral-Italic']) {
  const res = GlobalFonts.registerFromPath(
    resolve(root, 'assets/fonts/' + name + '.ttf'),
    name.split('-')[0]
  );
  if (!res) throw Error('Missing font ' + name);
}
export async function gameImages() {
  const images = {};
  for (const file of readdirSync(resolve(root, 'assets/art'))) {
    if (file.endsWith('.webp'))
      images[file.split('.')[0]] = await loadImage(resolve(root, 'assets/art', file));
  }
  return images;
}

export function surface(width = 1920, height = (width * 9) / 16) {
  const cv = createCanvas(width, height);
  const c = cv.getContext('2d');
  c.scale(width / 1920, width / 1920);
  c.imageSmoothingQuality = process.env.FILTER || 'low';
  return [cv, c];
}
export function folder(name) {
  const path = resolve(film, name);
  mkdirSync(path, { recursive: true });
  return path;
}
export const number = (i) => String(i).padStart(4, '0');
