import { W, H, spells, foes, rooms, rankName, modes, kits, itemById, relics } from './data.js';
import { blessings as boons, curses, changeCost, impact } from './endless.js';
import { reveals } from './reveals.js';
import { atlases } from './atlases.js';
import { artURL } from './assets.js';
import { atmosphere, lightning } from './scenery.js';
import { gradient, vignette, halo, flare, wave } from './ink.js';

const signs = {
  play: '<circle cx="12" cy="12" r="10" stroke-width=".8"/><path d="M10 7.6 16 12l-6 4.4Z" stroke-width=".6" fill="currentColor"/>',
  mute: '<path d="M11 5 6 9H3v6h3l5 4Z M16 9l6 6m0-6-6 6"/>',
  sound: '<path d="M11 5 6 9H3v6h3l5 4Z M15.8 8.2a5.7 5.7 0 010 7.6M18.7 5.2a9.6 9.6 0 010 13.6"/>',
  full: '<path d="M3 9V4h6m6 0h6v5M3 15v5h6m6 0h6v-5"/>',
  exit: '<path d="M9 4v5H3m18 0h-6V4m0 16v-5h6M3 15h6v5"/>',
  left: '<path d="M15 4 7 12l8 8"/>',
  right: '<path d="m9 4 8 8-8 8"/>',
  gear: '<circle cx="12" cy="12" r="3.1"/><path d="M10 2h4l1 3 2 1 3-1 2 4-3 2v2l3 2-2 4-3-1-2 1-1 3h-4l-1-3-2-1-3 1-2-4 3-2v-2L2 9l2-4 3 1 2-1Z"/>',
  roll: '<path d="M4 7h11l-3-4 M20 17H9l3 4 M4 7v10h2 M20 17V7h-2"/>',
};
const sign = (name) =>
  '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
  signs[name] +
  '</svg>';
const seal = '<div class="seal"></div>';
const rule = '<div class="rule"></div>';
const mark = '<div class="markline">' + seal + '</div>';
const smallMark = '<span class="tiny"></span>';
export const timeLabel = (t) =>
  String(Math.floor(t / 60)).padStart(2, '0') + ':' + String(Math.floor(t % 60)).padStart(2, '0');
export const safeSeed = (s) =>
  String(s)
    .toUpperCase()
    .replace(/[^A-Z0-9-]/g, '')
    .slice(0, 12);
const action = (cmd, label, cls = 'minor', disabled = false, attrs = '') =>
  `<button type="button" class="${cls}" data-act="${cmd}" ${disabled ? 'disabled' : ''} ${attrs}>${label}</button>`;
const back = action('back', sign('left') + ' Back', 'back');
const head = (k, t, adorn = true) =>
  `<div class="heading"><div class="eyebrow">${k}</div><h2>${t}</h2>${adorn ? rule : ''}</div>`;
const scene = (cls, content) => `<div class="scene ${cls}">${content}</div>`;
const rowButtons = (data, index, cmd) =>
  '<div class="tabbar">' +
  data
    .map(([key, label]) =>
      action(
        cmd + ':' + key,
        label,
        key === index ? 'active' : '',
        false,
        `aria-pressed="${key === index}"`
      )
    )
    .join('') +
  '</div>';
const icon = (i, w = 112) =>
  `<span class="gameicon" aria-hidden="true" style="background-position:${(i % 6) * 20}% ${(Math.floor(i / 6) * 100) / 3}%;width:${w}px;height:${w}px"></span>`;
const unit = (key) => {
  const [n, m] = atlases[key];
  return `<span aria-hidden="true" class="unit" style="background-image:url('${artURL(key)}');background-size:${n * 100}% ${m * 100}%"></span>`;
};
const stat = (label, num) => `<div class="stat"><b>${num}</b><span class="note">${label}</span></div>`;
const stats = (records) => `<div class="stats">${records.map((a) => stat(...a)).join('')}</div>`;
const tray = (items) =>
  `<div class="tray">${items.map((id) => action('inspect:' + id, icon(itemById[id].icon, 62), '', false, `aria-label="${itemById[id].name}" title="${itemById[id].text}"`)).join('')}</div>`;

