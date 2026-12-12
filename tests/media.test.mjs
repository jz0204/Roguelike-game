import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { atlases } from '../src/atlases.js';
import { rooms, foes, spells, relics } from '../src/data.js';
import { sounds } from '../src/soundmap.js';
import { audioCue, cues } from '../src/audio.js';
import { reveals } from '../src/reveals.js';
import { edit, duration, fps } from '../trailer/edit.mjs';

// Check the real sheet dimensions before using the cell strides in the game.
function dimensions(name) {
  const bytes = readFileSync('assets/art/' + name + '.webp');
  assert.equal(bytes.toString('ascii', 0, 4), 'RIFF', name);
  assert.equal(bytes.toString('ascii', 8, 12), 'WEBP', name);
  assert.equal(bytes.length, bytes.readUInt32LE(4) + 8, name);
  const format = bytes.toString('ascii', 12, 16);
  if (format === 'VP8X') return [bytes.readUIntLE(24, 3) + 1, bytes.readUIntLE(27, 3) + 1];
  if (format === 'VP8 ') return [bytes.readUInt16LE(26) & 16383, bytes.readUInt16LE(28) & 16383];
  if (format === 'VP8L') {
    const bits = bytes.readUInt32LE(21);
    return [(bits & 16383) + 1, ((bits >>> 14) & 16383) + 1];
  }
  assert.fail('Unknown WebP format for ' + name);
}

test('every atlas, icon, arena and character matches the renderer and field guide', () => {
  for (const [name, [n, m, edge]] of Object.entries(atlases)) {
    const [cols, rows] = name === 'relics' ? [6, 4] : [n, m];
    assert.equal(n * m, cols * rows);
    assert.deepEqual(dimensions(name), [edge * cols, edge * rows], name);
  }
  for (const foe of Object.keys(foes)) assert.ok(atlases[foe], foe);
  for (const name of Object.keys(rooms)) {
    const [w, h] = dimensions(name);
    assert.ok(w >= 1600 && Math.abs(w / h - 16 / 9) < 0.01, name);
  }
  assert.ok(dimensions('vesper')[0] >= 1600);
  assert.equal(relics.length + spells.length, 24);
  assert.ok(relics.every((item) => item.icon >= 6 && item.icon < 24));
  for (const family of ['Cinzel', 'Spectral-Italic', 'Barlow-SemiBold']) {
    assert.ok(statSync('assets/fonts/' + family + '.ttf').size > 10000);
  }
});

test('the sound bank has separate cue regions and covers all event mappings', () => {
  let end = 0;
  for (const [name, [start, duration]] of Object.entries(sounds)) {
    assert.ok(start >= end && duration > 0, name);
    end = start + duration;
  }
  const all = [
    ...Object.values(cues),
    ...spells.map((_, id) => audioCue({ type: 'cast', id })),
    ...['defeat', 'victory'].map((state) => audioCue({ type: 'state', state })),
    audioCue({ type: 'hurt', absorbed: true }),
    audioCue({ type: 'kill', strong: true }),
    audioCue({ type: 'arrive' }),
    audioCue({ type: 'warn', action: 'leap' }),
  ];
  for (const [key, gain] of all) {
    assert.ok(sounds[key], key);
    assert.ok(gain > 0 && gain <= 1, key);
  }
  for (const track of ['title', 'battle', 'guardian', 'effects', 'world']) {
    assert.ok(statSync('assets/audio/' + track + '.mp3').size > 100000, track);
  }
});

test('all guardian films and the prologue are mapped and packaged', () => {
  const ids = Object.values(rooms)
    .filter((room) => room.boss)
    .map((room) => room.boss);
  assert.deepEqual(Object.keys(reveals).sort(), [...ids, 'prologue'].sort());
  for (const { path } of Object.values(reveals)) {
    const bytes = readFileSync(path);
    assert.equal(bytes.readUInt32BE(0), 0x1a45dfa3);
    assert.ok(bytes.includes(Buffer.from('V_VP9')));
  }
});

test('the complete edit has unique slates and no missing frames or overlapping cuts', () => {
  let next = 0;
  assert.equal(new Set(edit.map((item) => item.scene)).size, edit.length);
  for (const shot of edit) {
    assert.equal(next, shot.first, shot.scene);
    assert.ok(Number.isInteger(shot.frames) && shot.frames > 0);
    if (shot.kind === 'game') {
      assert.ok(Number.isInteger(shot.take) && shot.depth >= 1 && shot.depth <= 9);
      if (shot.timing) {
        assert.equal(shot.timing[0][0], 0);
        assert.equal(Math.round(shot.timing.at(-1)[0] * fps), shot.frames);
        for (let i = 1; i < shot.timing.length; i++) {
          for (const j of [0, 1]) assert.ok(shot.timing[i][j] > shot.timing[i - 1][j]);
        }
      }
    }
    next += shot.frames;
  }
  assert.equal(next, duration * fps);
  assert.equal(next, 2100);
});
