import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const mime = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css',
  '.js': 'text/javascript',
  '.mjs': 'text/javascript',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.ttf': 'font/ttf',
  '.mp3': 'audio/mpeg',
  '.wav': 'audio/wav',
  '.mp4': 'video/mp4',
  '.webm': 'video/webm',
};
const host = process.env.HOST || '0.0.0.0',
  port = Number(process.env.PORT || 3000);
createServer(async (req, res) => {
  try {
    if (!['GET', 'HEAD'].includes(req.method)) {
      res.writeHead(405, { Allow: 'GET, HEAD' }).end();
      return;
    }
    const url = new URL(req.url, 'http://localhost');
    const file = url.pathname === '/' ? 'index.html' : decodeURIComponent(url.pathname.slice(1));
    const path = resolve(root, file);
    if (
      !path.startsWith(root) ||
      !(
        /^(src|assets\/(?:art|audio|fonts|scenes))\/[a-zA-Z0-9_-]+\.[a-z0-9]+$/.test(file) ||
        ['index.html', 'style.css', 'assets/seal.svg'].includes(file)
      )
    )
      throw Error();
    const body = await readFile(path);
    const headers = {
      'Content-Type': mime[extname(file)] || 'application/octet-stream',
      'Content-Length': body.length,
      'Accept-Ranges': 'bytes',
    };
    const range = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || '');
    let data = body;
    if (range && (range[1] || range[2])) {
      const start = range[1] ? Number(range[1]) : Math.max(0, body.length - Number(range[2]));
      const end = range[1] && range[2] ? Math.min(body.length - 1, Number(range[2])) : body.length - 1;
      if (start > end || start >= body.length) {
        res.writeHead(416, { 'Content-Range': 'bytes */' + body.length });
        res.end();
        return;
      }
      data = body.subarray(start, end + 1);
      headers['Content-Range'] = 'bytes ' + start + '-' + end + '/' + body.length;
      headers['Content-Length'] = data.length;
    }
    res.writeHead(headers['Content-Range'] ? 206 : 200, headers);
    res.end(req.method === 'HEAD' ? undefined : data);
  } catch {
    res.writeHead(404).end('Not found');
  }
}).listen(port, host, () => console.log('Bellworn running on port ' + port));
