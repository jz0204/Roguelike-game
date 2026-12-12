import { TAU, W, modes, rooms, foes, spells, kits, relics, itemById, spellPower, FINAL } from './data.js';
import { Random, fromSeed, clamp, dist2, distance, dir, polar, wrap, segmentDistance } from './math.js';
import { layout, gatesFor, encounter, spawnPoint } from './world.js';
import { impact, scales, nextRite, pressure, endure, changeCurse } from './endless.js';
import { advanceEnemy, makeEnemy } from './enemies.js';

const boltColors = { ember: '#ff5819', sun: '#ff9a2d', violet: '#f542f5' };
const combat = new Set(['play', 'clear', 'gates']);
const blank = () => {};
const pos = ({ x, y }) => ({ x, y });
export const VERSION = 1;

// The simulation has no browser dependencies. All timers are seconds of game time;
// particles, camera shake, audio and the film director listen to the same events.
export class Run {
  constructor({ seed, mode = 'vigil', kit = 0, sink = blank, resume } = {}) {
    this.sink = sink;
    if (resume) {
      if (resume.version !== VERSION) throw Error('Save version mismatch');
      Object.assign(this, structuredClone(resume));
      this.player.refrain ??= 0;
      this.player.chargedSlot ??= -1;
      this.rng = new Random(this.rng.state);
      this.loot = new Random(this.loot.state);
      this.difficulty = scales(this);
      return;
    }
    this.version = VERSION;
    this.seed = seed || Math.random().toString(36).slice(2, 9).toUpperCase();
    this.mode = mode;
    this.kit = kit;
    this.difficulty = modes[mode];
    this.rng = new Random(fromSeed(this.seed + '/action'));
    this.loot = new Random(fromSeed(this.seed + '/loot'));
    this.depth = 0;
    this.path = [];
    this.time = 0;
    this.id = 0;
    this.kills = 0;
    this.caught = 0;
    this.hits = 0;
    this.totalGold = 0;
    this.totalDamage = 0;
    this.slain = {};
    this.slow = 0;
    this.wickUsed = false;
    this.player = {
      x: W / 2,
      y: 952,
      r: 17,
      vx: 0,
      vy: 0,
      face: -Math.PI / 2,
      moveAngle: 0,
      frame: 0,
      stride: 0,
      hp: this.difficulty.health,
      maxHp: this.difficulty.health,
      ward: this.difficulty.ward,
      maxWard: this.difficulty.ward,
      recovery: 0,
      gold: 0,
      charge: 100,
      bell: 0,
      dash: 0,
      charges: 1,
      dodgeCd: 0,
      invincible: 0,
      cast: 0,
      armed: 0,
      refrain: 0,
      chargedSlot: -1,
      arsenal: kits[kit].ids.map((id) => ({ id, level: 1 })),
      count: 0,
      relics: [],
      ready: 0,
      hurt: 0,
      wisp: 0,
      moving: false,
    };
    this.enter('nave', null);
  }
  get room() {
    return rooms[this.area];
  }
  get weapon() {
    return this.player.arsenal[this.player.armed];
  }
  get playing() {
    return combat.has(this.state);
  }
  get wardMax() {
    return (
      this.player.maxWard +
      (this.blessing === 'grace' ? 2 : 0) +
      (this.endless?.boon === 'shelter' ? 3 : 0)
    );
  }
  get dashMax() {
    return this.has('wings') ? 2 : 1;
  }
  get boss() {
    return this.enemies.find((e) => e.boss && !e.dead);
  }
  get strength() {
    return (
      (this.has('crown') ? 1.4 : 1) *
      (1 + 0.026 * (this.depth - 1)) *
      (this.endless?.boon === 'fervor' ? 1.3 : 1)
    );
  }
  get fee() {
    return 15 + 10 * this.rerolls;
  }
  get bossRoom() {
    return !!this.room.boss;
  }
  has(key) {
    return this.player.relics.includes(key);
  }
  save() {
    const { sink, difficulty, ...data } = this;
    return structuredClone(data);
  }
  emit(type, source, fields) {
    this.sink({ type, x: source?.x, y: source?.y, ...fields });
  }
  change(state) {
    this.state = state;
    this.emit('state', this.player, { state });
  }
  heal(n) {
    const p = this.player;
    p.hp = Math.min(p.maxHp, p.hp + n);
  }
  gold(n) {
    this.player.gold += n;
    this.totalGold += n;
  }
  recharge(n) {
    const p = this.player;
    if (p.charge >= 100 || p.bell > 0) return;
    p.charge = Math.min(100, p.charge + n * (this.has('ring') ? 1.5 : 1));
    if (p.charge === 100) this.emit('charged', p);
  }
  enter(area, blessing) {
    if (!this.endless) this.depth++;
    this.area = area;
    this.blessing = blessing;
    if (this.endless) this.difficulty = scales(this);
    this.bounds = this.room.bounds;
    if (!this.endless) this.path.push(area);
    this.props = layout(this);
    this.enemies = [];
    this.shots = [];
    this.hazards = [];
    this.waves = encounter(this);
    this.wave = 0;
    this.waveWait = 0.68;
    this.drops = [];
    this.gates = [];
    this.offers = [];
    this.shop = [];
    this.rerolls = 0;
    this.gifts = blessing === 'cursed' ? 2 : 1;
    this.roomTime = 0;
    this.omen = this.endless ? 2.55 : 6.5;
    this.slow = 0;
    this.stateTime = 0;
    this.echoDelay = 0;
    const p = this.player;
    Object.assign(p, {
      x: W / 2,
      y: this.bounds[3] - 164,
      face: -Math.PI / 2,
      vx: 0,
      vy: 0,
      ward: this.wardMax,
      moving: false,
      dash: 0,
      charges: this.dashMax,
      dodgeCd: 0,
      invincible: 1.14,
      cast: 0,
      hurt: 0,
      recovery: 0,
      ready: 0,
      bell: 0,
      wisp: 0.53,
    });
    if (blessing === 'spring') this.heal(2);
    if (blessing === 'gold') this.gold(30);
    if (this.bossRoom) p.charge = 100;
    this.change('play');
    this.emit('room', p, { area, blessing });
  }
  spawn(type, elite = false, delay = 0) {
    const e = makeEnemy(this, type, spawnPoint(this, type), elite, delay);
    this.enemies.push(e);
    return e;
  }
  startWave() {
    const wave = this.waves[this.wave++];
    for (let j = 0; j < wave.length; j++) this.spawn(wave[j].type, wave[j].elite, j * 0.114);
    this.waveWait = 0.977;
    this.emit('wave', this.player, { wave: this.wave, boss: this.room.boss });
  }

