"""The Drowned Choir. Each action is a closed loop in radians."""

import numpy as np
from sculpt import O, V, Y, Z, arc, aureole, bell, rx, ry, rz, seal, spire, unit, xy
from math import cos, pi, sin
from vesper import pauldron, leg


def thorn(m, ps, rs, mat="brass"):
    m.thread(mat, ps, rs, 8)


def eye(m, p, r, glow="flame", rim="brass"):
    with m.at(p, rx(pi / 2 + 0.235), r):
        m.orb("black", O, (1.02, 1.02, 0.74), 16)
        m.ring(rim, Z * 0.34, 0.961, 0.138)
        m.ring("gold", Z * 0.41, 0.822, 0.059)
        m.orb(glow, Z * 0.486, (0.742, 0.742, 0.314), 16)
        m.orb("onyx", Z * 0.781, (0.137, 0.51, 0.086))
        for t in arc(12):
            m.orb("gold", xy(t) * 0.967 + Z * 0.494, 0.064, 6)


def censer(m, t):
    with m.at((0, 0, 0.924 + 0.087 * sin(t)), rx(-0.125 + 0.082 * cos(t)) @ ry(0.094 * cos(t))):
        m.orb("heat", O, (0.475, 0.471, 0.512), 20)
        m.spin(
            "brass",
            [
                (-0.633, 0.069),
                (-0.561, 0.131),
                (-0.492, 0.248),
                (-0.361, 0.439),
                (-0.196, 0.51),
                (-0.144, 0.482),
                (-0.133, 0.392),
            ],
            24,
        )
        m.spin(
            "brass",
            [(0.174, 0.5), (0.21, 0.47), (0.331, 0.411), (0.436, 0.284), (0.493, 0.157), (0.611, 0.122)],
            24,
        )
        for i in [-1, 1]:
            m.ring("gold", Z * 0.178 * i, 0.504, 0.034)
            m.ring("red", Z * 0.257 * i, 0.453, 0.015)
        for j in arc(12):
            with m.at(O, rz(j)):
                m.thread(
                    "old",
                    [
                        (0, -0.216, -0.532),
                        (0, -0.493, -0.263),
                        (0, -0.49, 0.28),
                        (0, -0.25, 0.455),
                        (0, -0.11, 0.531),
                    ],
                    [0.062, 0.038, 0.04, 0.056, 0.043],
                )
                m.diamond("gold", (0, -0.496, 0), 0.096, 0.257, 4)
                m.diamond("flame", (0, -0.577, 0), 0.035, 0.144, 4)
                m.diamond("amber", (0, -0.32, 0.413), 0.048, 0.067)
        eye(m, (0, -0.465, 0.018), 0.283)
        with m.at(O, rz(t / 4)):
            for a in arc(4):
                with m.at(O, rz(a)):
                    m.chain("old", (0.114, -0.493, -0.164), (-0.508, -0.116, -0.19), 0.423, 0.084, 0.014)
                    m.orb("gold", (0, -0.493, -0.178), 0.065, 8)
                    with m.at((0, -0.349, 0.368), rx(0.39)):
                        spire(m, O, 0.41, "gold", r=0.153)
        spire(m, (0, 0, 0.462), 0.528, "old", 8, 0.245)
        m.diamond("flame", (0, 0, -0.645), 0.096, 0.145)


def crab_leg(m, a, b, c, d, mat="bone", red="red", s=1):
    m.along("gunmetal", a, b, [(0, 0.126 * s), (0.81, 0.067 * s), (1, 0.083 * s)], 9)
    m.along("brass", a, b, [(0.171, 0.143 * s), (0.67, 0.091 * s), (0.744, 0.101 * s)], 9)
    m.orb(mat, b, 0.127 * s, 10)
    m.orb("old", c, 0.089 * s, 10)
    m.segment("black", b, c, 0.092 * s, 0.057 * s, 8)
    m.along(
        mat,
        b,
        c,
        [(-0.1, 0.009 * s), (0.19, 0.122 * s), (0.224, 0.11 * s), (0.8, 0.078 * s), (0.87, 0.06 * s)],
        9,
    )
    m.along(red, b, c, [(0.735, 0.084 * s), (0.77, 0.089 * s)], 9)
    m.along("gold", b, c, [(0.265, 0.122 * s), (0.342, 0.118 * s)], 8)
    v = c - d
    m.thread(
        mat,
        [c, c - v * 0.21 + Z * 0.093 * s, c - v * 0.583 + Z * 0.121 * s, d],
        [0.068 * s, 0.09 * s, 0.06 * s, 0.003],
        9,
    )
    m.thread(
        "brass",
        [c, c + Z * 0.147 * s + v * 0.12, c + Z * 0.318 * s + v * 0.27],
        [0.076 * s, 0.051 * s, 0.002],
    )


