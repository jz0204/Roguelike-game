"""Original looping themes for Bellworn. Durations are in beats unless specified."""

import sys, time
from ensemble import A, As, Bb, Bs, C, D, Dm, Eb, Fmaj, G, Score
import numpy as np
from acoustics import SR, master, write

# Four bars over Dm – Bb – F – C. The falling second and open fifth become
# the bell in the distance, the chase, and the answer of the Drowned Choir.
ANSWER = [
    (0, 69, 2.21),
    (2.5, 65, 0.43, 0.82),
    (3, 64, 0.81, 0.85),
    (4, 62, 1.47),
    (5.5, 65, 0.47, 0.88),
    (6, 69, 1.37),
    (8, 72, 2.33, 1.03),
    (10.5, 69, 0.48, 0.85),
    (11, 67, 0.79),
    (12, 64, 2.66),
    (15, 62, 0.71, 0.64),
]
NIGHT = [
    (0, 69, 1.33),
    (1.5, 74, 1.24),
    (3, 76, 0.87),
    (4, 77, 1.79),
    (6, 76, 0.86),
    (7, 74, 0.92),
    (8, 72, 1.48),
    (9.5, 69, 0.39),
    (10, 67, 0.82),
    (11, 65, 0.81),
    (12, 64, 1.35),
    (13.5, 62, 1.29),
    (15, 61, 0.8, 0.78),
]
EMBER = [
    (0, 62, 1.33),
    (1.5, 65, 0.42),
    (2, 69, 1.79),
    (4, 67, 1.36),
    (5.5, 69, 0.46),
    (6, 72, 1.67),
    (8, 74, 2.73),
    (11, 72, 0.88),
    (12, 69, 1.63),
    (14, 65, 0.83),
    (15, 64, 0.75, 0.74),
]
RISE = [
    (0, 65, 1.45),
    (1.5, 69, 0.38, 0.78),
    (2, 74, 1.72),
    (4, 76, 1.56),
    (6, 79, 0.96),
    (7, 76, 0.88, 0.79),
    (8, 77, 1.26),
    (9.5, 76, 0.49),
    (10, 74, 1.29),
    (11.5, 72, 0.49),
    (12, 69, 3.43),
]
CHORUS = [
    (0, 74, 2.31),
    (2.5, 72, 0.45),
    (3, 69, 0.73),
    (4, 70, 1.43),
    (5.5, 69, 0.36),
    (6, 65, 1.94),
    (8, 69, 0.95),
    (9, 72, 2.42),
    (12, 67, 1.27),
    (13.5, 69, 0.41),
    (14, 67, 0.62),
    (15, 64, 0.71),
]
THRONE = [
    (0, 67, 1.47),
    (1.5, 65, 0.41),
    (2, 62, 1.85),
    (4, 63, 1.98),
    (6, 67, 1.37),
    (7.5, 69, 0.41),
    (8, 70, 1.29),
    (9.5, 69, 0.48),
    (10, 65, 0.79),
    (11, 62, 0.96),
    (12, 64, 2.45),
    (14.5, 62, 0.43, 0.78),
    (15, 61, 0.92),
]
MIDNIGHT = [
    (0, 69, 0.8),
    (1, 74, 0.91),
    (2, 76, 1.82),
    (4, 77, 2.95),
    (7, 79, 0.76),
    (8, 81, 1.83),
    (10, 79, 0.77),
    (11, 77, 0.89),
    (12, 76, 2.75),
    (15, 73, 0.79),
]
CYCLE = [D, Bb, Fmaj, C]
ROUND = [Bs, C, Dm, D]
BRIDGE = [G, Eb, Bb, A]
FINAL = [D, Bs, G, As]


