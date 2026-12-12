import { foes, TAU, W } from './data.js';
import { clamp, dir, dist2, distance, polar, wrap, lerp, beamEnd, segmentDistance } from './math.js';

export function makeEnemy(g, type, p, elite, delay = 0) {
  const spec = foes[type],
    boss = !!spec.boss;
  const hp = Math.round(
    spec.hp * g.difficulty.life * (boss ? 1 : (1 + (g.depth - 1) * 0.114) * (elite ? 1.85 : 1))
  );
  return {
    ...p,
    type,
    elite,
    boss,
    r: spec.r * (elite ? 1.16 : 1),
    id: ++g.id,
    hp,
    maxHp: hp,
    color: spec.color,
    face: dir(p, g.player),
    phase: 0,
    attacks: boss ? (g.endless?.attack ?? 0) : 0,
    time: 0,
    frame: g.rng.next(),
    strafe: g.rng.pick([-1, 1]),
    hurt: 0,
    spawn: (boss ? 1.64 : 0.76) + delay,
    intro: true,
    freeze: 0,
    stun: 0,
    pushX: 0,
    pushY: 0,
    cooldown: boss ? 0.87 : g.rng.range(0.42, 1.14),
    action: '',
    wind: 0,
    travel: 0,
    burst: 0,
    delay: 0,
    burstGap: 0,
    pattern: '',
    z: 0,
  };
}

function fan(g, e, angle, count, speed, spread, style = 'ember', params = {}) {
  for (let i = 0; i < count; i++) {
    g.fireEnemy(e, angle + (i - (count - 1) / 2) * spread, speed, style, params);
  }
}
function circle(g, e, angle, count, speed, style = 'ember', params = {}) {
  for (let i = 0; i < count; i++) g.fireEnemy(e, angle + (TAU * i) / count, speed, style, params);
}
function charge(g, e, name, duration) {
  e.action = name;
  e.wind = e.prep = duration;
  e.lock = dir(e, g.player);
  e.targetX = g.player.x;
  e.targetY = g.player.y;
  g.emit('warn', e, { action: name, strong: e.boss });
}
function cool(g, e, seconds) {
  e.cooldown = seconds * (e.elite ? 0.7 : 1) * (1 - 0.026 * (g.depth - 1)) * g.rng.range(0.95, 1.06);
  e.action = '';
  e.strafe *= g.rng.next() < 0.52 ? -1 : 1;
}

function monster(g, e, d, dt) {
  const a = dir(e, g.player);
  if (e.cooldown <= 0) {
    switch (e.type) {
      case 'skitter':
        if (d < 333) return charge(g, e, 'pounce', 0.48);
        break;
      case 'warden':
        if (d < 854) return charge(g, e, 'rush', 0.86);
        break;
      case 'censer':
        return charge(g, e, 'embers', 0.55);
      case 'cantor':
        return charge(g, e, 'fan', 0.76);
      case 'moth':
        return charge(g, e, 'rain', 0.48);
      case 'lens':
        return charge(g, e, 'beam', 1.19);
    }
  }
  let angle = a,
    speed = foes[e.type].speed;
  if (e.type === 'skitter' || e.type === 'warden') {
    angle += Math.sin(e.time * 4 + e.id) * 0.15;
    if (e.cooldown > 0.4 && d < 138) angle += e.strafe * 1.97;
  } else {
    const range = e.type === 'moth' ? 289 : e.type === 'lens' ? 581 : 422;
    angle +=
      e.strafe * (Math.PI / 2 - clamp((d - range) * 0.006, -1.32, 1.33) + Math.sin(e.time * 2) * 0.17);
    if (e.type === 'moth') speed *= 1.31;
  }
  e.face += clamp(wrap(a - e.face), -7 * dt, 7 * dt);
  g.walk(e, angle, speed * dt * (e.elite ? 1.24 : 1));
}