def skitter(m, t):
    hop = 0.046 * cos(2 * t)
    with m.at(Z * (0.467 + hop), rx(0.131 + 0.092 * sin(t))):
        m.orb("gunmetal", O, (0.398, 0.519, 0.31))
        for j in range(4):
            with m.at((0, 0.26 - 0.147 * j, 0.12), rx(0.36)):
                m.orb("bone", O, (0.382, 0.274, 0.231))
                m.thread(
                    "gold",
                    [V(0.381 * sin(a), -0.141, 0.19 * cos(a)) for a in np.linspace(-1.53, 1.54, 12)],
                    0.024,
                )
        for s in [-1, 1]:
            m.orb("bone", (0.168 * s, -0.404, 0.037), (0.178, 0.207, 0.23))
            thorn(
                m,
                [(0.202 * s, -0.38, 0.05), (0.29 * s, -0.553, -0.106), (0.135 * s, -0.722, -0.24)],
                [0.145, 0.092, 0.001],
                "gold",
            )
            thorn(
                m,
                [(0.235 * s, -0.18, 0.178), (0.42 * s, 0.06, 0.383), (0.46 * s, 0.224, 0.49)],
                [0.069, 0.058, 0.001],
                "brass",
            )
            for j in range(2):
                m.orb(
                    "red",
                    ((0.106 + 0.143 * j) * s, -0.585 + j * 0.06, 0.126 + 0.081 * j),
                    0.084 - j * 0.021,
                    9,
                )
        m.diamond("rose", (0, -0.478, 0.274), 0.103, 0.142, 6)
    for i in [-1, 1]:
        for j in range(3):
            f = t + pi * (j + i * 0.5)
            swing = sin(f) * 0.251
            h = max(0, cos(f)) * 0.201
            a = V(0.243 * i, (j - 1) * 0.259, 0.438 + hop)
            b = V(0.518 * i, (j - 1) * 0.453 + swing * 0.67, 0.546 + hop)
            c = V((0.726 + 0.128 * (j == 1)) * i, (j - 1) * 0.632 + swing, 0.786 + h)
            d = V((0.871 + 0.207 * (j == 1)) * i, (j - 1) * 0.799 + swing, h)
            crab_leg(m, a, b, c, d, s=0.786)


def rags(m, t, h, r, mat, trim="brass", n=14):
    # Knotted, scalloped train. Top seam is at origin.
    for j, a in enumerate(arc(n)):
        k = h * (0.917 + 0.12 * sin(j * 3.31) + 0.068 * cos(j * 13.42))
        with m.at(O, rz(a)):
            rows = []
            for u in np.linspace(0, 1, 13):
                wave = t - u * 4 + j
                rows.append(
                    [
                        V(
                            (v * pi * r / n) * 1.54 * (1 + u * 0.62) + 0.113 * u * u * sin(wave),
                            -r
                            * (
                                1
                                + 0.478 * u
                                + 0.136 * u * sin(wave)
                                + u**3 * 0.295
                                + 0.064 * cos(v * 3.41)
                            ),
                            -u * k + v * v * 0.132 * u**3,
                        )
                        for v in np.linspace(-1, 1, 7)
                    ]
                )
            m.patch(mat if j % 4 != 1 else "coal", rows)
            m.thread(trim, [q[0] for q in rows], 0.011)
            m.thread(trim, rows[-1], 0.014)


