import { Run } from '../src/game.js';
import { STEP } from '../src/data.js';
import { Pilot } from './pilot.mjs';
const count = Number(process.argv[2] || 6),
  mode = process.argv[3] || 'vigil',
  skill = Number(process.argv[4] || 0.86);
for (let j = 0; j < count; j++) {
  const seed = 'CHIME' + j;
  const g = new Run({ seed, mode, kit: Math.floor(j / 2) % 3 });
  const ai = new Pilot(skill, j);
  let last = 0,
    record = [];
  for (let i = 0; i < 120 * 900; i++) {
    if (['victory', 'defeat'].includes(g.state)) break;
    if (g.roomTime > 163) {
      console.log(
        'Timeout',
        g.area,
        JSON.stringify(g.player),
        g.enemies.map((e) => [e.type, e.x, e.y, e.hp])
      );
      break;
    }
    if (g.state === 'offer' && !record[g.depth - 1]) {
      record.push(Math.round(g.time - last));
      last = g.time;
    }
    if (!g.playing || g.state === 'gates') ai.decide(g);
    else g.step(STEP, ai.read(g));
  }
  console.log(
    seed,
    mode,
    g.state,
    g.depth,
    'time',
    Math.round(g.time),
    'hp',
    g.player.hp,
    'hits',
    g.hits,
    'reflected',
    g.caught,
    'room durations',
    record.join(','),
    'loot',
    g.player.relics.join('/')
  );
}
