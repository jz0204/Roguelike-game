"""Relics, spell foci and architecture for the field and inventory."""

import numpy as np
from sculpt import O, V, Y, Z, arc, aureole, bell, rx, ry, rz, seal, spire, xy
from math import pi, sin, tau


def column(m, kind):
    lit = kind == "beacon"
    m.spin(
        "granite",
        [(0, 0.99), (0.07, 1), (0.13, 0.986), (0.16, 0.858), (0.2, 0.834), (0.27, 0.787)],
        8,
        False,
    )
    m.spin(
        "rock", [(0.271, 0.801), (0.324, 0.833), (0.362, 0.74), (0.456, 0.72), (0.495, 0.629)], 16, False
    )
    m.spin("granite", [(0.483, 0.631), (0.545, 0.634), (0.568, 0.55), (1.439, 0.57)], 16, False)
    for j, a in enumerate(arc(12)):
        with m.at(xy(a) * 0.569, rz(a)):
            m.spin(
                "rock",
                [(0.461, 0.154), (0.545, 0.141), (0.584, 0.107), (1.297, 0.116), (1.363, 0.149)],
                9,
            )
            if j % 3 == 0:
                m.diamond("old", (0, -0.091, 0.911), 0.059, 0.364)
    for h, r in [(0.26, 0.804), (0.471, 0.667), (0.539, 0.681), (1.296, 0.697), (1.374, 0.779)]:
        m.ring("old", Z * h, r, 0.029, 24)
    m.spin("granite", [(1.32, 0.729), (1.44, 0.846), (1.506, 0.845)], 12, False)
    if lit:
        m.spin("brass", [(1.5, 0.522), (1.6, 0.66), (1.702, 0.683), (1.769, 0.6)])
        m.spin("heat", [(1.749, 0.55), (1.795, 0.564), (1.832, 0.461)])
        m.ring("gold", Z * 1.726, 0.656, 0.035)
        for a in arc(10):
            with m.at(xy(a) * 0.588, rz(a)):
                m.diamond("old", O + Z * 1.843, 0.128, 0.323, 4)
    else:
        m.spin("rock", [(1.502, 0.878), (1.558, 0.871), (1.597, 0.794)], 8, False)
        seal(m, Z * 1.598, 0.571, "old", "brass", 12)
        for a in arc(5):
            m.orb("rock", xy(a) * 0.723 + Z * 1.601, (0.078, 0.1, 0.04), 7)


def rubble(m, t):
    for j in range(40):
        a = j * 137.5 + t
        r = 0.029 + 0.15 * (sin(a * 5) ** 4)
        with m.at(xy(a) * (0.46 + 0.513 * sin(a * 9)), rx(a * 0.353) @ ry(a * 0.21)):
            m.spin(
                "rock" if j % 2 else "granite",
                [(-r * 0.63, r * 0.87), (0.13 * r, r), (0.746 * r, r * 0.495, 1.29 * r)],
                5,
                False,
            )


def urn(m):
    m.spin(
        "jade",
        [
            (0, 0.288),
            (0.09, 0.271),
            (0.54, 0.436),
            (0.687, 0.446),
            (0.77, 0.373),
            (0.815, 0.219),
            (0.954, 0.203),
        ],
    )
    m.ring("old", Z * 0.044, 0.297, 0.041)
    m.ring("brass", Z * 0.929, 0.237, 0.051)
    for a in arc(14):
        with m.at(O, rz(a)):
            m.thread(
                "brass",
                [(0, -0.269, 0.063), (0, -0.429, 0.436), (0, -0.423, 0.744), (0, -0.22, 0.818)],
                [0.041, 0.017, 0.036, 0.031],
            )
            m.diamond("gold", (0, -0.461, 0.631), 0.048, 0.113, 4)
    for z in [0.527, 0.731]:
        m.ring("gold", Z * z, 0.441, 0.022)
    m.spin("old", [(0.952, 0.221), (1.043, 0.118), (1.047, 0.052), (1.115, 0.103), (1.13, 0.041)], 12)
    for s in [-1, 1]:
        with m.at((s * 0.379, 0, 0.77), rx(pi / 2)):
            m.ring("brass", O, 0.164, 0.043, 18)