def hand(m, p, s, mat="bone", glow="plum", t=0):
    with m.at(p):
        m.orb(mat, O, (0.142, 0.085, 0.165))
        for j in range(5):
            a = V((j - 2) * 0.062 * s, -0.002, 0.072 - abs(j - 2) * 0.034)
            b = V((j - 2) * 0.113 * s, -0.091, 0.252 - abs(j - 2) * 0.053)
            c = b + V(0.015 * (j - 2) * s, -0.144, 0.087)
            if j == 0:
                a += V(0.01 * s, 0, -0.09)
                b += V(0.016 * s, -0.074, -0.178)
                c = b + V(0.072 * s, -0.049, 0.123)
            m.segment("old", a, b, 0.044, 0.033, 7)
            m.segment(mat, a, b * 0.857, 0.046, 0.026, 8)
            m.orb("gold", b, 0.038, 7)
            m.segment(mat, b, c, 0.034, 0.001, 7)
        m.orb(glow, (0, -0.172, 0.249 + 0.121 * sin(t)), 0.109, 12)


def cantor(m, t):
    with m.at((0, 0, 1.273 + 0.062 * cos(t)), rz(0.116 * sin(t))):
        rags(m, t, 1.022, 0.326, "iris", "silver")
        m.spin(
            "shroud",
            [(-0.311, 0.353, 0.312), (0.06, 0.273, 0.248), (0.369, 0.447, 0.252), (0.466, 0.353, 0.231)],
        )
        m.ring("gold", O, 0.326, 0.036)
        m.ring("plum", Z * 0.053, 0.319, 0.023)
        for i in [-1, 1]:
            a = V(i * 0.368, 0, 0.337)
            b = V((0.64 + 0.069 * cos(t)) * i, -0.03, 0.065)
            c = V((0.747 + 0.098 * cos(t)) * i, -0.32, 0.211 + 0.17 * sin(t))
            m.along("iris", a, b, [(0, 0.169), (0.191, 0.186), (1.123, 0.235)])
            m.along("gold", a, b, [(1.0, 0.241), (1.087, 0.228)])
            m.segment("bone", b, c, 0.114, 0.093)
            m.along("gunmetal", b, c, [(0.42, 0.119), (0.609, 0.147), (0.94, 0.117)])
            m.chain("gold", a, c, 0.427, 0.066, 0.012)
            hand(m, c, i, t=t + i)
            with m.at(a, ry(i * 0.763), 1.25):
                pauldron(m, i, "silver", "gold")
                spire(m, Z * 0.148, 0.493, "silver", 6, 0.162)
        with m.at((0, 0, 0.691), rx(-0.126)):
            m.orb("onyx", O, (0.262, 0.253, 0.341))
            rows = []
            for u in np.linspace(0, 1, 15):
                rows.append(
                    [
                        V(
                            (0.344 - 0.196 * u + 0.051 * sin(u * pi)) * sin(a),
                            -(0.323 - u * 0.117) * cos(a) + u * 0.222,
                            u * 0.818 - 0.353 + (0.42 - 0.32 * u) * max(0, cos(a)) ** 2,
                        )
                        for a in arc(32)
                    ]
                )
            m.patch("iris", rows, True)
            m.thread("gold", rows[0], 0.02, 8, True)
            m.thread("silver", rows[1], 0.011, 6, True)
            m.orb("iris", (0, 0.259, 0.411), (0.157, 0.193, 0.157))
            m.diamond("plum", (0, -0.254, -0.034), 0.074, 0.208, 6)
            for s in [-1, 1]:
                m.orb("rose", (0.096 * s, -0.228, -0.064), (0.084, 0.019, 0.032))
            m.diamond("gold", (0, -0.324, 0.21), 0.046, 0.157, 4)
        with m.at((0, -0.308, 0.252), rx(pi / 2)):
            seal(m, O, 0.164, "silver", "plum")
        for n in range(3):
            m.chain(
                "brass", (-0.406, -0.188, 0.29), (0.406, -0.188, 0.287), 0.241 + n * 0.083, 0.044, 0.01
            )
        aureole(m, (0, 0.295, 0.811), 0.536, 0.016, "silver", 12)


