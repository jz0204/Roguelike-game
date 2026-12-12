"""Mix the recorded cast/impact cues with the original score and foley.
Run after anthem.py and the game takes. Use --proof for test captures.
"""

import os
import json
from foley import Stage, armor, keeper, saint, tower, widow
import numpy as np
import soundfile as sf
from acoustics import F, SR, bell, fade, freq, master, samples_at, speed, write
from library import TEMP
from pathlib import Path
import sys
import pyloudnorm as pyln

FILM = Path(os.environ.get("BELL_FILM", "/tmp/bell/film"))


def stretch(x, times, gains):
    time = np.linspace(0, len(x) / SR, len(x), endpoint=False)
    return x * np.interp(time, times, gains).astype(F)[:, None]


def fx():
    s = Stage(70, 60218)
    tower(s)
    armor(s)
    keeper(s, 28.0)
    widow(s, 34.0)
    saint(s, 52.0)
    # Motion before a cut belongs in the next shot's sound field.
    for t, d, vol, p in [
        (4, 0.84, 0.48, -0.39),
        (7.97, 1.28, 0.493, -0.26),
        (14.49, 0.491, 0.578, -0.55),
        (16.49, 0.679, 0.63, 0.49),
        (17.993, 0.554, 0.62, -0.43),
        (20.0, 0.827, 0.488, 0.52),
        (22.517, 0.641, 0.536, 0.67),
        (23.97, 0.641, 0.763, 0.65),
        (25.957, 0.418, 0.677, -0.64),
        (27.93, 1.17, 0.924, 0.61),
        (30.98, 0.778, 0.84, -0.22),
        (33.936, 1.038, 0.943, 0.538),
        (36.968, 0.833, 0.822, -0.367),
        (39.926, 1.123, 0.759, 0.387),
        (43.937, 0.912, 0.819, -0.463),
        (47.97, 0.656, 0.856, 0.86),
        (49.957, 0.661, 0.827, -0.723),
        (51.979, 0.995, 0.786, 0.31),
        (55.912, 0.824, 0.792, -0.637),
        (58.937, 0.517, 0.667, 0.78),
    ]:
        s.whoosh(t, d, vol, p, t in [20.0, 22.517, 33.936, 36.968, 47.97])
    s.ambience(3.71, "storm", 4.85, 1.146, 15.04)
    s.ambience(11.69, "storm", 8.89, 0.839, 3.11)
    s.ambience(19.72, "choir", 8.472, 0.728, 1.92)
    s.ambience(30.63, "foundry", 3.834, 0.843, 8.81)
    s.ambience(36.58, "rime", 3.43, 1.013, 7.431)
    s.ambience(40.0, "choir", 4.37, 0.968, 13.139)
    s.ambience(43.61, "rime", 4.71, 0.766, 1.241)
    s.ambience(47.73, "storm", 4.55, 0.867, 11.819)
    s.ambience(55.65, "foundry", 6.0, 0.836, 14.23)
    s.ambience(62.11, "storm", 7.81, 0.943, 6.055)
    # Frost and electricity. Subtle reinforcement underneath the actual cues.
    s.shatter(12.076, 12, 0.639, 0.57)
    s.weight(16.793, 0.667, 0.68)
    s.shatter(18.344, 11, 0.554, 0.414)
    s.shatter(21.117, 10, 0.582, 0.38)
    s.weight(24.412, 0.673, 0.74)
    s.weight(26.238, 0.612, 0.52)
    s.shatter(38.116, 26, 0.611, 0.988)
    s.weight(38.058, 0.701, 0.36)
    # A bell inhaling its own tail. Leave a clean gap before impact.
    s.add(42.273, bell(3.521, freq(50), True)[::-1], 0.785, -0.13, 0.527)
    s.whoosh(45.56, 1.58, 0.617, 0.36, True)
    s.toll(46.0, 1.075, 4.118)
    s.shatter(46.226, 42, 0.838, 0.876)
    s.whoosh(46.842, 1.095, 0.891, 0.947, True)
    s.whoosh(47.093, 0.817, 0.524, -0.863, True)
    s.weight(48.676, 0.818, 0.36)
    s.hit("thunder", 51.036, 0.451, -6, -0.31, 1.19)
    s.weight(58.038, 0.838, 0.684)
    s.shatter(58.053, 16, 0.851, 0.737)
    s.weight(60.498, 1.057)
    s.whoosh(60.89, 0.622, 0.943, 0.788, True)
    s.whoosh(61.463, 0.683, 0.802, -0.76)
    s.whoosh(62.632, 1.24, 0.535, -0.41)
    s.toll(62.653, 1.091, 7.06)
    s.shatter(62.826, 32, 0.629, 1.822)
    x = s.mix(False, 0.552, 4.873)
    return stretch(
        x,
        [
            0,
            0.25,
            4,
            4.9,
            8,
            11.98,
            19,
            28,
            34,
            40,
            40.324,
            42.1,
            45.648,
            45.894,
            45.996,
            46.0,
            47.9,
            54,
            57.81,
            61.483,
            61.657,
            62.012,
            62.64,
            63.0,
            68.6,
            69.969,
        ],
        [
            0,
            0.913,
            0.927,
            0.617,
            0.697,
            0.829,
            0.771,
            0.893,
            0.996,
            0.917,
            0.19,
            0.57,
            0.68,
            0.015,
            0.015,
            0.979,
            0.884,
            0.823,
            0.885,
            0.947,
            0.0,
            0.0,
            0.77,
            0.881,
            0.628,
            0.0,
        ],
    )


