"""Bronze and marble construction for the belfry opening."""

from finery import brooch
import numpy as np
from sculpt import O, X, Y, Z, arc, rx, ry, rz, spire, xy
from math import cos, pi, sin, tau
from props import arch


def bellshell(m):
    # Cast lip, flared shoulder, and hollow inside. All coordinates below
    # are relative to the bearing above the headstock.
    contour = [
        (-0.411, 0.002),
        (-0.411, 0.316),
        (-0.449, 0.462),
        (-0.513, 0.642),
        (-0.61, 0.718),
        (-0.722, 0.766),
        (-0.798, 0.775),
        (-0.875, 0.759),
        (-1.271, 0.781),
        (-1.621, 0.833),
        (-1.923, 0.902),
        (-2.157, 0.986),
        (-2.358, 1.091),
        (-2.491, 1.201),
        (-2.643, 1.407),
        (-2.703, 1.464),
        (-2.746, 1.462),
        (-2.773, 1.421),
        (-2.779, 1.289),
        (-2.748, 1.259),
        (-2.659, 1.148),
        (-2.556, 1.064),
        (-2.486, 1.012),
        (-2.331, 0.924),
        (-2.197, 0.871),
        (-1.936, 0.788),
        (-1.692, 0.744),
        (-1.256, 0.673),
        (-0.902, 0.639),
        (-0.789, 0.613),
        (-0.642, 0.474),
        (-0.618, 0.016),
    ]

    def at(a, z, r):
        noise = 0.0009 * (cos(17 * a + sin(11 * z)) + sin(31 * a + z * 8.0 + cos(52 * a)))
        return xy(a) * (r + noise) + Z * (z + noise)

    m.patch("old", [[at(a, z, r) for a in arc(192)] for z, r in contour[::-1]], True, True)

    def surface(a, z, amount=0):
        outer = contour[:18]
        r = np.interp(z, [q[0] for q in outer[::-1]], [q[1] for q in outer[::-1]])
        return at(a, z, r + amount)

    for z, r, w, mat in [
        (-0.472, 0.503, 0.017, "brass"),
        (-0.718, 0.776, 0.024, "gold"),
        (-0.802, 0.779, 0.031, "brass"),
        (-0.874, 0.764, 0.018, "brass"),
        (-1.001, 0.771, 0.016, "gold"),
        (-1.051, 0.77, 0.014, "brass"),
        (-1.091, 0.777, 0.01, "gold"),
        (-1.92, 0.912, 0.019, "brass"),
        (-1.974, 0.932, 0.008, "gold"),
        (-2.039, 0.955, 0.016, "brass"),
        (-2.222, 1.036, 0.019, "gold"),
        (-2.266, 1.061, 0.027, "old"),
        (-2.317, 1.078, 0.014, "brass"),
        (-2.421, 1.152, 0.017, "gold"),
        (-2.51, 1.243, 0.027, "brass"),
        (-2.649, 1.43, 0.019, "gold"),
        (-2.693, 1.458, 0.016, "old"),
        (-2.753, 1.441, 0.014, "gold"),
        (-2.757, 1.298, 0.017, "flame"),
        (-2.734, 1.245, 0.012, "gold"),
        (-2.642, 1.136, 0.018, "brass"),
        (-2.482, 1.015, 0.019, "heat"),
        (-1.83, 0.75, 0.018, "brass"),
    ]:
        m.ring(mat, Z * z, r, w, 144, 7)
    for k, a in enumerate(arc(16)):
        # Arcade of repeated Gothic lancets, with a small rosette in each bay.
        for side in [-1, 1]:
            for dr, w, mat in [(0, 0.021, "brass"), (0.045, 0.006, "gold"), (-0.029, 0.006, "old")]:
                path = []
                for u in np.linspace(0, 1, 17):
                    ang = 0.167 - dr - 0.167 * max(0, (u - 0.623) / 0.377) ** 1.95
                    path.append(surface(a + side * max(0, ang), -1.913 + u * 0.818, 0.008))
                m.thread(mat, path, w, 7)
            m.thread(
                "gold",
                [
                    surface(a + side * 0.079 * sin(u * pi) ** 0.92, -1.882 + u * 0.514, 0.009)
                    for u in np.linspace(0, 1, 24)
                ],
                0.008,
                6,
            )
            m.thread(
                "old",
                [
                    surface(a + side * 0.134 * (1 - u), -1.897 + u * 0.391, 0.017)
                    for u in np.linspace(0, 1, 14)
                ],
                [0.034 * (1 - u) + 0.001 for u in np.linspace(0, 1, 14)],
            )
        with m.at(surface(a, -1.34, 0.005), rz(a) @ rx(1.505)):
            brooch(m, 0.091)
        with m.at(surface(a, -1.622, 0.011), rz(a) @ rx(-0.158)):
            m.diamond("brass", O, 0.061, 0.231, 6)
            m.diamond("heat", -Y * 0.036, 0.028, 0.202, 6)
        for k in range(5):
            ang = a + (k - 2) * tau / 80
            m.orb("gold", surface(ang, -1.995, 0.006), 0.014, 8)
            m.orb("brass", surface(ang, -2.375, 0.002), 0.018, 8)
            m.orb("brass", surface(ang, -0.956, 0.005), 0.016, 8)
            m.thread(
                "brass",
                [
                    surface(ang + sin(pi * u) * 0.034, -0.907 - u * 0.079, 0.006)
                    for u in np.linspace(0, 1, 7)
                ],
                0.0057,
                6,
            )
        with m.at(O, rz(a)):
            m.thread(
                "brass",
                [(0, -0.281, -0.396), (0, -0.531, -0.452), (0, -0.689, -0.555), (0, -0.791, -0.769)],
                [0.053, 0.071, 0.043, 0.023],
                9,
            )
    # An engraved frieze of bronze sunbursts set into the sound bow.
    for j, a in enumerate(arc(72)):
        with m.at(surface(a, -2.128, 0.0047), rz(a) @ rx(1.158)):
            m.deco("brass", O, 0.077 if j % 3 == 0 else 0.046, 8 if j % 3 == 0 else 4, 0.341)
            if j % 3 == 0:
                m.orb("gold", Z * 0.019, 0.016, 7)
        for s in [-1, 1]:
            pts = [
                surface(a + u * tau / 72, -2.126 + s * (0.03 + 0.031 * cos(tau * u)), 0.0067)
                for u in np.linspace(0, 1, 11)
            ]
            m.thread("brass", pts, 0.0052, 5)
        m.thread(
            "brass",
            [surface(a + u * 0.018, -2.512 - 0.116 * u, 0.003) for u in np.linspace(0, 1, 5)],
            [0.018, 0.014, 0.013, 0.009, 0.001],
        )
        m.diamond("old", surface(a, -2.681, 0.006), 0.014, 0.021, 5)
    for a in arc(8):
        with m.at(O, rz(a)):
            m.thread(
                "gunmetal",
                [
                    (0, -0.422, -0.497),
                    (0, -0.384, -0.18),
                    (0, -0.256, -0.077),
                    (0, -0.155, -0.051),
                    (0, -0.073, -0.514),
                ],
                0.071,
                9,
            )
    m.segment("brass", (0, -0.449, 0), (0, 0.449, 0), 0.093, n=24)
    m.orb("gunmetal", O, 0.196, 18)
    for side in [1, -1]:
        with m.at(Y * side * 0.361, rx(-pi / 2 * side)):
            brooch(m, 0.148)


