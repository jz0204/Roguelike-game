"""Seamless stereo room tones made from turbulence, droplets, resonance and embers.
The storm is two cycles of the light cue in scenery.js.
"""

import numpy as np
import soundfile as sf
from acoustics import (
    F,
    SR,
    TAU,
    bell,
    clock,
    fade,
    freq,
    master,
    panadd,
    rain,
    reverberate,
    sample,
    samples_at,
    write,
)
from library import TEMP

LENGTH = 22.66
PAD = 5.0
D = LENGTH + 2 * PAD
N = samples_at(LENGTH)


def layers(seed, patches):
    rng = np.random.default_rng(seed)
    data = np.zeros((samples_at(D), 2), dtype=F)
    t = clock(D)
    for i in [0, 1]:
        for lo, hi, level, rate in patches:
            curve = rain(t, 0, rate, rng)
            amp = 0.83 + 0.47 * np.tanh(curve)
            data[:, i] += level * rain(t, lo, hi, rng) * amp
    return rng, data


def wrap(x):
    out = x[samples_at(PAD) : -samples_at(PAD)].copy()
    # Equal-power overlap for uncorrelated ambience.
    n = samples_at(2.24)
    a = np.linspace(0, np.pi / 2, n)[:, None]
    out[:n] = out[:n] * np.sin(a) + x[-samples_at(PAD) :][:n] * np.cos(a)
    return out


def drops(rng, y, count, scale):
    for i in range(count):
        d = rng.uniform(0.022, 0.151)
        t = clock(d)
        base = rng.uniform(463, 3868)
        body = np.sin(TAU * (base * t + (base * 0.514 / d) * t * t)) * np.exp(-t * 8 / d)
        patter = rng.normal(0, 1, len(t)) * np.exp(-t * 16 / d)
        sig = fade((0.647 * body + patter).astype(F), 0.00046, 0.017)
        pos = rng.uniform(0, D)
        panadd(y, pos, sig, scale * rng.uniform(0.028, 0.48), rng.uniform(-1, 1))


def lightning(rng, d):
    z = clock(d)
    sub = rain(z, 34, 78, rng) * 0.439
    body = rain(z, 49, 218, rng) * 0.646
    crack = rain(z, 145, 843, rng) * 0.749 * np.exp(-z * 6.812)
    rumble = 0.52 + 0.197 * np.sin(z * 15.7) * np.sin(5.41 * z) + 0.193 * rain(z, 0, 3.6, rng)
    return fade(((sub + body) * rumble + crack).astype(F) * np.exp(-z * 3 / d), 0.021, d * 0.32)


def storm():
    rng, y = layers(
        300,
        [
            (41, 188, 0.105, 0.58),
            (251, 726, 0.058, 0.31),
            (568, 5819, 0.093, 1.2),
            (4638, 13416, 0.089, 1.86),
        ],
    )
    drops(rng, y, 2243, 1.43)
    for t, a in [(4.128, 0.814), (11.047, 0.59), (15.49, 0.973), (21.912, 0.481)]:
        for dt, m in [(0, 0.826), (0.079, 0.683), (0.43, 0.892), (0.86, 0.736)]:
            panadd(y, PAD + t + dt, lightning(rng, 2.81), a * m, rng.uniform(-0.67, 0.67))
        if t > 19:
            panadd(y, PAD + t - LENGTH, lightning(rng, 3.22), a * 0.833, 0.28)
    return wrap(y)


def foundry():
    rng, y = layers(
        917,
        [
            (46, 151, 0.217, 1.0),
            (105, 449, 0.148, 3.18),
            (350, 1200, 0.086, 6.1),
            (1710, 6846, 0.043, 9.3),
        ],
    )
    for i in range(945):
        d = rng.uniform(0.009, 0.108)
        t = clock(d)
        heat = rain(t, 381, 8432, rng) * np.exp(-t * 12 / d)
        tone = np.sin(TAU * t * rng.uniform(198, 1895)) * np.exp(-t * 8 / d)
        panadd(
            y,
            rng.uniform(0, D),
            fade((heat + tone * 0.571).astype(F), 0.00036, d * 0.25),
            rng.uniform(0.161, 0.96) ** 2,
            rng.uniform(-1, 1),
        )
    for i in range(9):
        panadd(
            y,
            rng.uniform(0.1, D),
            fade(sample("anvil", -19 + i % 4)[:SR], 0.002, 0.48),
            0.341,
            (-1) ** i * 0.65,
        )
    return wrap(y + reverberate(y, 2.46, 0.238))


def rime():
    rng, y = layers(
        623,
        [
            (61, 228, 0.172, 0.416),
            (248, 819, 0.124, 0.392),
            (1178, 3413, 0.068, 0.311),
            (2522, 8975, 0.047, 1.446),
        ],
    )
    for j in range(17):
        d = rng.uniform(1.781, 7.31)
        n = rng.choice([50, 57, 62, 69, 74, 81])
        f = freq(n)
        t = clock(d)
        hiss = rain(t, f * 0.989, f * 1.018, rng)
        sig = fade(hiss, 0.41 * d, 0.552 * d)
        panadd(y, rng.uniform(0, D), sig, rng.uniform(0.0193, 0.0731), rng.uniform(-0.82, 0.82))
    for j in range(28):
        panadd(
            y,
            rng.uniform(0, D),
            bell(1.913, freq(rng.choice([81, 86, 93, 98])), True),
            0.21,
            rng.uniform(-0.95, 0.95),
        )
    return wrap(y + reverberate(y, 4.71, 0.617))


def choir():
    rng, y = layers(
        187,
        [
            (41, 129, 0.134, 0.392),
            (129, 378, 0.091, 0.473),
            (467, 1635, 0.043, 1.11),
            (1930, 6971, 0.037, 1.74),
        ],
    )
    drops(rng, y, 62, 1.461)
    for j in range(6):
        panadd(
            y,
            rng.uniform(0, D),
            bell(5.278, freq(rng.choice([38, 45, 62, 69])), True),
            0.594,
            rng.uniform(-0.6, 0.6),
        )
    for j in range(21):
        panadd(
            y,
            rng.uniform(0, D),
            fade(sample("scrape", -20 + j % 5)[: SR * 2], 0.712, 0.891),
            rng.uniform(0.106, 0.31),
            rng.uniform(-0.92, 0.92),
        )
    return wrap(y + reverberate(y, 4.39, 0.886))


def export():
    slices = []
    for name in ["storm", "foundry", "rime", "choir"]:
        sound = globals()[name]()
        assert len(sound) == N
        print("Mixing", name, flush=True)
        s = master(np.concatenate([sound[-SR:], sound, sound[:SR]]), -27.8)[SR:-SR]
        # Give the MP3 encoder extra context on either side of the loop.
        slices.extend([s[-samples_at(0.17) :], s, s[: samples_at(0.17)]])
        sf.write(TEMP / ("air-" + name + ".wav"), s, SR, subtype="PCM_24")
    write("world", np.concatenate(slices), "144k")


if __name__ == "__main__":
    export()
