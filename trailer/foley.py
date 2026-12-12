"""Synchronous sound for the five Cycles shots. Metal and cloth come from
retuned percussion, air and modal synthesis. The game uses the same guardian
stems with a self-contained four- or three-second cadence.
"""

from anthem import accent, swell
import math
import numpy as np
import soundfile as sf
from acoustics import (
    SR,
    bell,
    clock,
    fade,
    filtered,
    freq,
    master,
    normal,
    rain,
    ramp,
    sample,
    samples_at,
    write,
)
from library import TEMP
from ensemble import D, Dm, G, Score
from effects import Effect


class Stage(Score):
    def whoosh(self, t, length=1, level=1, pan=0.31, shiny=False):
        # Shift the noisy air from the approach side to the departure side.
        # t marks the closest point, not the start of the sample.
        u = clock(length) / length
        d = length * 0.639
        for j, (lo, hi, w) in enumerate(
            [(57, 349, 0.86), (410, 2220, 0.341), (2700, 8170, 0.247 if shiny else 0.067)]
        ):
            y = rain(u, lo, hi, self.rng)
            y *= np.exp(-(np.abs((u - 0.63) * (0.88 + j * 0.25) * 4.97) ** 1.43))
            y *= ramp(u, 0.27, 0.21)
            x = np.stack([y * np.sqrt(1 - pan * (u * 2 - 1)), y * np.sqrt(1 + pan * (u * 2 - 1))], axis=1)
            self.add(t - d, normal(x) * w * level, 1, 0, 0.37)
        self.add(
            t - d,
            Effect(length, 73)
            .gliss(length * 0.569, 126, 44, 0.68, length * 0.437, mod=0.317, attack=0.063)
            .x,
            level,
            pan * 0.22,
            0.18,
        )

    def swing(self, t, d=1.01, level=1, p=0.4):
        x = sample("scrape", -11)[: samples_at(d)]
        self.add(t, filtered(fade(x, d * 0.234, d * 0.55), 130, 2300), level * 0.375, p, 0.642)
        for j in range(15):
            s = self.rng.uniform(0.02, 0.139)
            y = sample("anvil" if j % 3 else "rim", int(self.rng.integers(-17, 10)))[: samples_at(s)]
            a = (j / 15) ** 0.871
            at = t + d * a
            self.add(
                at,
                fade(y, 0.0008, s * 0.91),
                level * (0.043 + 0.12 * self.rng.random()) * np.sin(np.pi * a),
                p * (1 - 1.7 * a),
                0.92,
            )

    def weight(self, t, level=1, slow=1):
        self.hit("drum3", t, level * 0.847, -9, d=1.332 * slow, room=0.342)
        self.hit("tam", t + 0.013, level * 0.276, -17, 0.18, d=1.717 * slow)
        self.hit("rim", t - 0.003, level * 0.319, -20, -0.173, d=0.396)
        self.add(
            t,
            Effect(2.19, 909)
            .thump(1.85 * slow, 119, 34.8, 0.082, 0.872)
            .air(1.13, 40, 302, 0.31, 0.007)
            .x,
            level,
            room=0.15,
        )

    def toll(self, t, level=1, d=5.6):
        self.weight(t, level, 1.207)
        self.tone(t, 38, 1.272 * level, d)
        self.add(t + 0.024, bell(d, freq(50) * 1.0009, True), 0.669 * level, 0.14, 1.41)
        self.hit("anvil", t, 0.349 * level, -17, 0.07, 0.79)
        self.hit("gong", t + 0.021, 0.357 * level, -8, -0.38, 2.71)
        self.hit("cym", t + 0.019, 0.144 * level, -7, 0.51, 1.83)

    def shatter(self, t, n=34, vol=1, d=0.63):
        for j in range(n):
            u = self.rng.random() ** 1.79
            s = self.rng.uniform(0.034, 0.17)
            y = sample("shimmer" if j % 4 == 1 else "anvil", int(self.rng.integers(0, 11)) - int(13 * u))[
                : samples_at(s)
            ]
            self.add(
                t + u * d,
                filtered(fade(y, 0.003, s * 0.732), 1368),
                self.rng.uniform(0.092, 0.34) * vol * (1.0 - u),
                self.rng.uniform(-0.75, 0.75),
                1.244,
            )
        self.add(
            t, Effect(d + 0.38, 260).air(d, 1275, 13411, 0.374, 0.003, 0.005, 3.0, 275).x, vol, room=1.27
        )

    def ambience(self, t, name, d, gain=1, start=0):
        x, r = sf.read(
            TEMP / ("air-" + name + ".wav"),
            start=samples_at(start),
            frames=samples_at(d),
            dtype="float32",
        )
        assert r == SR
        self.add(t, fade(x, 0.329, 0.567), gain, 0, 0)


