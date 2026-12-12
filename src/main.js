import { STEP, rooms } from './data.js';
import { Run } from './game.js';
import { read, write, records, preferences, resumable } from './progress.js';
import { Renderer } from './render.js';
import { Quality } from './quality.js';
import { Controls, fitStage } from './controls.js';
import { menu, safeSeed, titleArt } from './menus.js';
import { Sound } from './audio.js';
import { Reveal, canShowFilms } from './reveals.js';
import { loadImages, artURL, prepareRoom, prepareGates } from './assets.js';

const stage = document.querySelector('#stage'),
  field = document.querySelector('#field');
const ui = document.querySelector('#ui'),
  status = document.querySelector('#status');
fitStage(stage);
const ctx = field.getContext('2d', { alpha: false, desynchronized: false });
class App {
  constructor(images) {
    this.images = images;
    this.renderer = new Renderer(images);
    this.quality = new Quality();
    this.films = canShowFilms();
    this.profile = records(read('profile'));
    const motion = !matchMedia('(prefers-reduced-motion:reduce)').matches;
    this.settings = preferences(this.profile, motion, read('settings'));
    this.seed = '';
    const saved = read('run');
    this.saved = resumable(saved) ? saved : null;
    this.canSave = write('profile', this.profile);
    this.audio = new Sound(this.settings);
    this.screen = 'title';
    this.parent = 'title';
    this.game = null;
    this.controls = new Controls(this, stage, field);
    this.titleTime = 0;
    this.last = performance.now();
    this.accum = 0;
    this.saveTimer = 0;
    this.cursorIndex = -1;
    this.unlock = '';
    this.bind();
    this.show('title');
    this.tick = this.tick.bind(this);
    requestAnimationFrame(this.tick);
    prepareRoom(this.images, this.saved);
  }
  bind() {
    document.documentElement.style.setProperty('--icons', 'url("' + artURL('relics') + '")');
    document.addEventListener('fullscreenchange', () => {
      if (['title', 'pause'].includes(this.screen)) this.refresh();
    });
    window.addEventListener('pagehide', () => this.checkpoint());
    window.addEventListener('pointerdown', () => this.audio.start(), { passive: true });
    ui.addEventListener('click', (ev) => {
      const b = ev.target.closest('button');
      if (b && !b.disabled) this.command(b.dataset.act);
    });
    ui.addEventListener('pointerover', (ev) => {
      const b = ev.target.closest('button');
      if (b && !b.disabled && !b.contains(ev.relatedTarget)) {
        this.audio.play('hover', 0.18);
        ui.querySelector('.focus')?.classList.remove('focus');
        this.cursorIndex = -1;
      }
    });
    ui.addEventListener('input', (ev) => {
      const k = ev.target.dataset.range;
      if (k) {
        this.settings[k] = Number(ev.target.value) / 100;
        ev.target.style.setProperty('--amount', ev.target.value + '%');
        ev.target.nextElementSibling.value = ev.target.value;
        this.store();
      }
      if (ev.target.id === 'seed') {
        this.seed = ev.target.value = safeSeed(ev.target.value);
      }
    });
    ui.addEventListener('change', (ev) => {
      if (ev.target.dataset.range === 'sound') this.audio.play('coin');
    });
  }
  checkpoint() {
    if (!this.game || ['defeat', 'victory'].includes(this.game.state)) return;
    this.saved = this.game.save();
    this.canSave = write('run', this.saved);
    write('profile', this.profile);
    this.saveTimer = 0;
  }
  store() {
    write('settings', this.settings);
    this.audio.update();
  }
  sustain() {
    const menu = this.screen !== 'play';
    const song = !this.game ? 'title' : this.game.bossRoom ? 'guardian' : 'battle';
    this.audio.prologue = this.movie?.boss === 'prologue';
    this.audio.score(song, this.screen === 'intro' || (menu && !!this.game));
    this.audio.place(this.game?.room.weather || 'rain');
  }
  refresh(preserve) {
    const old = preserve ? this.cursorIndex : -1;
    ui.innerHTML = menu(this);
    this.cursorIndex = -1;
    if (old >= 0) this.navigate(1, old);
    this.sustain();
  }
  show(screen) {
    this.screen = screen;
    this.controls.clear();
    this.accum = 0;
    field.classList.toggle(
      'aim',
      screen === 'play' && this.game.state !== 'gates' && !this.controls.touch
    );
    this.refresh();
  }
  navigate(step, to = null) {
    const buttons = [...ui.querySelectorAll('button:enabled,input[data-range]')];
    if (!buttons.length) return;
    const first = this.cursorIndex < 0 && step < 0 ? 0 : this.cursorIndex;
    this.cursorIndex = (to ?? first + step + buttons.length) % buttons.length;
    ui.querySelector('.focus')?.classList.remove('focus');
    const b = buttons[this.cursorIndex];
    b.classList.add('focus');
    b.focus({ preventScroll: true });
    this.audio.play('hover', 0.19);
  }
  adjustRange(direction) {
    const slider = ui.querySelector('input[data-range]:focus');
    if (!slider) return false;
    slider.valueAsNumber += direction * 5;
    for (const name of ['input', 'change']) slider.dispatchEvent(new Event(name, { bubbles: true }));
    return true;
  }
  activate() {
    if (ui.querySelector('input[data-range]:focus')) return this.navigate(1);
    const button =
      ui.querySelector('.focus') ||
      ui.querySelector('button:focus') ||
      (this.screen === 'confirm' && ui.querySelector('[data-act="back"]')) ||
      ui.querySelector('.primary') ||
      ui.querySelector('.card:enabled') ||
      ui.querySelector('button');
    button?.click();
  }
  start(resume = false, seed = this.seed, loadout = this.settings) {
    this.unlock = '';
    if (!resume) {
      this.profile.runs++;
      this.profile.best = Math.max(this.profile.best, 1);
    }
    const { kit, mode } = loadout;
    this.game = new Run({ mode, kit, seed, resume: resume ? this.saved : null });
    this.game.sink = (e) => this.receive(e);
    prepareRoom(this.images, this.game);
    this.renderer.effects.reset();
    this.renderer.camera = { x: 960, y: 540, zoom: 1.044 };
    this.sync();
    // A checkpoint can be a gift selection or a visit to the sanctuary.
    if (!this.game.playing) this.draw();
    this.audio.play('gate', 0.719);
    this.checkpoint();
  }
  receive(e) {
    this.renderer.event(e, this.game);
    this.audio.event(e);
    const p = this.profile;
    if (e.type === 'kill') {
      if ((e.actor === 'keeper' || e.actor === 'widow') && !p.bestiary[e.actor])
        this.unlock = e.actor === 'keeper' ? 'Choirmaster' : 'Stargazer';
      p.kills++;
      p.bestiary[e.actor] = (p.bestiary[e.actor] || 0) + 1;
    }
    if (e.type === 'grant' && e.item.kind === 'relic') p.discovered[e.item.id] = true;
    if (e.type === 'ring') p.caught += e.n;
    if (e.type === 'cleared' && this.game.endless) {
      p.streak = Math.max(p.streak || 0, this.game.endless.won);
      write('profile', p);
    }
    if (e.type === 'room') {
      prepareRoom(this.images, this.game);
      p.best = Math.max(p.best, this.game.depth);
      const boss = this.game.room.boss;
      const first = boss && !p.encounters[boss];
      if (boss) p.encounters[boss] = true;
      if (!first || !this.settings.cinema || !this.reveal(boss)) this.sync();
      this.checkpoint();
    }
    if (e.type === 'wave' || e.type === 'room' || e.type === 'grant') this.dirty = true;
    if (e.type === 'state') {
      if (e.state === 'gates' || e.state === 'rite') prepareGates(this.images, this.game);
      if (e.state === 'victory' || e.state === 'defeat') {
        if (e.state === 'victory') {
          p.wins++;
          p.bestTime = Math.min(p.bestTime || Infinity, this.game.time);
        }
        this.saved = null;
        write('run', null);
        write('profile', p);
      }
      if (e.state !== 'play' && e.state !== 'clear') this.sync();
      if (['rite', 'offer', 'shop', 'gates'].includes(e.state)) this.checkpoint();
    }
  }
  reveal(boss, archive = false) {
    if (
      this.movie ||
      !((boss === 'prologue' && this.screen === 'title') || this.profile.encounters[boss])
    )
      return false;
    const movie = new Reveal(boss, archive, this.settings);
    if (!movie.supported) return false;
    this.movie = movie;
    this.movieOrigin = this.screen;
    this.show('intro');
    const el = ui.querySelector('.intro');
    status.textContent = (el.querySelector('h2')?.textContent || 'Prologue') + '. Press Space to skip.';
    movie.start(el, () => {
      if (this.movie === movie) this.endReveal();
    });
    return true;
  }
  endReveal(paused = false) {
    if (!this.movie) return;
    const { archive } = this.movie;
    this.movie.stop();
    this.movie = null;
    status.textContent = '';
    if (archive) this.show(this.movieOrigin);
    else if (paused) {
      this.inspected = null;
      this.show('pause');
    } else this.sync();
  }
  sync() {
    const g = this.game;
    this.show(g.playing ? 'play' : g.state);
    if (
      g.state === 'play' &&
      g.roomTime < 0.4 &&
      !matchMedia('(prefers-reduced-motion:reduce)').matches
    ) {
      const curtain = document.createElement('div');
      curtain.className = 'curtain';
      ui.append(curtain);
      curtain.onanimationend = () => curtain.remove();
    }
    if (g.state === 'rite') status.textContent = 'Endless Vigil. Choose a blessing to enter.';
    else if (g.state === 'gates')
      status.textContent =
        'Choose a gate. ' + g.gates.map((o, i) => i + 1 + ' ' + rooms[o.area].name).join(', ');
    else if (g.state === 'play')
      status.textContent =
        rooms[g.area].name +
        '. Move with WASD, hold J to auto-aim, space to dash, E to reflect, Q to swap.';
    this.dirty = true;
  }
  pause() {
    if (!['play', 'offer', 'shop', 'rite'].includes(this.screen)) return;
    this.inspected = null;
    this.checkpoint();
    this.show('pause');
  }
  suspend() {
    this.controls.clear();
    this.endReveal(true);
    if (this.screen === 'play') this.pause();
    if (document.hidden) this.audio.ctx?.suspend().catch(() => {});
  }
  back() {
    if (this.screen === 'intro') this.endReveal();
    else if (this.screen === 'pause') this.sync();
    else if (['offer', 'shop', 'rite'].includes(this.screen)) this.pause();
    else if (this.screen === 'guide' || this.screen === 'options' || this.screen === 'confirm')
      this.show(this.parent);
    else if (this.screen === 'setup') this.show('title');
    else if (['defeat', 'victory'].includes(this.screen)) this.command('title');
  }
  command(value) {
    const [cmd, s] = value.split(':'),
      key = Number(s);
    this.audio.start();
    if (!['mute', 'take', 'buy'].includes(cmd)) this.audio.play('click', 0.32);
    switch (cmd) {
      case 'skip':
        this.endReveal();
        break;
      case 'movie':
        this.reveal(s, true);
        break;
      case 'begin':
        if (this.saved) {
          this.parent = this.screen;
          this.show('confirm');
        } else this.start();
        break;
      case 'replace':
        this.start();
        break;
      case 'continue':
        this.start(true);
        break;
      case 'again':
        this.seed = '';
        this.start();
        break;
      case 'retry':
        // The settings may have changed since this checkpoint was made.
        this.seed = this.game.seed;
        this.start(false, this.seed, this.game);
        break;
      case 'setup':
        this.show('setup');
        break;
      case 'daily':
        this.seed = new Date().toISOString().slice(0, 10).replaceAll('-', '');
        this.refresh(true);
        break;
      case 'resetSeed':
        this.seed = '';
        this.refresh(true);
        break;
      case 'kit':
        this.settings.kit = key;
        this.store();
        this.refresh(true);
        break;
      case 'mode':
        this.settings.mode = s;
        this.store();
        this.refresh(true);
        break;
      case 'pause':
        this.pause();
        break;
      case 'unpause':
        this.sync();
        break;
      case 'quit':
        this.checkpoint();
        this.game = null;
        this.show('title');
        break;
      case 'title':
        this.game = null;
        this.show('title');
        break;
      case 'back':
        this.back();
        break;
      case 'guide':
      case 'options':
        this.parent = this.screen;
        this.scheme = this.controls.touch ? 'touch' : this.controls.pad ? 'pad' : 'keys';
        this.tab = 'play';
        this.page = 0;
        this.show(cmd);
        break;
      case 'tab':
        this.tab = s;
        this.page = 0;
        this.refresh(true);
        break;
      case 'scheme':
        this.scheme = s;
        this.refresh(true);
        break;
      case 'page':
        this.page += key;
        this.refresh(true);
        break;
      case 'mute':
        this.settings.mute = !this.settings.mute;
        this.store();
        if (this.movie) this.movie.adjust();
        else if (this.screen !== 'play') this.refresh(true);
        break;
      case 'toggle':
        this.settings[s] = !this.settings[s];
        this.store();
        this.refresh(true);
        break;
      case 'fullscreen':
        if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
        else document.documentElement.requestFullscreen?.().catch(() => {});
        break;
      case 'inspectSpell':
      case 'inspect':
        this.inspected = cmd === 'inspectSpell' ? key : s;
        this.refresh(true);
        break;
      case 'switch':
        this.game.swap();
        this.refresh(true);
        this.checkpoint();
        break;
      case 'take':
        this.game.choose(key);
        this.checkpoint();
        break;
      case 'buy':
        this.game.purchase(key);
        this.refresh(true);
        this.checkpoint();
        break;
      case 'endless':
        this.game.beginEndless();
        break;
      case 'endure':
        this.game.endure(key);
        break;
      case 'curse':
        if (this.game.changeCurse()) {
          this.refresh(true);
          this.checkpoint();
        }
        break;
      case 'leave':
        this.game.openGates();
        this.checkpoint();
        break;
      case 'roll':
        this.game.reroll();
        this.checkpoint();
        break;
    }
  }
  draw() {
    this.renderer.draw(ctx, this.game, {
      ...this.settings,
      ...this.controls.options,
      lite: this.quality.lite,
    });
  }
  resolution(dt) {
    this.quality.sample(
      this.controls.fit.scale * (devicePixelRatio || 1),
      this.settings.lite,
      this.screen === 'play',
      dt
    );
    const { units } = this.quality;
    if (field.width !== units * 16) {
      field.width = units * 16;
      field.height = units * 9;
      ctx.setTransform(units / 120, 0, 0, units / 120, 0, 0);
      if (this.game && this.screen !== 'play') this.draw();
    }
  }
  tick(now) {
    const elapsed = Math.min(0.1, Math.max(0, (now - this.last) / 1000));
    this.last = now;
    this.resolution(elapsed);
    this.controls.poll();
    if (this.screen === 'play') {
      this.accum += elapsed;
      while (this.accum >= STEP && this.screen === 'play') {
        this.accum -= STEP;
        const dt = this.game.step(STEP, this.controls.read());
        this.renderer.step(dt, this.game);
      }
      this.saveTimer += elapsed;
      if (this.dirty || this.saveTimer >= 5) {
        this.dirty = false;
        this.checkpoint();
      }
      this.draw();
    } else if (!this.game && !this.movie) {
      this.titleTime += elapsed;
      titleArt(ctx, this.images, this.titleTime, this.settings);
    }
    requestAnimationFrame(this.tick);
  }
}

async function boot() {
  const images = await loadImages((f) => {
    document.querySelector('#progress').style.width = f * 100 + '%';
  });
  await Promise.all([
    document.fonts.load('24px Cinzel'),
    document.fonts.load('24px Barlow'),
    document.fonts.load('italic 24px Spectral'),
  ]);
  const app = new App(images);
  if (location.hostname === '127.0.0.1' && location.search === '?test') globalThis.testApp = app;
}
boot().catch((error) => {
  console.error(error);
  document.querySelector('#loading').textContent =
    'Loading failed. Reopen the offline game or start the local server.';
});