// Guardian attack lists alternate patterns that reward positioning and bell timing.
const cycles = {
  keeper: ['furnace', 'quake', 'wheel', 'rush', 'furnace', 'choir'],
  widow: ['lace', 'leap', 'brood', 'weave', 'leap', 'lace', 'weave'],
  saint: ['corona', 'rays', 'choir', 'vortex', 'judgment', 'corona', 'rays', 'vortex'],
};
const winds = {
  furnace: 0.88,
  quake: 1.1,
  wheel: 0.63,
  rush: 1,
  choir: 0.95,
  lace: 0.66,
  leap: 1.04,
  brood: 0.83,
  weave: 0.84,
  corona: 0.78,
  rays: 1.47,
  vortex: 0.66,
  judgment: 0.95,
};

function guardian(g, e, d, dt) {
  const phase = e.hp <= e.maxHp * 0.34 ? 2 : e.hp <= e.maxHp * 0.67 ? 1 : 0;
  if (phase > e.phase && !e.burst) {
    e.breaking = 0.72;
    e.phase = phase;
    e.cooldown = 0.74;
    e.strafe *= -1;
    g.emit('fury', e, { text: phase === 1 ? 'Second verse' : 'Final verse', color: e.color });
    circle(g, e, e.time, 15 + phase * 3, 206, e.type === 'widow' ? 'violet' : 'ember', {
      turn: 0.25 * e.strafe,
    });
    if (e.type === 'saint') g.shock(e, 980, 320);
  }
  if (e.cooldown <= 0 && !e.burst) {
    const list = cycles[e.type];
    const pattern = list[e.attacks++ % list.length];
    charge(g, e, pattern, winds[pattern] - phase * 0.048);
    if (pattern === 'rays') {
      e.rays = Array.from({ length: 8 + 2 * phase }, (_, j) => e.lock + (j * TAU) / (8 + 2 * phase));
    }
    if (pattern === 'leap') {
      const [l, t, r, b] = g.bounds;
      e.targetX = clamp(g.player.x + g.player.vx * 0.2, l + e.r, r - e.r);
      e.targetY = clamp(g.player.y + g.player.vy * 0.2, t + e.r, b - e.r);
      e.fromX = e.x;
      e.fromY = e.y;
    }
    return;
  }
  e.face += clamp(wrap(dir(e, g.player) - e.face), -2.9 * dt, 2.9 * dt);
  const aim = dir(e, g.player),
    range = e.type === 'widow' ? 293 : 435;
  let target = aim + e.strafe * (Math.PI / 2 - clamp((d - range) / 211, -1.4, 1.42));
  const center = { x: W / 2, y: 637 };
  if (distance(center, e) > 463 && d < 674) target = dir(e, center) + e.strafe * 0.54;
  g.walk(e, target, foes[e.type].speed * (1 + phase * 0.179) * dt * (e.burst ? 0.41 : 1));
}

