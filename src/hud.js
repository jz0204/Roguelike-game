import { W, H, TAU, foes, spells, rankName, blessings } from './data.js';
import { clamp } from './math.js';
import {
  stroke,
  path,
  oval,
  wave,
  text,
  gold,
  cream,
  cyan,
  gradient,
  glow,
  flare,
  halo,
  diamond,
  emblem,
  icon,
  ornament,
  ease,
} from './ink.js';

function sigil(c, x, y, r) {
  diamond(c, x, y, r + 4, r + 4, '#0b1014ed', '#7f5d35', 2);
  diamond(c, x, y, r, r, '#08121b', '#f2cd8f', 1.54);
  diamond(c, x, y, r - 6, r - 6, null, '#8b643e', 1.1);
  for (const i of [-1, 1]) diamond(c, x, y + i * r, 3.6, 7, gold);
}

function shield(c, g) {
  const p = g.player;
  const x = 86,
    y = 84,
    r = 48;
  glow(c, 126, 49, 514, 132, '#010507', 0.88, true);
  const hpWidth = Math.min(335, 239 + 12 * (p.maxHp - 5));
  const a = x + 17;
  const row = (y, n, current, w, h, colors) => {
    const dx = (w - 8) / n;
    const base = [
      [a - 16, y - h],
      [a + w + 10, y - h],
      [a + w - 4, y + h],
      [a - 16, y + h],
    ];
    path(c, base, '#090911f2', '#e5b67a', 1.6);
    for (let j = 0; j < n; j++) {
      const l = a + dx * j,
        b = a + dx * (j + 1) - 2;
      const fill = j < current ? gradient(c, 0, y - h, 0, y + h, ...colors) : '#291e24';
      path(
        c,
        [
          [l + 6, y - h + 3],
          [b + 6, y - h + 3],
          [b - 4, y + h - 3],
          [l - 4, y + h - 3],
        ],
        fill
      );
    }
    diamond(c, a + w + 14, y, 3, 4.5, gold);
  };
  row(69, p.maxHp, p.hp, hpWidth, 13, ['#ffe4a5', '#f05049', '#ba1b30', '#660e24']);
  row(100, g.wardMax, p.ward, Math.min(249, 122 + 22 * g.wardMax), 9, ['#effaff', '#61c4eb', '#23588c']);
  sigil(c, x, y, r);
  emblem(c, x, y, 30, '#e9c17d');
  diamond(c, x, y, 6, 15, p.hp <= 2 ? '#ff5d5a' : '#fbd69a', '#633419');
  text(c, p.hp + ' / ' + p.maxHp, a + hpWidth + 34, 69, 24, cream, 'Barlow', 1.4, 'left');
  if (p.hp < 3 && p.ward === 0) halo(c, x, y, 132, 93, '#ff3028', 0.21 + 0.23 * wave(g.time * 7));
}

