import test from 'node:test';
import assert from 'node:assert/strict';
import { Run } from '../src/game.js';
import { bosses, foes, modes, spells, relics, kits, STEP } from '../src/data.js';
import { distance, beamEnd, dir } from '../src/math.js';
import { gatesFor } from '../src/world.js';
import { Pilot } from '../tools/pilot.mjs';

const plain = (obj) => JSON.parse(JSON.stringify(obj));
const start = (seed = 'DWELL', extra = {}) => new Run({ seed, ...extra });
const play = (g, n, input = {}) => {
  for (let i = 0; i < n; i++) g.step(STEP, input);
};
const grant = (g, id) => g.grant({ kind: 'relic', id });

function assertFinite(g) {
  const p = g.player;
  for (const o of [p, ...g.enemies, ...g.shots, ...g.hazards, ...g.props, ...g.drops]) {
    assert.ok(Number.isFinite(o.x) && Number.isFinite(o.y));
    for (const [k, v] of Object.entries(o))
      if (typeof v === 'number') assert.ok(Number.isFinite(v), k + ' should be finite');
  }
  assert.ok(p.hp >= 0 && p.hp <= p.maxHp && p.ward >= 0 && p.ward <= g.wardMax);
  assert.ok(p.charge >= 0 && p.charge <= 100 && p.charges >= 0 && p.charges <= g.dashMax);
  assert.ok(p.gold >= 0);
  assert.equal(p.relics.length, new Set(p.relics).size);
  assert.ok(g.totalDamage >= 0 && g.time >= 0);
  assert.equal(new Set(g.path).size, g.depth);
  assert.equal(p.arsenal.length, 2);
  assert.notEqual(p.arsenal[0].id, p.arsenal[1].id);
}

test('the same seed and commands reproduce a run across JSON save boundaries', () => {
  const first = start();
  const copy = start();
  const pilot = new Pilot(0.61);
  let restored;
  for (let i = 0; i < 3600; i++) {
    if (!first.playing || first.state === 'gates') {
      for (const run of [first, copy, restored].filter(Boolean)) pilot.decide(run);
    } else {
      const action = pilot.read(first);
      const dt = first.step(STEP, action);
      assert.equal(copy.step(STEP, action), dt);
      if (restored) assert.equal(restored.step(STEP, action), dt);
    }
    if (i % 329 === 91) {
      if (restored) assert.deepEqual(plain(restored.save()), plain(first.save()));
      restored = new Run({ resume: plain(first.save()) });
    }
  }
  assert.ok(first.depth >= 2);
  assert.deepEqual(copy.save(), first.save());
  assert.deepEqual(plain(restored.save()), plain(first.save()));
  assert.throws(() => new Run({ resume: { version: -1 } }), /version/);
});

test('random layouts provide two distinct routes, one trial, no repeated room and never block the spawn', () => {
  const seen = new Set();
  for (let j = 0; j < 64; j++) {
    const g = start('MAP' + j);
    for (let n = 1; n < 9; n++) {
      const p = g.player;
      for (const prop of g.props) {
        assert.ok(distance(prop, p) > p.r + prop.r);
      }
      const gates = gatesFor(g);
      assert.deepEqual(gates, gatesFor(g));
      assert.equal(gates.length, bosses[n + 1] ? 1 : 2);
      if (gates.length === 2) {
        assert.notEqual(gates[0].area, gates[1].area);
        assert.equal(gates.filter((gate) => gate.blessing === 'cursed').length, 1);
      } else assert.equal(gates[0].area, bosses[n + 1]);
      assert.ok(gates.every((gate) => !g.path.includes(gate.area)));
      g.openGates();
      assert.equal(g.travel(2), false);
      assert.equal(g.travel((j + n) % gates.length), true);
    }
    seen.add(g.path.join());
    assert.equal(g.area, 'spire');
  }
  assert.ok(seen.size > 26);
});

test('a bell toll reflects only live hostile projectiles and clears only hazards that threaten the player', () => {
  const g = start();
  const target = g.spawn('warden');
  target.spawn = 0;
  g.playerShot(g.player, 1, 1, 50, 0, 17);
  g.fireEnemy(target, 1, 128);
  g.shots[1].dead = true;
  for (let i = 0; i < 28; i++) g.fireEnemy(target, i * 0.1, 320, 'sun');
  g.field(target, 'void', 15);
  g.mark(g.player, 124, 0.678, 'ember');
  g.shock(g.player, 800, 240);
  grant(g, 'echo');
  grant(g, 'ring');
  g.player.ward = 0;
  assert.equal(g.ring(), true);
  assert.equal(g.ring(), false);
  assert.equal(g.caught, 28);
  assert.equal(g.player.ward, 2);
  assert.equal(g.hazards.length, 1);
  assert.equal(g.hazards[0].kind, 'void');
  const reflected = g.shots.filter((s) => !s.dead && s.id === 6);
  assert.equal(reflected.length, 56);
  assert.ok(reflected.every((s) => s.ghost && s.steer && Number.isFinite(s.damage)));
  assert.ok(g.shots.every((s) => !s.enemy || s.dead));
  assert.ok(!g.shots[0].dead);
  play(g, 184);
  assertFinite(g);
});