export function titleArt(c, images, t, settings) {
  const im = images.vesper;
  const w = (H * im.width) / im.height,
    x = (W - w) * 0.511;
  c.drawImage(im, x, 0, w, H);
  c.fillStyle = gradient(c, 0, 0, W * 0.56, 0, '#00080e42', '#03080d26', '#02070a18', '#04090d00');
  c.fillRect(0, 0, W * 0.56, H);
  atmosphere(c, t, 'rain', settings.lite, true);
  if (settings.flash) lightning(c, t, true);
  const s = H / im.height;
  halo(c, x + 1263 * s, 258 * s, 97, 19, '#56c5ff', 0.321 + 0.179 * wave(t * 1.87));
  halo(c, x + 1128 * s, 749 * s, 133, 119, '#ff922d', 0.273 + 0.15 * wave(t * 3.4));
  flare(c, x + 1129 * s, 750 * s, 41, '#ffb94a', 0.39 + 0.095 * Math.sin(t * 14));
  vignette(c, 0.57);
  c.fillStyle = gradient(c, 0, H * 0.73, 0, H, '#01080e00', '#02090e5e');
  c.fillRect(0, H * 0.73, W, H * 0.27);
}

function tools(s) {
  return (
    '<div class="tools">' +
    action(
      'mute',
      sign(s.mute ? 'mute' : 'sound'),
      '',
      false,
      'aria-label="' + (s.mute ? 'Unmute' : 'Mute') + '" title="Sound  ·  M"'
    ) +
    (document.fullscreenEnabled
      ? action(
          'fullscreen',
          sign(document.fullscreenElement ? 'exit' : 'full'),
          '',
          false,
          'aria-label="Toggle fullscreen" title="Fullscreen  ·  F"'
        )
      : '') +
    '</div>'
  );
}
function title(a) {
  const current = a.saved;
  return `<div class="title ${current ? 'continue' : ''}">${mark}
    <h1><b>B</b>ellwor<b>n</b></h1>${rule}
    <p class="motto">Silence the Drowned Choir.</p>
    <div class="choicegroup">
    ${action(current ? 'continue' : 'begin', (current ? 'Continue' : 'Begin descent') + '<span></span>', 'primary')}
    ${current ? action('begin', 'New descent') : ''}
    ${action('guide', 'Field guide')}
    ${action('options', 'Settings')}
    </div>
    ${action('setup', sign('left') + modes[a.settings.mode].name + smallMark + kits[a.settings.kit].name + sign('right'), 'setup', false, 'title="Choose challenge, starting spells and seed"')}
  </div>${tools(a.settings)}
    ${a.films ? action('movie:prologue', sign('play') + 'Watch prologue', 'prologue') : ''}
    ${a.canSave ? '' : '<p class="temporary">Temporary save · Keep this tab open</p>'}`;
}
function setup(a) {
  const { mode, kit } = a.settings;
  return scene(
    'loadout',
    back +
      head('PREPARE THE DESCENT', 'Take your vows') +
      `<div class="choose">${rowButtons(
        Object.entries(modes).map(([k, m]) => [k, m.name]),
        mode,
        'mode'
      )}
       <em>${modes[mode].detail}</em></div>
    <div class="cardrow">${kits
      .map((o, i) =>
        action(
          'kit:' + i,
          `
      <div>${o.ids.map((j) => icon(j, 122)).join('')}</div><h3>${o.name}</h3>
      <p>${o.test(a.profile) ? o.ids.map((j) => spells[j].name).join('  +  ') : o.rule + ' to unlock'}</p>`,
          'card ' + (i === kit ? 'current' : ''),
          !o.test(a.profile),
          'aria-pressed="' + (i === kit) + '"'
        )
      )
      .join('')}</div>
    <div class="seed"><label>Run seed <input id="seed" value="${safeSeed(a.seed)}" maxlength="12" autocapitalize="characters" autocomplete="off" placeholder="RANDOM" spellcheck="false"></label>
      ${action('daily', 'Daily', '')}${action('resetSeed', 'Random', '')}</div>
    <div class="nav">${action('begin', 'Begin descent', 'primary')}</div>`
  );
}
function settings(a) {
  const s = a.settings;
  const toggle = (label, id) =>
    action(
      'toggle:' + id,
      `<span>${label}</span><span class="value">${s[id] ? 'On' : 'Off'}<i class="dot ${s[id] ? 'on' : ''}"></i></span>`,
      'row',
      false,
      'aria-pressed="' + !!s[id] + '"'
    );
  const slider = (label, id) =>
    `<label class="row">${label}<span class="value"><input type="range" value="${Math.round(s[id] * 100)}" data-range="${id}" min="0" max="100" style="--amount:${s[id] * 100}%"><output style="width:55px">${Math.round(s[id] * 100)}</output></span></label>`;
  return scene(
    'options',
    back +
      head('BELLWORN', 'Settings') +
      `<div class="settings">
    ${slider('Music', 'music')}${slider('Sound effects', 'sound')}${slider('Camera shake', 'shake')}
    ${toggle('Lightning & screen flashes', 'flash')}${toggle('Damage numbers', 'numbers')}
    ${toggle('Aim assistance', 'assist')}${toggle('Control hints', 'hints')}${toggle('Guardian films on first encounter', 'cinema')}${toggle('Performance mode', 'lite')}
  </div><div class="nav">${action('mute', sign(s.mute ? 'mute' : 'sound') + (s.mute ? 'Unmute' : 'Mute'), 'secondary')}${action('back', 'Done', 'primary')}</div>`
  );
}
const controls = {
  keys: [
    ['Move', 'W A S D'],
    ['Aim & cast', 'Hold left click'],
    ['Auto-aim & cast', 'Hold J'],
    ['Directional cast', 'Arrow keys'],
    ['Dash', 'Space / Shift'],
    ['Reflect with bell', 'E / Right click'],
    ['Swap spell', 'Q / Scroll wheel'],
    ['Pause', 'Esc / P'],
  ],
  pad: [
    ['Move', 'Left stick'],
    ['Aim & cast', 'Right stick'],
    ['Auto-aim & cast', 'RT'],
    ['Dash', 'A / LT'],
    ['Reflect with bell', 'B / RB'],
    ['Swap spell', 'Y / LB'],
    ['Menus', 'D-pad  ·  A  ·  B'],
    ['Pause', 'Start'],
  ],
  touch: [
    ['Move', 'Drag on the left'],
    ['Aim & cast', 'Drag on the right'],
    ['Auto-aim & cast', 'Hold still on right'],
    ['Dash', 'Tap the chevrons'],
    ['Reflect', 'Tap the bell'],
    ['Swap spell', 'Tap a spell'],
    ['Pause', 'Tap Ⅱ'],
    ['Choose a path', 'Tap a gate'],
  ],
};
function guide(a) {
  const { tab, page } = a;
  const tabs = rowButtons(
    [
      ['play', 'Controls'],
      ['spells', 'Spells'],
      ['relics', 'Relics'],
      ['foes', 'Choir'],
      ['record', 'Records'],
    ],
    tab,
    'tab'
  );
  let body = '',
    pages = 1;
  if (tab === 'play')
    body = `<div class="columns"><div class="panel">
    ${controls[a.scheme].map(([label, button]) => `<div class="row"><span>${label}</span><b>${button}</b></div>`).join('')}
    </div><div class="copy">
      <h3>Hold back the tide</h3>
      <p>Climb nine chambers and silence three guardians. Fall, and you begin anew.</p>
      <p><strong>Cast</strong> without limit. Dash through danger. Red is health. Your blue ward absorbs hits and recovers after a few safe seconds.</p>
      <p><strong>Swap spells</strong> when the smaller diamond fills. Your next cast becomes a powerful Refrain.</p>
      <p><strong>Ring the bell</strong> when its circle is gold. Reflect shots and clear hazards. Deal damage to recharge it faster.</p>
      <p><strong>Shatter</strong> red crystals to blast enemies. Break urns for obols to spend on rerolls and sanctuary gifts.</p>
    </div></div>`;
  if (tab === 'spells' || tab === 'relics' || tab === 'foes') {
    const list = tab === 'spells' ? spells : tab === 'relics' ? relics : Object.entries(foes);
    pages = Math.ceil(list.length / 6);
    body =
      '<div class="list">' +
      list
        .slice(page * 6, page * 6 + 6)
        .map((o, i) => {
          const creature = tab === 'foes',
            q = creature ? o[1] : o;
          const art = creature ? unit(o[0]) : icon(q.icon ?? i, 118);
          const replay =
            a.films && creature && q.boss && a.profile.encounters[o[0]]
              ? action(
                  'movie:' + o[0],
                  'Replay ' + sign('right'),
                  'replay',
                  false,
                  'aria-label="Replay ' + q.name + ' film"'
                )
              : '';
          const found =
            tab === 'relics' && a.profile.discovered[q.id] ? '<span class="found">Found</span>' : '';
          return `<div class="entry">${art}<div><h3>${q.name} ${found}${replay}</h3><p>${q.text || q.tip}</p>${q.refrain ? '<p class="refrain">Refrain · ' + q.refrain + '</p>' : ''}</div></div>`;
        })
        .join('') +
      '</div>';
  }
  if (tab === 'record') {
    const p = a.profile;
    body = `<div class="record">${mark}
      ${stats([
        ['Runs', p.runs],
        ['Victories', p.wins],
        ['Deepest room', p.best],
        ['Slain', p.kills],
        ['Reflections', p.caught],
      ])}
      <em>${p.bestTime ? 'Fastest ascent  ·  ' + timeLabel(p.bestTime) : 'The cathedral remembers every descent.'}</em>
      ${p.wins ? '<div class="info">Endless Vigil  ·  Best streak   ' + (p.streak || 0) + (p.streak === 1 ? ' guardian' : ' guardians') + '</div>' : ''}
    <div class="info">${Object.keys(p.discovered).length} / 18 relics found ${smallMark} ${kits.filter((k) => k.test(p)).length} / 3 vows unlocked</div>
    </div>`;
  }
  const pager =
    tab === 'play'
      ? rowButtons(
          [
            ['keys', 'Keyboard'],
            ['pad', 'Controller'],
            ['touch', 'Touch'],
          ],
          a.scheme,
          'scheme'
        )
      : pages === 1
        ? '<div class="pager"></div>'
        : `<div class="pager nav">${action('page:-1', sign('left'), 'pagebutton', page === 0, 'aria-label="Previous page"')}
      <span class="info">${page + 1} / ${pages}</span>${action('page:1', sign('right'), 'pagebutton', page >= pages - 1, 'aria-label="Next page"')}</div>`;
  return scene(
    'guide',
    back +
      head('THE KEEPER’S ARCHIVE', 'Field guide', false) +
      tabs +
      `<div class="body">${body}</div>` +
      pager
  );
}

