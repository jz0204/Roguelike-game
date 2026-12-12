import { clamp } from './math.js';

// A unit is 16 by 9 pixels in the canvas buffer. DOM text, hit testing and
// simulation stay at the same design resolution at every quality setting.
export class Quality {
  constructor() {
    this.units = 120;
    this.lite = false;
  }
  sample(scale, manual, playing, elapsed) {
    const target = clamp(Math.round(120 * scale), 72, 120);
    if (this.manual !== manual || this.target !== target) {
      this.target = target;
      this.manual = manual;
      this.lite = manual;
      this.units = manual ? 72 : target;
      this.seconds = this.frames = this.stable = 0;
      this.recovery = 3;
      this.probe = false;
    }
    if (!playing || manual || elapsed <= 0) return;
    // Include slow frames even on machines that never break 10 fps.
    this.seconds += Math.min(0.1, elapsed);
    this.frames++;
    // With a slow software renderer, waiting through several full windows
    // would stall much of the first wave. Ignore a single startup hitch.
    if (!this.lite && this.frames >= 8 && this.frames / this.seconds < 22) {
      if (this.probe) this.recovery = Math.min(this.recovery + 2, 10);
      this.units = 60;
      this.lite = true;
      this.probe = false;
      this.seconds = this.frames = this.stable = 0;
      return;
    }
    if (this.seconds < 1.5) return;
    const fps = this.frames / this.seconds;
    this.seconds = this.frames = 0;
    if (fps < 39) {
      if (this.probe) this.recovery = Math.min(this.recovery + 2, 10);
      this.probe = false;
      this.stable = 0;
      if (this.units > 72) this.units = Math.max(72, this.units - (fps < 25 ? 24 : 16));
      else if (fps < 32) {
        this.lite = true;
        this.units = 60;
      }
    } else if (fps > 55 && (this.units < this.target || this.lite)) {
      // Recover more slowly than we shed work. Back off if a trial higher
      // resolution slows the browser again.
      if (++this.stable >= this.recovery) {
        this.stable = 0;
        this.probe = true;
        if (this.lite) {
          this.units = 72;
          this.lite = false;
        } else this.units = Math.min(this.target, this.units + 8);
      }
    } else {
      this.stable = 0;
      this.probe = false;
    }
  }
}
