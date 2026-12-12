// Optional epilogue after a full victory. The original nine chambers and
// clear time stay intact. Only the next guardian and its conditions change.
import { modes } from './data.js';
import { polar } from './math.js';

export const blessings = [
  {
    id: 'fervor',
    name: 'Fervor',
    icon: 1,
    description: 'Deal 30% more damage until the next guardian falls.',
  },
  { id: 'rest', name: 'Respite', icon: 14, description: 'Restore three hearts before the next fight.' },
  {
    id: 'shelter',
    name: 'Shelter',
    icon: 9,
    description: 'Gain three extra ward segments for the next fight.',
  },
];
export const curses = {
  tremor: {
    name: 'Aftershock',
    description: 'The guardian sends out extra shockwaves. Dash through the rings.',
  },
  stars: {
    name: 'Falling stars',
    description: 'The sky marks your path with burning circles. Keep moving.',
  },
  chorus: {
    name: 'Reinforcements',
    description: 'The guardian summons extra members of the Choir. Clear them quickly.',
  },
};
export const changeCost = 100;
// Each trio raises the cost of a mistake. Even the deepest round has
// bounded damage and readable attack speeds.
export const impact = (round) => 1 + Math.min(4, Math.floor((Math.max(1, round) - 1) / 3));

export function nextRite(g) {
  const e = g.endless;
  if (!e.queue.length) {
    e.queue = g.loot.shuffle(['foundry', 'ice', 'spire']);
    if (e.queue[0] === g.area) e.queue.push(e.queue.shift());
  }
  e.next = e.queue.shift();
  e.curse = g.loot.pick(Object.keys(curses).filter((id) => id !== e.curse));
  e.attack = g.loot.index(6);
  g.change('rite');
}

export function changeCurse(g) {
  if (g.state !== 'rite' || !g.endless || g.player.gold < changeCost) return false;
  g.player.gold -= changeCost;
  const e = g.endless;
  e.curse = g.loot.pick(Object.keys(curses).filter((id) => id !== e.curse));
  g.emit('roll', g.player);
  return true;
}

export function scales(g) {
  const original = modes[g.mode],
    e = g.endless;
  if (!e) return original;
  // A fully equipped keeper returns to the first arenas. Bring all three
  // guardians up to the Saint's level, then ramp speed toward a legible limit.
  const multiplier = { foundry: 2.54, ice: 1.56, spire: 1.123 }[g.area];
  return {
    ...original,
    life: original.life * multiplier * (1 + 0.092 * e.round),
    speed: original.speed * (1.027 + 0.356 * (1 - Math.exp(-e.round * 0.127))),
  };
}

export function endure(g, i) {
  if (g.state !== 'rite' || !g.endless || !blessings[i]) return false;
  const e = g.endless;
  const boon = blessings[i].id;
  if (boon === 'rest') {
    if (g.player.hp >= g.player.maxHp) return false;
    g.heal(3);
  }
  e.boon = boon;
  e.round = e.won + 1;
  g.enter(e.next, 'boss');
  return true;
}

export function pressure(g, dt) {
  const e = g.endless,
    boss = g.boss;
  if (!boss || boss.spawn > 0) return;
  g.omen -= dt * g.difficulty.speed;
  if (g.omen > 0) return;
  const scale = Math.max(0.521, 1 - e.round * 0.043);
  switch (e.curse) {
    case 'tremor':
      g.shock(boss, 1580, 344 + Math.min(105, 6 * e.round), 0.46);
      g.omen = 5.187 * scale;
      break;
    case 'stars': {
      const a = g.rng.range(-Math.PI, Math.PI);
      g.mark(g.player, 115, 1.22, 'sun');
      for (const side of [-1, 1]) g.mark(polar(g.player, a, 213 * side), 101, 1.36, 'violet');
      g.omen = 4.171 * scale;
      break;
    }
    case 'chorus':
      if (g.enemies.length < 6) g.spawn(g.rng.pick(['cantor', 'lens', 'moth', 'warden']), e.round > 6);
      g.omen = 5.072 * scale;
      break;
  }
}