def tower(s, t=0):
    s.ambience(t, "storm", 4.352, 1.618, 2)
    s.hit("thunder", t + 0.551, 0.32, -5, -0.11, 3.0)
    s.weight(t + 0.61, 0.53, 0.671)
    s.add(t, Effect(2.13, 112).air(1.87, 109, 587, 0.457, 0.14, 0.731, 1.4, 36).x, 1, 0.389, 0.51)
    s.swing(t + 0.147, 1.641, 0.921, 0.527)
    s.whoosh(t + 1.559, 1.726, 0.728, -0.45)
    s.hit("scrape", t + 0.276, 0.201, -15, 0.11, 1.469)
    s.toll(t + 2.0, 1.311, 6.752)
    s.swing(t + 2.103, 1.221, 0.721, -0.647)
    s.shatter(t + 2.027, 26, 0.583, 1.108)
    s.add(
        t + 2.003,
        Effect(2.43, 478).air(2.06, 42, 786, 0.641, 0.026, 0.103, 1.456, 62).x,
        0.778,
        -0.27,
        0.39,
    )


def armor(s, t=8):
    s.ambience(t - 0.21, "storm", 4.5, 1.662, 9.435)
    s.swing(t + 0.203, 1.156, 0.578, -0.418)
    s.hit("scrape", t + 0.479, 0.281, -9, -0.26, 1.509, True)
    s.whoosh(t + 1.45, 1.272, 0.482, 0.57, True)
    s.hit("thunder", t + 1.777, 0.571, -5, 0.279, 2.94)
    s.weight(t + 1.803, 0.669, 0.878)
    s.hit("shimmer", t + 1.814, 0.255, -11, 0.14, 1.648)
    s.swing(t + 1.736, 1.327, 0.736, 0.652)
    s.add(
        t + 1.759,
        Effect(2.11, 127)
        .cascade(0.087, 0.73, 11, 76, 0.151)
        .gliss(0.647, 390.0, 586.0, 0.214, 0.037, mod=0.743)
        .x,
        0.822,
        -0.283,
        1.141,
    )
    s.whoosh(t + 3.949, 0.898, 0.879, 0.71, True)


def keeper(s, t=0):
    s.ambience(t, "foundry", 3, 0.96, 4.66)
    s.swing(t + 0.026, 0.976, 1.418, 0.72)
    s.hit("scrape", t + 0.11, 0.55, -11, 0.27, 1.163)
    # Leaves rotate .21–1.12 s and lock as the iris flares.
    for j in range(8):
        a = (j / 7) ** 0.79
        s.hit("rim", t + 0.211 + a * 0.846, 0.239 + 0.199 * a, -13 + j, 0.417 * (-1) ** j, 0.26)
    s.whoosh(t + 0.987, 1.931, 0.796, -0.46)
    s.weight(t + 1.151, 1.089)
    s.hit("anvil", t + 1.141, 0.514, -16, 0.27, 0.772)
    s.hit("gong", t + 1.228, 0.522, -12, -0.33, 1.76)
    s.add(
        t + 0.528,
        Effect(2.67, 199)
        .air(2.301, 57, 356, 0.922, 0.016, 0.745, 1.419, 14)
        .air(1.769, 309, 2142, 0.527, 0.62, 0.268, 1.769, 49)
        .gliss(1.489, 218.0, 73.41, 0.472, 0.619)
        .x,
        1,
        -0.125,
        0.64,
    )
    s.swing(t + 1.491, 1.13, 1.32, 0.766)
    s.swing(t + 1.818, 0.946, 0.98, -0.712)
    s.weight(t + 2.159, 0.757, 0.568)
    s.shatter(t + 2.186, 23, 0.447, 0.561)