function startBurst(g, e, pattern, n, gap) {
  e.pattern = pattern;
  e.burst = e.total = n;
  e.delay = 0;
  e.burstGap = gap;
  cool(g, e, n * gap + (e.boss ? 0.98 - e.phase * 0.17 : 1.39));
}
function volley(g, e) {
  const step = e.total - e.burst,
    a = dir(e, g.player),
    k = e.phase;
  e.burst--;
  e.delay += e.burstGap;
  switch (e.pattern) {
    case 'embers':
      fan(g, e, a, e.elite || g.depth > 6 ? 3 : 1, 356, 0.225);
      break;
    case 'fan':
      fan(g, e, e.lock + step * 0.154, 5 + Number(e.elite) * 2, 294, 0.299, 'violet');
      break;
    case 'furnace':
      fan(g, e, a, 5 + k * 2, 358 + step * 16, 0.195, 'ember', { r: 14 });
      if (k) fan(g, e, a + Math.PI, 5, 325, 0.43);
      break;
    case 'wheel':
      circle(g, e, e.lock + e.strafe * step * 0.138, 3 + k, 254 + step * 4, 'ember', {
        turn: 0.169 * e.strafe,
      });
      break;
    case 'lace':
      circle(g, e, e.lock + step * 0.18, 12 + k * 3, 214 + step * 22, 'violet', {
        turn: (step % 2 ? 1 : -1) * 0.48,
      });
      break;
    case 'weave':
      fan(g, e, a, 3 + k * 2, 342, 0.214, 'violet', { turn: 0.28 * e.strafe });
      g.mark(g.player, 103, 0.94, 'violet');
      break;
    case 'corona':
      circle(g, e, a + step * 0.131, 16 + k * 4, 277, 'sun', { turn: step % 2 ? 0.267 : -0.267 });
      fan(g, e, a, 3 + k * 2, 453, 0.141, 'ember');
      break;
    case 'vortex':
      circle(g, e, e.lock + step * 0.182 * e.strafe, 4 + k, 328, 'sun', { turn: -0.364 * e.strafe });
      if (step % 6 === 0) fan(g, e, a, 3, 411, 0.32, 'violet');
      break;
    case 'judgment':
      g.mark(g.player, 118, 0.956, 'sun');
      for (let i = 0; i < 2 + k; i++)
        g.mark(polar(g.player, e.time + (i * TAU) / (2 + k), 234), 93, 1.1, 'sun');
      break;
  }
  g.emit('volley', e, { color: e.color, kind: e.pattern, strong: e.boss });
}
function act(g, e) {
  const k = e.phase,
    a = e.lock;
  e.recoil = 0.18;
  switch (e.action) {
    case 'pounce':
    case 'rush': {
      e.travel = e.duration = e.boss ? 0.56 : e.type === 'warden' ? 0.44 : 0.283;
      e.speed = e.boss ? 1341 : e.type === 'warden' ? 1440 : 1064;
      e.hitWall = false;
      g.emit('rush', e, { angle: a, strong: e.boss });
      return;
    }
    case 'embers':
      return startBurst(g, e, 'embers', 2, 0.218);
    case 'fan':
      return startBurst(g, e, 'fan', g.depth >= 5 ? 3 : 2, 0.427);
    case 'rain':
      g.mark(g.player, 99, 1.09, 'ember');
      if (e.elite || g.depth > 4) g.mark(polar(g.player, a, 202), 95, 1.1, 'ember');
      return cool(g, e, 2.047);
    case 'beam':
    case 'rays':
      for (const angle of e.rays || [e.lock]) {
        const to = beamEnd(e, angle, g.bounds, g.props);
        g.emit('beam', e, { to, color: e.color, strong: e.boss });
        if (segmentDistance(g.player.x, g.player.y, e, to) < g.player.r + (e.boss ? 16 : 11))
          g.hitPlayer(e, 1);
      }
      return cool(g, e, e.boss ? 1.478 : 2.359);
    case 'furnace':
      return startBurst(g, e, 'furnace', 3 + k, 0.38);
    case 'quake':
      g.shock(e, 1301, 364 + k * 34);
      circle(g, e, a, 14 + k * 4, 282, 'ember', { r: 14 });
      if (k > 0) g.shock(e, 1288, 361, 0.644);
      break;
    case 'wheel':
      return startBurst(g, e, 'wheel', 15 + k * 2, 0.122);
    case 'choir':
    case 'brood': {
      const brood = e.action === 'brood';
      const type = brood ? 'skitter' : e.type === 'keeper' ? 'censer' : 'moth';
      const limit = (brood ? 4 : 3) + k;
      const count = Math.min(limit - g.enemies.length, 2 + k);
      for (let i = 0; i < count; i++) g.spawn(type, false, 0.117 * i);
      circle(g, e, a, 14 + 3 * k, 273, brood ? 'violet' : 'ember');
      break;
    }
    case 'lace':
      return startBurst(g, e, 'lace', 4 + k, 0.456);
    case 'weave':
      return startBurst(g, e, 'weave', 5 + k, 0.431);
    case 'leap':
      e.z = 0;
      g.mark(e, 158, 0, 'violet');
      circle(g, e, a, 13 + k * 3, 351, 'violet', { turn: 0.132 });
      if (k === 2) g.shock(e, 670, 266);
      break;
    case 'corona':
      return startBurst(g, e, 'corona', 3 + k, 0.679);
    case 'vortex':
      return startBurst(g, e, 'vortex', 18 + 2 * k, 0.102);
    case 'judgment':
      return startBurst(g, e, 'judgment', 3 + k, 0.591);
  }
  cool(g, e, 1.613 - k * 0.178);
}