def warden(m, t):
    z = 0.052 * sin(t * 2) - 0.023
    for s in [-1, 1]:
        with m.at((0.056 * s, 0, 0), scale=1.135):
            leg(m, s, t + s * pi / 2, 0.633, 0)
    with m.at((0, 0, z), rx(0.174)):
        m.spin(
            "gunmetal",
            [
                (0.821, 0.373, 0.333),
                (1.1, 0.37, 0.293),
                (1.43, 0.513, 0.37),
                (1.697, 0.602, 0.431),
                (1.808, 0.376, 0.366),
            ],
        )
        for j in range(3):
            m.ring("heat", Z * (0.964 + 0.143 * j), 0.394 + j * 0.05, 0.031)
            m.ring("brass", Z * (1.022 + 0.143 * j), 0.392 + j * 0.052, 0.041)
        for s in [-1, 1]:
            with m.at((0.424 * s, -0.02, 1.684), ry(0.229 * s), 1.941):
                pauldron(m, s, "brass", "silver")
                for j in [-1, 0, 1]:
                    spire(m, (0.054 * s, j * 0.139, 0.143), 0.295 - 0.086 * abs(j), "old", 6, 0.233)
            a = V(0.537 * s, 0, 1.59)
            b = V(0.711 * s, -0.017 + 0.129 * s * cos(t), 1.082)
            c = V(0.78 * s, -0.393 + 0.176 * s * cos(t), 0.863 + 0.114 * sin(t) * s)
            m.segment("black", a, b, 0.195, 0.146)
            m.orb("brass", b, 0.194)
            m.along(
                "gunmetal",
                b,
                c,
                [(0, 0.157), (0.11, 0.254), (0.31, 0.231), (0.83, 0.207), (0.89, 0.253), (1, 0.223)],
            )
            m.along("red", b, c, [(0.293, 0.253), (0.368, 0.248)])
            m.along("gold", b, c, [(0.851, 0.263), (0.93, 0.263)])
            m.orb("black", c, (0.21, 0.254, 0.208))
            for j in range(4):
                m.orb("brass", c + V((j - 1.5) * 0.086, -0.164, -0.076), (0.054, 0.113, 0.13))
            with m.at((0.273 * s, -0.377, 1.091), rz(s * 0.49) @ ry(s * -0.315)):
                m.spin("rust", [(-0.397, 0.214, 0.093), (-0.041, 0.19, 0.052), (0.037, 0.24, 0.087)])
                m.diamond("brass", (0, -0.086, -0.213), 0.073, 0.217, 6)
        with m.at((0, -0.243, 1.826), rx(0.14)):
            m.spin(
                "black",
                [(-0.307, 0.143), (-0.176, 0.259), (0.109, 0.274), (0.253, 0.222), (0.319, 0.06)],
                12,
                False,
            )
            m.ring("red", O, 0.274, 0.053, 18)
            for a in arc(14):
                with m.at(O, rz(a)):
                    m.thread(
                        "brass",
                        [(0, -0.153, -0.29), (0, -0.28, -0.116), (0, -0.29, 0.145), (0, -0.178, 0.314)],
                        [0.024, 0.046, 0.037, 0.013],
                        6,
                    )
            for i in [-1, 1]:
                thorn(
                    m,
                    [(0.193 * i, 0.004, 0.119), (0.361 * i, 0.078, 0.243), (0.385 * i, 0.199, 0.518)],
                    [0.12, 0.085, 0.002],
                    "bone",
                )
        eye(m, (0, -0.431, 1.473), 0.219)


def lens(m, t):
    with m.at((0, 0, 1.045 + 0.121 * sin(t)), rx(0.317)):
        eye(m, O, 0.44, "rose", "silver")
        for j in range(3):
            with m.at(
                O, rx(pi * 0.5 + 0.534 * cos(t + j)) @ ry(0.541 * sin(t * 2 + j)) @ rz((-1) ** j * t)
            ):
                r = 0.538 + j * 0.159
                m.ring("gold", O, r, 0.043)
                m.ring("rose", O, r + 0.052, 0.015)
                for a in arc(6):
                    with m.at(xy(a) * r, rz(a) @ rx(pi / 2)):
                        m.diamond("silver", O, 0.047, 0.218 if j == 2 else 0.097, 4)