def prism(m):
    m.spin("black", [(0, 0.54), (0.057, 0.587), (0.136, 0.457), (0.191, 0.425)], 8, False)
    for a in arc(7):
        with m.at(xy(a) * 0.293 + Z * 0.149, rz(a) @ rx(0.514)):
            m.diamond("wine", Z * 0.204, 0.176, 0.546 + 0.123 * sin(a * 3), 5)
            m.diamond("rose", Z * 0.227 - Y * 0.079, 0.108, 0.408, 5)
    m.diamond("rose", Z * 0.778, 0.274, 0.776)
    m.diamond("flame", Z * 0.86 - Y * 0.116, 0.181, 0.579)
    for j in range(3):
        m.ring("gold" if j == 1 else "old", Z * (0.138 + 0.078 * j), 0.479 + 0.03 * j, 0.027)


def arch(m):
    # The opening is transparent for a live portal.
    for s in [-1, 1]:
        with m.at((0.931 * s, 0, 0)):
            m.spin(
                "granite",
                [
                    (0, 0.388),
                    (0.166, 0.392),
                    (0.222, 0.283),
                    (0.338, 0.264),
                    (1.616, 0.267),
                    (1.702, 0.332),
                    (1.798, 0.298),
                ],
                8,
                False,
            )
            for a in arc(6):
                with m.at(0.212 * xy(a), rz(a)):
                    m.spin(
                        "rock",
                        [(0.252, 0.102), (0.382, 0.099), (0.415, 0.057), (1.59, 0.071), (1.62, 0.11)],
                    )
                    m.ring("brass", Z * 0.413, 0.073, 0.019, 10)
            for h, r in [(0.31, 0.289), (1.623, 0.315), (1.747, 0.327)]:
                m.ring("brass", Z * h, r, 0.044)
            spire(m, Z * 1.699, 0.977, "old", 6, 0.178)
            spire(m, (0, -0.291, 1.622), 0.542, "gold", 6, 0.138)
        for j, (r, w, mat, y) in enumerate(
            [
                (1.111, 0.182, "rock", 0),
                (0.915, 0.114, "granite", -0.039),
                (0.814, 0.051, "brass", -0.173),
                (1.009, 0.054, "old", -0.173),
                (1.199, 0.038, "brass", -0.152),
            ]
        ):
            pts = [(s * (r * (1 - u**2.34)), y, 1.694 + u * r * 1.477) for u in np.linspace(0, 1, 19)]
            m.thread(mat, pts, w, 10)
        for j in range(5):
            u = (j + 1) * 0.154
            spire(
                m,
                (s * 1.104 * (1 - u**2.34), -0.054, 1.824 + u * 1.512),
                0.475 - 0.057 * j,
                "granite",
                6,
                0.225,
            )
    with m.at((0, -0.202, 3.063), rx(pi / 2)):
        seal(m, O, 0.254, "gold", "pale")
    spire(m, (0, 0, 3.25), 0.549)


def chalice(m, flame):
    m.spin(
        "brass",
        [
            (-0.782, 0.512),
            (-0.733, 0.531),
            (-0.644, 0.351),
            (-0.589, 0.26),
            (-0.559, 0.117),
            (-0.223, 0.121),
            (-0.161, 0.19),
            (-0.087, 0.18),
            (-0.04, 0.325),
            (0.11, 0.5),
            (0.491, 0.587),
            (0.57, 0.62),
        ],
    )
    m.orb("gold", -Z * 0.329, 0.183, 12)
    for h, r in [
        (-0.684, 0.465),
        (-0.218, 0.173),
        (-0.154, 0.205),
        (0.101, 0.496),
        (0.172, 0.519),
        (0.528, 0.609),
    ]:
        m.ring("gold", Z * h, r, 0.032)
    for a in arc(9):
        with m.at(O, rz(a)):
            m.diamond("gold", (0, -0.566, 0.287), 0.067, 0.133, 6)
            m.orb("ruby", (0, -0.619, 0.291), 0.04)
    m.orb(flame, Z * 0.547, (0.588, 0.582, 0.096), 20)


