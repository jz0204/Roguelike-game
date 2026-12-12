import { W, H, Y, TAU, SHOT_HEIGHT, foes, spells, blessings, rooms } from './data.js';
import { clamp, dist2, polar, wrap, beamEnd, lerp } from './math.js';
import {
  castShadow,
  stroke,
  glow,
  halo,
  text,
  oval,
  sprite,
  flare,
  cream,
  gold,
  cyan,
  diamond,
  alpha,
  wave,
  path,
  cycle,
  gradient,
  emblem,
  icon,
} from './ink.js';
import { Scenery, atmosphere } from './scenery.js';
import { Effects } from './effects.js';
import { hud } from './hud.js';

export class Renderer {
  constructor(images) {
    this.images = images;
    this.scenery = new Scenery(images);
    this.effects = new Effects();
    this.camera = { x: W * 0.5, y: H * 0.5, zoom: 1.044 };
  }
  screenToFloor(x, y) {
    const camera = this.camera;
    return {
      x: camera.x + (x - W * 0.5) / camera.zoom,
      y: (camera.y + (y - H * 0.5) / camera.zoom + SHOT_HEIGHT) / Y,
    };
  }
  event(e, g) {
    this.effects.receive(e, g);
    if (e.type === 'room') this.camera = { x: W * 0.5, y: H * 0.5, zoom: 1.044 };
  }
  step(dt, g) {
    this.effects.step(dt, g);
    const s = 1 - Math.exp(-dt * 4.66);
    this.camera.x = lerp(this.camera.x, 960 + (g.player.x - 960) * 0.042, s);
    this.camera.y = lerp(this.camera.y, 540 + (g.player.y * Y - 554) * 0.047, s);
  }
  floorActor(c, o, g, isPlayer, settings) {
    const x = o.x,
      y = o.y * Y,
      hero = isPlayer,
      spec = hero ? null : foes[o.type];
    const floating = !hero && ['censer', 'cantor', 'moth', 'lens', 'saint', 'keeper'].includes(o.type);
    if (o.spawn > 0) {
      const f = clamp(1 - o.spawn / (o.boss ? 1.69 : 0.81)),
        t = g.roomTime;
      const rad = (o.r + 34) * (1.77 - 0.77 * f),
        col = o.color;
      glow(c, x, y, rad * 1.31, rad, '#080206', 0.77, true);
      halo(c, x, y, rad * 1.33, rad * 1.21, col, f * 0.81);
      oval(c, x, y, rad, rad * Y, alpha(col, 0.103 * f), alpha(col, 0.33 + f * 0.48), 2.4);
      oval(c, x, y, rad * 0.83, rad * 0.83 * Y, null, alpha(col, f), 1.65);
      for (let j = 0; j < 8; j++) {
        const a = (j * TAU) / 8 + t;
        stroke(
          c,
          x + rad * Math.cos(a),
          y + rad * Y * Math.sin(a),
          x + 0.6 * rad * Math.cos(a),
          y + 0.6 * rad * Y * Math.sin(a),
          alpha(col, f),
          2.07
        );
      }
      return;
    }
    const radius = hero ? 39 : o.r;
    this.scenery.shadow(c, x, y, radius, floating || o.z > 21);
    if (!settings.lite) {
      if (hero) {
        const { key, frame } = this.pose(o);
        castShadow(c, this.images, key, x, y, 73, frame, o.face, 0.61, 0.43);
      } else
        castShadow(
          c,
          this.images,
          o.type,
          x,
          y,
          spec.size,
          o.frame,
          o.face,
          0.51,
          floating ? 0.23 : 0.39
        );
    }
    if (!settings.lite && g.room.wet > 0.39 && !(o.z > 31)) {
      c.save();
      c.translate(x, y + 2);
      c.scale(0.958, -0.41);
      c.globalAlpha = 0.197 * g.room.wet;
      if (hero) this.modelPlayer(c, o, 0, 0);
      else sprite(c, this.images, o.type, 0, 0, spec.size, o.frame, o.face);
      c.restore();
      halo(c, x, y + 34, radius * 0.95, 84, hero ? cyan : o.color, 0.097 * g.room.wet);
    }
    if (hero) {
      const col = spells[g.weapon.id].color;
      const a = 0.61 + 0.2 * wave(o.frame * 6);
      halo(c, x, y, 131, 89, col, o.dash ? 0.55 : 0.214);
      oval(c, x, y, 41, 41 * Y, null, alpha('#d0edff', a), 1.6);
      oval(c, x, y, 45, 45 * Y, null, alpha(col, 0.44), 1.5);
      const aim = o.face,
        cs = Math.cos(aim),
        sn = Math.sin(aim);
      path(
        c,
        [
          [x + cs * 59, y + sn * 59 * Y],
          [x + cs * 45 - sn * 6, y + (sn * 45 + cs * 6) * Y],
          [x + cs * 45 + sn * 6, y + (sn * 45 - cs * 6) * Y],
        ],
        '#dcfaff'
      );
    } else {
      if (o.elite) {
        oval(c, x, y, radius * 1.41, radius * 1.41 * Y, null, '#ffb54aaa', 1.84);
        oval(c, x, y, radius * 1.51, radius * 1.51 * Y, null, '#ffba54cc', 1.11);
      }
      halo(c, x, y, radius * 2.41, radius * 1.72, o.color, o.wind > 0 ? 0.491 : 0.173);
    }
  }
  pose(p) {
    let key = 'hero',
      frame = p.frame;
    if (p.moving || p.dash > 0) {
      const delta = wrap((p.dash > 0 ? p.dashAngle : p.moveAngle) - p.face);
      key = Math.abs(Math.sin(delta)) > 0.755 ? 'strafe' : 'run';
      const reverse = key === 'strafe' ? Math.sin(delta) > 0 : Math.cos(delta) < 0;
      frame = p.stride * (reverse ? -1 : 1);
    }
    return { key, frame };
  }
  modelPlayer(c, p, x, y) {
    const { key, frame } = this.pose(p);
    sprite(c, this.images, key, x, y, 73, frame, p.face);
  }
  player(c, g) {
    const p = g.player,
      x = p.x,
      y = p.y * Y;
    const col = spells[g.weapon.id].color;
    if (p.dash > 0) halo(c, x, y - 64, 135, 146, '#88eaff', 0.818);
    const exposed = p.invincible > 0 && p.hurt <= 0 && p.bell <= 0 && g.roomTime > 1.36;
    c.globalAlpha = exposed ? 0.54 + 0.42 * wave(g.roomTime * 38) : 1;
    this.modelPlayer(c, p, x, y);
    c.globalAlpha = 1;
    if (p.hurt > 0) {
      c.globalAlpha = p.hurt * 2;
      c.globalCompositeOperation = 'lighter';
      this.modelPlayer(c, p, x, y);
      c.globalCompositeOperation = 'source-over';
      c.globalAlpha = 1;
    }
    const v = p.moving ? 22 : 9;
    const h = y - (p.moving ? 103 : 114);
    const cs = Math.cos(p.face),
      sn = Math.sin(p.face);
    const handX = x + cs * (50 + v) + sn * 36,
      handY = y - 84 + sn * (33 + v * 0.52) - cs * 19;
    const charge = clamp(p.cast * 8);
    flare(c, handX, handY, 48 + 42 * charge, col, 0.74 + 0.26 * charge);
    if (sn > -0.17) halo(c, x + cs * (v + 19), h + 13 * sn, 23, 13, '#54beff', 0.665);
    if (p.charge === 100)
      halo(
        c,
        x - 32 * sn + 34 * cs,
        y - 47 + 19 * sn + 21 * cs,
        39,
        32,
        '#ffb844',
        0.54 + 0.25 * wave(g.time * 5.52)
      );
    if (p.bell > 0) flare(c, x, h + 36, 154, '#ffd474', clamp(p.bell * 1.74));
    if (g.has('wisp')) {
      const w = polar(p, g.time * 2, 98);
      glow(c, w.x, w.y * Y, 32, 13, '#010708', 0.61, true);
      icon(c, this.images, 23, w.x, w.y * Y - 63 + 6 * Math.sin(g.time * 3), 57);
      halo(c, w.x, w.y * Y - 62, 73, 72, '#59d7ff', 0.746);
    }
  }
  enemy(c, o, g, settings) {
    const z = o.z || 0,
      posY = o.y * Y,
      x = o.x,
      y = posY - z;
    const spec = foes[o.type],
      scale = spec.size * (o.elite ? 1.16 : 1);
    const t = g.roomTime + o.id * 16;
    const birth = 1 - clamp(o.spawn / 0.43);
    if (birth <= 0) return;
    const pulse = o.wind > 0 ? 1 - o.wind / o.prep : 0;
    const r = o.r;
    if (o.boss || o.elite) {
      halo(c, x, y - scale, scale * 2.33, scale * 2.34, o.color, 0.26 + 0.11 * Math.sin(t * 4));
    }
    if (o.spawn > 0) {
      c.globalAlpha = birth;
      glow(c, x, y - 77, 43, 200, o.color, 0.77);
    }
    const artY = y - (1 - birth) * 46;
    let face = o.face;
    if (o.boss && o.type !== 'widow')
      face = Math.PI / 2 + clamp(wrap(o.face - Math.PI / 2) * 0.553, -0.8, 0.8);
    if (o.type === 'widow') face = Math.PI / 2 + clamp(wrap(o.face - Math.PI / 2) * 0.6, -1.36, 1.36);
    sprite(c, this.images, o.type, x, artY, scale, o.frame, face);
    if (o.hurt > 0 || o.freeze > 0 || o.breaking > 0) {
      c.globalCompositeOperation = 'lighter';
      c.globalAlpha = clamp(
        o.hurt * (o.boss ? 0.78 : 1.52) + (o.freeze > 0 ? 0.013 : 0) + (o.breaking > 0 ? 0.079 : 0)
      );
      sprite(c, this.images, o.type, x, artY, scale, o.frame, face);
      c.globalAlpha = 1;
      if (o.freeze > 0) glow(c, x, y - scale, scale * 1.51, scale * 1.7, '#4fb9ff', 0.29, true);
      c.globalCompositeOperation = 'source-over';
    }
    c.globalAlpha = 1;
    if (o.spawn > 0) return;
    const glowH = {
      censer: 0.76,
      moth: 0.814,
      cantor: 1.505,
      skitter: 0.51,
      warden: 1.416,
      lens: 0.88,
      keeper: 1.439,
      widow: 1.194,
      saint: 1.82,
    }[o.type];
    const source = polar(
      o,
      face,
      scale * (o.type === 'widow' ? 0.624 : o.type === 'lens' ? 0.22 : 0.427)
    );
    const lightY = y - scale * glowH + (source.y - o.y) * 0.56;
    halo(
      c,
      source.x,
      lightY,
      r * (1.37 + pulse),
      r * (1.29 + pulse),
      o.color,
      0.361 + 0.169 * wave(t * 4)
    );
    if (pulse || o.recoil > 0) {
      const f = o.recoil > 0 ? o.recoil * 5 : pulse;
      flare(c, source.x, lightY, r * 1.2 + f * 49, o.color, f * 0.63);
      if (o.wind > 0 && !o.boss) {
        const rad = (1.19 - 0.7 * f) * r;
        oval(c, source.x, lightY, rad, rad, null, alpha('#ffdfb6', f), 2);
      }
    }
    if (!o.boss && !settings.clean && (o.hp < o.maxHp || o.elite)) {
      const size = o.elite ? 82 : 58;
      const top =
        y -
        scale *
          { skitter: 1.19, warden: 2.21, moth: 1.73, lens: 1.941, cantor: 2.32, censer: 1.77 }[o.type] -
        11;
      const hl = o.elite ? '#ffc35d' : '#fe7753';
      stroke(c, x - size / 2 - 2, top, x + size / 2 + 2, top, '#130d0afa', 6);
      stroke(c, x - size / 2, top, x - size / 2 + size * (o.hp / o.maxHp), top, hl, 3.2);
      if (o.elite) diamond(c, x, top - 12, 5, 8, '#ffc562', '#562309');
    }
  }
  warning(c, e, g) {
    if (e.wind <= 0) return;
    const k = clamp(1 - e.wind / e.prep);
    if (e.action === 'leap') {
      this.mark(c, e.targetX, e.targetY * Y, 161, k, '#ff3d83');
      return;
    }
    if (!['pounce', 'rush', 'beam', 'rays', 'quake'].includes(e.action)) return;
    if (e.action === 'quake') {
      this.mark(c, e.x, e.y * Y, 181, k, '#ff8032');
      return;
    }
    const beam = ['beam', 'rays'].includes(e.action);
    const h = beam ? SHOT_HEIGHT : 5;
    const x = e.x,
      y = e.y * Y - h;
    for (const a of e.action === 'rays' ? e.rays : [e.lock]) {
      const to = beamEnd(e, a, g.bounds, g.props);
      const length = beam ? 2000 : e.boss ? 751 : e.type === 'warden' ? 634 : 299;
      const end = dist2(e, to) > length ** 2 ? polar(e, a, length) : to;
      const tx = end.x,
        ty = end.y * Y - h;
      const r = beam ? 11 : e.r * 0.87;
      stroke(c, x, y, tx, ty, alpha('#ff2146', 0.094 + 0.19 * k), r * 2);
      stroke(c, x, y, tx, ty, alpha('#ff543d', 0.55 + 0.43 * k), 2.21);
      for (const s of [-1, 1]) {
        const dx = r * Math.sin(a) * s,
          dy = -r * Math.cos(a) * s * Y;
        stroke(c, x + dx, y + dy, tx + dx, ty + dy, '#ff666687', 1.57);
      }
      stroke(c, x, y, lerp(x, tx, k), lerp(y, ty, k), alpha('#fff2be', k), 2.83);
      halo(c, tx, ty, 52, 42, '#ff3f27', k);
    }
  }
  mark(c, x, y, r, k, col) {
    const q = clamp(k);
    oval(c, x, y, r, r * Y, alpha(col, 0.11 + 0.16 * q), '#370410a6', 5.2);
    oval(c, x, y, r, r * Y, null, alpha('#ff7468', 0.84), 2.73);
    oval(c, x, y, r * q, r * q * Y, alpha(col, 0.25), alpha('#fff0bd', 0.42 + 0.57 * q), 2.4);
    for (let j = 0; j < 4; j++) {
      const a = (j * TAU) / 4;
      stroke(
        c,
        x + (r + 13) * Math.cos(a),
        y + (r + 13) * Math.sin(a) * Y,
        x + (r - 21) * Math.cos(a),
        y + (r - 21) * Math.sin(a) * Y,
        '#ffbbb0',
        2.4
      );
    }
    halo(c, x, y, r, r * Y, col, 0.65 * q);
  }
  hazard(c, h, g) {
    const x = h.x,
      y = h.y * Y,
      r = h.r;
    if (h.kind === 'mark') {
      this.mark(c, x, y, r, 1 - h.wait / h.life, h.color);
      return;
    }
    if (h.kind === 'shock') {
      if (h.wait > 0) return;
      oval(c, x, y, r, r * Y, null, '#fd43144e', 35);
      oval(c, x, y, r, r * Y, null, '#ff6625', 12);
      oval(c, x, y, r + 6, (r + 6) * Y, null, '#ffefad', 3);
      c.globalCompositeOperation = 'lighter';
      for (let j = 0; j < 32; j++) {
        const a = (TAU * j) / 32 + g.roomTime;
        glow(c, x + Math.cos(a) * r, y + Math.sin(a) * r * Y, 73, 48, '#ff7421', 0.878);
      }
      c.globalCompositeOperation = 'source-over';
      return;
    }
    const w = clamp(h.life * 3);
    if (h.kind === 'void') {
      glow(c, x, y, r * 1.28, r * Y, '#040016', w, true);
      oval(c, x, y, r, r * Y, alpha('#0a000f', 0.39 * w), alpha(h.color, 0.716 * w), 2);
      for (let j = 0; j < 8; j++) {
        const a = (TAU * j) / 8 + g.roomTime * 4,
          u = r * cycle(j * 0.462 - g.roomTime * 1.24);
        oval(c, x, y, u, u * Y, null, alpha(h.color, 0.5 * w), 3.46, a, a + 1.935);
        halo(c, x + Math.cos(a) * u, y + Math.sin(a) * u * Y, 88, 53, h.color, 0.781 * w);
      }
      oval(c, x, y, 29, 25, '#000004', '#ff84d4', 3);
      flare(c, x, y - 21, 66, h.color, 0.76 * w);
    } else {
      halo(c, x, y, r * 1.37, r, '#ff6616', w);
      for (let i = 0; i < 12; i++) {
        const p = polar(h, 31 * i, r * wave(i * 5.18));
        halo(c, p.x, p.y * Y - 21, 11, 17 + 18 * Math.sin(g.time * 21 + i * 2.6), '#ff9236', w);
      }
    }
  }
  shot(c, s, g) {
    const x = s.x,
      y = s.y * Y - SHOT_HEIGHT,
      a = Math.atan2(Math.sin(s.a) * Y, Math.cos(s.a));
    const col = s.color,
      r = s.r;
    const steps = g.time;
    if (s.enemy) {
      const cs = Math.cos(a),
        sn = Math.sin(a);
      stroke(
        c,
        x - cs * 31,
        y - sn * 31,
        x,
        y,
        gradient(c, x - cs * 31, y - sn * 31, x, y, alpha(col, 0), alpha(col, 0.76)),
        r * 1.53
      );
      oval(c, x, y, r + 3, r + 3, '#38100cdb', alpha(col, 0.91), 1.67);
      oval(c, x, y, r, r, col);
      halo(c, x, y, r * 4.31, r * 4.31, col, 0.921);
      oval(c, x, y, r * 0.612, r * 0.612, '#fff5c5');
      if (s.style === 'sun') diamond(c, x, y, r * 0.83, r * 1.47, '#ffef96', '#fffed9', 1.44);
      return;
    }
    c.save();
    c.translate(x, y);
    c.rotate(a);
    const len = Math.min(24 + s.time * s.speed, s.id === 1 ? 96 : s.id === 5 ? 106 : 76);
    const h = s.id === 1 || s.id === 5 ? 18 : 8;
    c.globalCompositeOperation = 'lighter';
    const trail = gradient(c, -len, 0, 0, 0, alpha(col, 0), alpha(col, 0.51), col);
    path(
      c,
      [
        [-len, 0],
        [-11, -h],
        [6, 0],
        [-11, h],
      ],
      trail
    );
    glow(c, -len * 0.29, 0, len * 1.14, h * 2.659, col, 0.635);
    glow(c, 0, 0, r * 5.11, r * 4.93, col, 0.77);
    if (s.id === 0 || s.id === 3 || s.id === 6) {
      path(
        c,
        [
          [13, 0],
          [-9, -r * 0.61],
          [-35, 0],
          [-9, r * 0.61],
        ],
        '#ffffff',
        col,
        1.1
      );
      for (const k of [-1, 1]) stroke(c, -12, k * r * 0.552, -27, k * r * 0.912, col, 1.5);
    } else if (s.id === 2) {
      for (let j = 0; j < 3; j++) {
        c.beginPath();
        c.moveTo(4, 0);
        for (let k = 1; k < 8; k++) c.lineTo(-k * 11, Math.sin(81 * k + j * 11 + steps * 71) * 12);
        c.lineWidth = j ? 1.4 : 3;
        c.strokeStyle = j ? col : '#f6feff';
        c.stroke();
      }
    } else if (s.id === 4) {
      c.rotate(steps * 24);
      oval(c, 0, 0, r, r, null, '#bcfff5', 5, 0, 4.977);
      oval(c, 0, 0, r * 0.77, r * 0.77, null, col, 3, 1, 4);
      diamond(c, 0, 0, r * 1.42, r * 0.24, '#efffff');
    } else if (s.id === 1) {
      for (let j = 0; j < 6; j++) {
        const t = cycle(j * 0.159 + steps * 2.3);
        glow(c, -76 * t, Math.sin(16 * j + steps * 13) * 16, 47 - 24 * t, 43 - 22 * t, '#ff7b21', 1 - t);
      }
      oval(c, 0, 0, r, r, '#fff7ab', '#ffd45c', 3);
    } else {
      c.globalCompositeOperation = 'source-over';
      oval(c, 0, 0, r, r, '#100421', '#ff94c7', 2.5);
      c.rotate(steps * 8);
      oval(c, 0, 0, 29, 13, null, col, 3.4);
    }
    c.restore();
  }
  portal(c, g, j, settings) {
    const o = g.gates[j],
      x = o.x,
      y = o.y * Y;
    const { color } = blessings[o.blessing],
      t = g.roomTime;
    const near = dist2(g.player, o) < 201 ** 2 || settings.hoverGate === j;
    const w = near ? 1 : 0.82;
    halo(c, x, y - 46, 224, 226, color, 0.426 * w);
    oval(c, x, y - 89, 55, 94, '#030811', color, 2.1);
    c.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 10; i++) {
      const u = cycle(i * 0.1 - t * 0.632);
      oval(
        c,
        x,
        y - 77,
        u * 48 + 8,
        u * 89 + 7,
        null,
        alpha(color, 0.417 * u * w),
        1.31,
        t + i * 3,
        t + i * 3 + 3.89
      );
      glow(c, x + Math.sin(i * 7.85) * 38, y - u * 159, 7, 18, color, u * w);
    }
    c.globalCompositeOperation = 'source-over';
    sprite(c, this.images, 'arch', x, y, 59);
    halo(c, x, y - 75, 139, 209, color, w * (0.386 + 0.133 * Math.sin(t * 4.38)));
    flare(c, x, y - 73, 58, color, w);
    emblem(c, x, y - 73, 28, cream);
  }
  portalLabel(c, g, j) {
    const o = g.gates[j],
      x = o.x,
      b = o.y * Y + 40;
    const { color, tip } = blessings[o.blessing];
    const back = gradient(
      c,
      x - 224,
      b,
      x + 224,
      b,
      '#07090900',
      '#05080cf5',
      '#04090bfa',
      '#07080df5',
      '#05080c00'
    );
    c.fillStyle = back;
    c.fillRect(x - 224, b - 16, 448, 86);
    stroke(
      c,
      x - 181,
      b - 15,
      x + 181,
      b - 15,
      gradient(c, x - 181, b, x + 181, b, alpha(color, 0), color, alpha(color, 0)),
      1.3
    );
    diamond(c, x - 157, b + 20, 18, 18, '#151821', color, 1.5);
    text(c, j + 1, x - 157, b + 20, 19, color);
    text(c, rooms[o.area].name, x + 9, b + 11, 24, cream, 'Cinzel', 0.7);
    text(c, tip.toUpperCase(), x + 9, b + 44, 19, color, 'Barlow', 2);
  }
  draw(c, g, settings = {}, cinema) {
    const fx = this.effects,
      cam = cinema || this.camera;
    const shake = fx.shake * (settings.shake ?? 0.62),
      t = g.roomTime;
    c.save();
    c.translate(W * 0.5 + Math.sin(t * 142.43) * shake, H * 0.5 + Math.cos(t * 129.71) * shake);
    c.rotate((cinema?.angle || 0) + shake * Math.sin(t * 87) * 0.000281);
    c.scale(cam.zoom, cam.zoom);
    c.translate(-cam.x, -cam.y);
    this.scenery.plate(c, g, settings);
    fx.floor(c);
    const actors = [];
    for (const o of g.props) {
      this.scenery.propGround(c, o, g);
      if (!o.dead) actors.push(o);
    }
    for (const h of g.hazards) this.hazard(c, h, g);
    for (const o of g.enemies) {
      this.floorActor(c, o, g, false, settings);
      this.warning(c, o, g);
      actors.push(o);
    }
    for (const d of g.drops) {
      const x = d.x,
        y = d.y * Y,
        f = d.time * 5;
      const col = d.kind === 'gold' ? gold : '#ff4534';
      glow(c, x, y, 27, 12, '#020608', 0.72);
      const h = y - 24 - 6 * Math.sin(f) - Math.sin(clamp(d.time * 2.55) * Math.PI) * 36;
      halo(c, x, h, 48, 48, col, 0.694);
      if (d.kind === 'gold') {
        oval(c, x, h, 3 + 7 * wave(f * 2), 11, '#cd8125', '#fff2b2', 2.31);
        diamond(c, x, h, 3, 5, '#fff8c2');
      } else icon(c, this.images, 14, x, h, 63);
    }
    this.floorActor(c, g.player, g, true, settings);
    actors.push(g.player);
    fx.traces(c, this.images);
    c.globalCompositeOperation = 'lighter';
    if (!settings.lite)
      for (const s of g.shots) glow(c, s.x, s.y * Y, s.r * 4.2, s.r * 2.7, s.color, 0.181);
    c.globalCompositeOperation = 'source-over';
    if (g.state === 'gates') for (let j = 0; j < g.gates.length; j++) this.portal(c, g, j, settings);
    actors.sort((a, b) => a.y - b.y);
    for (const o of actors) {
      if (o === g.player) this.player(c, g);
      else if (o.id) this.enemy(c, o, g, settings);
      else this.scenery.prop(c, o, g, settings.lite);
    }
    for (const s of g.shots) if (!s.enemy) this.shot(c, s, g);
    fx.paint(c, settings);
    for (const s of g.shots) if (s.enemy) this.shot(c, s, g);
    // Keep the choices readable even if a column stands in front of the arch.
    if (!settings.clean && g.state === 'gates') {
      for (let j = 0; j < g.gates.length; j++) this.portalLabel(c, g, j);
    }
    c.restore();
    atmosphere(c, t, g.room.weather, settings.lite);
    if (fx.flash > 0 && settings.flash !== false) {
      c.fillStyle = alpha(fx.flashTint, fx.flash);
      c.fillRect(0, 0, W, H);
    }
    if (fx.hurt > 0.02) {
      const v = c.createRadialGradient(W / 2, H / 2, 249, W / 2, H / 2, 989);
      const color = g.player.ward ? '#53c4ff' : '#fb160b';
      v.addColorStop(0, alpha(color, 0));
      v.addColorStop(1, alpha(color, fx.hurt * 0.673));
      c.fillStyle = v;
      c.fillRect(0, 0, W, H);
    }
    if (!settings.clean) hud(c, g, this.images, fx, settings);
  }
}
