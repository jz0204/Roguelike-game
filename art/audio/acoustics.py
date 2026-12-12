"""Offline sampler and acoustics for Bellworn. Times in seconds, levels linear.
A generated stereo impulse models a long, fairly dark stone nave.
"""

import math
from functools import lru_cache
import subprocess
import numpy as np
import soundfile as sf
import soxr
from scipy import signal, ndimage
from library import CACHE, samples, FILES, TEMP

ROOT = FILES.parents[1]
AUDIO = ROOT / "assets/audio"
SR = 44100
TAU = math.tau
F = np.float32
TEMP.mkdir(parents=True, exist_ok=True)
AUDIO.mkdir(parents=True, exist_ok=True)


def samples_at(d):
    return round(d * SR)


def freq(n):
    return 440 * 2 ** ((n - 69) / 12)


def clock(d):
    return np.arange(samples_at(d)) / SR


def db(v):
    return 10.0 ** (v / 20.0)


def filtered(x, lo=0, hi=0, order=2):
    y = x
    if lo:
        y = signal.sosfilt(signal.butter(order, lo, fs=SR, btype="highpass", output="sos"), y, axis=0)
    if hi:
        y = signal.sosfilt(signal.butter(order, hi, fs=SR, btype="lowpass", output="sos"), y, axis=0)
    return y.astype(F)


def ramp(t, attack, release):
    return (
        np.sin(
            np.pi
            / 2
            * np.minimum(
                np.clip((t[-1] - t) / max(0.0001, release), 0, 1), np.clip(t / max(0.0001, attack), 0, 1)
            )
        )
        ** 2
    )


def fade(x, attack=0.004, release=0.04):
    y = x.copy()
    for d, sl in ((attack, 1), (release, -1)):
        size = min(len(x), samples_at(d))
        if size:
            gain = np.sin(np.linspace(0, np.pi * 0.5, size, dtype=F)) ** 2
            y[::sl][:size] *= gain[:, None] if y.ndim == 2 else gain
    return y


def panadd(track, start, sound, level=1, p=0):
    """Mix into a mono or stereo destination, including pickup notes."""
    i = samples_at(start)
    offset = max(0, -i)
    i = max(0, i)
    n = min(len(sound) - offset, len(track) - i)
    if n <= 0:
        return
    dest = track[i : i + n]
    src = sound[offset : offset + n]
    if dest.ndim == 1:
        dest += level * (src if src.ndim == 1 else src.mean(axis=1))
    else:
        p = max(-1, min(1, p))
        if src.ndim == 1:
            dest[:, 0] += level * math.sqrt(1 - p) * src
            dest[:, 1] += level * math.sqrt(1 + p) * src
        else:
            dest[:, 0] += level * math.sqrt(1 - p) * src[:, 0]
            dest[:, 1] += level * math.sqrt(1 + p) * src[:, 1]


def speed(x, ratio):
    return soxr.resample(x, SR * ratio, SR, quality="HQ") if abs(ratio - 1) > 0.00003 else x