def gameplay(proof):
    key = "proof-" if proof else ""
    edit = json.loads((FILM / "edit.json").read_text())
    x, r = sf.read(TEMP / "effects.wav", dtype="float32")
    assert x.ndim == 1 and r == SR
    s = Stage(70, 970271)
    # Lift transient actions. Reduce repeated high-frequency sounds, avoid
    # changing the note of a tonal event when changing film speed.
    levels = {
        "hit": 0.596,
        "kill": 0.925,
        "cast0": 1.247,
        "cast1": 0.89,
        "cast2": 1.37,
        "cast3": 1.023,
        "cast4": 1.153,
        "cast5": 1.16,
        "bell": 0.723,
        "beam": 1.291,
        "ouch": 0.785,
        "tick": 0.36,
        "coin": 0.531,
        "arc": 1.24,
        "dash": 1.326,
        "step": 0.961,
        "shield": 0.721,
        "hostile": 0.76,
        "roar": 0.686,
        "charge": 0.657,
        "ward": 0.821,
        "take": 0.866,
        "boom": 0.79,
    }
    events = []
    for item in edit:
        if item["kind"] != "game":
            continue
        data = json.loads((FILM / (key + item["scene"]) / "capture.json").read_text())
        if data["shot"] != item:
            raise ValueError("Capture out of date for " + item["scene"])
        sounds = data["sounds"]
        events.extend(data["events"])
    events.extend(
        [
            (19.988, "page", 0.54, -0.11, 1.0),
            (21.066, "hover", 0.78, 0, 1.0),
            (22.426, "take", 0.854, 0, 1.0),
        ]
    )
    tonal = ["bell", "take", "gate", "charge", "ward", "heal", "hover"]
    for t, name, gain, pan, rate in sorted(events, key=lambda event: event[0]):
        start, duration = map(samples_at, sounds[name])
        source = x[start : start + duration]
        if name not in tonal:
            var = s.rng.uniform(0.936, 1.032) * np.clip(rate**0.54, 0.627, 1.116)
            source = speed(source, var)
        elif name == "bell" and t > 46.4 and t < 48.0:
            gain *= 0.637
        s.add(t, source, gain * levels.get(name, 1.0), pan, 0.384)
    print("Mixed", len(events), "controller and simulation cues", flush=True)
    x = s.mix(False, 0.352, 2.629)
    return stretch(
        x,
        [
            0,
            12.0,
            27.796,
            28.471,
            30.92,
            31.067,
            33.93,
            34.51,
            36.94,
            37.16,
            39.952,
            40.261,
            44.0,
            45.656,
            45.91,
            45.996,
            46.2,
            47.9,
            51.897,
            52.429,
            55.963,
            56.033,
            59.51,
            61.457,
            61.608,
            70.0,
        ],
        [
            0,
            1.14,
            1.127,
            0.23,
            0.37,
            0.996,
            0.93,
            0.17,
            0.376,
            0.915,
            1.0,
            0.0,
            0.99,
            0.742,
            0.0,
            0.0,
            0.752,
            0.983,
            0.98,
            0.0,
            0.34,
            0.913,
            0.943,
            0.873,
            0.0,
            0.0,
        ],
    )


def report(label, x):
    meter = pyln.Meter(SR)
    avg = lambda y: 10 * np.log10(np.mean(y**2) + 1.0e-10)
    print(
        label
        + "   LUFS %.2f   RMS %.2f   peak %.2f dBFS"
        % (meter.integrated_loudness(x), avg(x), 20 * np.log10(np.max(abs(x)))),
        flush=True,
    )
    q = x.reshape(35, 2 * SR, 2)
    print("Two-second RMS  " + " ".join(str(round(avg(y))) for y in q), flush=True)


def mix(proof=False):
    music, r = sf.read(TEMP / "anthem.wav", dtype="float32")
    assert r == SR and len(music) == samples_at(70)
    path = TEMP / "film-sound.wav"
    if not path.exists() or "--rebuild" in sys.argv:
        sf.write(path, fx(), SR, subtype="FLOAT")
    sync = sf.read(path, dtype="float32")[0]
    game = gameplay(proof)
    # Preserve the clarity of the lead line while bringing the foreground
    # impacts forward. The attack at 46 s has the last word.
    music = stretch(
        music,
        [
            0,
            1.869,
            2.0,
            3.0,
            5.0,
            10.0,
            12.0,
            26.0,
            28.0,
            34.0,
            39.0,
            40.0,
            43.0,
            45.722,
            46.0,
            46.5,
            48.0,
            52.0,
            55.0,
            58.0,
            61.6,
            62.0,
            62.61,
            64.0,
            70.0,
        ],
        [
            0.748,
            0.804,
            0.491,
            0.644,
            0.857,
            0.763,
            0.722,
            0.749,
            0.641,
            0.688,
            0.714,
            0.738,
            0.834,
            0.737,
            0.347,
            0.494,
            0.707,
            0.744,
            0.72,
            0.653,
            0.627,
            0.667,
            0.624,
            0.751,
            0.723,
        ],
    )
    sync *= 0.682
    game *= 0.743
    for k, y in [("Orchestra", music), ("Foley", sync), ("Gameplay", game)]:
        report(k, y)
    combined = fade(music + game + sync, 0.238, 0.725)
    # Soft saturation followed by linked stereo peak control.
    combined = 1.199 * np.tanh(combined / 1.199)
    final = master(combined, -14.46)
    report("Final", final)
    write("proof" if proof else "film", final, web=False)


if __name__ == "__main__":
    mix("--proof" in sys.argv)
