import test from 'node:test';
import assert from 'node:assert/strict';
import { Run } from '../src/game.js';
import { STEP } from '../src/data.js';
import { preferences, records, resumable, read, write } from '../src/progress.js';

test('settings recover independently, clamp preferences and keep discovered vows', () => {
  const data = records({
    runs: 7,
    kills: 'many',
    bestiary: { keeper: 2 },
    bestTime: 68.123,
    discovered: { heart: true, typo: true },
    best: 5900,
  });
  assert.equal(data.runs, 7);
  assert.equal(data.kills, 0);
  assert.equal(data.best, 9);
  assert.deepEqual(data.encounters, { keeper: true });
  assert.deepEqual(data.discovered, { heart: true });
  const prefs = preferences(data, false, {
    mode: 'constructor',
    kit: 1,
    sound: -1,
    music: 'unreadable',
    shake: 2,
    cinema: null,
  });
  assert.equal(prefs.mode, 'vigil');
  assert.equal(prefs.kit, 1);
  assert.equal(prefs.cinema, false);
  assert.equal(prefs.sound, 0);
  assert.equal(prefs.music, 0.57);
  assert.equal(prefs.shake, 1);
  assert.equal(preferences(data, true, { kit: 2 }).kit, 0);
  assert.equal(preferences(records(null), false, null).flash, false);
  // Also handles inaccessible file:// storage. Node has no storage enabled here.
  assert.equal(read('missing'), null);
  assert.equal(typeof write('test', null), 'boolean');
});

test('damaged checkpoints never expose a broken Continue action', () => {
  const g = new Run({ seed: 'VIGIL' });
  const valid = g.save();
  for (const invalid of [
    null,
    false,
    {},
    'no',
    { version: 1, area: 'nave' },
    { ...valid, area: 'missing' },
    { ...valid, state: 'victory' },
    { ...valid, state: 'defeat' },
    { ...valid, state: 'gates' },
    { ...valid, player: {} },
    { ...valid, mode: 'toString' },
    { ...valid, player: { ...valid.player, arsenal: [null, null] } },
    { ...valid, player: { ...valid.player, relics: ['phantom'] } },
    { ...valid, waves: [[null]] },
    { ...valid, enemies: [{ type: 'hero', x: 3, y: 5 }] },
    { ...valid, endless: { next: 'nave' } },
    { ...valid, state: 'rite' },
    { ...valid, version: -1 },
  ])
    assert.equal(resumable(invalid), false, JSON.stringify(invalid));
  assert.equal(resumable(valid), true);
});

test('valid checkpoints at combat, gift, sanctuary, gate and endless transitions are restorable', () => {
  let g = new Run({ seed: 'VIGIL' });
  const check = () => {
    const parsed = JSON.parse(JSON.stringify(g.save()));
    assert.equal(resumable(parsed), true, g.state);
    g = new Run({ resume: parsed });
  };
  check();
  for (let i = 0; i < 156; i++) g.step(STEP, { auto: true });
  assert.ok(g.enemies.length);
  check();
  g.change('clear');
  check();
  g.present();
  check();
  g.choose(1);
  check();
  g.travel(0);
  g.enter('foundry', 'boss');
  g.present();
  g.choose(0);
  check();
  g.openGates();
  check();
  g.depth = 9;
  g.area = 'spire';
  g.change('victory');
  g.beginEndless();
  check();
  g.endure(0);
  check();
});
