// Produce an offline desktop release. There is no server or runtime dependency.
import { build } from 'esbuild';
import { readFileSync, readdirSync, mkdirSync, writeFileSync } from 'node:fs';
import { extname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

process.chdir(fileURLToPath(new URL('../', import.meta.url)));
const dest = resolve('dist/Bellworn.html');
const types = {
  '.svg': 'image/svg+xml',
  '.ttf': 'font/ttf',
  '.webp': 'image/webp',
  '.mp3': 'audio/mpeg',
  '.webm': 'video/webm',
};
function encode(file) {
  const mime = types[extname(file)];
  if (!mime) throw Error('Unknown embedded resource ' + file);
  const bytes = readFileSync(file);
  if (!bytes.length) throw Error('Empty media file ' + file);
  return [mime, bytes.toString('base64')];
}
function inline(file) {
  const [mime, data] = encode(file);
  return 'data:' + mime + ';base64,' + data;
}
// Separate parser blocks let the browser release each base64 string once
// the corresponding Blob is available. Only the short local URLs survive.
function install(path, mime, b64) {
  let bytes;
  if (Uint8Array.fromBase64) bytes = Uint8Array.fromBase64(b64);
  else {
    const text = atob(b64);
    bytes = new Uint8Array(text.length);
    for (let i = 0; i < bytes.length; i++) bytes[i] = text.charCodeAt(i);
  }
  globalThis.BELL_FILES[path] = URL.createObjectURL(new Blob([bytes], { type: mime }));
  document.currentScript.remove();
}
function payload(files) {
  const init =
    '<script>globalThis.BELL_FILES=Object.create(null);globalThis.BELL_ADD=' +
    install.toString() +
    ';</script>';
  const blocks = Object.entries(files).map(
    ([path, [mime, b64]]) =>
      '<script>BELL_ADD(' + [path, mime, b64].map((s) => JSON.stringify(s)).join(',') + ');</script>'
  );
  return [init, ...blocks, '<script>delete globalThis.BELL_ADD;</script>'].join('\n');
}
const files = {};
for (const dir of ['assets/art', 'assets/audio', 'assets/scenes']) {
  for (const name of readdirSync(dir).sort()) {
    if (!/^[a-z0-9-]+\.(webp|mp3|webm)$/.test(name)) continue;
    const path = dir + '/' + name;
    files[path] = encode(path);
  }
}
for (const key of ['title', 'battle', 'guardian', 'effects', 'world']) {
  if (!files['assets/audio/' + key + '.mp3']) throw Error('Missing the ' + key + ' soundtrack.');
}
for (const key of ['prologue', 'keeper', 'widow', 'saint']) {
  if (!files['assets/scenes/' + key + '.webm']) throw Error('Missing the ' + key + ' cinematic.');
}
const css = readFileSync('style.css', 'utf8').replace(
  /url\(["']?(assets\/[\w./-]+)["']?\)/g,
  (_, path) => 'url("' + inline(path) + '")'
);
const { outputFiles } = await build({
  entryPoints: ['src/main.js'],
  bundle: true,
  format: 'iife',
  target: 'es2021',
  minify: true,
  write: false,
});
const js = outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const copyright = readdirSync('assets/fonts')
  .filter((f) => f.endsWith('.txt'))
  .map((file) => readFileSync('assets/fonts/' + file, 'utf8'))
  .join('\n');
const credits = [
  'Bellworn · Original score and models. Background illustrations made with generative image tools.',
  'Samples from VS Chamber Orchestra Community Edition by Sam Gossner and Simon Dalzell, CC0.',
  'Small Cathedral lighting panorama from Poly Haven, CC0. Fonts under the SIL Open Font License.',
  copyright,
].join('\n');
const html = readFileSync('index.html', 'utf8')
  .replace('href="assets/seal.svg"', () => 'href="' + inline('assets/seal.svg') + '"')
  .replace(/<link\s+rel="stylesheet"\s+href="style\.css"\s*\/?>/, () => '<style>' + css + '</style>')
  .replace(
    /<script\s+type="module"\s+src="src\/main\.js"\s*>\s*<\/script>/,
    () =>
      '<script type="text/plain" id="credits">' +
      credits +
      '</script>\n' +
      payload(files) +
      '\n<script>' +
      js +
      '</script>'
  );
if (
  !html.includes('<style>') ||
  !html.includes('document.currentScript.remove()') ||
  /<(?:link|script)\b[^>]*(?:src|href)="(?!data:)/i.test(html)
)
  throw Error('Incomplete offline bundle. Check index.html.');
mkdirSync('dist', { recursive: true });
writeFileSync(dest, html);
console.log(
  'Packed ' +
    Object.keys(files).length +
    ' media files in ' +
    dest +
    ' (' +
    (Buffer.byteLength(html) / 1048576).toFixed(1) +
    ' MiB).'
);
