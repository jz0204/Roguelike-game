import { W, H, Y } from './data.js';
import { dir } from './math.js';

export function fitStage(stage) {
  const w = window.innerWidth,
    h = window.innerHeight;
  const rotate = w < h && matchMedia('(pointer:coarse)').matches;
  const scale = Math.min((rotate ? h : w) / W, (rotate ? w : h) / H);
  stage.style.transform =
    'rotate(' + (rotate ? 90 : 0) + 'deg) scale(' + scale + ') translate(-50%,-50%)';
  return { rotate, scale };
}

const stick = (x, y) => {
  const d = Math.hypot(x, y);
  const f = d < 0.174 ? 0 : Math.min(1, (d - 0.17) / 0.76) / d;
  return { x: f * x, y: f * y };
};
export class Controls {
  constructor(app, stage, field) {
    this.app = app;
    this.stage = stage;
    this.field = field;
    this.touch = matchMedia('(pointer:coarse)').matches;
    this.pad = false;
    this.held = [];
    this.cursor = null;
    this.keys = new Set();
    this.touches = new Map();
    this.resize();
    this.clear();
    window.addEventListener('resize', () => this.resize());
    window.addEventListener('keydown', (ev) => this.key(ev));
    window.addEventListener('keyup', (ev) => this.keys.delete(ev.code));
    window.addEventListener('pointerup', (ev) => this.up(ev));
    window.addEventListener('pointercancel', (ev) => this.up(ev));
    window.addEventListener('pointermove', (ev) => this.move(ev));
    field.addEventListener('pointerdown', (ev) => this.down(ev));
    field.addEventListener('contextmenu', (ev) => ev.preventDefault());
    field.addEventListener(
      'wheel',
      (ev) => {
        if (this.app.screen === 'play') {
          this.edges.swap = true;
          ev.preventDefault();
        }
      },
      { passive: false }
    );
    field.addEventListener('pointerleave', (ev) => {
      if (!ev.buttons) this.cursor = null;
    });
    field.addEventListener('lostpointercapture', (ev) => this.up(ev));
    window.addEventListener('gamepaddisconnected', () => {
      this.held = [];
      this.pad = false;
      this.gameAxes = null;
      this.clear();
    });
    window.addEventListener('blur', () => app.suspend());
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) app.suspend();
    });
  }
  resize() {
    this.fit = fitStage(this.stage);
    this.touches.clear();
  }
  clear() {
    this.keys.clear();
    this.edges = {};
    this.firing = false;
    this.touches.clear();
    this.pointer = null;
    this.gameAxes = null;
    this.hoverGate = -1;
  }
  coord(ev) {
    const x = (ev.clientX - window.innerWidth / 2) / this.fit.scale;
    const y = (ev.clientY - window.innerHeight / 2) / this.fit.scale;
    return { x: W / 2 + (this.fit.rotate ? y : x), y: H / 2 + (this.fit.rotate ? -x : y) };
  }
  gate(p) {
    const g = this.app.game;
    if (g?.state !== 'gates') return -1;
    const cam = this.app.renderer.camera;
    const x = cam.x + (p.x - W / 2) / cam.zoom,
      y = cam.y + (p.y - H / 2) / cam.zoom;
    return g.gates.findIndex((o) => Math.abs(o.x - x) < 181 && y > o.y * Y - 223 && y < o.y * Y + 123);
  }
  down(ev) {
    const a = this.app;
    if (a.screen !== 'play') return;
    ev.preventDefault();
    a.audio.start();
    this.touch = ev.pointerType === 'touch';
    this.pad = false;
    const p = this.coord(ev);
    if (p.x > 1752 && p.y < 158) return a.pause();
    if (p.x < 280 && p.y > 891) {
      this.edges.swap = true;
      return;
    }
    if (p.x > 1718 && p.y > 854) {
      this.edges.bell = true;
      return;
    }
    if (p.x > 1545 && p.y > 868) {
      this.edges.dash = true;
      return;
    }
    const gate = this.gate(p);
    if (gate !== -1) {
      a.game.travel(gate);
      return;
    }
    this.field.setPointerCapture(ev.pointerId);
    if (this.touch) {
      const left = p.x < W / 2;
      for (const [id, s] of this.touches) if (s.left === left) this.touches.delete(id);
      this.touches.set(ev.pointerId, { ...p, left, dx: 0, dy: 0 });
    } else {
      this.cursor = p;
      this.pointer = ev.pointerId;
      if (ev.button === 0) this.firing = true;
      if (ev.button === 2) this.edges.bell = true;
    }
  }
  move(ev) {
    const p = this.coord(ev);
    if (ev.pointerType === 'touch') {
      const s = this.touches.get(ev.pointerId);
      if (!s) return;
      const dx = p.x - s.x,
        dy = p.y - s.y,
        mag = Math.max(90, Math.hypot(dx, dy));
      s.dx = dx / mag;
      s.dy = dy / mag;
    } else if (this.app.screen === 'play') {
      this.touch = false;
      this.pad = false;
      if (this.pointer === ev.pointerId) {
        this.firing = !!(ev.buttons & 1);
        if (ev.button === 2 && ev.buttons & 2) this.edges.bell = true;
      }
      this.cursor = p;
      this.hoverGate = this.gate(p);
      this.field.classList.toggle('aim', this.hoverGate === -1 && this.app.game.state !== 'gates');
    }
  }
  up(ev) {
    this.touches.delete(ev.pointerId);
    if (ev.pointerId === this.pointer) {
      this.firing = false;
      this.pointer = null;
    }
  }
  key(ev) {
    if (ev.ctrlKey || ev.altKey || ev.metaKey) return;
    const a = this.app,
      k = ev.code;
    if (ev.target.tagName === 'INPUT') {
      if (ev.target.dataset.range) {
        if (k === 'Escape') {
          ev.preventDefault();
          return a.back();
        }
        if (['ArrowUp', 'ArrowDown', 'Enter'].includes(k)) {
          ev.preventDefault();
          return a.navigate(k === 'ArrowUp' ? -1 : 1);
        }
        return;
      }
      if (k === 'Escape' || k === 'Enter') {
        ev.target.blur();
        ev.preventDefault();
      }
      return;
    }
    if (['Space', 'ArrowDown', 'ArrowUp', 'ArrowLeft', 'ArrowRight', 'Enter'].includes(k))
      ev.preventDefault();
    if (ev.repeat) return;
    this.pad = false;
    this.touch = false;
    a.audio.start();
    if (k === 'KeyM') return a.command('mute');
    if (k === 'KeyF') return a.command('fullscreen');
    if (a.screen !== 'play') {
      if (k === 'Escape' || (k === 'KeyP' && ['pause', 'offer', 'shop', 'rite'].includes(a.screen)))
        return a.back();
      if (k === 'KeyQ' && a.screen === 'offer') return a.command('switch');
      if (k === 'KeyR' && a.screen === 'offer') return a.command('roll');
      if (k === 'KeyR' && a.screen === 'rite') return a.command('curse');
      if (k.startsWith('Digit') && ['offer', 'shop', 'rite'].includes(a.screen)) {
        const idx = Number(k.slice(-1)) - 1;
        if (idx >= 0 && idx < 3)
          a.command((a.screen === 'shop' ? 'buy:' : a.screen === 'rite' ? 'endure:' : 'take:') + idx);
        return;
      }
      if (k === 'Enter' || k === 'Space') return a.activate();
      if (['ArrowDown', 'ArrowRight', 'KeyS', 'KeyD'].includes(k)) return a.navigate(1);
      if (['ArrowUp', 'ArrowLeft', 'KeyW', 'KeyA'].includes(k)) return a.navigate(-1);
      return;
    }
    if (k === 'KeyP' || k === 'Escape') return a.pause();
    if (k === 'Digit1' || k === 'Digit2') {
      if (a.game.state === 'gates') a.game.travel(Number(k.slice(-1)) - 1);
      else if (a.game.player.armed !== Number(k.slice(-1)) - 1) this.edges.swap = true;
      return;
    }
    this.keys.add(k);
    if (k === 'KeyE' || k === 'KeyK') this.edges.bell = true;
    if (k === 'KeyQ') this.edges.swap = true;
    if (k === 'Space' || k === 'ShiftLeft' || k === 'ShiftRight') this.edges.dash = true;
  }
  poll() {
    // A restricted embedding can block the Gamepad API completely. Keep
    // keyboard, pointer and touch playable in that case.
    if (this.noPadAPI) return;
    let dev;
    try {
      dev = navigator.getGamepads?.()?.find?.((p) => p && p.connected);
    } catch {
      this.noPadAPI = true;
      this.pad = false;
      this.gameAxes = null;
      return;
    }
    if (!dev) return;
    const buttons = dev.buttons.map((b) => b.pressed);
    const first = (i) => buttons[i] && !this.held[i];
    const [lx, ly, rx, ry] = dev.axes;
    const m = stick(lx || 0, ly || 0),
      r = stick(rx || 0, ry || 0);
    if (buttons.some((v, i) => v && !this.held[i]) || m.x || m.y || r.x || r.y) {
      this.pad = true;
      this.touch = false;
    }
    const app = this.app;
    if (this.pad) {
      if (buttons.some((v, i) => v && !this.held[i])) app.audio.start();
      if (app.screen === 'play') {
        this.gameAxes = { m, r, auto: !!buttons[7] };
        if (first(9)) app.pause();
        else if (app.game.state === 'gates' && (first(14) || first(15) || first(12))) {
          app.game.travel(first(15) && app.game.gates.length > 1 ? 1 : 0);
        } else {
          if (first(0) || first(6)) this.edges.dash = true;
          if (first(1) || first(5)) this.edges.bell = true;
          if (first(3) || first(4)) this.edges.swap = true;
        }
      } else {
        if (app.screen === 'offer' && first(3)) app.command('switch');
        if (first(12) || (first(14) && !app.adjustRange(-1))) app.navigate(-1);
        if (first(13) || (first(15) && !app.adjustRange(1))) app.navigate(1);
        if (first(0)) app.activate();
        if (first(1) || first(9)) app.back();
      }
    }
    this.held = buttons;
  }
  read() {
    const has = (k) => +this.keys.has(k);
    const g = this.app.game;
    const auto = has('KeyJ'),
      a = this.app.settings.assist;
    const command = {
      ...this.edges,
      x: has('KeyD') - has('KeyA'),
      y: has('KeyS') - has('KeyW'),
      fire: this.firing,
      auto,
      assist: a ? 0.091 : 0,
    };
    this.edges = {};
    if (this.cursor && !this.pad && !this.touch) {
      command.aim = dir(g.player, this.app.renderer.screenToFloor(this.cursor.x, this.cursor.y));
    }
    const ax = has('ArrowRight') - has('ArrowLeft'),
      ay = has('ArrowDown') - has('ArrowUp');
    if (ax || ay) {
      command.aim = Math.atan2(ay, ax);
      command.fire = true;
      command.assist = a ? 0.395 : 0;
    }
    if (this.touch) {
      for (const s of this.touches.values()) {
        if (s.left) {
          command.x = s.dx;
          command.y = s.dy;
        } else if (Math.hypot(s.dx, s.dy) > 0.223) {
          command.fire = true;
          command.aim = Math.atan2(s.dy / Y, s.dx);
          command.assist = a ? 0.238 : 0;
        } else command.auto = true;
      }
    }
    if (this.pad && this.gameAxes) {
      const { m, r, auto } = this.gameAxes;
      command.x = m.x;
      command.y = m.y;
      command.auto = auto;
      if (r.x || r.y) {
        command.fire = true;
        command.aim = Math.atan2(r.y / Y, r.x);
        command.assist = a ? 0.19 : 0;
      }
    }
    return command;
  }
  get options() {
    return {
      touch: this.touch,
      pad: this.pad,
      hoverGate: this.hoverGate,
      sticks: this.touches.values(),
      cursor: this.pad ? null : this.cursor,
    };
  }
}
