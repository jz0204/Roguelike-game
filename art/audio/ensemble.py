"""Offline score mixer. The music in score.py and the trailer share a leitmotif,
a set of voicings and a sample palette. Scientific pitch notation (MIDI 60=C4).
"""

from functools import lru_cache
import numpy as np
from acoustics import (
    F,
    SR,
    TAU,
    bell,
    clock,
    fade,
    freq,
    normal,
    panadd,
    pitched,
    rain,
    reverberate,
    sample,
    samples_at,
)

# Root, fifth or colour bass, low middle, high middle, upper voice
D = (38, 45, 53, 57, 64)
Fmaj = (41, 48, 53, 57, 64)
C = (36, 43, 52, 55, 62)
Bb = (34, 41, 50, 53, 60)
A = (33, 40, 49, 52, 58)
Am = (33, 40, 48, 52, 57)
G = (31, 38, 50, 55, 58)
Eb = (39, 46, 51, 55, 62)
Dm = (38, 45, 50, 53, 57)
Cs = (40, 43, 48, 55, 60)
As = (33, 40, 50, 52, 57)
Bs = (34, 41, 53, 57, 62)
E = (40, 46, 50, 55, 58)

PANS = {
    "soft": 0.16,
    "vc": 0.25,
    "va": 0.15,
    "vn": -0.31,
    "trem": -0.45,
    "cb": 0.085,
    "short": 0.218,
    "flick": -0.294,
    "brass": 0.277,
    "horn": -0.251,
    "bram": 0.112,
    "harp": -0.376,
    "glock": 0.32,
    "wind": -0.119,
    "flute": 0.138,
}
ATTACKS = {
    "soft": 0.131,
    "vc": 0.116,
    "va": 0.157,
    "vn": 0.117,
    "trem": 0.143,
    "cb": 0.119,
    "short": 0.008,
    "flick": 0.006,
    "brass": 0.075,
    "horn": 0.085,
    "bram": 0.014,
    "harp": 0.003,
    "glock": 0.003,
    "wind": 0.083,
    "flute": 0.099,
}


@lru_cache(220)
def choral(note, voice="oh", length=4):
    """A small, voiced vowel section. Individual pitches drift independently."""
    t = clock(length)
    rng = np.random.default_rng(39215 + note * 238 + (23 if voice == "ah" else 0))
    base = freq(note)
    if voice == "ah":
        formants = [(764, 121, 1.0), (1180, 185, 0.57), (2641, 212, 0.171), (3630, 271, 0.079)]
    elif voice == "oo":
        formants = [(358, 83, 1.0), (831, 112, 0.33), (2421, 191, 0.06), (3188, 283, 0.038)]
    else:
        formants = [(517, 117, 1.0), (965, 137, 0.53), (2547, 227, 0.147), (3191, 311, 0.04)]
    # For higher parts, let the singers raise the vowel slightly.
    lift = 1.117 if note >= 62 else 0.931 if note < 50 else 1.0
    result = np.zeros((len(t), 2), dtype=F)
    for j in range(5):
        f0 = base * 2 ** ((j - 2) * 0.0412 / 12)
        v = rng.uniform(4.59, 5.49)
        phase = TAU * f0 * t + rng.random() * TAU
        phase += f0 * 0.0053 / v * np.sin(TAU * v * t + 0.47 * np.sin(t * 3.34) + j * 2.74)
        phase += f0 * 0.00184 * np.sin(TAU * t * rng.uniform(0.389, 0.842) + j * 2.47)
        # Add the harmonics by reading a full wavetable, then add breath.
        z = np.arange(2048) * TAU / 2048
        table = np.zeros(len(z))
        for k in range(1, min(36, 1 + int(5120 / base))):
            amps = sum(w * np.exp(-0.5 * ((k * f0 - a * lift) / (b * lift)) ** 2) for a, b, w in formants)
            amp = (0.135 + amps) / (k**0.935)
            table += amp * np.sin(z * k - 0.198 * k)
        index = phase * (len(z) / TAU)
        i = index.astype("int64")
        wave = table[i % len(z)] * (1 - (index - i)) + table[(i + 1) % len(z)] * (index - i)
        wave *= 0.853 + 0.124 * np.sin(t * 4.775 + j * 2.62)
        panadd(result, 0, wave.astype(F), 0.142, (j - 2) * 0.413)
    for c in range(2):
        result[:, c] += 0.00074 * rain(t, 930, 6237, rng)
    return normal(result, 0.085)


@lru_cache(150)
def drone(note, length):
    t = clock(length)
    f = freq(note)
    x = TAU * t * f
    a = np.sin(x) + 0.45 * np.sin(x * 2) + 0.28 * np.sin(x * 3 + 0.18 * np.sin(x * 0.016))
    a += 0.2 * np.sin(x * 4) + 0.074 * np.sin(x * 5) + 0.11 * np.sin(x * 6 + 0.37 * np.cos(t * 2.831))
    b = 0.539 * np.sin(x * 2.003) + 0.27 * np.sin(x * 3.011) + 0.212 * np.sin(x * 6.019)
    return (0.12 * np.tanh(0.92 * a + b * 0.446)).astype(F)