def moth(m, t):
    with m.at((0, 0, 0.966 + 0.126 * sin(t))):
        m.orb("gunmetal", O, (0.236, 0.587, 0.208))
        for j in range(4):
            m.orb("brass", (0, 0.495 - j * 0.172, 0.081), (0.133 + 0.037 * j, 0.236, 0.112 + 0.021 * j))
            m.diamond("flame", (0, 0.584 - j * 0.172, 0.218), 0.078, 0.091)
        eye(m, (0, -0.376, 0.061), 0.179, "flame")
        for s in [-1, 1]:
            with m.at((0.11 * s, 0, 0.111), ry(-s * (0.241 + 0.784 * cos(t)))):
                base = V(0, 0, 0)
                for k in range(6):
                    a = V(s * (0.504 - 0.025 * k), -0.261 + 0.136 * k, 0.217)
                    b = V(s * (1.127 - 0.121 * k), -0.912 + 0.329 * k, 0.428 + 0.179 * sin(t))
                    c = V(s * (0.456 - 0.027 * k), -0.091 + 0.13 * k, 0.143)
                    d = V(s * (0.92 - 0.081 * k), -0.548 + 0.279 * k, 0.26 + 0.137 * sin(t))
                    m.patch("wine" if k % 2 else "ruby", [[base, a, b], [base + Y * 0.07, c, d]])
                    m.thread("gold", [base, a, b], [0.045, 0.032, 0.007])
                    m.thread("heat", [a, (b + d) * 0.5], [0.022, 0.009])
                    m.thread("old", [b, d], [0.012, 0.013])
            thorn(
                m,
                [(0.111 * s, -0.421, 0.088), (0.134 * s, -0.592, 0.384), (0.391 * s, -0.713, 0.455)],
                [0.042, 0.021, 0.001],
            )
            for j in range(3):
                thorn(
                    m,
                    [
                        (0.09 * s, 0.14 * j, 0.038),
                        (0.318 * s, 0.231 * j - 0.164, -0.107),
                        (0.541 * s, 0.322 * j - 0.226, -0.44),
                    ],
                    [0.064, 0.051, 0.002],
                    "brass",
                )