def title():
    # Lanterns on the Deep, 24 bars at 72 BPM, 80 seconds.
    s = Score(80, 103, 72)
    bar = s.b * 4
    changes = CYCLE + [D, Bs, G, A] + ROUND + [G, Bb, As, A] + CYCLE + [G, Bs, As, A]
    for j, ch in enumerate(changes):
        t = j * bar
        section = j // 4
        v = [0.287, 0.482, 0.57, 0.677, 0.772, 0.513][section]
        s.bed(
            t,
            ch,
            bar * 0.977,
            v,
            "calm" if section not in [3, 4] else "flow",
            [0, 0.54, 0.81, 1.076, 1.42, 0.94][section],
            0.716,
        )
        if section:
            s.climb(t, ch, [0, 0.362, 0.457, 0.493, 0.372, 0.334][section], j // 2)
        else:
            for beat, n, vel in [
                (0, ch[0], 0.63),
                (1.5, ch[2], 0.46),
                (2, ch[3], 0.49),
                (3.5, ch[4], 0.381),
            ]:
                s.note("harp", n, t + beat * s.b, 2.26, vel)
        if j in [0, 4, 12, 16]:
            s.tone(t, 50 if j != 12 else 43, 0.36 if j != 16 else 0.469, 5.26)
        if j in [6, 10, 15, 19]:
            s.hit("cym", t + bar - 2.82, 0.197, -4, 0.413, 2.82, True)
        if j in [8, 12, 16, 20]:
            s.down(t, 0.427 if j in [12, 16] else 0.318, True)
            s.hit("tam", t, 0.211, -8, 0.24, 3.6)
        if section in [3, 4]:
            s.note("trem", ch[3] + 12, t, bar * 0.96, 0.142, sw=0.63)
            s.note("horn", ch[1], t, bar * 0.936, 0.254, sw=0.584)
    s.melody("harp", 0, ANSWER, 0.85)
    s.melody("chime", 0, ANSWER, 0.211, 12)
    s.melody("soft", bar * 4, NIGHT, 0.642, -12, sw=0.314)
    s.melody("flute", bar * 4, NIGHT, 0.206, 0, sw=0.471, room=1.482)
    s.melody("wind", bar * 8, RISE, 0.453, 0, sw=0.226, room=1.371)
    s.melody("soft", bar * 8, RISE, 0.61, -12, sw=0.334)
    s.melody(
        "vn",
        bar * 12,
        [
            (0, 70, 2.75),
            (3, 69, 0.91),
            (4, 65, 1.72),
            (6, 69, 1.91),
            (8, 74, 2.96),
            (11, 72, 0.85),
            (12, 73, 3.74),
        ],
        0.68,
        sw=0.42,
    )
    s.melody(
        "soft",
        bar * 12,
        [
            (0, 55, 2.31),
            (2.5, 57, 0.37),
            (3, 58, 0.79),
            (4, 62, 2.77),
            (7, 60, 0.82),
            (8, 57, 3.67),
            (12, 52, 3.43),
        ],
        0.557,
        sw=0.47,
    )
    s.melody("vn", bar * 16, CHORUS, 0.74, sw=0.27)
    s.melody("flute", bar * 16, CHORUS, 0.31, sw=0.36, room=1.31)
    s.melody("vc", bar * 16, ANSWER, 0.436, -12, sw=0.39)
    s.melody("chime", bar * 16, ANSWER, 0.14, 12)
    end = [
        (0, 70, 2.21),
        (2.5, 69, 0.462),
        (3, 67, 0.79),
        (4, 65, 2.91),
        (7, 62, 0.8),
        (8, 64, 3.21),
        (12, 61, 1.71),
        (14, 57, 1.53),
    ]
    s.melody("soft", bar * 20, end, 0.552, -12)
    s.melody("harp", bar * 20, end, 0.721)
    s.melody("chime", bar * 20, end, 0.158, 12)
    return s.mix(True, 0.666, 4.628)


def battle():
    # Salt and Silver, 48 bars at 120 BPM, 96 seconds.
    s = Score(96, 442, 120)
    changes = (
        CYCLE
        + FINAL
        + ROUND
        + [G, C, D, A]
        + CYCLE
        + [D, Bb, G, A]
        + ROUND
        + BRIDGE
        + CYCLE
        + FINAL
        + ROUND
        + [G, Bs, As, A]
    )
    for j, ch in enumerate(changes):
        t = j * 2
        k = j // 4
        power = [0.744, 0.813, 0.65, 0.768, 0.981, 1.01, 0.558, 0.661, 1.0, 1.038, 0.817, 0.852][k]
        s.bed(
            t,
            ch,
            1.927,
            power * 0.67,
            "flow" if k not in [1, 5, 8, 9] else "fire",
            0.634 if k in [2, 4, 6, 8, 9] else 0,
            0.54,
        )
        if k != 6:
            s.ost(t, ch, 0.682 * power, 0.622 if k in [1, 4, 5, 8, 9] else 0.372, (j % 3 if j % 4 else 0))
            s.beat(t, 1.57 * power, [0, 2, 0, 1, 2, 3, 0, 0, 3, 2, 1, 0][k], j in [7, 15, 23, 31, 39])
        else:
            s.hit("taiko2", t, 0.648, -3, -0.17, 0.91)
            s.note("short", ch[1], t + 0.726, 0.24, 0.476)
            s.note("short", ch[2], t + 1.492, 0.25, 0.517)
        if k in [0, 2, 6, 7, 10, 11]:
            s.climb(t, ch, 0.412 if k != 6 else 0.612, j)
        if j in [0, 8, 16, 24, 32, 40]:
            s.tone(t, 50 if j % 16 == 0 else 46, 0.331, 3.51)
            s.hit("cym", t, 0.42, -6, -0.413, 2.25)
        if j in [3, 7, 14, 23, 27, 31, 39, 46]:
            s.hit("cym", t - 0.011, 0.34, -5, 0.247, 1.987, True)
        if k in [1, 3, 5, 7, 9, 11] and j % 4 in [2, 3]:
            s.note("trem", ch[4] + 12, t, 1.974, 0.219, sw=0.691)
        if k in [4, 5, 8, 9]:
            s.note("bram", ch[0], t, 0.394, 0.783)
            s.note("horn", ch[1], t + 0.749, 0.27, 0.611)
            s.hit("ghost", t + 0.981, 0.47, -3, 0.32, 0.47)
    s.melody("vc", 0, ANSWER, 0.669, -12)
    s.melody("glock", 0, ANSWER, 0.182, 12)
    s.melody("vn", 8, NIGHT, 0.677, sw=0.27)
    s.melody("wind", 16, RISE, 0.439, room=1.172)
    s.melody("soft", 16, RISE, 0.559, -12)
    s.melody(
        "horn",
        24,
        [
            (0, 58, 2.82),
            (3, 57, 0.9),
            (4, 55, 2.39),
            (6.5, 57, 0.42),
            (7, 60, 0.92),
            (8, 62, 3.24),
            (12, 61, 3.45),
        ],
        0.572,
        sw=0.4,
    )
    s.melody("vn", 32, CHORUS, 0.781, sw=0.228)
    s.melody("vc", 32, CHORUS, 0.71, -12)
    s.melody("horn", 32, ANSWER, 0.384, -12)
    s.melody("vn", 40, MIDNIGHT, 0.67, sw=0.217)
    s.melody("horn", 40, NIGHT, 0.662, -12)
    s.melody("flute", 48, RISE, 0.422, room=1.46)
    s.melody("harp", 48, RISE, 0.657)
    s.melody("vc", 56, THRONE, 0.721, -12)
    s.melody("wind", 56, THRONE, 0.367, room=1.314)
    s.melody("vn", 64, CHORUS, 0.824, sw=0.35)
    s.melody("horn", 64, CHORUS, 0.67, -12, sw=0.19)
    s.melody("glock", 64, ANSWER, 0.191, 12)
    s.melody("vn", 72, NIGHT, 0.79, sw=0.34)
    s.melody("vc", 72, NIGHT, 0.781, -12)
    s.melody("horn", 80, RISE, 0.68, -12)
    tail = [
        (0, 62, 2.46),
        (2.5, 65, 0.39),
        (3, 67, 0.8),
        (4, 69, 2.76),
        (7, 65, 0.87),
        (8, 64, 1.35),
        (9.5, 62, 1.8),
        (12, 61, 2.69),
        (15, 57, 0.74),
    ]
    s.melody("va", 88, tail, 0.722)
    s.melody("harp", 88, tail, 0.518)
    return s.mix(True, 0.421, 3.312)


def guardian():
    # Dies Maris, 56 bars at 140 BPM, 96 seconds.
    s = Score(96, 1245, 140)
    bar = s.b * 4
    changes = (
        BRIDGE
        + [D, Eb, Bs, A]
        + CYCLE
        + FINAL
        + ROUND
        + BRIDGE
        + CYCLE
        + [D, Bb, G, A]
        + BRIDGE
        + [D, Eb, Bb, A]
        + ROUND
        + BRIDGE
        + CYCLE
        + FINAL
    )
    for j, ch in enumerate(changes):
        t = bar * j
        k = j // 4
        amp = [1.0, 0.967, 0.838, 0.893, 0.583, 0.8, 1.055, 0.977, 1.0, 0.996, 0.651, 0.844, 1.08, 1.03][
            k
        ]
        choir = [1.37, 1.284, 0.574, 0.667, 1.0, 1.0, 1.34, 1.18, 1.34, 0.944, 0.8, 0.931, 1.53, 1.46][k]
        s.bed(t, ch, bar * 0.932, amp * 0.809, "flow" if k in [4, 10] else "fire", choir, 0.617)
        s.beat(t, 1.786 * amp, [2, 3, 1, 2, 0, 2, 3, 1, 2, 3, 0, 1, 3, 2][k], j % 8 == 7)
        if k not in [0, 4, 10] or j % 4 > 1:
            s.ost(t, ch, 0.84 * amp, 0.773 if k not in [4, 10] else 0.49, j % 3)
        else:
            s.climb(t, ch, 0.43, j)
        if k not in [4, 10]:
            for beat, v in (
                [(0, 1.0), (1.5, 0.74), (3, 0.84)] if k in [0, 1, 7, 8, 9] else [(0, 0.92), (2, 0.831)]
            ):
                s.note("bram", ch[0], t + s.b * beat, 0.273, amp * v * 0.846)
                s.note("short", ch[1], t + s.b * beat, 0.251, amp * v * 0.808)
                s.note("brass", ch[1], t + s.b * beat, 0.212, amp * v * 0.654)
        if j % 4 == 0:
            s.hit("crash" if not j % 8 else "cym", t, 0.512 * amp, -9, -0.315, 2.416)
            s.hit("gong", t, 0.466 * amp, -3, 0.17, 3.687)
        if j % 8 == 0:
            s.tone(t, ch[0] + 12, 0.542, 3.22)
        if j % 8 in [6, 7] or j in [3, 19, 43]:
            s.note("trem", ch[4] + 12, t, bar, 0.331 * amp, sw=0.613)
            s.hit("cym", t, 0.42, -8, 0.39, bar, True)
        if k in [0, 1, 5, 8, 9, 11, 12, 13]:
            for beat in [1.5, 3]:
                s.hit("anvil", t + s.b * beat, 0.184, -13, 0.46, 0.338)
    for k, line in enumerate(
        [
            THRONE,
            MIDNIGHT,
            CHORUS,
            NIGHT,
            RISE,
            THRONE,
            CHORUS,
            NIGHT,
            THRONE,
            MIDNIGHT,
            RISE,
            THRONE,
            CHORUS,
            NIGHT,
        ]
    ):
        t = k * 4 * bar
        if k in [4, 10]:
            s.melody("wind", t, line, 0.517)
            s.melody("soft", t, line, 0.761, -12)
            s.melody("chime", t, line, 0.19, 12)
        else:
            s.melody("vn", t, line, 0.893 if k not in [0, 8] else 0.638, sw=0.17)
            s.melody("horn", t, line, 0.72, -12, sw=0.153)
            if k in [0, 1, 6, 7, 8, 12, 13]:
                s.melody("ah", t, line, 0.513, sw=0.251)
                s.melody("vc", t, line, 0.718, -12)
            if k in [3, 6, 12]:
                s.melody("glock", t, line, 0.214, 12)
    return s.mix(True, 0.492, 3.721)


def export(key):
    start = time.monotonic()
    print("Recording", key, flush=True)
    audio = {"title": title, "battle": battle, "guardian": guardian}[key]()
    # Filter circularly, including each side of the loop boundary.
    guarded = np.concatenate([audio[-SR:], audio, audio[:SR]])
    result = master(guarded, -18.3 if key == "title" else -17.5)[SR:-SR]
    write(key, result, "192k")
    print(
        key, round(len(result) / SR, 2), "s ready in", round(time.monotonic() - start, 2), "s", flush=True
    )


if __name__ == "__main__":
    for key in sys.argv[1:] or ["title", "battle", "guardian"]:
        export(key)