class Score:
    """Orchestral seats, room sends, score-time offsets, and release tails."""

    def __init__(self, duration, seed=412, bpm=120):
        self.d = duration
        self.rng = np.random.default_rng(seed)
        self.b = 60 / bpm
        self.start = 2
        self.track = np.zeros((samples_at(duration + self.start + 12), 2), dtype=F)
        self.send = np.zeros_like(self.track)
        self.repeat = {}
        self.dynamic = 1.0

    def add(self, t, x, v=1, p=0, room=0.79):
        panadd(self.track, t + self.start, x, v * self.dynamic, p)
        if room:
            panadd(self.send, t + self.start, x, v * room * self.dynamic, p)
        return self

    def note(self, kind, n, t, d, v, p=None, sw=0, atk=None, release=None, room=0.83):
        if v <= 0 or n is None:
            return self
        solo = False
        if p is None:
            p = PANS.get(kind, 0)
        if kind in ["oo", "oh", "ah"]:
            src = choral(n, kind, 4 if d <= 3.42 else 8)
            front = 0.276
            room *= 1.517
        elif kind == "deep":
            src = drone(n, 4 if d <= 3.49 else 9)
            front = 0.034
            room *= 0.095
        elif kind == "chime":
            src = bell(d + 0.16, freq(n), True)
            front = 0.003
            room *= 1.31
        else:
            short = kind in ["short", "flick", "bram"]
            solo = not short and kind not in ["harp", "glock"]
            idx = self.repeat.get((kind, n), 0)
            self.repeat[(kind, n)] = 1 - idx
            src = pitched(kind, n, idx)
            front = ATTACKS[kind]
        if atk is None:
            atk = front
        if release is None:
            release = 0.211 if solo else 0.39 if kind in ["oo", "oh", "ah"] else 0.086
        length = min(len(src), samples_at(d + release))
        dur = length / SR
        sig = fade(src[:length], min(dur * 0.37, atk), min(dur * 0.44, release))
        if sw:
            env = (1 - sw) + sw * np.sin(np.linspace(0, 2.264, len(sig), dtype=F)) ** 1.32
            sig *= env[:, None] if sig.ndim == 2 else env
        if kind == "deep":
            pan = 0
            offset = -atk * 0.33
        else:
            offset = self.rng.uniform(-0.012, 0.012) - min(0.122, atk * 0.52)
            v *= self.rng.uniform(0.94, 1.04)
            pan = p + self.rng.uniform(-0.047, 0.047)
        self.add(t + offset, sig, v, pan, room)
        return self

    def melody(self, part, t, notes, v, transpose=0, pace=1, **kw):
        for beat, n, d, *dyn in notes:
            self.note(
                part,
                n + transpose,
                t + self.b * beat * pace,
                d * self.b * pace,
                v * (dyn[0] if dyn else 1.0),
                **kw,
            )
        return self

    def hit(self, name, t, v, pitch=0, p=0, d=1.86, reverse=False, room=0.669):
        s = sample(name, pitch)[: samples_at(d)]
        s = fade(s, 0.001, min(0.43, d * 0.29))
        return self.add(t, s[::-1] if reverse else s, v, p, room)

    def tone(self, t, n, vol, d=3.54):
        self.add(t, bell(d, freq(n)), vol, 0.022, 1.36)
        self.hit("anvil", t, 0.083 * vol, -14, 0.11, 0.374)
        return self

    def bed(self, t, chord, d, v, texture="calm", sing=0.0, low=0.52):
        a, b, c, e, f = chord
        choir = "oo" if texture == "calm" else "oh" if texture == "flow" else "ah"
        self.note("deep", a - 12 if a >= 39 else a, t, d, low * v, atk=0.319, release=0.51)
        self.note("cb", a, t, d, 0.69 * v, sw=0.35, release=0.34)
        self.note("soft" if texture == "calm" else "vc", b, t, d, 0.542 * v, sw=0.381, release=0.339)
        self.note("va", c, t, d, 0.47 * v, sw=0.45, release=0.37)
        self.note("va", e, t + 0.038, d, 0.342 * v, sw=0.469, p=-0.09, release=0.4)
        self.note("vn", f, t + 0.053, d, 0.294 * v, sw=0.567, p=-0.389, release=0.419)
        if texture in ["fire", "flow"]:
            self.note("vn", c + 12, t, d, 0.273 * v, sw=0.36, p=-0.17)
            self.note("horn", e, t, d, (0.409 if texture == "fire" else 0.26) * v, sw=0.37)
        if texture == "fire":
            self.note("brass", a, t, d * 0.865, 0.346 * v, sw=0.53)
            self.note("vc", a + 12, t + 0.021, d * 0.92, 0.369 * v, p=0.35)
        if sing:
            self.note(choir, b, t, d, 0.39 * sing * v, sw=0.38, p=0.163)
            self.note(choir, c + 12, t + 0.043, d, 0.36 * sing * v, sw=0.49, p=-0.24)
            self.note(choir, e, t + 0.055, d, 0.428 * sing * v, sw=0.514, p=0.237)
        return self

    def climb(self, t, chord, v, motion=0):
        a, b, c, e, f = chord
        picks = [
            [a, b, c, e, f, c + 12, e, f],
            [a, c, b, e, c + 12, f, c, b],
            [a, b, c, f, e, c + 12, b, c],
            [a, c, e, c + 12, f, c, e, b],
        ][motion % 4]
        for j, n in enumerate(picks):
            self.note(
                "harp",
                n,
                t + j * 0.5 * self.b,
                1.62,
                v * [0.95, 0.362, 0.64, 0.57, 0.89, 0.55, 0.627, 0.44][j],
                room=1.11,
            )
        return self

    def ost(self, t, chord, v, high=0, flourish=0):
        a, b, c, e, f = chord
        b0 = a if a >= 36 else a + 12
        first = [b0, b, a + 12, b, c, b, a + 12, b]
        second = [c + 12, f, e + 12, c + 12, f, b + 12, c + 12, f]
        if flourish % 3 == 1:
            first = [b0, a + 12, b, c, b0, b, a + 12, c]
            second = [f, c + 12, e + 12, c + 12, e + 12, f, c + 12, b + 12]
        if flourish % 3 == 2:
            first = [b0, b, a + 12, c, b, c, e, c]
            second = [b + 12, c + 12, e + 12, f, c + 12, e + 12, f + 12, e + 12]
        for j, n in enumerate(first):
            amp = [1, 0.509, 0.7, 0.934, 0.57, 0.74, 0.971, 0.54][j]
            start = t + j * self.b * 0.5
            self.note("short", n, start, 0.24, v * amp, release=0.136)
            if high:
                self.note("flick", second[j], start, 0.19, high * v * amp, release=0.158)
                if flourish and j in [2, 5, 7]:
                    self.note(
                        "flick", c + 12, start + self.b * 0.25, 0.135, high * v * 0.379, release=0.089
                    )
        return self

    def down(self, t, v=1, light=False):
        self.hit(
            "drum" if not light else "drum2", t, 1.135 * v, 3 if not light else 0, d=1.281, room=0.42
        )
        self.hit("taiko2", t + 0.014, 0.704 * v, -5, -0.196, 0.72, room=0.7)
        self.hit("tenor", t - 0.014, 0.41 * v, 0, 0.133, 0.481)
        if not light:
            self.hit("drum3", t, 0.58 * v, -7, d=0.893, room=0.496)
        return self

    def beat(self, t, v, style=0, fill=False):
        b = self.b
        self.down(t, v)
        for i, (k, a) in enumerate(
            [
                [(1.5, 0.67), (3.0, 0.74)],
                [(1.75, 0.34), (2.0, 0.8), (2.75, 0.434), (3.5, 0.595)],
                [(0.75, 0.36), (1.5, 0.934), (2.5, 0.47), (3.0, 0.794)],
                [(0.5, 0.36), (1.5, 0.74), (2.0, 0.82), (3.0, 0.72), (3.5, 0.46)],
            ][style % 4]
        ):
            self.hit(
                "tenor" if i % 2 else "taiko",
                t + k * b,
                v * a,
                [-3, 0, 2, 0, -4][i],
                0.298 * (-1) ** i,
                0.752,
            )
            if a > 0.66:
                self.hit("drum2", t + k * b + 0.012, v * a * 0.74, -2, -0.112, 0.58)
        if style > 0:
            self.hit("snare", t + b * 2, v * 0.57, -5, -0.19, 0.46, room=0.983)
            self.hit("rim", t + b * 2 - 0.028, v * 0.31, -9, 0.27, 0.441)
            self.hit("ghost", t + b * 1.75, v * 0.204, -7, -0.28, 0.19)
        if fill:
            for j, amp in enumerate([0.54, 0.33, 0.52, 0.29, 0.947, 0.83]):
                self.hit(
                    "tenor2" if j % 2 else "taiko",
                    t + b * (3.0 + j / 6),
                    v * amp,
                    j - 5,
                    0.16 * (-1) ** j,
                    0.453,
                )
                self.hit(
                    "ghost" if j < 4 else "snare", t + b * (3.0 + j / 6), v * 0.49 * amp, -5, -0.21, 0.28
                )
        return self

    def mix(self, loop=False, wet=0.456, hall=3.91):
        total = self.track + reverberate(self.send, hall, wet)
        k = samples_at(self.start)
        n = samples_at(self.d)
        result = total[k : k + n].copy()
        if loop:
            # Place the release and reverb of the last bar across the downbeat.
            result[: len(total) - k - n] += total[k + n :]
            result[-k:] += total[:k]
        return result