function center(c, g) {
  const x = W / 2,
    boss = g.boss;
  const fx = gradient(
    c,
    x - 399,
    51,
    x + 399,
    51,
    '#05080d00',
    '#0a0a0caa',
    '#07080ac4',
    '#0a0a0caa',
    '#05080d00'
  );
  c.fillStyle = fx;
  c.fillRect(x - 398, 0, 796, boss ? 110 : 97);
  if (boss) {
    const end = 321,
      w = 2 * end;
    const name = foes[boss.type].name.toUpperCase();
    const title = g.endless ? '∞  ' + g.endless.round + '    ·    ' + name : name;
    text(c, title, x, 38, 27, cream, 'Cinzel', 3);
    const y = 79;
    path(
      c,
      [
        [x - end - 12, y],
        [x - end, y - 9],
        [x + end, y - 9],
        [x + end + 12, y],
        [x + end, y + 9],
        [x - end, y + 9],
      ],
      '#130c11',
      '#dfb778',
      1.55
    );
    const d = w * clamp(boss.hp / boss.maxHp);
    if (d > 0) {
      c.fillStyle =
        boss.breaking > 0 ? '#ffe4a4' : gradient(c, 0, y - 8, 0, y + 8, '#ffb177', '#cc312d', '#781323');
      c.fillRect(x - end, y - 6, d, 12);
    }
    for (const j of [0.34, 0.67]) diamond(c, x - end + w * j, y, 4, 11, '#240b0f', '#fbd89b', 1.2);
    for (const j of [-1, 1]) diamond(c, x + (end + 12) * j, y, 6, 9, '#e4b878', '#48281b');
  } else {
    const place = g.endless ? 'ENDLESS ' + g.endless.round : '0' + g.depth;
    text(c, place + '    /    ' + g.room.name.toUpperCase(), x, 35, 23, cream, 'Cinzel', 3.3);
    const n = g.waves.length;
    for (let i = 0; i < n; i++) {
      const v = x + (i - (n - 1) / 2) * 31;
      if (i === g.wave - 1) diamond(c, v, 72, 10, 10, null, '#ffdb96', 1.4);
      diamond(c, v, 72, 6, 6, i < g.wave ? gold : '#2b241e', gold, 1.25);
    }
    for (const i of [-1, 1])
      stroke(
        c,
        x + i * (n * 15 + 8),
        72,
        x + i * 168,
        72,
        gradient(c, x, 72, x + i * 168, 72, gold, '#dfbb7a00'),
        1.3
      );
  }
}
function keycap(c, key, x, y, w = 36) {
  path(
    c,
    [
      [x - w * 0.5, y - 14],
      [x + w * 0.5, y - 14],
      [x + w * 0.5, y + 11],
      [x + w * 0.5 - 4, y + 15],
      [x - w * 0.5, y + 15],
    ],
    '#0e1016f2',
    '#c4af89',
    1.42
  );
  text(c, key, x, y, 18, cream, 'Barlow', 1);
}
function abilities(c, g, images, settings) {
  const p = g.player,
    t = g.time;
  const x = 99,
    y = 982;
  glow(c, 92, 1030, 496, 151, '#03080a', 0.939, true);
  const current = spells[g.weapon.id];
  const other = p.arsenal[1 - p.armed].id;
  const readyToSwap = p.chargedSlot === 1 - p.armed;
  const active = p.chargedSlot === p.armed;
  const nextColor = spells[other].color;
  sigil(c, x + 82, y + 11, 41);
  // Trace the charge around the second spell's diamond, clockwise from its tip.
  const pts = [
    [0, -44],
    [44, 0],
    [0, 44],
    [-44, 0],
    [0, -44],
  ];
  for (let k = 0; k < 4; k++) {
    const amount = clamp(p.refrain * 4 - k);
    const [x0, y0] = pts[k],
      [x1, y1] = pts[k + 1];
    const ax = x + 82 + x0,
      ay = y + 11 + y0;
    if (amount > 0) stroke(c, ax, ay, ax + (x1 - x0) * amount, ay + (y1 - y0) * amount, nextColor, 3.7);
  }
  if (readyToSwap) {
    halo(c, x + 82, y + 11, 91, 91, nextColor, 0.582 + 0.19 * Math.cos(t * 5));
    flare(c, x + 82, y - 33, 22, nextColor, 0.91);
  }
  icon(c, images, other, x + 82, y + 12, 61);
  sigil(c, x, y, 68);
  halo(c, x, y, 53, 52, current.color, 0.211);
  icon(c, images, g.weapon.id, x, y, 111);
  text(c, current.name, x + 134, y - 4, 29, cream, 'Cinzel', 0.6, 'left');
  const key = settings.pad ? 'Y' : settings.touch ? 'TAP' : 'Q';
  keycap(c, key, x + 84, y + 48, settings.touch ? 55 : 33);
  text(c, 'RANK  ' + rankName[g.weapon.level], x + 136, y + 31, 17, current.color, 'Barlow', 2.8, 'left');
  if (readyToSwap || active) {
    text(
      c,
      active ? 'EMPOWERED' : 'SWAP NOW',
      x + 235,
      y + 31,
      17,
      active ? current.color : nextColor,
      'Barlow',
      2.11,
      'left'
    );
  }
  const b = 1811,
    m = 985;
  const ready = p.charge === 100;
  glow(c, b, m, 331, 164, '#010309', 0.982, true);
  oval(c, b, m, 65, 65, '#090b0fef', ready ? gold : '#887a69', 1.7);
  oval(c, b, m, 57, 57, '#13191df1', '#654c32', 3);
  oval(
    c,
    b,
    m,
    57,
    57,
    null,
    ready ? '#ffe29d' : '#caa25a',
    5,
    -Math.PI / 2,
    -Math.PI / 2 + (TAU * p.charge) / 100
  );
  for (const side of [-1, 1]) diamond(c, b + side * 63, m, 8, 5, gold, '#412f18');
  icon(c, images, 6, b, m - 4, 106);
  if (ready) {
    halo(c, b, m, 104, 99, '#ffac36', 0.23 + 0.231 * wave(t * 3));
    flare(c, b, m - 56, 32, gold, 0.71);
  } else {
    oval(c, b, m, 52, 52, '#04071286');
    text(c, Math.floor(p.charge) + '%', b, m - 3, 24, cream);
  }
  const d = settings.touch ? 1631 : 1666;
  oval(c, d, m, 47, 47, '#0c1115ed', '#c19967', 1.8);
  oval(c, d, m, 41, 41, null, '#685547', 1.45);
  for (let j = 0; j < g.dashMax; j++) {
    const a = -Math.PI / 2 + (j * TAU) / g.dashMax;
    const k = j < p.charges ? 1 : j === p.charges ? 1 - p.dodgeCd / 1.18 : 0;
    if (k > 0)
      oval(
        c,
        d,
        m,
        42,
        42,
        null,
        cyan,
        3.7,
        a + 0.026,
        a + 0.026 + Math.max(0, (TAU / g.dashMax) * k - 0.05)
      );
  }
  c.globalAlpha = p.charges > 0 ? 1 : 0.34;
  for (let j = -1; j < 2; j++) {
    const xx = d + j * 14;
    path(
      c,
      [
        [xx - 9, m - 22],
        [xx + 9, m - 4],
        [xx - 9, m + 14],
        [xx - 2, m - 4],
      ],
      j === 1 ? cream : cyan
    );
  }
  c.globalAlpha = 1;
  if (!settings.touch) {
    keycap(c, settings.pad ? 'B' : 'E', b, m + 52, 40);
    keycap(c, settings.pad ? 'A' : 'SPACE', d, m + 43, settings.pad ? 34 : 87);
  }
}

