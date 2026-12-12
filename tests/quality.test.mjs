import test from 'node:test';
import assert from 'node:assert/strict';
import { Quality } from '../src/quality.js';

const frames = (q, n, fps, playing = true, manual = false, scale = 1) => {
  for (let i = 0; i < n; i++) q.sample(scale, manual, playing, 1 / fps);
};
test('slower machines shed draw work, paused menus never trigger a downgrade', () => {
  const q = new Quality();
  frames(q, 100, 10, false);
  assert.equal(q.units, 120);
  frames(q, 8, 8);
  assert.equal(q.units, 60);
  assert.equal(q.lite, true);
  frames(q, 110, 60);
  assert.equal(q.units, 60);
  frames(q, 170, 60);
  assert.equal(q.units, 72);
  assert.equal(q.lite, false);
  frames(q, 16, 9);
  assert.equal(q.lite, true);
  frames(q, 300, 60);
  assert.equal(q.lite, true);
  frames(q, 3600, 60);
  assert.equal(q.lite, false);
  assert.equal(q.units, 120);
});

test('manual performance mode is fixed and ignores isolated stalls, with a fresh start on resize', () => {
  const q = new Quality();
  frames(q, 1, 1);
  frames(q, 180, 60);
  assert.equal(q.units, 120);
  frames(q, 60, 35);
  assert.equal(q.units, 104);
  frames(q, 150, 12, true, true);
  assert.equal(q.units, 72);
  assert.equal(q.lite, true);
  frames(q, 300, 90, true, true);
  assert.equal(q.units, 72);
  frames(q, 12, 59, true, false, 0.7);
  assert.equal(q.units, 84);
  assert.equal(q.lite, false);
  frames(q, 10, 59, true, false, 4);
  assert.equal(q.units, 120);
});