def keeper(m, t):
    # A cathedral walks. The fire is behind a ribbed swinging bell cage.
    with m.at((0, 0, 0.624 + 0.074 * cos(t)), rx(0.096 * sin(t)) @ ry(0.081 * cos(t))):
        with m.at((0, 0, 0.011), scale=1.627):
            bell(m, "old", "flame")
        for i in [-1, 1]:
            for j in range(3):
                h = 0.446 + j * 0.437
                with m.at((i * (0.501 + 0.166 * j), 0, h), ry(0.543 * i), 1.881):
                    pauldron(m, i, "gunmetal" if j != 1 else "brass", "gold")
                    if j == 2:
                        spire(m, (0, 0, 0.129), 0.396, "brass", 6, 0.16)
                        for k in [-1, 1]:
                            spire(m, (0, 0.154 * k, 0.096), 0.304, "gold", 6, 0.135)
            a = V(i * 0.903, 0, 1.206)
            c = V(i * (1.152 + 0.133 * cos(t)), -0.433, 0.351 + 0.221 * sin(t + i))
            b = (a + c) / 2 + V(i * 0.188, 0.102, 0.113)
            m.segment("black", a, b, 0.206, 0.19)
            m.orb("gold", b, 0.189)
            m.segment("black", b, c, 0.119, 0.158)
            m.chain("gold", a, c, 0.401, 0.098, 0.021)
            with m.at(c, ry(i * 0.185) @ rx(-0.21)):
                m.spin("gunmetal", [(-0.287, 0.299), (-0.242, 0.369), (0.094, 0.38), (0.411, 0.227)])
                for k in range(3):
                    m.ring(
                        "gold" if k != 1 else "flame", Z * (k * 0.069 + 0.059), 0.386 - 0.021 * k, 0.032
                    )
                for j in arc(9):
                    m.diamond("brass", xy(j) * 0.363 - Z * 0.124, 0.079, 0.224, 6)
                for j in range(4):
                    m.orb("brass", (0.139 * (j - 1.5), -0.203, -0.283), (0.091, 0.184, 0.197))
                m.orb("flame", (0, -0.339, -0.308), 0.092)
        m.orb("heat", Z * 1.28, (0.671, 0.614, 0.716))
        m.spin(
            "brass", [(1.419, 0.686), (1.484, 0.68), (1.664, 0.631), (1.819, 0.497), (1.945, 0.206)], 24
        )
        for a in arc(12):
            with m.at(O, rz(a)):
                m.thread(
                    "old",
                    [
                        (0, -0.419, 0.664),
                        (0, -0.678, 1.019),
                        (0, -0.65, 1.494),
                        (0, -0.521, 1.806),
                        (0, -0.266, 1.968),
                    ],
                    [0.11, 0.071, 0.106, 0.067, 0.027],
                )
                m.diamond("flame", (0, -0.646, 1.631), 0.057, 0.11)
                m.diamond("gold", (0, -0.68, 1.465), 0.061, 0.13)
        for j in range(3):
            m.ring("gold", Z * (1.414 + 0.064 * j), 0.699 - 0.012 * j, 0.025)
        with m.at((0, -0.564, 1.207), rx(-0.271), 0.82):
            eye(m, O, 0.472, "flame", "gold")
            with m.at(O, rx(pi / 2)):
                for j in arc(12):
                    m.diamond("gold", xy(j) * 0.541 + Z * 0.202, 0.059, 0.095, 6)
        with m.at((0, 0.11, 2.046)):
            m.orb("gunmetal", O, (0.348, 0.386, 0.261))
            spire(m, Z * 0.118, 0.748, "gold", 8, 0.147)
            for a in arc(8):
                with m.at(xy(a) * 0.358, rz(a)):
                    spire(m, -Z * 0.099, 0.61 + 0.079 * cos(a * 4), "old", 6, 0.182)
                    m.diamond("amber", (0, -0.113, 0.111), 0.044, 0.128)
                    m.chain("old", (0, 0, 0.257), (0.257, 0.102, 0.242), 0.133, 0.057, 0.012)
        aureole(m, (0, 0.466, 1.784), 1.05, 0.041, "brass", 24, True)
        for j in range(2):
            m.chain(
                "gold", (-0.782, -0.237, 1.14 - j * 0.156), (0.861, -0.294, 1.117), 0.896, 0.073, 0.012
            )


def mask(m):
    m.spin(
        "marble",
        [
            (-0.426, 0.033, 0.021, -0.128),
            (-0.343, 0.133, 0.118, -0.08),
            (-0.069, 0.237, 0.197),
            (0.14, 0.251, 0.226),
            (0.251, 0.18, 0.184),
            (0.311, 0.048, 0.078),
        ],
        24,
    )
    for s in [-1, 1]:
        with m.at((s * 0.113, -0.192, 0.022), ry(-s * 0.246) @ rz(s * 0.476)):
            m.orb("black", O, (0.105, 0.041, 0.073))
            m.orb("plum", (0, -0.036, 0.015), (0.061, 0.018, 0.044))
            m.orb("rose", (0, -0.052, 0.015), (0.019, 0.016, 0.038))
            for j in range(2):
                thorn(
                    m,
                    [
                        (0, -0.046, -0.038),
                        (s * 0.023 * j, -0.023, -0.136),
                        (-s * 0.042, -0.042, -0.202 - j * 0.1),
                    ],
                    [0.013, 0.008, 0.001],
                    "gold",
                )
        m.orb("gold", (s * 0.186, -0.081, -0.176), (0.039, 0.064, 0.052))
    m.diamond("gold", (0, -0.207, 0.204), 0.046, 0.181, 4)
    m.diamond("bone", (0, -0.198, -0.074), 0.044, 0.112, 4)
    m.orb("black", (0, -0.209, -0.214), (0.058, 0.02, 0.029))