const review = action('pause', '<span class="tiny"></span>View build', 'review');
function offer(a, shop = false) {
  const g = a.game,
    p = g.player;
  const cards = (shop ? g.shop : g.offers)
    .map((o, i) => {
      const isSpell = o.kind === 'spell',
        s = isSpell
          ? spells[o.id]
          : o.kind === 'heal'
            ? { name: 'Spring Water', icon: 7, text: 'Heal up to three lost hearts.' }
            : itemById[o.id];
      const existing = isSpell && p.arsenal.find((w) => w.id === o.id);
      const note = existing
        ? 'Upgrade  ·  Rank ' + rankName[existing.level + 1]
        : isSpell
          ? 'New spell'
          : o.kind === 'heal'
            ? 'Restoration'
            : s.rare
              ? 'Sacred relic'
              : 'Relic';
      const failed = shop && (o.sold || o.price > p.gold || (o.kind === 'heal' && p.hp >= p.maxHp));
      const cost = o.sold
        ? 'Taken'
        : o.kind === 'heal' && p.hp === p.maxHp
          ? 'Full health'
          : icon(8, 45) + o.price;
      const info = existing ? '+32% base damage' : isSpell ? 'Replaces ' + spells[g.weapon.id].name : '';
      return action(
        (shop ? 'buy:' : 'take:') + i,
        `
      <span class="shortcut">${i + 1}</span><span class="eyebrow">${note}</span>
      <div class="iconback">${icon(isSpell ? o.id : s.icon, 196)}</div>
      <h3>${s.name}</h3>${rule}<p>${s.text}</p>
      ${shop ? '<div class="price">' + cost + '</div>' : info ? '<span class="last">' + info + '</span>' : ''}`,
        'card ' + (isSpell ? 'spell' : s.rare ? 'rare' : ''),
        failed
      );
    })
    .join('');
  const title = shop ? 'The sanctuary' : g.gifts > 1 ? 'Choose two gifts' : 'Choose a gift';
  const label = shop
    ? 'Guardian fallen    ·    Two hearts restored'
    : g.blessing === 'cursed'
      ? 'Trial complete  ·  ' + g.gifts + ' remaining'
      : 'Chamber  0' + g.depth + '  cleared';
  const navigation = shop
    ? action('leave', 'Continue', 'primary')
    : action('roll', 'Reroll ' + icon(8, 43) + g.fee, 'secondary', p.gold < g.fee) +
      action(
        'switch',
        a.controls.touch ? 'Swap slot' : (a.controls.pad ? 'Y' : 'Q') + '  ·  Swap slot',
        'minor'
      ) +
      action('take:-1', p.hp < p.maxHp ? 'Heal instead  +3' : 'Take 24 obols', 'secondary');
  return scene(
    'offer',
    head(label, title, false) +
      `
    <div class="info">${icon(8, 46)}${p.gold} obols <i class="sep"></i> ${p.hp} / ${p.maxHp} Health
      <i class="sep"></i> ${icon(g.weapon.id, 49)}${spells[g.weapon.id].name} ${rankName[g.weapon.level]}</div>
    <div class="cardrow">${cards}</div>
    <div class="nav">${navigation}</div>`
  );
}
function pause(a) {
  const g = a.game,
    p = g.player;
  const arms = p.arsenal
    .map((w, i) =>
      action(
        'inspectSpell:' + w.id,
        `${icon(w.id, 60)}${spells[w.id].name} ${rankName[w.level]}<span class="slot">${i === p.armed ? 'Active' : 'Reserve'}</span>`,
        'info spellslot' + (a.inspected === w.id ? ' selected' : '')
      )
    )
    .join('');
  const selection = Number.isInteger(a.inspected) ? spells[a.inspected] : itemById[a.inspected];
  const reviewTitle = g.playing ? 'Paused' : 'Your build';
  const resume =
    { offer: 'Back to gifts', shop: 'Back to shop', rite: 'Back to vigil' }[g.state] || 'Resume';
  const details = selection
    ? `<h3>${selection.name}</h3><p>${selection.text}</p>
      ${selection.refrain ? '<p class="refrain">Refrain · ' + selection.refrain + '</p>' : ''}`
    : '<em>Select a spell or relic to inspect it.</em>';
  const next = g.state === 'rite';
  const round = next ? g.endless.won + 1 : g.endless?.round;
  const arena = next ? rooms[g.endless.next] : g.room;
  const location = g.endless
    ? 'Endless Vigil ' + round + '   ·   Hit damage ×' + impact(round)
    : 'Chamber  0' + g.depth;
  return (
    scene(
      'pause',
      head(arena.name + '   ·   ' + location, reviewTitle) +
        `
    <div class="columns">
      <div class="choicegroup">
        ${action('unpause', resume, 'primary')}
        ${action('guide', 'Field guide')}${action('options', 'Settings')}
        ${action('quit', a.canSave ? 'Save & leave' : 'Return to title')}
      </div>
      <div class="record">${arms}${rule}
        ${tray(p.relics)}
        <div class="details" aria-live="polite">${details}</div>
        <div class="info">${icon(8, 49)}${p.gold} Obols ${smallMark} ${g.kills} slain</div>
      </div>
    </div>
    <span class="note">${modes[g.mode].name}   ·   Seed ${safeSeed(g.seed)}   ·   ${timeLabel(g.time)}</span>`
    ) + tools(a.settings)
  );
}
function outcome(a, won) {
  const g = a.game;
  const streak = g.endless?.won;
  const caption = g.endless
    ? 'Endless Vigil   ·   ' + g.room.name
    : won
      ? 'The Choir is silent'
      : 'Fallen in ' + g.room.name;
  const line = g.endless
    ? 'Daybreak is yours. The cathedral remembers your vigil.'
    : won
      ? 'For the first time in a thousand years, the sea recedes.'
      : 'The bell waits for another keeper.';
  const first = g.endless ? ['Guardians', streak] : ['Chamber', g.depth + ' / 9'];
  const extra = won ? action('endless', 'Endless Vigil', 'primary') : '';
  return scene(
    'outcome ' + (won ? 'ending' : ''),
    mark +
      head(caption, won ? 'Daybreak' : 'The tide returns') +
      `<em>${line}</em>
     ${stats([first, ['Slain', g.kills], ['Reflections', g.caught], ['Time', timeLabel(g.time)]])}
     ${a.unlock && !g.endless ? '<div class="info">Vow unlocked · ' + a.unlock + '</div>' : ''}
     <div class="note">${modes[g.mode].name}   ·   Seed ${safeSeed(g.seed)}</div>
     ${won ? '<p class="copy">Keep your build in Endless Vigil and face a procession of stronger guardians.</p>' : ''}
     <div class="nav">${extra}${action('again', 'New descent', won ? 'secondary' : 'primary')}${action('retry', 'Retry seed', 'secondary')}</div>
     ${action('title', 'Title screen')}`
  );
}
function rite(a) {
  const { game: g } = a,
    { player: p, endless: e } = g;
  const boss = foes[rooms[e.next].boss],
    curse = curses[e.curse];
  const cards = boons
    .map((boon, i) =>
      action(
        'endure:' + i,
        `
    <span class="shortcut">${i + 1}</span>${icon(boon.icon, 153)}
    <h3>${boon.name}</h3>${rule}
    <p>${boon.description}</p>`,
        'card',
        boon.id === 'rest' && p.hp >= p.maxHp
      )
    )
    .join('');
  return scene(
    'rite',
    head(
      'Endless Vigil   ·   Guardian ' + (e.won + 1) + '   ·   Hit damage ×' + impact(e.won + 1),
      boss.name
    ) +
      `
    <p class="omen"><b>${curse.name}</b>${smallMark}${curse.description}</p>
    <div class="info">${icon(8, 43)}${p.gold} obols ${smallMark} ${p.hp} / ${p.maxHp} Health
       ${smallMark} Best streak  ${a.profile.streak || 0}</div>
    <div class="eyebrow">Choose a blessing to enter</div>
    <div class="cardrow">${cards}</div>
    <div class="nav">${action('curse', 'Change hazard ' + icon(8, 46) + changeCost, 'secondary', p.gold < changeCost)}
      ${action('quit', a.canSave ? 'Save & leave' : 'Title screen', 'secondary')}</div>`
  );
}
function intro(a) {
  const id = a.movie.boss,
    room = reveals[id];
  const label = a.controls.touch ? 'Tap to skip' : a.controls.pad ? 'A  ·  Skip' : 'Space  ·  Skip';
  const skip = action('skip', '<span>' + label + ' ' + sign('right') + '</span>', 'skip');
  if (id === 'prologue') return `<div class="intro">${skip}</div>`;
  return `<div class="intro"><div class="introtext">
      <span class="eyebrow">${room.number} &nbsp; · &nbsp; ${room.name}</span>
      <h2>${foes[id].name}</h2>${rule}
    </div>${skip}</div>`;
}
export function menu(a) {
  switch (a.screen) {
    case 'title':
      return title(a);
    case 'intro':
      return intro(a);
    case 'rite':
      return rite(a) + review;
    case 'setup':
      return setup(a);
    case 'options':
      return settings(a);
    case 'guide':
      return guide(a);
    case 'pause':
      return pause(a);
    case 'offer':
      return offer(a) + review;
    case 'shop':
      return offer(a, true) + review;
    case 'confirm':
      return scene(
        'confirm',
        mark +
          head('A journey is unfinished', 'Begin again?') +
          `
      <em>This replaces your saved run in ${rooms[a.saved.area].name}.</em>
      <div class="nav">${action('back', 'Keep save', 'secondary')}${action('replace', 'New descent', 'primary')}</div>`
      );
    case 'victory':
    case 'defeat':
      return outcome(a, a.screen === 'victory');
    default:
      return '';
  }
}