def quill(m, mat="silver"):
    q = np.linspace(0, 1, 25)

    def pt(u, a):
        return V(
            0.221 * u**2 + a * (0.09 + 0.216 * sin(u * pi)) * (1 - u**7),
            0.134 * a * a - 0.164 * u**2,
            u * 1.46 - 0.597,
        )

    m.patch(mat, [[pt(u, a) for a in np.linspace(-1, 1, 8)] for u in q])
    m.thread("gold", [pt(u, 0) - Y * 0.011 for u in q], np.linspace(0.043, 0.006, len(q)))
    m.segment("gold", -Z * 0.923, -Z * 0.551, 0.006, 0.048)
    for j in [-1, 1]:
        for k in np.linspace(0.05, 0.85, 14):
            m.thread("brass", [pt(k, 0), pt(k + 0.125, j)], [0.013, 0.006], 5)


def focus(m, idx):
    if idx == 0:
        with m.at(O, ry(0.4)):
            m.diamond("glass", O, 0.374, 0.95, 6)
            m.diamond("azure", -Y * 0.208, 0.161, 0.537, 5)
            for a in arc(5):
                with m.at(O, rz(a)):
                    m.thread(
                        "gold",
                        [(0, -0.05, -0.842), (0, -0.441, -0.229), (0, -0.416, 0.164), (0, -0.081, 0.841)],
                        [0.019, 0.042, 0.048, 0.002],
                    )
            m.ring("gold", O, 0.461, 0.026)
            m.ring("pale", Z * 0.078, 0.464, 0.012)
    elif idx == 1:
        with m.at(O, rx(pi / 2)):
            m.orb("ruby", O, 0.386, 24)
            m.ring("brass", O, 0.436, 0.087, 34)
            m.ring("amber", Z * 0.143, 0.361, 0.031, 34)
            for a in arc(14):
                with m.at(xy(a) * 0.503, rz(a)):
                    m.deco("gold", O, 0.143, 4, 0.296)
                    m.thread(
                        "gold", [(0, 0, 0), (0.08, -0.192, 0), (0, -0.399, 0)], [0.113, 0.081, 0.001]
                    )
            seal(m, Z * 0.371, 0.172, "gold", "flame")
    elif idx == 2:
        with m.at(O, rx(pi / 2 + 0.179) @ ry(0.215)):
            m.ring("silver", O, 0.733, 0.071, 36)
            m.ring("brass", O, 0.616, 0.032, 36)
            for i in range(3):
                with m.at(O, rz(tau * i / 3) @ rx(pi / 2)):
                    m.thread(
                        "gold",
                        [(0.096, 0, 0.751), (-0.143, 0, 0.283), (0.052, 0, 0.226), (-0.043, 0, -0.071)],
                        [0.121, 0.084, 0.105, 0.001],
                        6,
                    )
                    m.diamond("plum", (0, 0, 0.749), 0.071, 0.146)
            m.orb("plum", O, 0.176, 14)
    elif idx == 3:
        for i in [-1, 1, 0]:
            with m.at((i * 0.378, abs(i) * 0.321, 0), ry(i * 0.662 - 0.144), 1.0 - abs(i) * 0.21):
                quill(m, "jade" if i else "silver")
    elif idx == 4:
        with m.at(O, rx(pi / 2) @ rz(-0.425)):
            for s in [-1, 1]:
                with m.at(O, rz(pi * s / 2)):
                    m.ring("silver", O, 0.629, 0.159, 42, 10, 0.062, pi - 0.098)
                    m.ring("aqua", O, 0.454, 0.021, 36, 6, 0.076, pi - 0.112)
                    for a in np.linspace(0.196, pi - 0.196, 9):
                        with m.at(xy(a) * 0.741, rz(a)):
                            m.deco("gold", Z * 0.077, 0.137, 4, 0.396)
            m.deco("gold", Z * 0.017, 0.678, 4, 0.241)
            seal(m, Z * 0.081, 0.246, "silver", "aqua")
    elif idx == 5:
        m.orb("onyx", O, 0.551, 32)
        for k in range(3):
            with m.at(O, rx(k * 1.04) @ ry(0.466)):
                m.ring("brass", O, 0.686, 0.038)
                m.ring("rose", O, 0.746, 0.023)
                m.diamond("silver", -Y * 0.687, 0.073, 0.134)
        with m.at((0, -0.487, 0.195), rx(1.21)):
            m.deco("rose", O, 0.282, 8, 0.313)
    elif idx == 6:
        with m.at((-0.128, 0, -0.66), ry(0.23), 1.034):
            bell(m)
    elif idx == 7:
        chalice(m, "rose")
    elif idx == 8:
        with m.at(O, rx(0.91)):
            seal(m, O, 0.68, "gold", "amber")
            m.ring("old", -Z * 0.1, 0.643, 0.098)
    elif idx == 9:
        with m.at(O, rx(pi / 2)):
            seal(m, O, 0.749, "silver", "azure", 6)
            for a in arc(6):
                with m.at(xy(a) * 0.722, rz(a)):
                    m.deco("gold", Z * 0.178, 0.179, 4, 0.33)
    elif idx == 10:
        for j in [-1, 0, 1]:
            with m.at((j * 0.429, 0.03, -0.212), ry(j * 0.422), 1.11):
                spire(m, -Z * 0.366, 1.076 - 0.166 * abs(j), "gold", 6, 0.21)
                m.diamond("ruby", -Y * 0.194, 0.083, 0.187)
        m.ring("brass", -Z * 0.472, 0.633, 0.092)
        m.ring("gold", -Z * 0.326, 0.62, 0.041)
    elif idx == 11:
        from choir import eye

        eye(m, O, 0.636, "flame", "gold")
        aureole(m, O, 0.758, 0.027, "gold", 16, True)
    elif idx == 12:
        for s in [-1, 1]:
            with m.at((s * 0.209, 0, 0.214), ry(0.551 * s), 0.772):
                quill(m, "gold")
        m.ring("gold", -Z * 0.406, 0.56, 0.053)
        m.ring("brass", -Z * 0.557, 0.481, 0.035)
        m.diamond("aqua", -Z * 0.304 - Y * 0.521, 0.139, 0.266)
    elif idx == 13:
        m.spin(
            "gold",
            [
                (-0.453, 0.641),
                (-0.38, 0.571),
                (-0.256, 0.431),
                (-0.17, 0.363),
                (0.07, 0.21),
                (0.224, 0.157),
            ],
        )
        for j in range(5):
            m.ring("gold", Z * (0.222 + 0.085 * j), 0.158 + 0.073 * j, 0.073)
        m.orb("rose", Z * 0.541, (0.339, 0.339, 0.11))
        m.segment("bone", -Z * 0.338, -Z * 0.723, 0.181, 0.138)
        m.diamond("amber", Z * 0.682, 0.091, 0.186)
    elif idx == 14:
        m.orb("ruby", O, (0.571, 0.548, 0.542), 24)
        m.spin("old", [(0.268, 0.449), (0.312, 0.446), (0.481, 0.212), (0.712, 0.23), (0.804, 0.266)])
        for a in arc(6):
            with m.at(O, rz(a)):
                m.thread(
                    "brass",
                    [(0, -0.228, 0.696), (0, -0.231, 0.48), (0, -0.59, 0.039), (0, -0.371, -0.502)],
                    [0.078, 0.043, 0.059, 0.009],
                )
        m.ring("gold", Z * 0.716, 0.284, 0.047)
        m.ring("gold", -Z * 0.361, 0.496, 0.058)
        m.orb("rose", -Y * 0.571, 0.163)
    elif idx == 15:
        with m.at(O, rx(pi / 2) @ ry(0.226)):
            for i in range(3):
                with m.at(O, rz(tau * i / 3)):
                    m.ring("gold", -Y * 0.332, 0.427, 0.085, 32)
                    m.ring("brass", -Y * 0.332, 0.346, 0.029, 32)
                    m.orb("plum", -Y * 0.743 + Z * 0.072, 0.109)
    elif idx == 16:
        with m.at(O, ry(0.338)):
            for i in [-1, 1]:
                with m.at(O, rx(pi if i < 0 else 0)):
                    m.spin("glass", [(0.01, 0.051), (0.494, 0.382), (0.566, 0.382)])
                    m.ring("gold", Z * 0.55, 0.429, 0.058)
                    m.orb("pale", Z * 0.494, (0.31, 0.31, 0.077))
                    m.diamond("brass", Z * 0.613, 0.22, 0.151)
            for a in arc(3):
                m.segment("gold", xy(a) * 0.399 - Z * 0.536, xy(a) * 0.399 + Z * 0.546, 0.038)
    elif idx == 17:
        from choir import mask

        with m.at(Z * 0.109, ry(-0.21), 1.773):
            mask(m)
        aureole(m, Z * 0.121 + Y * 0.236, 0.611, 0.039, "gold", 14)
    elif idx == 18:
        with m.at(O, rx(pi / 2)):
            m.ring("brass", O, 0.537, 0.141, 36, 10, pi * 0.39, pi * 1.92)
            for a in np.linspace(pi * 0.416, pi * 1.897, 16):
                m.orb("pale", xy(a) * 0.541 + Z * 0.144, 0.047)
            m.deco("silver", (0.367, 0.066, 0.269), 0.441, 4, 0.228)
            m.deco("aqua", (0.367, 0.066, 0.306), 0.26, 4, 0.139)
    elif idx == 19:
        with m.at((0, 0, -0.73), scale=1.36):
            urn(m)
    elif idx == 20:
        with m.at(O, rx(pi / 2 + 0.206)):
            for i in range(11):
                with m.at(O, rz(i * tau / 11)):
                    m.diamond("brass", -Y * 0.642, 0.091, 0.114, 4)
            m.deco("gold", O, 0.877, 11, 0.531)
            seal(m, Z * 0.121, 0.512, "silver", "plum", 11)
    elif idx == 21:
        for a in arc(5):
            with m.at(xy(a) * 0.189, rz(a) @ rx(0.789)):
                m.diamond("ruby", Z * 0.207, 0.255, 0.561)
                m.thread(
                    "gold",
                    [(0, -0.082, -0.459), (0, -0.294, 0.297), (0, -0.053, 0.795)],
                    [0.016, 0.042, 0.001],
                )
        m.diamond("amber", Z * 0.346, 0.154, 0.316)
        m.ring("gold", -Z * 0.194, 0.507, 0.04)
    elif idx == 22:
        with m.at(O, ry(-0.335)):
            m.ring("brass", O, 0.632, 0.091, 36)
            m.ring("gold", Z * 0.134, 0.602, 0.047)
            with m.at(-Y * 0.61, rx(pi / 2)):
                seal(m, O, 0.379, "gold", "ruby")
    else:
        with m.at(-Z * 0.562, ry(0.296), 0.839):
            m.spin(
                "steel",
                [
                    (-0.13, 0.461),
                    (0.03, 0.541),
                    (0.175, 0.442),
                    (0.708, 0.448),
                    (0.793, 0.49),
                    (0.916, 0.337),
                    (1.04, 0.163),
                ],
            )
            for t in arc(12):
                with m.at(O, rz(t)):
                    m.diamond("ice", (0, -0.467, 0.407), 0.064, 0.264)
            m.ring("gold", Z * 0.137, 0.468, 0.046)
            m.ring("gold", Z * 0.815, 0.471, 0.056)
            with m.at(Z * 1.244, rx(pi / 2)):
                m.ring("gold", O, 0.261, 0.049)


def prop(m, name, t, detail):
    if name in ("column", "beacon"):
        column(m, name)
    elif name == "rubble":
        rubble(m, t)
    elif name == "urn":
        urn(m)
    elif name == "prism":
        prism(m)
    elif name == "arch":
        arch(m)
    elif name == "relics":
        focus(m, round(t / tau * 24))
    else:
        raise ValueError(name)