test('movement, dash, extra dash and ward use independent cooldowns', () => {
  const g = start();
  const p = g.player;
  p.invincible = 0;
  g.hitPlayer({ x: 65, y: 668 }, 2);
  assert.equal(p.hp, p.maxHp);
  assert.equal(p.ward, 1);
  const x = p.x;
  grant(g, 'wings');
  grant(g, 'moon');
  g.dash(0);
  g.dash(0);
  assert.equal(p.charges, 1);
  assert.equal(g.shots.length, 8);
  play(g, 23);
  assert.ok(p.x - x > 185);
  g.dash(Math.PI);
  assert.equal(p.charges, 0);
  g.waveWait = 9;
  play(g, 320);
  assert.equal(p.charges, 2);
  assert.equal(p.ward, 1);
  play(g, 460);
  assert.equal(p.ward, g.wardMax);
});

test('spell choices preserve the inactive slot, cap upgrades and produce finite casts with every relic', () => {
  const g = start();
  const original = g.player.arsenal[1];
  for (const id of relics.map((r) => r.id)) grant(g, id);
  grant(g, 'crown');
  assert.equal(g.player.maxHp, modes.vigil.health + 1);
  for (const id of [2, 3, 4, 5, 0, 1]) {
    g.grant({ kind: 'spell', id });
    assert.equal(g.weapon.id, id);
    for (let i = 0; i < 4; i++) g.grant({ kind: 'spell', id });
    assert.equal(g.weapon.level, 3);
    assert.equal(g.player.arsenal[1], original);
    for (let i = 0; i < 5; i++) g.cast(0.67 + i * 0.72);
    assertFinite(g);
    assert.ok(g.shots.some((p) => p.id === id));
    assert.ok(g.shots.some((p) => p.id === 6));
  }
  assert.equal(spells.length, 6);
  assert.equal(g.player.relics.length, relics.length);
});

test('gifts, paid rerolls, sanctuary purchases and visits are transactional', () => {
  const g = start();
  g.enter('rose', 'cursed');
  g.gold(15);
  g.present();
  const saved = g.save();
  assert.equal(g.reroll(), true);
  assert.equal(g.player.gold, 0);
  assert.equal(g.fee, 25);
  assert.equal(g.reroll(), false);
  assert.equal(g.choose(17), false);
  assert.equal(g.choose(0), true);
  assert.equal(g.state, 'offer');
  const second = new Run({ resume: plain(saved) });
  second.reroll();
  second.choose(0);
  assert.deepEqual(g.offers, second.offers);
  assert.equal(g.choose(-1), true);
  assert.equal(g.state, 'gates');
  assert.equal(g.choose(2), false);
  assert.equal(g.travel(0), true);
  assert.equal(g.room.boss, 'keeper');
  g.present();
  assert.equal(g.choose(2), true);
  assert.equal(g.state, 'shop');
  g.gold(160);
  const total = g.player.gold;
  assert.equal(g.purchase(0), false);
  assert.equal(g.purchase(1), true);
  assert.equal(g.purchase(1), false);
  assert.equal(g.player.gold, total - g.shop[1].price);
  g.openGates();
  assert.equal(g.purchase(2), false);
  assertFinite(g);
});

test('Last Candle revives once. Defeat freezes the run', () => {
  const g = start();
  grant(g, 'wick');
  for (let j = 0; j < 2; j++) {
    Object.assign(g.player, { invincible: 0, hp: 1, ward: 0 });
    g.hitPlayer({ x: 22, y: 892 }, 1);
    if (!j) {
      assert.equal(g.player.hp, 3);
      assert.equal(g.state, 'play');
    }
  }
  assert.equal(g.state, 'defeat');
  const checkpoint = g.save();
  play(g, 25, { auto: true });
  assert.deepEqual(g.save(), checkpoint);
});

test('guardians cannot lose two phases to one volley, and defeat cancels pending attacks', () => {
  const g = start();
  g.enter('foundry', 'boss');
  g.startWave();
  const enemy = g.boss;
  enemy.spawn = 0;
  enemy.cooldown = 50;
  for (const phase of [1, 2]) {
    g.hurtEnemy(enemy, 1e6, g.player);
    const health = enemy.hp;
    assert.ok(health > 0);
    g.hurtEnemy(enemy, 1e6, g.player);
    assert.equal(enemy.hp, health);
    g.step(STEP);
    assert.equal(enemy.phase, phase);
    g.shots.length = 0;
    enemy.breaking = 0;
  }
  Object.assign(g.player, { ward: 0, hp: 1, invincible: 0 });
  g.playerShot(enemy, 0, 0, 1e6, 0, 12);
  g.fireEnemy(enemy, dir(enemy, g.player), 1, 'sun', { x: g.player.x, y: g.player.y });
  g.mark(g.player, 152, 0, 'ember');
  g.step(STEP);
  assert.equal(g.player.hp, 1);
  assert.equal(g.state, 'clear');
  assert.ok(!g.shots.length && !g.hazards.length);
});

