"""The Answer · a through-composed cut of the Bellworn themes for the film.
35 bars, 4/4, 120 bpm. Score times are in seconds. Melody times are in beats.
The silence under the second card, the pulled-bell glissando and the downbeat
under the seal are part of this arrangement, not trims of the game loops.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art/audio"))
from score import CYCLE, NIGHT
import numpy as np
import soundfile as sf
from acoustics import F, SR, clock, fade, sample, samples_at, volume
from library import TEMP
from ensemble import A, As, Bb, Bs, C, D, Dm, Eb, Fmaj, G, Score

# The horn call ends on the ninth. Answer it in the high strings a bar later.
CALL = [
    (0, 62, 1.38),
    (1.5, 65, 0.37, 0.78),
    (2, 69, 1.9),
    (4, 70, 1.27),
    (5.5, 69, 0.4, 0.83),
    (6, 65, 1.84),
    (8, 69, 0.81),
    (9, 72, 1.41),
    (10.5, 74, 0.49, 0.89),
    (11, 72, 0.79),
    (12, 67, 1.38),
    (13.5, 65, 0.42),
    (14, 64, 1.59),
]
HEAVE = [
    (0, 50, 0.62),
    (1.5, 50, 0.61, 0.87),
    (3, 50, 0.61),
    (4, 51, 1.45),
    (5.5, 55, 0.38),
    (6, 58, 1.72),
    (8, 62, 1.34),
    (9.5, 58, 0.42, 0.8),
    (10, 57, 1.86),
]
FLIGHT = [
    (0, 62, 1.44),
    (1.5, 65, 0.35),
    (2, 69, 0.9),
    (3, 77, 0.87),
    (4, 76, 1.46),
    (5.5, 74, 0.42),
    (6, 70, 1.87),
    (8, 74, 1.48),
    (9.5, 70, 0.38),
    (10, 69, 0.92),
    (11, 65, 0.86),
]
CROWN = [
    (0, 69, 0.89),
    (1, 74, 1.39),
    (2.5, 76, 0.42),
    (3, 77, 0.81),
    (4, 79, 1.82),
    (6, 77, 0.86),
    (7, 76, 0.89),
    (8, 77, 1.83),
    (10, 74, 1.46),
    (11.5, 72, 0.39),
    (12, 74, 1.8),
    (14, 77, 0.82),
    (15, 79, 0.88),
    (16, 81, 2.87),
]
FALL = [
    (0, 74, 2.16),
    (2.5, 72, 0.47, 0.72),
    (3, 69, 0.89),
    (4, 65, 2.43),
    (6.5, 64, 0.4, 0.78),
    (7, 62, 3.72),
]


def swell(s, t, d=1.513, v=0.84):
    # Align the last transient of the cymbal, whatever that sample's length.
    for i, (kind, pitch, p) in enumerate([("cym", -6, -0.39), ("roll", -3, 0.27)]):
        x = sample(kind, pitch)
        x = fade(x[: samples_at(d)], 0.005, d * 0.393)
        s.add(t - len(x) / SR, x[::-1], v * (1 if i == 0 else 0.48), p, 0.82)


def accent(s, t, ch, weight=1.0, span=0.47):
    a, b, c, e, f = ch
    s.note("bram", a, t, span, 0.92 * weight)
    s.note("brass", b, t + 0.007, span, 0.66 * weight, atk=0.014, sw=0.2)
    s.note("horn", c, t + 0.01, span, 0.69 * weight, atk=0.038)
    s.note("short", a + 12, t, 0.25, 0.82 * weight)
    s.down(t, 1.44 * weight)
    s.hit("timp", t + 0.022, 0.67 * weight, -3, -0.06, 0.91)


def wake(s):
    # One voice reflected in a cluster of fifths.
    s.note("deep", 26, 0, 7.927, 0.937, atk=1.36)
    s.note("cb", 38, 0, 3.967, 0.563, atk=0.96)
    s.note("trem", 57, 0.28, 1.633, 0.432, atk=1.335)
    s.note("oo", 57, 0.175, 3.62, 0.421, sw=0.84)
    swell(s, 2.0, 1.432, 0.46)
    s.note("brass", 38, 2, 1.51, 0.666, atk=0.057, release=0.887)
    s.note("horn", 45, 2, 1.834, 0.558, atk=0.087, release=0.887)
    s.note("oh", 50, 2.17, 1.667, 0.446)
    s.note("vc", 45, 2.19, 1.571, 0.517, p=0.5)
    s.bed(4.0, Bs, 1.911, 0.489, "calm", 1.492, 0.35)
    s.bed(6.0, As, 1.889, 0.608, "calm", 1.593, 0.46)
    voice = [(0, 74, 2.12), (2.5, 72, 0.381, 0.85), (3, 69, 0.763), (4, 64, 2.438), (6.5, 62, 1.22)]
    s.melody("oo", 4.0, voice, 0.48, sw=0.311)
    s.melody("harp", 4.0, voice, 0.42, -12)
    s.note("glock", 86, 4, 0.927, 0.19, room=1.86)
    s.note("glock", 76, 6, 1.68, 0.21, room=1.86)
    # Lift of the head. The second eighth-note group anticipates the cut.
    s.bed(8, D, 1.966, 0.678, "flow", 1.173)
    s.bed(10, A, 1.829, 0.811, "flow", 1.236)
    s.ost(8, D, 0.48)
    s.ost(10, A, 0.81, 0.69, 2)
    for t, vol in [
        (8, 1.0),
        (8.75, 0.58),
        (9.5, 0.75),
        (10, 1.226),
        (10.75, 0.665),
        (11, 0.713),
        (11.5, 0.85),
        (11.75, 0.549),
    ]:
        s.down(t, vol, light=t != 8 and t != 10)
    s.note("horn", 57, 8, 1.87, 0.712, sw=0.562)
    s.note("horn", 58, 10, 0.92, 0.812)
    s.note("horn", 61, 11, 0.912, 0.945)
    s.note("brass", 33, 10, 1.66, 0.836, sw=0.761)
    s.note("trem", 73, 10.171, 1.696, 0.618, atk=1.5)
    swell(s, 12, 1.873, 1.07)


def descent(s):
    for j, ch in enumerate(CYCLE):
        t = 12 + 2 * j
        s.bed(t, ch, 1.916, 0.784, "fire", 0.731, 0.64)
        s.ost(t, ch, 0.851, 0.67, 1 + j)
        s.beat(t, 1.641, [0, 2, 3, 1][j], j == 3)
        s.note("bram", ch[0], t, 0.396, 0.838)
        if j % 2 == 0:
            s.hit("crash", t, 0.611, -5, -0.23, 1.982)
    s.melody("horn", 12, CALL, 1.049, -12, sw=0.14)
    s.melody("vc", 12, CALL, 0.791, -12, p=0.404)
    s.melody("vn", 12, CALL, 0.84, sw=0.332)
    s.melody("flick", 12, CALL, 0.324)
    for t, ch in [(14.5, Bb), (16.5, Fmaj), (18, C)]:
        s.hit("anvil", t, 0.198, -12, 0.181, 0.61)
        s.note("bram", ch[1], t, 0.248, 0.529)
        if t != 18:
            s.down(t, 1.05, True)
    # The ritual of choosing a gift. A softer interlude at the harp.
    s.bed(20, Bs, 1.86, 0.66, "calm", 1.16, 0.52)
    s.note("harp", 46, 20, 2.34, 0.635)
    for i, n in enumerate([53, 57, 62, 69, 74, 69, 65, 62]):
        s.note("harp", n, 20 + 0.25 * i, 1.21, 0.538, p=-0.49 + 0.125 * i)
        if i in [2, 4]:
            s.note("glock", n + 12, 20 + 0.25 * i, 1.221, 0.205)
    s.note("flute", 74, 20.5, 1.295, 0.484, sw=0.448)
    s.hit("tree", 20.11, 0.27, -6, 0.258, 2.21)
    s.bed(22, C, 1.869, 0.767, "flow", 1.01)
    s.ost(22, C, 0.673, 0.332, 2)
    s.down(22.5, 1.43)
    s.hit("taiko", 23.261, 0.608, -1, -0.21, 0.418)
    s.hit("taiko2", 23.493, 0.867, 3, 0.22, 0.489)
    swell(s, 24, 1.367, 0.971)
    s.melody("vc", 20, [(0, 50, 2.17), (2.75, 53, 1.04), (4, 55, 2.27), (6.5, 57, 1.36)], 0.713)
    for j, ch in enumerate([Dm, A]):
        t = 24 + 2 * j
        s.bed(t, ch, 1.889, 0.78, "fire", 1.34)
        s.ost(t, ch, 0.842, 0.781, 1 - j)
        s.beat(t, 1.779, 2 + j, bool(j))
        s.hit("cym", t, 0.621, -8 + j * 4, 0.428 * (1 - 2 * j))
    s.melody("horn", 24, NIGHT[:6], 0.822, -12)
    s.melody("vn", 24, NIGHT[:6], 0.861, sw=0.283)
    s.melody("ah", 24, NIGHT[:6], 0.586, -12)
    swell(s, 28, 1.141, 0.779)


def guardians(s):
    # Three bars each. Anvil and low strings give way to glass and tremolo.
    for i, ch in enumerate([Dm, Eb, Bb]):
        t = 28 + 2 * i
        s.bed(t, ch, 1.861, 0.903, "fire", 1.276, 0.747)
        s.hit("tam", t, 0.473, -7, 0.05, 2.136)
        if i:
            s.ost(t, ch, 0.822, 0.465, i)
        if i == 2:
            s.beat(t, 1.48, 3, True)
    for t, ch, v, d in [
        (28, D, 1.21, 0.431),
        (28.75, D, 0.97, 0.361),
        (29.5, D, 0.96, 0.346),
        (30, Eb, 1.116, 0.757),
        (31, Eb, 1.2, 0.581),
        (32, Bb, 0.97, 0.476),
    ]:
        accent(s, t, ch, v, d)
        s.hit("anvil", t, 0.314 * v, -10, 0.337, 0.794)
    s.melody("vc", 28, HEAVE, 0.87)
    s.melody("horn", 28, HEAVE, 0.963)
    s.melody("va", 28, HEAVE, 0.678, 12)
    s.note("vn", 74, 31, 2.311, 0.527, sw=0.617)
    swell(s, 34, 1.418, 0.971)
    for j, ch in enumerate([G, Eb, As]):
        t = 34 + j * 2
        s.bed(t, ch, 1.933, 0.766, "flow", 1.617)
        s.note("trem", ch[2] + 24, t, 1.778, 0.424)
        s.ost(t, ch, 0.688, 0.937, j + 2)
        s.climb(t, ch, 0.46, j)
        s.beat(t, 1.349, 1 if j == 0 else 3)
    white = [
        (0, 74, 1.27),
        (1.5, 70, 0.451, 0.78),
        (2, 67, 1.82),
        (4, 63, 1.34),
        (5.5, 67, 0.381),
        (6, 70, 1.732),
        (8, 69, 1.396),
        (9.5, 64, 0.436),
        (10, 61, 1.684),
    ]
    s.melody("wind", 34, white, 0.656)
    s.melody("vn", 34, white, 0.791)
    s.melody("glock", 34, white, 0.267, 12)
    s.melody("oh", 34, white, 0.519, -12, sw=0.26)
    s.hit("gong", 34, 0.43, 2, 0.24, 2.662)
    accent(s, 37, Eb, 1.18, 0.722)
    accent(s, 39, As, 1.19, 0.742)
    s.note("brass", 33, 39.11, 0.762, 1.155, sw=0.561)
    swell(s, 39.96, 0.811, 0.784)


def answer(s):
    # A caesura. The reverb fills the void until the time-stretched bell.
    s.note("oo", 57, 40.42, 3.177, 0.623, sw=0.789, atk=1.346)
    s.note("oo", 65, 41.041, 2.532, 0.459, sw=0.763, atk=1.174)
    s.note("oo", 62, 42.01, 1.862, 0.584, sw=0.567, atk=0.464)
    s.note("deep", 38, 41.34, 2.613, 0.827, atk=1.18)
    s.note("trem", 74, 42.52, 1.396, 0.461, atk=1.036)
    for i, t in enumerate([42.0, 42.319, 43.25, 43.511, 44.0, 44.249, 44.638, 44.817, 45.09, 45.285]):
        s.hit("drum2", t, 0.652 + 0.14 * (i // 2), -8 if i % 2 else -4, d=0.617)
    s.bed(44, A, 1.671, 0.83, "flow", 1.743)
    s.note("brass", 33, 44, 1.577, 0.958, sw=0.611)
    s.note("trem", 73, 44, 1.589, 0.813, atk=1.421)
    swell(s, 45.747, 1.751, 1.074)
    for j, ch in enumerate([Dm, Bb, G]):
        t = 46 + 2 * j
        s.bed(t, ch, 1.909, 0.819, "fire", 1.28, 0.61)
        s.ost(t, ch, 0.892, 0.876, j)
        if j:
            s.beat(t, 1.754, 2 + j, j == 2)
        else:
            s.down(46, 1.18)
            s.down(47.5, 1.46, True)
        s.hit("cym", t, 0.611, -7, (-1) ** j * 0.41)
        if j:
            s.note("bram", ch[0], t, 0.491, 1.051)
    s.melody("vn", 46, FLIGHT, 0.841)
    s.melody("vc", 46, FLIGHT, 0.892, -12)
    s.melody("horn", 46, FLIGHT, 0.883, -12)
    s.melody("ah", 46, FLIGHT, 0.66, -12, sw=0.411)
    swell(s, 52, 1.372, 1.14)


def eclipse(s):
    for j, ch in enumerate([D, C, Bb, G, As]):
        t = 52 + j * 2
        d = 1.344 if j == 4 else 1.927
        s.bed(t, ch, d, 0.919, "fire", 1.558, 0.58)
        if j < 2:
            s.down(t, 1.66)
            s.note("brass", ch[1], t, 1.725, 0.852, sw=0.688)
            s.note("trem", ch[-1] + 12, t, 1.813, 0.576, sw=0.615)
            s.climb(t, ch, 0.542, 2)
            s.hit("gong", t, 0.486, -6, 0.226, 2.238)
            for k in [0, 1.5, 3.0]:
                s.hit("taiko", t + k * 0.5, 0.91, -7 if k == 0 else -2, -0.217, 0.681)
        elif j != 4:
            s.beat(t, 1.816, 3, j == 3)
            s.ost(t, ch, 0.91, 0.84, 2)
            s.hit("crash", t, 0.713, -3, -0.27, 2.396)
    s.melody("ah", 52, CROWN, 1.026, -12, sw=0.286)
    s.melody("vn", 52, CROWN, 1.082, sw=0.297)
    s.melody("horn", 52, CROWN, 0.97, -12)
    s.melody("vc", 52, CROWN, 0.93, -12, p=0.454)
    s.melody("glock", 52, CROWN[:7], 0.197)
    s.hit("crash", 54.58, 0.671, -8, 0.37, 1.72)
    swell(s, 56.0, 1.401, 0.94)
    for t, ch in [(56, Bb), (58, G), (59, G), (60, As), (60.5, As)]:
        accent(s, t, ch, 0.96, 0.32)
    s.hit("tam", 60.51, 0.79, -7, -0.269, 1.164)
    s.note("brass", 33, 60.49, 0.864, 1.171)
    # Resolve the open fifth from the prologue under the final title.
    s.bed(62.65, Dm, 3.633, 0.863, "fire", 1.514, 0.742)
    s.bed(66.41, D, 2.384, 0.516, "calm", 1.414, 0.56)
    s.note("deep", 26, 62.65, 4.788, 0.871)
    s.note("brass", 38, 62.65, 2.883, 0.793, atk=0.057)
    s.hit("gong", 62.65, 0.671, -9, 0.191, 4.271)
    accent(s, 62.65, Dm, 1.379, 0.756)
    s.melody("oo", 62.65, FALL, 0.669, sw=0.34)
    s.melody("soft", 62.65, FALL, 0.673, -12)
    s.melody("harp", 62.65, FALL, 0.509)
    s.note("glock", 86, 62.71, 2.92, 0.19)
    s.note("chime", 74, 66.13, 3.39, 0.425, p=-0.379, room=1.539)


def music():
    s = Score(70, 99284, 120)
    for section in (wake, descent, guardians, answer, eclipse):
        section(s)
        print(section.__name__, "arranged", flush=True)
    x = s.mix(False, 0.471, 4.28)
    t = clock(70)
    gain = np.interp(
        t,
        [
            0,
            0.31,
            2.0,
            4.0,
            8.0,
            12.0,
            16.0,
            20.0,
            22.0,
            24.0,
            28.0,
            36.0,
            39.93,
            40.21,
            43.0,
            44.0,
            45.63,
            45.84,
            46.0,
            48.0,
            52.0,
            56.0,
            61.37,
            61.61,
            62.45,
            62.62,
            63.71,
            66.0,
            68.0,
            69.98,
        ],
        [
            0,
            0.88,
            0.87,
            1.167,
            1.026,
            0.911,
            0.897,
            1.014,
            1.051,
            0.931,
            0.899,
            0.981,
            0.981,
            0.13,
            0.626,
            0.858,
            0.879,
            0.0,
            0.728,
            0.929,
            0.954,
            0.926,
            0.89,
            0.0,
            0.0,
            0.874,
            0.922,
            1.0,
            0.791,
            0.0,
        ],
    ).astype(F)
    return fade(x * gain[:, None], 0.069, 0.821)


if __name__ == "__main__":
    # Float stem keeps all the natural headroom until the film is mixed.
    mix = music()
    sf.write(TEMP / "anthem.wav", mix, SR, subtype="FLOAT")
    print("Stem peak", np.max(np.abs(mix)), "level", volume(mix))
