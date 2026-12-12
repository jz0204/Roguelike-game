import { rooms } from './data.js';
import { atlases } from './atlases.js';

export const resource = (path) => globalThis.BELL_FILES?.[path] || path;
export const artURL = (name) => resource('assets/art/' + name + '.webp');

function imageFile(name) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error('Could not read ' + name));
    image.src = artURL(name);
  });
}

export async function loadImages(onProgress = () => {}) {
  const images = {};
  const names = ['vesper', ...Object.keys(rooms), ...Object.keys(atlases)];
  // All files must be local and available before play. Only expand the title
  // and first view to raw pixels here. The three guardian sheets on their own
  // would otherwise consume over 145 MiB before the first input.
  const first = new Set(['vesper', 'nave', 'hero', 'relics']);
  let n = 0;
  await Promise.all(
    names.map(async (name) => {
      const image = await imageFile(name);
      if (first.has(name)) await image.decode();
      images[name] = image;
      onProgress(++n / names.length);
    })
  );
  return images;
}

const decoding = new WeakSet();
function warm(images, names) {
  // This is a cache hint. On memory pressure the browser is free to evict
  // a sheet and decode its already loaded bytes again when drawImage runs.
  const queue = new Set(names).values();
  async function worker() {
    for (const name of queue) {
      const image = images[name];
      if (!image || decoding.has(image)) continue;
      decoding.add(image);
      try {
        await image.decode();
      } catch {
        /* Decoding on demand is still possible. */
      } finally {
        decoding.delete(image);
      }
    }
  }
  worker();
  worker();
}
export function prepareRoom(images, run) {
  const actors = run?.waves.flat().map((e) => e.type) ?? ['skitter', 'censer'];
  warm(images, [
    run?.area ?? 'nave',
    'hero',
    ...actors,
    'column',
    'beacon',
    'prism',
    'urn',
    'run',
    'strafe',
    'arch',
    'rubble',
  ]);
  if (run) prepareGates(images, run);
}
export function prepareGates(images, run) {
  const areas = run.state === 'rite' ? [run.endless.next] : run.gates.map((g) => g.area);
  warm(
    images,
    areas.flatMap((area) => [area, rooms[area].boss])
  );
}