def widow(m, t):
    h = 0.823 + 0.091 * cos(t * 2)
    with m.at((0, 0, h), rx(0.162)):
        m.orb("iris", (0, 0.406, 0.141), (0.701, 1.044, 0.651))
        for j in range(5):
            with m.at((0, 0.593 + j * 0.139, 0.177), rx(0.141 * j)):
                m.orb("marble" if j % 2 == 0 else "old", O, (0.715 - 0.04 * j, 0.426, 0.664 - 0.035 * j))
                m.diamond("plum", (0, 0, 0.61 - 0.033 * j), 0.116, 0.228)
        for j in arc(8):
            with m.at((0, 0.558, 0.033), ry(j)):
                m.thread(
                    "gold",
                    [(0, -0.431, 0.411), (0, 0.145, 0.728), (0, 0.661, 0.622), (0, 0.911, 0.272)],
                    [0.007, 0.034, 0.043, 0.082],
                    7,
                )
        m.orb("gunmetal", (0, -0.376, 0.193), (0.561, 0.664, 0.505))
        for s in [-1, 1]:
            for j in range(3):
                eye(m, (s * (0.344 + j * 0.048), -0.814 + j * 0.128, 0.34 + 0.078 * j), 0.114, "plum")
            thorn(
                m,
                [(s * 0.344, -0.781, 0.139), (s * 0.456, -1.041, -0.076), (s * 0.146, -1.284, -0.279)],
                [0.177, 0.104, 0.001],
                "bone",
            )
            with m.at((0.428 * s, -0.311, 0.612), ry(s * 0.488)):
                spire(m, O, 0.861, "silver", 6, 0.151)
                m.chain("silver", O, (-0.624 * s, -0.073, 0.412), 0.419, 0.05, 0.014)
        with m.at((0, -0.62, 0.638), rx(-0.179), 1.553):
            mask(m)
            for j in range(5):
                with m.at(((j - 2) * 0.103, 0.044, 0.157), ry((j - 2) * 0.18)):
                    spire(m, O, 0.529 - 0.037 * abs(j - 2), "silver", 5, 0.116)
        aureole(m, (0, -0.365, 0.881), 0.711, 0.021, "silver", 20)
    for k in range(8):
        s = 1 if k % 2 else -1
        a = (0.521 + 0.682 * (k // 2)) * s
        q = t + (k // 2 + k % 2) * pi
        low = max(0, sin(q))
        v = xy(a)
        start = v * 0.386 + Z * h
        knee = v * 0.996 + Z * (h + 0.068) + Y * 0.094 * cos(q)
        heel = v * (1.451 + 0.151 * abs(v[1])) + Z * (1.477 + 0.222 * low) + Y * 0.208 * cos(q)
        tip = v * 2.062 + Z * (low * 0.362 + 0.014) + Y * 0.347 * cos(q)
        crab_leg(m, start, knee, heel, tip, "marble", "plum", 1.74)
        if k < 4:
            m.chain("brass", knee, heel, 0.41, 0.064, 0.011)


def plume(m, a, b, w, offset, mat):
    d = b - a
    side = unit(np.cross(d, Y))

    def v(u, t):
        width = w * max(0.001, (1 - u**2.1)) ** 0.654
        return (
            a
            + d * u
            + side * (width * t + offset * sin(u * pi))
            + Y * (t * t * 0.052 + u * 0.06)
            - Z * (0.115 * u**3)
        )

    pts = [[v(u, t) for t in [-1, -0.39, -0.03, 0.03, 0.39, 1.0]] for u in np.linspace(0, 1, 11)]
    m.patch(mat, pts)
    m.thread("gold", [q[2] for q in pts], np.linspace(0.026, 0.003, len(pts)), 5)
    m.thread("brass", [q[-1] for q in pts], 0.009, 5)


def saint(m, t):
    # The eclipse is always visible behind the empty crown.
    with m.at((0, 0, 1.729 + 0.133 * sin(t))):
        with m.at((0, 0.286, 0.864), rx(-0.283)):
            m.orb("onyx", O, (0.954, 0.117, 0.954), 36)
            for j, mat in enumerate(["flame", "gold", "brass"]):
                with m.at(O, ry(t * (1 if j % 2 else -1))):
                    aureole(m, O, 0.938 + j * 0.134, 0.043 if j == 0 else 0.019, mat, 24, True)
            for a in arc(32):
                with m.at(O, ry(a)):
                    m.diamond("gold", (0, 0, 1.286), 0.042, 0.302 + 0.115 * cos(a * 8), 5)
        for s in [-1, 1]:
            for j in range(3):
                with m.at(
                    (0.371 * s, 0.251 - 0.076 * j, 0.403 - 0.207 * j),
                    ry(s * (0.071 + 0.607 * j + 0.196 * cos(t - 0.631 * j))) @ rz(0.148 * s * sin(t)),
                ):
                    m.thread(
                        "brass",
                        [(0, 0, 0), (0.714 * s, 0.044, 0.905), (1.234 * s, 0.091, 1.113)],
                        [0.191, 0.136, 0.015],
                        10,
                    )
                    for k in range(10):
                        d = k / 9
                        a = V(0.641 * s * d, -0.04, 0.877 * d)
                        b = V(
                            (1.292 + 0.058 * j + 0.26 * sin(d * pi)) * s,
                            0.23 - 0.256 * d,
                            1.908 * d - 0.171 - 0.51 * j * d,
                        )
                        plume(m, a, b, 0.192, 0.111 * s, "marble" if j != 1 else "gold")
                    for k in range(6):
                        m.orb(
                            "brass",
                            (0.297 * s + k * 0.089 * s, -0.072, 0.293 + k * 0.131),
                            (0.16, 0.11, 0.186),
                        )
        rags(m, t, 1.51, 0.429, "linen", "gold", 20)
        m.spin(
            "gold",
            [
                (-0.173, 0.461, 0.334),
                (0.016, 0.32, 0.222),
                (0.451, 0.484, 0.332),
                (0.638, 0.518, 0.357),
                (0.766, 0.273, 0.218),
            ],
        )
        for i in range(4):
            m.ring("old" if i % 2 else "flame", Z * (0.013 + i * 0.09), 0.336 + 0.039 * i, 0.029)
        for s in [-1, 1]:
            for j in range(2):
                a = V(s * 0.458, 0.072, 0.561 - 0.202 * j)
                b = V(s * (0.862 + 0.07 * j), -0.155 - j * 0.126, 0.281 - 0.364 * j + 0.167 * cos(t))
                c = V(
                    s * (1.129 - 0.276 * j + 0.131 * sin(t)),
                    -0.367 - 0.322 * j,
                    0.57 - 0.862 * j + 0.242 * sin(t + j),
                )
                m.segment("gunmetal", a, b, 0.177, 0.106)
                m.orb("brass", b, 0.146)
                m.along(
                    "gold",
                    b,
                    c,
                    [(0.02, 0.099), (0.127, 0.156), (0.234, 0.168), (0.761, 0.088), (0.93, 0.102)],
                )
                m.chain("gold", a, c, 0.461, 0.08, 0.013)
                hand(m, c, s, "marble", "flame", t + j)
            with m.at((0.442 * s, 0, 0.648), ry(s * 0.174), 1.42):
                pauldron(m, s, "gold", "brass")
                spire(m, Z * 0.162, 0.441, "gold", 6, 0.146)
        eye(m, (0, -0.316, 0.488), 0.233)
        with m.at((0, -0.126, 0.994), rx(-0.226)):
            m.orb("onyx", O, (0.264, 0.283, 0.386))
            for a in arc(14):
                with m.at(O, rz(a)):
                    m.thread(
                        "gold",
                        [
                            (0, -0.151, -0.311),
                            (0, -0.31, 0.014),
                            (0, -0.24, 0.321),
                            (0, -0.284, 0.58 + 0.183 * cos(a * 4)),
                        ],
                        [0.036, 0.043, 0.064, 0.002],
                        6,
                    )
            m.ring("flame", O, 0.31, 0.028)
            m.diamond("flame", (0, -0.344, 0.031), 0.054, 0.203, 4)
            m.ring("gold", Z * 0.289, 0.264, 0.032)
            spire(m, (0, 0, 0.302), 0.673, "brass", 6, 0.167)


def choir(m, name, t, detail=False):
    makers = {
        "censer": censer,
        "skitter": skitter,
        "cantor": cantor,
        "warden": warden,
        "lens": lens,
        "moth": moth,
        "keeper": keeper,
        "widow": widow,
        "saint": saint,
    }
    if name in makers:
        makers[name](m, t)
    else:
        from props import prop

        prop(m, name, t, detail)