function hint(c, g, settings) {
  let label = '',
    details = [];
  if (g.state === 'gates')
    label = settings.touch
      ? 'TAP A GATE TO CONTINUE'
      : settings.pad
        ? 'WALK INTO A GATE OR USE THE D-PAD'
        : 'ENTER A GATE   ·   CLICK OR PRESS ITS NUMBER';
  else if (!settings.touch && settings.hints && g.state === 'play' && g.depth === 1) {
    details = settings.pad
      ? [
          ['LS', 'Move'],
          ['RS', 'Cast'],
          ['A', 'Dash'],
          ['B', 'Bell'],
          ['Y', 'Swap'],
        ]
      : [
          ['WASD', 'Move'],
          ['LMB', 'Cast'],
          ['J', 'Auto'],
          ['SPACE', 'Dash'],
          ['E', 'Reflect'],
          ['Q', 'Swap'],
        ];
  } else if (settings.touch && g.state === 'play' && settings.hints && g.depth === 1 && g.roomTime < 7) {
    label = 'LEFT THUMB TO MOVE   ·   RIGHT THUMB TO AIM & CAST';
  } else if (g.state === 'play' && settings.hints && g.depth === 2 && g.roomTime < 5) {
    label = 'RING THE BELL TO TURN ENEMY SHOTS AGAINST THEM';
  }
  if (!label && !details.length) return;
  const y = 1029;
  c.fillStyle = gradient(
    c,
    471,
    y,
    1449,
    y,
    '#070a0e00',
    '#04070aca',
    '#04070adc',
    '#04070aca',
    '#070a0e00'
  );
  c.fillRect(471, y - 29, 978, 58);
  if (label) text(c, label, 960, y, 20, cream, 'Barlow', 2.7);
  for (let i = 0; i < details.length; i++) {
    const [key, what] = details[i];
    const x = 960 - 78 * details.length + i * 156 + 33,
      w = key.length * 14 + 20;
    keycap(c, key, x + 27, y, w);
    text(c, what, x + 39 + w / 2, y, 21, cream, 'Barlow', 0.3, 'left');
  }
}
function banner(c, g, fx) {
  const t = g.roomTime;
  const clear = g.state === 'clear';
  if ((!clear && t < 1.784) || (clear && g.stateTime > 0.23)) {
    const time = clear ? g.stateTime - 0.23 : t;
    const a = clamp(Math.min(time * 5.26, ((clear ? (g.bossRoom ? 2.03 : 0.94) : 1.781) - time) * 2.69));
    const h = clear ? 506 : 473;
    c.globalAlpha = a;
    glow(c, 960, h, 678, 163, '#010607', 0.81, true);
    const label = clear
      ? g.depth === 9 && !g.endless
        ? 'Dawn breaks'
        : g.bossRoom
          ? 'Guardian fallen'
          : 'Chamber clear'
      : g.room.name;
    const sub = clear
      ? '✦'
      : g.endless
        ? 'ENDLESS VIGIL    ·    ' + g.endless.round
        : g.blessing && g.blessing !== 'boss'
          ? blessings[g.blessing].name.toUpperCase() +
            '    ·    ' +
            blessings[g.blessing].tip.toUpperCase()
          : 'CHAMBER  0' + g.depth + '    /    09';
    if (clear) ornament(c, 960, h - 36, 168);
    else text(c, sub, 960, h - 37, 20, gold, 'Barlow', 4.7);
    text(c, label, 960, h + 26, 54, cream, 'Cinzel', 3 + ease(time) * 3);
    c.globalAlpha = 1;
  } else if (fx.toast && g.state === 'play') {
    const m = fx.toast;
    c.globalAlpha = clamp(Math.min((m.life - m.time) * 4, m.time * 7));
    glow(c, 960, 922, 269, 43, '#000306', 0.77, true);
    text(c, m.label, 960, 922, 22, m.color, 'Barlow', 4.7);
    c.globalAlpha = 1;
  }
}
export function hud(c, g, images, fx, settings) {
  const p = g.player;
  for (const side of [-1, 1]) {
    c.fillStyle = gradient(
      c,
      0,
      side === 1 ? H : 0,
      0,
      side === 1 ? H - 141 : 141,
      '#000408ab',
      '#01040700'
    );
    c.fillRect(0, side === 1 ? H - 141 : 0, W, 141);
  }
  shield(c, g);
  center(c, g);
  glow(c, 1811, 61, 324, 119, '#020608', 0.822, true);
  icon(c, images, 8, 1652, 66, 64);
  text(c, p.gold, 1689, 67, 30, cream, 'Barlow', 1.31, 'left');
  diamond(c, 1839, 69, 37, 37, '#0e1219c2', gold, 1.43);
  for (const s of [-1, 1]) stroke(c, 1839 + s * 5, 59, 1839 + s * 5, 79, cream, 4.55);
  abilities(c, g, images, settings);
  hint(c, g, settings);
  banner(c, g, fx);
  if (settings.touch && settings.sticks) {
    for (const s of settings.sticks) {
      oval(c, s.x, s.y, 103, 103, '#08121c59', '#ffedcaa8', 2.75);
      oval(c, s.x + s.dx * 83, s.y + s.dy * 83, 43, 43, '#ffffff4c', '#fff6deee', 2.1);
    }
  }
  if (settings.cursor && !settings.touch && g.state === 'play') {
    const { x, y } = settings.cursor;
    const color = spells[g.weapon.id].color;
    oval(c, x, y, 13, 13, null, '#061019ee', 4);
    oval(c, x, y, 13, 13, null, cream, 1.9);
    for (let j = 0; j < 4; j++) {
      const a = (j * TAU) / 4,
        dx = Math.cos(a),
        dy = Math.sin(a);
      stroke(c, x + dx * 10, y + dy * 10, x + dx * 23, y + dy * 23, '#071222', 4.36);
      stroke(c, x + dx * 10, y + dy * 10, x + dx * 23, y + dy * 23, color, 2.33);
    }
    diamond(c, x, y, 3.6, 3.6, cream, '#020508');
  }
}
