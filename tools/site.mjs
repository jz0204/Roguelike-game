// Keep the public root limited to the game, its credits and the web trailer.
import { cp, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

process.chdir(fileURLToPath(new URL('../', import.meta.url)));
const site = 'dist/site';
await mkdir(site, { recursive: true });
for (const path of ['index.html', 'style.css', 'src', 'assets', 'CREDITS.md']) {
  await cp(path, site + '/' + path, { recursive: true });
}
await cp('docs/Bellworn-Trailer.mp4', site + '/trailer.mp4');