test('line-of-sight, projectiles, beams and cover agree', () => {
  const g = start();
  const p = g.player;
  const prop = { x: p.x, y: p.y - 211, solid: true, r: 63, type: 'column' };
  g.props = [prop];
  const target = { x: p.x, y: p.y - 481 };
  assert.equal(g.visible(p, target), false);
  assert.equal(beamEnd(p, -Math.PI / 2, g.bounds, g.props).y, prop.y + 63);
  g.cast(-Math.PI / 2);
  play(g, 20);
  assert.equal(g.shots.length, 0);
  prop.dead = true;
  assert.equal(g.visible(p, target), true);
  assert.equal(beamEnd(p, -Math.PI / 2, g.bounds, g.props).y, g.bounds[1]);
});

test('full runs use legal actions, visit each guardian and expose both subsequent starting vows', () => {
  const archive = { bestiary: {} };
  for (const [kit, mode] of [
    [0, 'pilgrim'],
    [1, 'vigil'],
    [2, 'eclipse'],
  ]) {
    const events = [];
    const g = start('CHIME' + (2 * kit + 1), {
      mode,
      kit,
      sink: (e) => {
        if (e.type === 'fury' || (e.type === 'kill' && e.strong)) events.push(e);
      },
    });
    const pilot = new Pilot(0.89, 1);
    assert.ok(kits[kit].test(archive));
    for (let i = 0; i < 120 * 520 && g.state !== 'victory' && g.state !== 'defeat'; i++) {
      if (!g.playing || g.state === 'gates') pilot.decide(g);
      else g.step(STEP, pilot.read(g));
      if (!(i % 241)) assertFinite(g);
    }
    assert.equal(g.state, 'victory', mode + ' ' + g.area + ' hp ' + g.player.hp);
    assert.equal(g.depth, 9);
    assert.ok(g.caught > 50);
    assert.equal(events.filter((e) => e.type === 'fury').length, 6);
    for (const key of Object.keys(foes).filter((key) => foes[key].boss)) {
      assert.equal(g.slain[key], 1);
      archive.bestiary[key] = 1;
    }
    assertFinite(g);
  }
});

test('each reserve spell charges during combat and holds its Refrain across a swap and a reload', () => {
  for (let id = 0; id < spells.length; id++) {
    const events = [];
    const g = start('REFRAIN' + id);
    const e = g.spawn('warden');
    e.spawn = 0;
    g.player.arsenal = [
      { id: (id + 1) % 6, level: 1 },
      { id, level: 1 },
    ];
    for (let i = 0; i < 52; i++) g.cast(0.84);
    assert.equal(g.player.refrain, 1);
    assert.equal(g.player.chargedSlot, 1);
    g.swap();
    g.swap();
    g.shots = [];
    const restored = new Run({ resume: plain(g.save()), sink: (e) => events.push(e) });
    restored.swap();
    restored.enemies[0].spawn = 1;
    restored.cast(0.44);
    assert.equal(restored.player.refrain, 1);
    restored.enemies[0].spawn = 0;
    restored.cast(0.29);
    assert.equal(events.filter((e) => e.type === 'refrain' && e.id === id).length, 1);
    assert.equal(restored.player.chargedSlot, -1);
    assert.equal(restored.player.refrain, 0);
    if (id === 2) assert.ok(restored.totalDamage > 0);
    else assert.ok(restored.shots.filter((s) => s.enhanced).length >= 2);
    assertFinite(restored);
  }
});

test('gift generation never upgrades a capped spell or repeats an owned relic', () => {
  for (let i = 0; i < 70; i++) {
    const g = start('CROWN' + i);
    g.depth = 7;
    g.player.arsenal = [
      { id: i % 6, level: 3 },
      { id: (i + 2) % 6, level: (i % 3) + 1 },
    ];
    for (const r of relics.slice(0, i % 19)) grant(g, r.id);
    g.present();
    const [left, spell, right] = g.offers;
    assert.equal(spell.kind, 'spell');
    assert.ok(!g.player.arsenal.some((w) => w.id === spell.id && w.level === 3));
    for (const choice of [left, right]) {
      if (choice.kind === 'relic') assert.ok(!g.has(choice.id));
      else assert.equal(choice.kind, 'heal');
    }
    if (left.kind === 'relic' && right.kind === 'relic') assert.notEqual(left.id, right.id);
  }
});
