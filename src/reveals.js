// The film can be skipped, disabled, reopened from the archive or fail to
// decode entirely. No simulation time elapses while a reveal is active.
import { resource } from './assets.js';
import { rooms } from './data.js';

export const reveals = Object.fromEntries(
  ['foundry', 'ice', 'spire'].map((area, i) => {
    const { name, boss } = rooms[area];
    return [boss, { name, number: ['I', 'II', 'III'][i], path: 'assets/scenes/' + boss + '.webm' }];
  })
);

reveals.prologue = { name: 'The Drowned City', path: 'assets/scenes/prologue.webm' };

export const canShowFilms = () =>
  !!document.createElement('video').canPlayType('video/webm; codecs="vp9, opus"');

export class Reveal {
  constructor(boss, archive, settings) {
    this.boss = boss;
    this.archive = archive;
    this.settings = settings;
    this.video = document.createElement('video');
  }
  get supported() {
    return !!reveals[this.boss] && this.video.canPlayType('video/webm; codecs="vp9, opus"') !== '';
  }
  adjust() {
    const { mute, music } = this.settings;
    const sound = this.boss === 'prologue' ? music : this.settings.sound;
    // On some mobile browsers the system volume is read-only.
    if (this.video.volume !== sound) this.video.volume = sound;
    this.video.muted = !!(this.quiet || mute || !sound);
  }
  start(parent, done) {
    const v = this.video;
    parent.prepend(v);
    v.playsInline = true;
    v.disablePictureInPicture = true;
    v.setAttribute('aria-hidden', 'true');
    this.adjust();
    this.timeout = setTimeout(done, 6500);
    v.onplaying = () => {
      clearTimeout(this.timeout);
      parent.classList.add('running');
      this.timeout = setTimeout(done, this.boss === 'prologue' ? 17500 : 7500);
    };
    v.onended = v.onerror = done;
    v.src = resource(reveals[this.boss].path);
    const begin = () =>
      v.play().catch((error) => {
        if (this.stopped) return;
        if (!v.muted && error.name === 'NotAllowedError') {
          this.quiet = true;
          this.adjust();
          return begin();
        }
        done();
      });
    begin();
  }
  stop() {
    this.stopped = true;
    clearTimeout(this.timeout);
    const v = this.video;
    v.onended = v.onerror = v.onplaying = null;
    v.pause();
    v.removeAttribute('src');
    v.load();
    v.remove();
  }
}