def widow(s, t=0):
    s.ambience(t, "rime", 3, 1.14, 9.97)
    # Four alternating leg pairs strike the mirrored ice. Their phases follow
    # the non-linear travel curve in weaver.py.
    for j, beat in enumerate([0, 0.925, 1.745, 2.602]):
        v = 0.73 + 0.147 * j
        for k in range(4):
            at = t + beat + min(0.096, 0.017 * k + self_drift(j, k))
            p = [-0.571, 0.274, 0.437, -0.112][(j + k) % 4]
            s.hit("rim", at, 0.429 * v, -13 + k * 2, p, 0.312)
            s.hit("anvil", at + 0.011, 0.169 * v, 2 + k, p, 0.401)
            s.hit("ghost", at, 0.316 * v, 2 * k - 11, p, 0.273)
        s.weight(t + beat + 0.017, 0.688 * v, 0.422)
        s.shatter(t + beat + 0.031, 14, 0.472 * v, 0.514)
    s.hit("shimmer", t + 0.321, 0.532, -7, -0.241, 2.49)
    s.hit("scrape", t + 1.297, 0.372, -9, 0.421, 1.41, True)
    s.whoosh(t + 1.641, 1.821, 0.624, 0.578, True)
    s.add(
        t + 1.434,
        Effect(1.666, 319)
        .air(1.38, 2707, 11071, 0.475, 0.025, 0.179, 0.797, 46)
        .gliss(1.573, 1133, 872, 0.146, 0.25, mod=3.14)
        .cascade(0.564, 0.818, 12, 75, 0.096)
        .x,
        0.782,
        0,
        1.478,
    )


def self_drift(j, k):
    return math.sin(j + 1.73 * k) ** 2 * 0.022


def saint(s, t=0):
    s.ambience(t, "choir", 4, 1.143, 3.652)
    s.swing(t + 0.028, 1.46, 0.926, -0.73)
    s.hit("tam", t, 0.43, -11, 0.1, 2.176)
    s.add(
        t,
        Effect(3.979, 344)
        .gliss(1.41, 43.0, 73.416, 0.788, 0.171, mod=1.379, attack=0.452)
        .air(3.274, 99, 909, 0.764, 0.452, 1.177, 1.092, 67)
        .x,
        0.934,
        0.01,
        0.93,
    )
    s.whoosh(t + 1.452, 1.421, 0.492, 0.28)
    for j in range(3):
        k = t + 1.161 + j * 0.26
        s.hit("scrape", k, 0.281, -15 + j * 5, (-1) ** j * 0.611, 1.087)
        s.swing(k, 1.363, 0.724, (-1) ** j * 0.641)
        s.whoosh(k + 0.874, 1.56, 0.419, (-1) ** j * 0.74, True)
        s.hit("anvil", k + 0.914, 0.211, -12 + j * 4, (-1) ** j * 0.538, 0.433)
    s.weight(t + 2.584, 1.555)
    s.tone(t + 2.607, 50, 0.637, 3.89)
    s.shatter(t + 2.584, 37, 0.73, 0.931)
    s.add(
        t + 2.51,
        Effect(1.78, 773)
        .air(1.497, 28, 293, 0.677, 0.03, 0.177, 1.307, 69)
        .air(0.819, 416, 2657, 0.481, 0.092, 0.209, 1.867, 81)
        .x,
        0.79,
        -0.31,
        0.541,
    )


def stingers():
    for i, (name, scene, ch, d) in enumerate(
        [("keeper", keeper, Dm, 3), ("widow", widow, G, 3), ("saint", saint, D, 4)]
    ):
        s = Stage(d, 422 + i)
        scene(s)
        # A short harmonic introduction under each nameplate.
        s.bed(0.036, ch, d - 0.382, 0.663, "fire" if i != 1 else "flow", 1.47 if i == 2 else 0.83, 0.821)
        if i == 0:
            s.down(0, 0.787)
            accent(s, 1.184, ch, 0.81, 0.812)
            s.note("brass", 38, 1.531, 1.328, 0.619)
        if i == 1:
            s.note("trem", 74, 0, 2.72, 0.532, sw=0.633)
            s.note("oo", 70, 0.913, 1.897, 0.661)
            s.note("glock", 86, 1.717, 1.284, 0.319)
        if i == 2:
            s.note("ah", 74, 0.118, 3.48, 0.76, atk=1.81)
            s.note("trem", 77, 1.26, 1.38, 0.416, atk=1.26)
            swell(s, 2.62, 1.44, 0.729)
            accent(s, 2.596, ch, 1.084, 0.84)
        mix = master(fade(s.mix(False, 0.461, 3.8), 0.068, 0.376), -17.84)
        write(name + "-stinger", mix, web=False)
        print(name, len(mix) / SR, "seconds", flush=True)


if __name__ == "__main__":
    stingers()