  // Continuous movement with local tangential steering around columns.
  constrain(o) {
    const [l, t, r, b] = this.bounds;
    o.x = clamp(o.x, l + o.r, r - o.r);
    o.y = clamp(o.y, t + o.r, b - o.r);
  }
  move(o, dx, dy) {
    o.x += dx;
    o.y += dy;
    const x = o.x,
      y = o.y;
    for (const c of this.props) {
      if (c.dead || !c.solid) continue;
      const radius = o.r + c.r;
      if (dist2(c, o) >= radius * radius) continue;
      const a = dir(c, o);
      o.x = c.x + Math.cos(a) * radius;
      o.y = c.y + Math.sin(a) * radius;
    }
    this.constrain(o);
    return Math.abs(o.x - x) + Math.abs(o.y - y) > 0.05;
  }
  walk(o, a, d) {
    for (const c of this.props) {
      if (!c.solid || c.dead) continue;
      const len = distance(o, c),
        edge = c.r + o.r;
      if (len > edge + 94) continue;
      const diff = wrap(dir(o, c) - a);
      if (Math.abs(diff) < 1.51 && Math.abs(Math.sin(diff)) * len < edge + 16) {
        if (o.around !== c.x) {
          o.around = c.x;
          o.side = diff > 0 ? -1 : 1;
        }
        a = dir(o, c) + o.side * Math.asin(clamp((edge + 7) / len));
        break;
      }
    }
    this.move(o, Math.cos(a) * d, Math.sin(a) * d);
  }
  visible(a, b) {
    return !this.props.some((o) => o.solid && !o.dead && segmentDistance(o.x, o.y, a, b) < o.r);
  }
  nearest(p, max = Infinity, skip = null, clear = false) {
    let found = null,
      best = max ** 2;
    for (const e of this.enemies) {
      if (e.dead || e.spawn > 0 || e.z > 122 || skip?.includes(e.id)) continue;
      const d = dist2(p, e);
      if (d < best && (!clear || this.visible(p, e))) {
        found = e;
        best = d;
      }
    }
    return found;
  }
  autoAim(source = this.player) {
    const e = this.nearest(source, Infinity, null, true) || this.nearest(source);
    return e ? dir(source, e) : null;
  }
  adjustAim(a, tolerance) {
    const p = this.player;
    let min = Infinity,
      aim = a;
    for (const e of this.enemies) {
      if (e.dead || e.spawn > 0 || e.z > 122) continue;
      const b = dir(p, e),
        d = distance(p, e),
        diff = Math.abs(wrap(a - b));
      const cost = diff + d * 0.000053;
      if (diff < tolerance + Math.atan2(e.r * 0.68, d) && cost < min && this.visible(p, e)) {
        aim = b;
        min = cost;
      }
    }
    return aim;
  }
  swap() {
    const p = this.player;
    p.armed = 1 - p.armed;
    this.emit('swap', p, { id: this.weapon.id });
  }
  dash(a) {
    const p = this.player;
    if (p.charges < 1 || p.dash > 0) return;
    if (p.charges === this.dashMax) p.dodgeCd = 1.18;
    p.charges--;
    p.dash = 0.161;
    p.dashAngle = a;
    p.invincible = Math.max(p.invincible, 0.291);
    this.emit('dash', p, { angle: a });
    if (this.has('moon')) {
      for (let j = 0; j < 8; j++)
        this.playerShot(p, a + (j * TAU) / 8, 4, 31, 811, 12, { pierce: 3, life: 0.741 });
    }
    if (this.has('sand')) {
      for (const e of this.enemies) if (distance(e, p) < 310) e.freeze = 2.3;
      this.emit('frost', p);
    }
  }
  ring() {
    const p = this.player;
    if (p.charge < 100 || this.state !== 'play') return false;
    p.charge = 0;
    p.bell = 0.516;
    p.invincible = Math.max(0.704, p.invincible);
    this.slow = 0.391;
    if (this.has('ring')) p.ward = Math.min(this.wardMax, p.ward + 2);
    if (this.has('echo')) this.echoDelay = 0.678;
    this.pulse(false);
    return true;
  }
  pulse(second) {
    const p = this.player;
    const volley = this.shots.reduce((sum, s) => sum + Number(!!s.enemy && !s.dead), 0);
    const scale = Math.min(1, 10 / Math.max(1, volley));
    let n = 0;
    for (const s of this.shots) {
      if (!s.enemy || s.dead) continue;
      s.dead = true;
      n++;
      this.reflect(s, scale);
      if (this.has('echo')) this.reflect(s, scale, 0.39);
    }
    this.caught += n;
    this.hazards = this.hazards.filter((h) => h.friendly);
    for (const e of this.enemies) {
      if (e.spawn > 0 || e.dead) continue;
      const d = distance(p, e);
      if (d < 373 + e.r) {
        e.stun = e.boss ? 0 : 0.717;
        this.hurtEnemy(e, (second ? 44 : 83) * (1 - (0.402 * d) / 478), p, false);
      }
    }
    this.emit('ring', p, { n, second });
  }
  reflect(s, scale, offset = 0) {
    const e = this.nearest(s);
    this.playerShot(s, (e ? dir(s, e) : s.a + Math.PI) + offset, 6, 21 * scale, 863, 11, {
      steer: 9,
      life: 1.74,
      ghost: true,
    });
  }
  hero(dt, input) {
    const p = this.player;
    for (const key of ['cast', 'hurt', 'dash', 'bell', 'invincible', 'wisp'])
      p[key] = Math.max(0, p[key] - dt);
    p.ready = Math.max(-dt, p.ready - dt);
    if (p.ward < this.wardMax) {
      p.recovery -= dt;
      if (p.recovery <= 0) {
        p.ward++;
        p.recovery = 1.14;
        this.emit('ward', p);
      }
    }
    if (p.charges < this.dashMax && (p.dodgeCd -= dt) <= 0) {
      p.charges++;
      p.dodgeCd = 1.18;
    }
    if (this.state === 'play') this.recharge(3.24 * dt);
    if (this.echoDelay > 0 && (this.echoDelay -= dt) <= 0) this.pulse(true);
    let dx = input.x || 0,
      dy = input.y || 0;
    const length = Math.hypot(dx, dy);
    if (length > 1) {
      dx /= length;
      dy /= length;
    }
    const move = Math.atan2(dy, dx);
    p.moving = length > 0.08;
    const assist = input.auto ? this.autoAim() : null;
    const aim = assist ?? input.aim;
    if (aim != null) p.face = aim;
    else if (p.moving) p.face = move;
    if (input.swap) this.swap();
    if (input.dash) this.dash(p.moving ? move : p.face);
    if (input.bell) this.ring();
    const speed = 368 * (this.has('wings') ? 1.15 : 1);
    const lerp = 1 - Math.exp(-dt * 28);
    p.vx += (dx * speed - p.vx) * lerp;
    p.vy += (dy * speed - p.vy) * lerp;
    if (p.dash > 0) {
      this.move(p, Math.cos(p.dashAngle) * dt * 1290, Math.sin(p.dashAngle) * dt * 1290);
    } else {
      this.move(p, p.vx * dt, p.vy * dt);
      if ((input.fire || input.auto) && p.ready <= 0) {
        this.cast(this.adjustAim(p.face, input.auto ? 0.25 : (input.assist ?? 0.084)));
      }
    }
    if (this.has('wisp') && p.wisp <= 0 && this.state === 'play') {
      const lamp = polar(p, this.time * 2, 98);
      const target = this.nearest(lamp, 880);
      if (target) {
        const a = dir(lamp, target);
        this.playerShot(lamp, a, 0, 19, 912, 8, { steer: 4, ghost: true });
        p.wisp = 0.431;
        this.emit('cast', lamp, { angle: a, id: 0, quiet: true });
      }
    }
    if (p.moving) {
      const previous = p.stride;
      p.moveAngle = move;
      p.stride += dt * 2.37 * Math.min(1, length);
      if (Math.floor(previous * 2) !== Math.floor(p.stride * 2)) this.emit('step', p);
    }
    p.frame += dt * 0.579;
  }
  playerShot(source, a, id, damage, speed, r, extra = {}) {
    const crit = this.rng.next() < (this.has('eye') ? 0.33 : 0.08);
    this.shots.push({
      ...pos(source),
      a,
      id,
      speed,
      r,
      damage: damage * this.strength * (crit ? 2 : 1),
      color: spells[id]?.color || '#ffdb68',
      crit,
      hit: [],
      time: 0,
      life: 2.13,
      steer: this.has('star') ? 1.75 : 0,
      pierce: 0,
      ...extra,
    });
    if (this.has('star')) this.shots.at(-1).pierce++;
  }
  // A Refrain belongs to the reserve slot. Letting a volley end, opening a
  // gift, or swapping twice never wastes the next empowered cast.
  refrain(s, origin, a, power) {
    const p = this.player,
      id = this.weapon.id;
    p.refrain = 0;
    p.chargedSlot = -1;
    this.emit('refrain', p, { id, angle: a, color: s.color });
    const extra = (angle, dmg, speed, options = {}) =>
      this.playerShot(origin, angle, id, power * dmg, speed, s.radius * 1.21, {
        ...options,
        enhanced: true,
      });
    switch (id) {
      case 0:
        for (const sign of [-1, 1])
          for (let j = 1; j <= 5; j++) {
            extra(a + sign * j * 0.162, 2.11, 1196 - j * 41, { freeze: true, pierce: 6, steer: 1.97 });
          }
        break;
      case 1:
        for (const k of [-2, -1, 1, 2])
          extra(a + k * 0.296, 0.84, 680 - Math.abs(k) * 50, { steer: 1.262 });
        break;
      case 2: {
        const targets = this.enemies
          .filter((e) => !e.dead && e.spawn <= 0 && e.z < 134)
          .sort((a, b) => dist2(p, a) - dist2(p, b))
          .slice(0, 5);
        for (let j = 0; j < 5; j++) {
          const e = targets[j % targets.length];
          if (e.dead) continue;
          const from = polar(p, a + (j - 2) * 0.903, 94);
          this.emit('arc', from, { to: pos(e), color: s.color });
          this.hurtEnemy(e, power * 0.95 * this.strength, p);
        }
        break;
      }
      case 3:
        for (let j = 0; j < 22; j++)
          extra(a + (j * TAU) / 22, 1.221, 933, {
            turn: (j % 2 ? -1 : 1) * 0.47,
            steer: 1.43,
            pierce: 1,
            life: 1.122,
          });
        break;
      case 4:
        for (let j = 1; j <= 6; j++)
          extra(a + (j * TAU) / 7, 0.819, 1000, { pierce: 9, bounce: 6, life: 1.92, steer: 1.21 });
        break;
      case 5:
        for (const k of [-1, 1]) extra(a + k * 0.55, 1, 521, { steer: 2.683 });
        break;
    }
  }
  cast(a) {
    const p = this.player,
      { id, level } = this.weapon,
      s = spells[id];
    p.count++;
    p.cast = 0.111;
    p.ready += s.interval / (this.has('mask') && p.ward > 0 ? 1.3 : 1);
    const origin = polar(p, a, 29);
    const power = s.damage * spellPower(level);
    const ice = id === 0 && p.count % 5 === 0;
    for (let j = 0; j < (id === 3 ? 7 : 1); j++) {
      const angle = a + (id === 3 ? (j - 3) * 0.123 : 0);
      const extra = ice
        ? { freeze: true, damage: power * 1.59 * this.strength, pierce: 4 }
        : id === 4
          ? { bounce: 3, pierce: 9, life: 1.67 }
          : id === 3
            ? { life: 0.789 }
            : {};
      this.playerShot(origin, angle, id, power, s.speed, ice ? 13 : s.radius, extra);
    }
    if (this.has('chord')) {
      for (const direction of [-1, 1])
        this.playerShot(origin, a + direction * 0.232, 6, power * (id === 3 ? 1.36 : 0.36), s.speed, 7, {
          steer: 1.49,
        });
    }
    if (this.state === 'play' && this.enemies.some((e) => !e.dead && e.spawn <= 0 && e.z < 134)) {
      if (p.chargedSlot === p.armed) this.refrain(s, origin, a, power);
      else if (p.chargedSlot === -1) {
        p.refrain = Math.min(1, p.refrain + s.interval / 6.25);
        if (p.refrain >= 1 - 1e-6) {
          p.refrain = 1;
          p.chargedSlot = 1 - p.armed;
          this.emit('reserve', p, { color: spells[p.arsenal[p.chargedSlot].id].color });
        }
      }
    }
    this.emit('cast', origin, { angle: a, id, ice });
  }
  fireEnemy(e, a, speed, style = 'ember', extra = {}) {
    if (e.dead) return;
    this.shots.push({
      ...polar(e, a, e.r * 0.61),
      a,
      style,
      color: boltColors[style],
      enemy: true,
      speed: speed * (e.elite ? 1.097 : 1),
      r: style === 'sun' ? 12 : 10,
      life: 8,
      time: 0,
      ...extra,
    });
  }
  mark(p, r, wait, style) {
    const at = pos(p);
    const [l, t, rx, b] = this.bounds;
    at.x = clamp(at.x, l, rx);
    at.y = clamp(at.y, t, b);
    this.hazards.push({ ...at, kind: 'mark', color: boltColors[style], wait, life: wait, r });
    if (wait > 0) this.emit('mark', at);
  }
  shock(e, limit, speed, wait = 0) {
    this.hazards.push({ ...pos(e), kind: 'shock', r: 10, wait, limit, speed, color: '#ff9954' });
  }
  field(o, kind, damage) {
    const voided = kind === 'void';
    this.hazards.push({
      ...pos(o),
      kind,
      r: voided ? 167 : 89,
      life: voided ? 1.728 : 2,
      tick: 0,
      damage,
      friendly: true,
      color: voided ? '#db539f' : '#ff8c29',
    });
    this.emit('field', o, { kind });
  }
  hitPlayer(source, amount) {
    const p = this.player;
    if (p.invincible > 0 || p.hp <= 0 || this.state !== 'play') return;
    this.hits++;
    if (this.endless) amount *= impact(this.endless.round);
    p.recovery = this.mode === 'eclipse' ? 6 : 4.9;
    p.invincible = 0.867;
    p.hurt = 0.32;
    const absorbed = Math.min(p.ward, amount);
    p.ward -= absorbed;
    p.hp = Math.max(0, p.hp - amount + absorbed);
    this.emit('hurt', p, { absorbed, angle: dir(p, source) });
    this.recharge(8);
    if (p.hp === 0) {
      if (this.has('wick') && !this.wickUsed) {
        this.wickUsed = true;
        p.hp = 3;
        p.charge = 100;
        p.invincible = 2;
        this.emit('revive', p);
        this.pulse(false);
      } else {
        this.change('defeat');
      }
    }
  }
  hurtEnemy(e, amount, source, crit = false, effect = true) {
    if (e.dead || e.spawn > 0 || e.z > 134 || amount <= 0) return;
    // A guardian sheds its outer shell twice. A giant reflected volley can crack
    // a shell, but cannot bypass the next phase in the same instant.
    let value = Math.round(amount);
    if (e.boss) {
      if (e.breaking > 0) return;
      const threshold = e.phase === 0 ? 0.67 : e.phase === 1 ? 0.34 : 0;
      value = Math.min(value, e.hp - Math.floor(e.maxHp * threshold));
      if (value <= 0) return;
    }
    this.totalDamage += Math.min(e.hp, value);
    e.hp -= value;
    e.hurt = 0.116;
    if (!e.boss) {
      const a = dir(source, e);
      const v = Math.min(166, value * 4) * (e.type === 'warden' ? 0.28 : 1);
      e.pushX = Math.cos(a) * v;
      e.pushY = Math.sin(a) * v;
    }
    this.recharge(Math.min(value * 0.021, 2.31));
    this.emit('hit', e, { value, crit, angle: dir(source, e), strong: e.boss });
    if (crit && effect && this.has('bloom')) this.field(e, 'burn', 5 * this.strength);
    if (e.hp <= 0) this.kill(e);
  }
  kill(e) {
    e.dead = true;
    this.kills++;
    this.slain[e.type] = (this.slain[e.type] || 0) + 1;
    this.emit('kill', e, {
      actor: e.type,
      color: e.color,
      strong: e.boss,
      elite: e.elite,
      face: e.face,
      frame: e.frame,
    });
    this.recharge(e.elite ? 9 : 2.5);
    const value = Math.ceil(foes[e.type].gold * (e.elite ? 2 : 1) * (this.has('mint') ? 1.5 : 1));
    this.drop(e, 'gold', value);
    if (!e.boss && this.loot.next() < 0.027) this.drop(e, 'heart', 1);
    if (this.has('blood') && this.kills % 12 === 0) {
      this.heal(1);
      this.emit('heal', this.player);
    }
    if (this.has('vase') && !e.boss) this.blast(e, 155, 57 * this.strength, '#ff8536');
    if (e.boss) {
      for (const other of this.enemies)
        if (!other.dead) {
          other.dead = true;
          this.emit('kill', other, {
            actor: other.type,
            color: other.color,
            face: other.face,
            frame: other.frame,
          });
        }
      this.slow = 0.88;
      // Clear the arrays in place. A projectile or pool can end the fight
      // during iteration, and a later entry must not hit the player again.
      this.shots.length = 0;
      this.hazards.length = 0;
    }
  }
  drop(e, kind, value) {
    const a = this.loot.range(0, TAU);
    this.drops.push({ ...pos(e), kind, value, angle: a, time: 0 });
  }
  collect(dt, all = false) {
    const p = this.player;
    for (const d of this.drops) {
      d.time += dt;
      const dist = distance(d, p);
      if (d.time < 0.247 && !all) {
        d.x += Math.cos(d.angle) * dt * 189;
        d.y += Math.sin(d.angle) * dt * 189;
      } else if (dist < 33 || all) {
        if (d.kind === 'heart') {
          if (p.hp < p.maxHp) {
            this.heal(1);
            this.emit('heal', p);
          } else {
            this.gold(6);
            this.emit('coin', p, { value: 6 });
          }
        } else {
          this.gold(d.value);
          this.emit('coin', p, { value: d.value });
        }
        d.dead = true;
      } else if (d.time > 1.77 || dist < 304 || this.state !== 'play') {
        const v = Math.min(1, ((566 + 510 * d.time) * dt) / dist);
        d.x += (p.x - d.x) * v;
        d.y += (p.y - d.y) * v;
      }
    }
    this.drops = this.drops.filter((d) => !d.dead);
  }
  blast(o, r, damage, color, except) {
    this.emit('blast', o, { r, color });
    for (const e of this.enemies) {
      if (e !== except && !e.dead && distance(o, e) < r + e.r) {
        this.hurtEnemy(e, damage * (1 - 0.37 * clamp(distance(o, e) / r)), o, false, false);
      }
    }
    for (const c of this.props) if (!c.solid && !c.dead && distance(c, o) < r + c.r) this.break(c);
  }
  break(c) {
    if (c.dead || c.solid) return;
    c.dead = true;
    this.emit('break', c, { actor: c.type });
    if (c.type === 'prism') this.blast(c, 203, 158, '#ff3156');
    else this.drop(c, this.loot.next() < 0.13 ? 'heart' : 'gold', 5);
  }
  impact(s, target) {
    s.dead = true;
    if (s.id === 1) this.blast(s, 151, s.damage, s.color, target);
    if (s.id === 5) this.field(s, 'void', s.damage * 0.211);
    if (!target) this.emit('spark', s, { angle: s.a, color: s.color });
  }
  chain(s, e) {
    let last = e;
    const used = [e.id];
    for (let i = 0; i < 3; i++) {
      const to = this.nearest(last, 361, used);
      if (!to) break;
      this.emit('arc', last, { to: pos(to), color: s.color });
      this.hurtEnemy(to, s.damage * (0.87 - 0.126 * i), last, s.crit);
      used.push(to.id);
      last = to;
    }
  }
  advanceShot(s, dt) {
    if (s.dead) return;
    if (s.enemy) dt *= this.difficulty.speed * (this.has('sand') ? 0.8 : 1);
    s.life -= dt;
    s.time += dt;
    if (s.life <= 0) {
      s.dead = true;
      return;
    }
    if (s.steer) {
      const e = this.nearest(s, s.id === 6 ? 1680 : 495, s.hit);
      if (e) s.a += clamp(wrap(dir(s, e) - s.a), -s.steer * dt, s.steer * dt);
    }
    if (s.turn) s.a += s.turn * dt;
    const dx = Math.cos(s.a) * dt * s.speed,
      dy = Math.sin(s.a) * dt * s.speed;
    s.x += dx;
    s.y += dy;
    const [l, t, r, b] = this.bounds;
    const offX = s.x < l || s.x > r,
      offY = s.y < t || s.y > b;
    if (offX || offY) {
      if (s.bounce > 0) {
        s.bounce--;
        s.hit = [];
        if (offX) s.a = Math.PI - s.a;
        if (offY) s.a = -s.a;
        s.x = clamp(s.x, l, r);
        s.y = clamp(s.y, t, b);
        this.emit('spark', s, { angle: s.a, color: s.color });
      } else {
        if (s.enemy) s.dead = true;
        else this.impact(s);
        return;
      }
    }
    if (!s.ghost)
      for (const o of this.props) {
        if (o.dead || dist2(s, o) > (o.r + s.r * 0.6) ** 2) continue;
        if (o.solid && s.bounce > 0) {
          const a = dir(o, s);
          s.a = 2 * a + Math.PI - s.a;
          s.bounce--;
          s.hit = [];
          Object.assign(s, polar(o, a, o.r + s.r * 0.6 + 1));
          this.emit('spark', s, { angle: a, color: s.color });
          break;
        }
        if (!o.solid) {
          if (s.enemy) continue;
          o.hp -= s.damage;
          if (o.hp <= 0) this.break(o);
        }
        this.impact(s);
        return;
      }
    if (s.enemy) {
      if (dist2(s, this.player) < (s.r + this.player.r) ** 2) {
        this.hitPlayer(s, 1);
        s.dead = true;
      }
      return;
    }
    for (const e of this.enemies) {
      if (
        e.spawn > 0 ||
        e.dead ||
        e.z > 134 ||
        dist2(e, s) > (s.r + e.r) ** 2 ||
        s.hit.includes(e.id) ||
        e.breaking > 0
      )
        continue;
      if (s.freeze) e.freeze = 1.54;
      this.hurtEnemy(e, s.damage, s, s.crit);
      if (s.id === 2) this.chain(s, e);
      if (s.pierce > 0) {
        s.hit.push(e.id);
        s.pierce--;
      } else {
        this.impact(s, e);
        break;
      }
    }
  }
  advanceHazards(dt) {
    for (const h of this.hazards) {
      if (this.state === 'defeat') return;
      if (h.friendly) {
        h.life -= dt;
        h.tick -= dt;
        for (const e of this.enemies) {
          if (e.dead || e.spawn > 0 || distance(h, e) > h.r + e.r) continue;
          if (h.tick <= 0) this.hurtEnemy(e, h.damage, h, false, false);
          if (h.kind === 'void' && !e.boss && distance(h, e) > 24) this.walk(e, dir(e, h), dt * 198);
        }
        if (h.tick <= 0) h.tick += 0.181;
        if (h.life <= 0) h.dead = true;
      } else if ((h.wait -= dt * this.difficulty.speed) <= 0) {
        const d = distance(h, this.player);
        if (h.kind === 'mark') {
          if (d < h.r + this.player.r * 0.6) this.hitPlayer(h, 1);
          this.emit('blast', h, { r: h.r, color: h.color, hostile: true });
          h.dead = true;
        } else {
          if (h.r === 10) this.emit('shock', h);
          h.r += dt * h.speed * this.difficulty.speed;
          if (!h.hit && Math.abs(d - h.r) < this.player.r + 13) {
            this.hitPlayer(h, 1);
            h.hit = true;
          }
          if (h.r > h.limit) h.dead = true;
        }
      }
    }
    this.hazards = this.hazards.filter((h) => !h.dead);
  }
  separate() {
    for (let i = 0; i < this.enemies.length; i++) {
      const a = this.enemies[i];
      if (a.dead || a.spawn > 0 || a.z > 100 || a.travel > 0) continue;
      for (let j = i + 1; j < this.enemies.length; j++) {
        const b = this.enemies[j];
        if (b.dead || b.spawn > 0 || b.z > 100 || b.travel > 0) continue;
        const space = a.r + b.r + 16,
          d = distance(a, b);
        if (d >= space) continue;
        const angle = dir(a, b),
          dx = Math.cos(angle) * (space - d) * 0.14,
          dy = Math.sin(angle) * (space - d) * 0.14;
        if (!a.boss) this.move(a, -dx, -dy);
        if (!b.boss) this.move(b, dx, dy);
      }
    }
  }
  beginEndless() {
    if (this.state !== 'victory' || this.endless) return false;
    this.endless = { won: 0, round: 0, start: this.time, queue: [] };
    nextRite(this);
    return true;
  }
  endure(i) {
    return endure(this, i);
  }
  changeCurse() {
    return changeCurse(this);
  }
  finishRoom() {
    if (this.endless) this.endless.won++;
    this.shots = [];
    this.hazards = [];
    this.echoDelay = 0;
    this.stateTime = 0;
    this.change('clear');
    this.emit('cleared', this.player, { boss: this.bossRoom });
  }
  step(dt, input = {}) {
    if (!this.playing) return 0;
    // Brief hit stop on a toll or a guardian's collapse. Count down in real time.
    this.time += dt;
    this.stateTime += dt;
    if (this.slow > 0) {
      this.slow = Math.max(0, this.slow - dt);
      dt *= this.state === 'clear' ? 0.21 : 0.404;
    }
    this.roomTime += dt;
    if (this.state === 'clear') {
      this.player.moving = false;
      this.player.frame += dt * 0.58;
      this.collect(dt);
      if (this.stateTime > (this.bossRoom ? 2.26 : 1.17)) {
        this.collect(0, true);
        if (this.endless) nextRite(this);
        else if (this.depth === FINAL) this.change('victory');
        else this.present();
      }
      return dt;
    }
    this.hero(dt, input);
    if (this.state === 'play') {
      for (const e of this.enemies) {
        advanceEnemy(this, e, dt);
        if (this.state === 'defeat') return dt;
      }
      this.separate();
      if (this.endless) pressure(this, dt);
      if (
        !this.bossRoom &&
        this.depth >= 4 &&
        this.enemies.length &&
        (this.omen -= dt * this.difficulty.speed) < 0
      ) {
        this.omen = this.depth < 7 ? 5.84 : 4.21;
        const color = this.area === 'crypt' || this.area === 'thorns' ? 'violet' : 'ember';
        const a = this.rng.range(0, TAU);
        this.mark(this.player, 123, 1.32, color);
        if (this.depth >= 7 || this.blessing === 'cursed') {
          for (const s of [-1, 1]) this.mark(polar(this.player, a, s * 229), 108, 1.54, color);
        }
      }
    }
    for (const s of this.shots) {
      this.advanceShot(s, dt);
      if (this.state === 'defeat') return dt;
    }
    this.shots = this.shots.filter((s) => !s.dead);
    this.advanceHazards(dt);
    if (this.state === 'defeat') return dt;
    this.enemies = this.enemies.filter((e) => !e.dead);
    this.collect(dt);
    if (this.state === 'play' && !this.enemies.length) {
      if (this.wave >= this.waves.length) this.finishRoom();
      else if ((this.waveWait -= dt) <= 0) this.startWave();
    } else if (this.state === 'gates') {
      for (let i = 0; i < this.gates.length; i++) {
        if (distance(this.gates[i], this.player) < 87 && this.stateTime > 0.56 && this.player.moving) {
          this.travel(i);
          break;
        }
      }
    }
    return dt;
  }
  rollRelics(n, rare = false, excluded = []) {
    const available = this.loot.shuffle(
      relics.filter((r) => !this.has(r.id) && !excluded.includes(r.id))
    );
    if (!rare && this.loot.next() < 0.68) available.sort((a, b) => Number(!!a.rare) - Number(!!b.rare));
    if (rare) available.sort((a, b) => Number(!!b.rare) - Number(!!a.rare));
    const chosen = available.slice(0, n).map((r) => ({ kind: 'relic', id: r.id }));
    while (chosen.length < n) chosen.push({ kind: 'heal' });
    return chosen;
  }
  present() {
    const arsenal = this.player.arsenal;
    const owned = arsenal.map((w) => w.id);
    const upgrades = arsenal.filter((w) => w.level < 3);
    const newId = this.loot.pick(spells.map((_, i) => i).filter((i) => !owned.includes(i)));
    const upgrade = upgrades.length > 0 && this.depth > 1 && this.loot.next() < 0.46;
    const id = upgrade ? this.loot.pick(upgrades).id : newId;
    const list = this.rollRelics(2, this.blessing === 'cursed' || this.bossRoom);
    this.offers = [list[0], { kind: 'spell', id }, list[1]];
    this.change('offer');
  }
  reroll() {
    if (this.state !== 'offer' || this.player.gold < this.fee) return false;
    this.player.gold -= this.fee;
    this.rerolls++;
    this.present();
    this.emit('roll', this.player);
    return true;
  }
  grant(item) {
    const p = this.player;
    if (item.kind === 'relic') {
      if (this.has(item.id)) return;
      p.relics.push(item.id);
      switch (item.id) {
        case 'ward':
          p.maxWard += 2;
          p.ward = this.wardMax;
          break;
        case 'heart':
          p.maxHp += 2;
          this.heal(3);
          break;
        case 'crown':
          p.maxHp--;
          p.hp = Math.min(p.hp, p.maxHp);
          break;
        case 'mint':
          this.gold(40);
          break;
        case 'wings':
          p.charges = this.dashMax;
          break;
      }
    } else if (item.kind === 'spell') {
      const index = p.arsenal.findIndex((w) => w.id === item.id);
      if (index !== -1) {
        p.arsenal[index].level = Math.min(3, p.arsenal[index].level + 1);
        p.armed = index;
      } else p.arsenal[p.armed] = { id: item.id, level: 1 };
    } else if (item.kind === 'heal') this.heal(3);
    else if (item.kind === 'cash') this.gold(24);
    this.emit('grant', p, { item });
  }
  choose(index) {
    if (this.state !== 'offer') return false;
    const p = this.player;
    const choice = index === -1 ? { kind: p.hp < p.maxHp ? 'heal' : 'cash' } : this.offers[index];
    if (!choice) return false;
    this.grant(choice);
    if (--this.gifts > 0) this.present();
    else if (this.bossRoom) {
      this.heal(2);
      const [a, b] = this.rollRelics(2, true, ['mint']);
      this.shop = [
        { kind: 'heal', price: 35 },
        { ...a, price: itemById[a.id]?.rare ? 118 : 87 },
        { ...b, price: itemById[b.id]?.rare ? 118 : 87 },
      ];
      this.change('shop');
    } else this.openGates();
    return true;
  }
  purchase(index) {
    const item = this.shop[index];
    if (this.state !== 'shop' || !item || item.sold || this.player.gold < item.price) return false;
    if (item.kind === 'heal' && this.player.hp >= this.player.maxHp) return false;
    this.player.gold -= item.price;
    item.sold = true;
    this.grant(item);
    return true;
  }
  openGates() {
    this.stateTime = 0;
    this.gates = gatesFor(this);
    this.change('gates');
    this.emit('gates', this.player);
  }
  travel(i) {
    const next = this.gates[i];
    if (this.state !== 'gates' || !next) return false;
    this.enter(next.area, next.blessing);
    return true;
  }
}
