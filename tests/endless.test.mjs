import test from 'node:test';
import assert from 'node:assert/strict';
import { Run } from '../src/game.js';
import { STEP, bosses, modes } from '../src/data.js';
import { impact, pressure, changeCost } from '../src/endless.js';

function finish(g) {
  g.startWave();
  g.kill(g.boss);
  g.step(STEP);
  for (let i = 0; i < 300 && g.state === 'clear'; i++) g.step(STEP);
}
function victory() {
  const g = new Run({ seed: 'LAST-TOLL' });
  assert.equal(g.beginEndless(), false);
  g.depth = 8;
  g.enter('spire', 'boss');
  finish(g);
  assert.equal(g.state, 'victory');
  assert.ok(g.beginEndless());
  assert.equal(g.state, 'rite');
  assert.equal(g.beginEndless(), false);
  return g;
}

test('bonus guardians cycle without immediate repeats, retain the build and never alter the recorded path', () => {
  const g = victory();
  const path = g.path.slice();
  g.grant({ kind: 'relic', id: 'chord' });
  g.grant({ kind: 'spell', id: 0 });
  g.player.hp = 3;
  const win = g.endless.start;
  for (let i = 0; i < 5; i++) {
    const batch = [];
    for (let j = 0; j < 3; j++) {
      const old = g.area;
      assert.equal(g.endless.won, i * 3 + j);
      assert.equal(g.endless.start, win);
      assert.equal(g.depth, 9);
      assert.deepEqual(g.path, path);
      assert.ok(g.has('chord') && g.weapon.level === 2);
      assert.ok(g.endure(j === 1 && g.player.hp === g.player.maxHp ? 0 : j));
      assert.notEqual(g.area, old);
      assert.equal(g.endure(0), false);
      if (j === 1) assert.equal(g.player.hp, g.player.maxHp);
      assert.equal(g.wardMax, g.player.maxWard + (j === 2 ? 3 : 0));
      assert.equal(g.player.ward, g.wardMax);
      assert.equal(g.endless.round, 3 * i + j + 1);
      batch.push(g.area);
      finish(g);
      assert.equal(g.state, 'rite');
    }
    assert.deepEqual(batch.sort(), Object.values(bosses).sort());
  }
});

test('endless hazard prices and blessings are transactional, hazard effects remain distinct', () => {
  const g = victory(),
    p = g.player;
  assert.equal(g.endure(1), false);
  assert.equal(g.endure(-1), false);
  assert.equal(g.endure(3), false);
  p.gold = changeCost - 1;
  const choice = g.endless.curse;
  assert.equal(g.changeCurse(), false);
  assert.equal(g.endless.curse, choice);
  p.gold++;
  assert.equal(g.changeCurse(), true);
  assert.notEqual(g.endless.curse, choice);
  assert.equal(p.gold, 0);
  const power = g.strength;
  g.endure(0);
  assert.equal(g.strength, power * 1.3);
  assert.equal(g.changeCurse(), false);
  g.startWave();
  g.boss.spawn = 0;
  for (const curse of ['tremor', 'stars', 'chorus']) {
    g.omen = 0;
    g.endless.curse = curse;
    pressure(g, STEP);
    assert.ok(g.omen > 0);
  }
  assert.equal(g.hazards.filter((h) => h.kind === 'shock').length, 1);
  assert.equal(g.hazards.filter((h) => h.kind === 'mark').length, 3);
  assert.equal(g.enemies.length, 2);
});

test('late-round damage caps, save data restores hazards and the same scaled guardian', () => {
  assert.deepEqual([1, 3, 4, 7, 10, 13, 10000].map(impact), [1, 1, 2, 3, 4, 5, 5]);
  const g = victory();
  g.endless.won = 15;
  g.endure(2);
  assert.ok(g.difficulty.speed > modes.vigil.speed && g.difficulty.speed < 1.4);
  g.startWave();
  g.player.invincible = 0;
  const expected = g.player.ward - 5;
  g.hitPlayer({ x: 900, y: 700 }, 1);
  assert.equal(g.player.ward, expected);
  const copy = new Run({ resume: JSON.parse(JSON.stringify(g.save())) });
  assert.deepEqual(copy.difficulty, g.difficulty);
  for (let i = 0; i < 900; i++) {
    const input = { x: Math.cos(0.008 * i), y: Math.sin(0.008 * i), auto: true, bell: i === 733 };
    g.step(STEP, input);
    copy.step(STEP, input);
  }
  assert.deepEqual(JSON.parse(JSON.stringify(copy.save())), JSON.parse(JSON.stringify(g.save())));
});