def pendant(m):
    m.spin(
        "old",
        [
            (-2.627, 0.022),
            (-2.48, 0.062),
            (-2.373, 0.112),
            (-2.314, 0.197),
            (-2.26, 0.153),
            (-2.104, 0.087),
            (-0.107, 0.072),
            (-0.061, 0.168),
            (0, 0.047),
        ],
        28,
    )
    m.orb("black", Z * -2.11, (0.232, 0.232, 0.255), 32)
    for h, r, w in [
        (-1.613, 0.092, 0.017),
        (-1.791, 0.107, 0.017),
        (-1.82, 0.107, 0.013),
        (-2.039, 0.229, 0.017),
        (-2.11, 0.239, 0.016),
        (-2.16, 0.236, 0.018),
        (-2.287, 0.182, 0.017),
    ]:
        m.ring("brass", Z * h, r, w, 40)
    for a in arc(12):
        m.orb("gold", xy(a) * 0.229 - Z * 2.072, 0.011, 7)


def colonnade(m, innermost=2.85):
    # The headstock is fixed to the tower. A gimbal hangs between its jaws.
    with m.at(Z * 3.55):
        for side in [-1, 1]:
            m.segment("black", X * 0.373 * side, X * 3.211 * side, 0.191, n=24)
            for i in range(12):
                x = side * (0.493 + 0.152 * i)
                with m.at(X * x, ry(pi / 2)):
                    m.ring("brass" if i % 3 else "old", O, 0.19, 0.021 if i % 3 else 0.045, 36)
            m.segment("old", X * 1.789 * side, X * 1.922 * side, 0.257, n=24)
            with m.at(X * 0.564 * side, ry(pi / 2)):
                m.ring("gold", O, 0.284, 0.047, 37)
        m.ring("gunmetal", O, 0.409, 0.129, 72, 10)
        m.ring("brass", O, 0.534, 0.023, 72, 7)
        m.ring("gold", O, 0.294, 0.013, 72, 7)
        m.segment("old", (0, 0, 0.114), (0, 0, 5.0), 0.26, n=16)
        m.spin("granite", [(0.395, 0.336), (0.434, 0.531), (0.633, 0.693), (4.61, 1.234)], 12, False)
    for s in [-1, 1]:
        for depth in [0, 3.73, 8.215]:
            x = s * (innermost + depth * 0.444)
            with m.at((x, depth, 0), rz(0.39)):
                m.spin(
                    "granite",
                    [
                        (-7, 0.53),
                        (-1.041, 0.544),
                        (-0.91, 0.832),
                        (-0.615, 0.799),
                        (-0.46, 0.589),
                        (2.583, 0.514),
                        (2.691, 0.727),
                        (2.893, 0.772),
                        (3.153, 0.851),
                        (3.612, 0.816),
                        (3.721, 0.731),
                        (12, 0.604),
                    ],
                    8,
                    False,
                )
                for a in arc(12):
                    with m.at(xy(a) * 0.518, rz(a)):
                        m.segment("rock", (0, 0, -5), (0, 0, 2.773), 0.147, 0.137, 10)
                        for h in [0.213, 1.861, 2.529]:
                            m.ring("brass", Z * h, 0.161, 0.023, 18)
                            for offset in [-0.067, 0.067]:
                                m.ring("old", Z * (h + offset), 0.156, 0.018, 16)
                        m.segment("old", (0, -0.136, 0.26), (0, -0.126, 1.85), 0.026, 0.018, n=8)
                        m.diamond("brass", (0, -0.148, 1.541), 0.046, 0.247, 6)
                        for sign in [-1, 1]:
                            m.thread(
                                "old",
                                [
                                    (sign * 0.112, -0.082, 0.283),
                                    (sign * 0.094, -0.113, 1.149),
                                    (0, -0.141, 1.837),
                                ],
                                0.014,
                                6,
                            )
                        spire(m, (0, -0.178, 2.661), 0.86, "granite")
                        m.segment("old", (0, -0.274, 2.948), (0, -0.274, 3.58), 0.06, n=9)
                        m.diamond("gold", (0, -0.338, 3.234), 0.056, 0.124, 5)
                        if cos(a) > 0.9:
                            m.orb("flame", (0, -0.312, 2.787), (0.038, 0.038, 0.103), 7)
                for z, r, w in [
                    (2.69, 0.719, 0.031),
                    (3.101, 0.791, 0.019),
                    (3.548, 0.813, 0.036),
                    (-0.733, 0.781, 0.039),
                ]:
                    m.ring("old", Z * z, r, w, 8)
            with m.at((x * 0.632, depth + 3.678, -1.871), scale=2.744):
                arch(m)
                with m.at((0, -0.301, 3.062), rx(pi / 2)):
                    brooch(m, 0.227)
                for sign in [-1, 1]:
                    for k in range(4):
                        m.thread(
                            "old",
                            [
                                (
                                    sign * (0.904 - k * 0.007) * (1 - u**2.34),
                                    -0.183 - 0.035 * k,
                                    1.693 + u * 1.49,
                                )
                                for u in np.linspace(0, 1, 20)
                            ],
                            0.016,
                            6,
                        )
            m.segment(
                "gunmetal",
                (x - s * 1.837, depth, 4.271),
                (x + s * 0.164, depth + 4.82, 4.341),
                0.28,
                n=12,
            )
            with m.at((s * (innermost + 0.61), depth, 0)):
                m.segment("old", (-s * 1.942, -0.051, 4.29), (s * 0.041, 0.615, 4.263), 0.189, n=12)
                for k in range(3):
                    m.chain(
                        "gunmetal",
                        (0, 0.24 * k, 4.23),
                        (-s * (0.973 + 0.33 * k), 1.316 * k, -3.717),
                        0.08,
                        0.164,
                        0.022,
                    )
    # Suspended chains nearer the cinematographer than the stone pillars.
    for s in [-1, 1]:
        for j in range(2):
            m.chain(
                "old",
                (s * (2.65 + j * 0.264), -0.821, 6.877),
                (s * (1.761 + j * 0.881), -1.841, -3.471),
                0.09,
                0.176,
                0.027,
            )