def volume(x, window=0.12):
    size = min(samples_at(window), len(x))
    levels = np.mean(x[: len(x) // size * size].reshape(-1, size, *x.shape[1:]) ** 2, axis=1)
    return float(np.sqrt(np.amax(levels)) + 1e-8)


def normal(x, want=0.1, window=0.12):
    return x * (want / volume(x, window))


@lru_cache(164)
def dry(key):
    x, rate = sf.read(CACHE / (key + ".wav"), dtype="float32", always_2d=True)
    if rate != SR:
        x = soxr.resample(x, rate, SR)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    x = x[:, :2]
    # Remove only pre-roll. Preserve the noise and the bow in the attack.
    am = np.max(abs(x), axis=1)
    first = np.argmax(am > max(0.00002, np.max(am) * 0.035))
    x = x[max(0, first - samples_at(0.006)) :]
    x = filtered(x, 24)
    x = fade(x, 0.001, 0.09)
    return normal(x, 0.105)


@lru_cache(370)
def sample(key, tuning=0):
    return speed(dry(key), 2 ** (tuning / 12))


@lru_cache(500)
def pitched(name, note, choice=0):
    notes = [int(k.split("-")[1]) for k in samples if k.startswith(name + "-") and k.endswith("-0")]
    # VSCO's harp follows scientific pitch notation. Other sections use C3=60.
    goal = note + 12 if name == "harp" else note
    ref = min(notes, key=lambda n: abs(goal - n))
    alt = f"{name}-{ref}-{choice}"
    key = alt if alt in samples else f"{name}-{ref}-0"
    adjust = {"harp": 0.107, "glock": -0.1}.get(name, 0)
    return sample(key, goal - ref + adjust)


def rain(t, lo, hi, rng):
    x = filtered(rng.normal(0, 1, len(t)).astype(F), lo, hi)
    return x / max(0.001, np.std(x))


def bell(d, f0=293.6648, soft=False):
    """Inharmonic bell with near-unison mode splitting and a minor third tierce."""
    t = clock(d)
    y = np.zeros(len(t))
    modes = [
        (0.5, 0.62, 0.46),
        (1.0, 1.0, 0.56),
        (1.19, 0.485, 0.88),
        (1.507, 0.261, 0.83),
        (2.003, 0.523, 0.879),
        (2.514, 0.137, 1.43),
        (2.973, 0.126, 1.621),
        (3.112, 0.18, 2.13),
        (4.103, 0.176, 1.62),
        (4.91, 0.081, 2.07),
        (5.424, 0.163, 4.83),
        (7.025, 0.083, 6.241),
        (9.141, 0.031, 8.56),
        (11.286, 0.046, 9.847),
        (13.321, 0.06, 21.43),
        (17.523, 0.032, 16.827),
    ]
    for i, (mode, level, decay) in enumerate(modes):
        if mode * f0 > 16600:
            continue
        a = TAU * t * (f0 * mode)
        split = 0.00183 + 0.0011 * np.cos(i * 11.027)
        y += (
            level
            / (1 + mode**2 * 0.15 if soft else 1)
            * (np.sin(a + 0.77 * i) + 0.58 * np.sin(a * (1 + split) - 0.397 * i))
            * np.exp(-decay * t * (f0 / 277) ** 0.43)
        )
    return fade(normal(y.astype(F)), 0.007 if soft else 0.0016, min(d * 0.42, 1.43))


@lru_cache(18)
def impulse(seconds, channel=0, color=0):
    rng = np.random.default_rng(321904 + channel * 411 + color)
    t = clock(seconds)
    scale = seconds / 3.8
    ir = np.zeros_like(t)
    # High frequencies damp more rapidly with every reflection.
    for lo, hi, level, decay in [
        (130, 1400, 1.2, 1.0),
        (1035, 5148, 0.84, 1.48),
        (4295, 10056, 0.39, 2.61),
    ]:
        ir += rain(t, lo, hi, rng) * level * np.exp(-t * (6.91 * decay / seconds))
    ir *= np.clip((t - 0.026 * scale) / (0.084 * scale), 0, 1)
    ir /= np.linalg.norm(ir)
    for i, ms in enumerate([33, 47, 61, 83, 102, 124, 153, 209, 241]):
        n = samples_at(0.001 * ms * scale * (0.87 + 0.26 * rng.random()))
        ir[n] += (0.361 if not i % 3 else -0.246) * (0.84**i)
    return filtered(ir.astype(F), 104, 9208)


def reverberate(x, seconds=3.8, wet=0.36, full=False):
    duration = len(x) + samples_at(seconds) - 1 if full else len(x)
    result = np.zeros((duration, *x.shape[1:]), dtype=F)
    if x.ndim == 2:
        mid = x.mean(axis=1)
        for c in (0, 1):
            send = 0.48 * mid + 0.52 * x[:, c]
            result[:, c] = signal.oaconvolve(send, impulse(seconds, c))[:duration] * wet
    else:
        result[:] = signal.oaconvolve(x, impulse(seconds))[:duration] * wet
    return result


def limiter(x, ceiling=0.87):
    # A linked lookahead limiter keeps transients intact and the mix centred.
    peak = np.max(abs(x), axis=1) if x.ndim > 1 else abs(x)
    n = samples_at(0.087)
    peak = ndimage.maximum_filter1d(peak, n, origin=n // 2 - samples_at(0.018))
    drop = np.maximum(1.0, peak / ceiling)
    drop = ndimage.uniform_filter1d(drop, samples_at(0.023))
    gain = 1 / np.maximum(drop, 1.0)
    y = x * gain[:, None] if x.ndim > 1 else x * gain
    return np.clip(y, -ceiling, ceiling)


def master(x, loudness=-17):
    import pyloudnorm as pyln

    meter = pyln.Meter(SR)
    x = filtered(x, 27, 17700)
    x *= db(loudness - meter.integrated_loudness(x))
    y = limiter(x)
    print(
        "Loudness",
        round(meter.integrated_loudness(y), 2),
        "LUFS / peak",
        round(20 * np.log10(np.max(abs(y))), 2),
        "dBFS",
        flush=True,
    )
    return y


def write(name, x, rate="160k", web=True):
    raw = TEMP / (name + ".wav")
    sf.write(raw, x, SR, subtype="PCM_24")
    if web:
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(raw),
                "-ar",
                str(SR),
                "-codec:a",
                "libmp3lame",
                "-b:a",
                rate,
                "-write_xing",
                "1",
                str(AUDIO / (name + ".mp3")),
            ],
            check=True,
        )