export function advanceEnemy(g, e, dt) {
  if (e.dead) return;
  e.hurt = Math.max(0, e.hurt - dt);
  e.recoil = Math.max(0, (e.recoil || 0) - dt);
  e.frame +=
    dt *
    (e.type === 'moth' ? 3.93 : e.type === 'skitter' ? 2.68 : e.type === 'warden' ? 1.44 : 0.621) *
    (e.freeze > 0 ? 0.32 : 1);
  if (e.spawn > 0) {
    e.spawn -= dt;
    if (e.spawn <= 0) {
      e.intro = false;
      g.emit('arrive', e, { color: e.color, strong: e.boss });
    }
    return;
  }
  if (Math.abs(e.pushX) + Math.abs(e.pushY) > 1 && !e.boss) {
    g.move(e, e.pushX * dt, e.pushY * dt);
    e.pushX *= Math.exp(-12 * dt);
    e.pushY *= Math.exp(-12 * dt);
  }
  e.breaking = Math.max(0, (e.breaking || 0) - dt);
  e.freeze = Math.max(0, e.freeze - dt);
  e.stun = Math.max(0, e.stun - dt);
  if (e.stun > 0) return;
  dt *= g.difficulty.speed * (e.freeze > 0 ? (e.boss ? 0.785 : 0.312) : 1);
  e.time += dt;
  e.cooldown -= dt;
  if (e.burst > 0) {
    e.delay -= dt;
    if (e.delay <= 0) volley(g, e);
  }
  const d = distance(e, g.player);
  if (e.travel > 0) {
    e.travel -= dt;
    const f = clamp(1 - e.travel / e.duration);
    if (e.type === 'skitter') e.z = Math.sin(f * Math.PI) * 62;
    const stuck = g.move(e, Math.cos(e.lock) * dt * e.speed, Math.sin(e.lock) * dt * e.speed);
    if (e.travel <= 0 || stuck) {
      e.z = 0;
      e.travel = 0;
      if (e.type === 'warden' || e.boss) {
        g.mark(e, e.boss ? 162 : 97, 0, 'ember');
        if (e.boss) circle(g, e, e.time, 14 + 2 * e.phase, 301);
      }
      cool(g, e, e.type === 'skitter' ? 1.047 : 1.677);
    }
  } else if (e.wind > 0) {
    e.wind -= dt;
    if (e.action === 'leap') {
      const f = clamp(1 - e.wind / e.prep);
      e.z = Math.sin(f * Math.PI) * 572;
      e.x = lerp(e.fromX, e.targetX, f);
      e.y = lerp(e.fromY, e.targetY, f);
    } else {
      if (e.wind > 0.42 && ['beam', 'rush', 'rays'].includes(e.action)) {
        const delta = clamp(wrap(dir(e, g.player) - e.lock), -dt * 1.12, dt * 1.12);
        e.lock += delta;
        if (e.action === 'rays') e.rays = e.rays.map((angle) => angle + delta);
      }
      e.face = e.lock;
    }
    if (e.wind <= 0) act(g, e);
  } else if (e.boss) guardian(g, e, d, dt);
  else monster(g, e, d, dt);
  if (e.z < 75 && dist2(e, g.player) < (g.player.r + e.r * 0.884) ** 2) g.hitPlayer(e, 1);
}
