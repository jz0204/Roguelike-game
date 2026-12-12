"""Vesper, last keeper of the tide bell. Procedural articulated armour."""

import numpy as np
from sculpt import O, V, X, Y, Z, arc, aureole, bell, rx, ry, rz, seal, spire, xy
from math import cos, pi, sin, tau


def helm(m, detail=False):
    # Hinge disks, bladed cheek plates, fluted skull and separate upper and lower visors.
    m.spin(
        "black",
        [
            (-0.211, 0.104, 0.13),
            (-0.133, 0.183, 0.182),
            (0.022, 0.205, 0.221),
            (0.103, 0.19, 0.189),
            (0.17, 0.145, 0.158),
            (0.213, 0.047, 0.052),
            (0.22, 0.01),
        ],
        32,
    )

    def dome(a, t):
        q = 1 + 0.018 * cos(16 * a)
        return V(0.205 * sin(a) * q, -0.212 * cos(a) * q, 0.23) * V(cos(t), cos(t), sin(t))

    for j, t in enumerate(arc(12)):
        p = [[dome(a, h) for a in np.linspace(t, t + tau / 12, 6)] for h in np.linspace(-0.18, 1.54, 9)]
        m.patch("steel" if j % 3 else "gunmetal", p)
        m.thread("gold" if j % 3 == 0 else "silver", [q[0] for q in p], 0.0052)
    for i in [-1, 1]:
        for j in range(3):
            row = []
            for t in [0, 0.18, 0.44, 0.9, 1.0]:
                row.append(
                    [
                        V(
                            (0.2 + 0.012 * t + 0.003 * j) * sin(a) * i,
                            -(0.235 - 0.06 * t) * cos(a) + 0.02 * t,
                            0.035 - 0.082 * j - 0.127 * t + 0.017 * sin(a * 3),
                        )
                        for a in np.linspace(0.63 + j * 0.095, pi, 13)
                    ]
                )
            m.patch("steel" if j < 1 else "gunmetal", row, smooth=False)
            m.thread("gold", row[-1], 0.0067)
        with m.at((0.212 * i, 0, -0.01), ry(i * pi / 2)):
            seal(m, O, 0.048, "gold", "brass")
        p = V(0.132 * i, -0.042, 0.148)
        with m.at(p, ry(i * 0.168)):
            spire(m, O, 0.265, r=0.15)
            m.segment("gold", (0.0, -0.044, -0.012), (0, -0.068, 0.135), 0.022, 0.0005, 5, False)

    # Side profile of the bevor has a hooked beak. The gap is cut along two sweeping curves.
    def visor(t, z):
        q = abs(t)
        return V(
            0.205 * sin(1.44 * t),
            -0.017 - (0.319 - 0.036 * z) * pow(max(0, 1 - q), 1.19),
            -0.032 + 0.118 * q + 0.02 * q * q + z,
        )

    for s in [-1, 1]:
        x = np.linspace(0, 1, 19)
        top = [visor(s * t, 0) for t in x]
        bottom = [v + V(0, 0.026, -0.033 + 0.02 * t) for v, t in zip(top, x)]
        m.patch("ice", [[a + Y * 0.012 for a in top], bottom])
        ridge = [v + V(0, 0.014 + 0.062 * (1 - t), 0.055 + 0.005 * t) for v, t in zip(top, x)]
        forehead = [v + V(-s * t * 0.061, 0.05 * (1 - t), 0.067) for v, t in zip(ridge, x)]
        m.patch("steel", [top, ridge, forehead])
        m.thread("gold", top, 0.009)
        m.thread("silver", ridge, 0.007)
        lower = [q + V(-s * t * 0.042, 0.027 + 0.042 * t, -0.205 - 0.036 * t) for q, t in zip(bottom, x)]
        mid = [q + V(-s * t * 0.008, -0.014 * t + 0.011, -0.033) for q, t in zip(bottom, x)]
        m.patch("gunmetal", [lower, mid, bottom])
        m.thread("gold", bottom, 0.005)
        m.thread("gold", lower, 0.008)
        m.thread("brass", mid, 0.004)
        for j in range(1, 6):
            v = mid[j * 2]
            q = lower[j * 2]
            m.thread("black", [v, V(*(v * 0.3 + q * 0.7))], 0.0075)
            if detail:
                m.thread(
                    "brass", [v + X * 0.006 * s + V(0, -0.002, -0.016), q + V(0, -0.003, 0.008)], 0.0022
                )
        m.thread("gold", [lower[0], mid[0], bottom[0]], [0.001, 0.014, 0.005])
        m.thread(
            "gold",
            [top[0], ridge[0], forehead[0], (0, -0.157, 0.186), (0, -0.068, 0.239)],
            [0.012, 0.021, 0.029, 0.024, 0.009],
        )
        if detail:
            m.thread(
                "brass", [forehead[j] * 0.25 + ridge[j] * 0.75 - Y * 0.001 for j in range(len(x))], 0.0025
            )
            for k in range(2, 17, 2):
                m.orb("gold", forehead[k] * 0.48 + ridge[k] * 0.52 - Y * 0.003, 0.0048, 6)
    with m.at((0, -0.256, 0.069), rx(pi / 2 - 0.45)):
        m.deco("gold", O, 0.065, 4, 0.32)
        m.orb("glass", Z * 0.01, (0.012, 0.021, 0.012))
    spire(m, (0, -0.067, 0.202), 0.346, r=0.128)
    m.orb("gold", (0, -0.071, 0.473), 0.015, 8)
    m.segment("gold", (-0.029, -0.068, 0.493), (0.029, -0.068, 0.493), 0.006, n=6)


def gorget(m):
    for j, (z, r, tw) in enumerate([(1.51, 0.265, 0.083), (1.566, 0.221, -0.079), (1.609, 0.192, 0.063)]):
        with m.at((0, 0, z), ry(tw) @ rx(0.11)):
            a = arc(38)
            path = [
                xy(t) * V(r + 0.013 * sin(5 * t), r * 0.907, 0) + Z * (0.021 * sin(2 * t + 0.6 * j))
                for t in a
            ]
            m.thread("velvet", path, 0.067 - j * 0.005, 10, True)
            m.thread("ruby", [p + Z * 0.014 + xy(t) * 0.055 for t, p in zip(a, path)], 0.013, 6, True)
    with m.at((-0.221, -0.223, 1.57), rz(-0.55) @ rx(pi / 2 - 0.24)):
        seal(m, O, 0.091, "gold", "brass")


def torso(m, detail=False):
    m.spin(
        "coal",
        [
            (0.79, 0.15, 0.12),
            (0.87, 0.245, 0.166),
            (1.14, 0.193, 0.135),
            (1.43, 0.301, 0.158),
            (1.557, 0.209, 0.131),
            (1.61, 0.135, 0.102),
        ],
    )
    for j in range(4):
        h = 0.926 + j * 0.075
        a = arc(32)
        rows = []
        for d in (0, 0.026, 0.095):
            rows.append(
                [
                    xy(t) * V(0.249 + 0.007 * j - d * 0.42, 0.208 + 0.004 * j - d * 0.44, 1)
                    + Z * (h + d - 0.048 * cos(t * 2))
                    for t in a
                ]
            )
        m.patch("steel" if j > 0 else "gunmetal", rows, True)
        m.thread("gold" if j % 2 else "silver", rows[0], 0.006, 6, True)
    sections = [
        (1.095, 0.204, 0.161),
        (1.122, 0.246, 0.185),
        (1.213, 0.277, 0.21),
        (1.37, 0.341, 0.248),
        (1.434, 0.344, 0.227),
        (1.534, 0.243, 0.143),
    ]

    def breast(a, z, x, y):
        f = 1 + 0.022 * cos(12 * a) + 0.05 * pow(max(0, cos(a)), 48)
        return V(x * sin(a), -y * f * cos(a), z - 0.148 * pow(max(0, cos(a)), 7) * (1.538 - z) * 2.0)

    m.patch("steel", [[breast(t, *s) for t in arc(60)] for s in sections], True, True)
    for j in range(-4, 5):
        q = [breast(j * (0.245 + 0.07 * k / 6), *s) for k, s in enumerate(sections)]
        m.thread("silver" if j % 2 else "gold", q, 0.007 if j else 0.012)
    for s in [-1, 1]:
        m.thread("gold", [breast(t, *sections[1]) for t in np.linspace(0, s * 1.55, 24)], 0.009)
        for k in [0, 1]:
            m.thread(
                "gold",
                [
                    V(s * x, y, z - 0.037 * k)
                    for x, y, z in [
                        (0, -0.272, 1.307),
                        (0.09, -0.239, 1.348),
                        (0.192, -0.211, 1.429),
                        (0.293, -0.157, 1.462),
                    ]
                ],
                0.006,
            )
        with m.at((s * 0.166, -0.156, 0.904), ry(-s * 0.25) @ rz(0.423 * s) @ rx(-0.18)):
            for j in range(3):
                with m.at((0, 0.011 * j, 0.076 * j - 0.137)):
                    a = np.linspace(-0.115, 0.115, 12)
                    q = [
                        [
                            V(
                                t * (1 - 0.19 * w),
                                -0.079 * (1 - w) - 0.045 * cos(t * 13),
                                0.13 * w + 0.05 * (abs(t) / 0.115),
                            )
                            for t in a
                        ]
                        for w in [0, 0.3, 1]
                    ]
                    m.patch("gunmetal", q)
                    m.thread("gold", q[0], 0.006)
    m.spin("hide", [(0.915, 0.256, 0.204), (0.99, 0.252, 0.206)])
    m.spin("brass", [(0.951, 0.26, 0.213), (0.973, 0.257, 0.21)])
    with m.at((0, -0.23, 0.969), rx(pi / 2)):
        seal(m, O, 0.077, "gold", "old")
    with m.at((0, -0.252, 1.369), rx(pi / 2 - 0.25)):
        seal(m, O, 0.094, "gold", "glass")
    if detail:
        m.chain("gold", (-0.208, -0.256, 1.593), (0.312, -0.216, 1.506), 0.231, 0.022, 0.0038)
        m.chain("gold", (-0.208, -0.256, 1.593), (0.312, -0.216, 1.506), 0.181, 0.018, 0.0035)
        m.chain("brass", (0.21, -0.18, 0.961), (-0.23, -0.18, 0.941), 0.125, 0.023, 0.0041)
    gorget(m)


def pauldron(m, sign, mat="steel", trim="gold", detail=False):
    m.orb("black", O, (0.179, 0.19, 0.184))
    for j in range(3):
        t = arc(32)

        def pt(a, k):
            ang = 0.48 * j + 0.105 + 0.945 * k
            return V(
                0.227 * sin(ang) * sin(a),
                0.246 * sin(ang) * -cos(a),
                (0.211 * cos(ang) - j * 0.044 - k * 0.041 * abs(cos(2 * a)) ** 4),
            ) * (1 - 0.059 * j)

        rows = [[pt(a, k) for a in t] for k in [1, 0.965, 0.75, 0.41, 0.25, 0.08, 0.0]]
        if j == 0:
            rows.append([pt(a, 0) * V(0.04, 0.04, 1.0) for a in t])
        m.patch(mat if j != 1 else "gunmetal", rows, True)
        m.thread(trim, rows[0], 0.009, 6, True)
        if detail:
            m.thread("brass", rows[1], 0.002, 5, True)
            for k in range(4, 32, 8):
                m.orb(trim, rows[0][k] * 0.63 + rows[2][k] * 0.37, 0.011, 8)
        for a in arc(8)[::2]:
            m.thread("silver", [pt(a, k) for k in np.linspace(0.1, 1, 9)], 0.006)
    with m.at((0.045 * sign, -0.194, 0.07), rz(sign * 0.35) @ rx(pi * 0.32)):
        m.deco(trim, O, 0.068, 4, 0.268)


def gauntlet(m, s, open_hand=False):
    m.orb("black", O, (0.089, 0.061, 0.088))
    for i in range(4):
        p = V((i - 1.5) * 0.039, -0.025, 0.043 - 0.019 * abs(i - 1.55))
        with m.at(p, ry((i - 1.5) * (0.215 if open_hand else 0.076)) @ rx(0.068 if open_hand else 1.11)):
            q = V(0, -0.018, 0.093 - i * 0.002)
            e = q + V(0, -(0.037 if open_hand else 0.029), 0.047 if open_hand else -0.038)
            m.segment("silver", O, q, 0.022, 0.018, 8)
            m.orb("brass", q, (0.021, 0.023, 0.026), 8)
            m.segment("silver", q, e, 0.0195, 0.009, 7)
            m.orb("steel", O, 0.025, 8)
    p = V(0.07 * s, 0, -0.023)
    m.segment("steel", p, p + V(0.036 * s, -0.083, 0.054), 0.044, 0.029)
    m.orb("steel", p + V(0.026 * s, -0.091, 0.06), 0.03, 8)
    with m.at((0, 0.061, -0.015), rx(-pi / 2)):
        seal(m, O, 0.056, "gold", "glass")


def arm(m, s, t, run, detail, cast):
    # In the right hand, the bell. The other palm directs the canticle.
    shoulder = V(0.367 * s, 0.014 * s, 1.433)
    if s == -1:
        elbow = V(-0.47, 0.033 + 0.105 * run * cos(t), 1.166 + 0.04 * run * sin(t))
        grip = V(-0.516, -0.256 + 0.11 * run * cos(t), 1.074 + 0.081 * run * cos(t) + 0.442 * cast)
    else:
        elbow = V(0.502, -0.182 + 0.032 * run * sin(t), 1.209 + 0.084 * cast)
        grip = V(0.487, -0.53 - 0.105 * cast, 1.29 + 0.03 * cos(t) + 0.111 * cast)
    mid = 0.72 * grip + 0.28 * elbow
    m.along("coal", elbow, shoulder, [(0, 0.098), (0.56, 0.135), (1, 0.144)])
    m.along("steel", elbow, shoulder, [(0.08, 0.122), (0.23, 0.126), (0.39, 0.113), (0.88, 0.137)])
    m.orb("gunmetal", elbow, (0.131, 0.131, 0.133))
    m.orb("gold", elbow + X * 0.115 * s, (0.02, 0.058, 0.055))
    m.along("black", grip, elbow, [(0, 0.058), (0.8, 0.091), (1, 0.119)])
    m.along(
        "steel",
        grip,
        elbow,
        [(0.216, 0.086), (0.254, 0.089), (0.3, 0.081), (0.713, 0.121), (0.83, 0.135), (0.754, 0.096)],
    )
    for x, r in [(0.28, 0.092), (0.38, 0.093), (0.704, 0.126)]:
        m.along("gold", grip, elbow, [(x, r), (x + 0.046, r + 0.004)])
    m.segment("silver", mid - Z * 0.017 + X * s * 0.084, elbow + X * s * 0.129, 0.021, 0.014, 6)
    with m.at(shoulder, ry(-s * 0.292) @ rx(0.315 if s > 0 else 0.048)):
        pauldron(m, s, detail=detail)
    if s < 0:
        with m.at(grip, rz(-1.41) @ rx(-0.146) @ ry(1.555)):
            gauntlet(m, s)
        with m.at(grip, rx(0.168 + run * 0.242 * sin(t) - 0.411 * cast) @ ry(0.151), 0.273):
            with m.at(-1.196 * Z):
                bell(m, ornate=detail)
    else:
        with m.at(grip, rx(pi / 2 + 0.434) @ ry(-0.046)):
            gauntlet(m, s, True)
        m.orb("azure", grip + V(0, -0.111, 0.124), (0.049, 0.045, 0.052))


def leg(m, s, t, run, direction):
    hip = V(0.133 * s, 0, 0.917)
    stride = cos(t) * 0.431 * run
    lift = (max(0, sin(t)) ** 1.3) * run
    foot = V(s * 0.221, 0.146 * s, 0.123) + rz(direction) @ V(0.033 * run * s, stride, 0.242 * lift)
    knee = (hip + foot) * 0.5 + rz(direction * 0.54) @ V(
        0.043 * s, -0.172 - 0.201 * lift + 0.035 * run, -0.037
    )
    m.along("coal", knee, hip, [(0, 0.107), (0.599, 0.151), (1, 0.144)])
    m.along("steel", knee, hip, [(0.17, 0.121), (0.24, 0.135), (0.371, 0.122), (0.811, 0.156)])
    m.along("gold", knee, hip, [(0.24, 0.137), (0.266, 0.133)])
    m.orb("gunmetal", knee, (0.134, 0.122, 0.135))
    m.orb("steel", knee + V(0, -0.073, 0.022), (0.12, 0.09, 0.154))
    m.diamond("gold", knee + V(0, -0.158, 0.032), 0.022, 0.126)
    m.along("black", foot, knee, [(-0.12, 0.087), (0.148, 0.079), (0.681, 0.114), (1, 0.103)])
    m.along(
        "steel",
        foot,
        knee,
        [(0.003, 0.094), (0.182, 0.084), (0.672, 0.124), (0.79, 0.134), (0.808, 0.111)],
    )
    m.along("gold", foot, knee, [(0.71, 0.13), (0.754, 0.136)])
    m.segment("silver", foot - Y * 0.074, knee - Y * 0.108, 0.012, 0.019)
    with m.at(foot, rz(s * 0.174 + direction * 0.5) @ rx(0.954 * lift)):
        m.spin(
            "black", [(-0.113, 0.103, 0.198, -0.09), (-0.075, 0.108, 0.201, -0.085), (0.047, 0.09, 0.103)]
        )
        for i in range(4):
            m.orb(
                "steel",
                (0, -0.076 - i * 0.054, -0.005 - i * 0.018),
                (0.101 - i * 0.004, 0.105, 0.093 - i * 0.011),
            )
        m.orb("brass", (0, -0.296, -0.072), (0.067, 0.042, 0.031))


def mantle(m, t, run, detail=False, wind=0):
    # Two-layer bias cut, gathered at the clasps. Waves travel away from the neck.
    def pt(u, v):
        d = (
            0.031 * sin(16 * u)
            + 0.027 * cos(21 * u)
            + 0.033 * sin(9 * u)
            + 0.069 * cos(36 * u) * sin(18 * u)
        )
        v += v**6 * (d + 0.108 * abs(u) ** 7 + 0.04 * sin(11 * u))
        wave = sin(9 * v - t + 2.2 * u)
        x = u * (0.32 + 0.213 * v) + (0.358 + 0.109 * sin(3.1 * v - t)) * (v**1.7) + wind * 0.574 * v**2
        y = (
            0.155
            + 0.12 * (1 - u * u)
            + v * (0.21 + 0.101 * abs(u) + 0.472 * run)
            + v * v * (0.162 + 0.104 * wave + 0.23 * wind)
        )
        z = (
            1.558
            - 0.111 * abs(u)
            - v * (1.394 - 0.484 * run - 0.34 * wind)
            + v * v * (0.105 * wave + 0.126 * abs(u))
        )
        fold = (
            0.061 * cos(13 * u + v * 0.8) + 0.023 * sin(24 * u + v * 2.0) + 0.025 * sin(5 * u + v * 4 - t)
        )
        return V(
            x + 0.065 * wave * v * v,
            y + fold - 0.044 * wave * v,
            z + 0.063 * wave * v + fold * (0.233 + run),
        )

    u = np.linspace(-1, 1, 151 if detail else 61)
    v = np.linspace(0, 1, 49 if detail else 20)
    rows = [[pt(a, b) for a in u] for b in v]
    m.patch("velvet", rows)
    for a in [-0.96, 0.96]:
        m.thread("brass", [pt(a, b) + V(0, 0.003, 0.002) for b in v], 0.006)
    m.thread("ruby", rows[-1], 0.01)
    if detail:
        for b in [0.92, 0.944]:
            m.thread("gold", [pt(a, b) + V(0, 0.003, 0.002) for a in u], 0.004)
        for a in np.arange(-0.9, 0.95, 0.128):
            m.thread(
                "gold",
                [
                    pt(a + dx, 0.91 - dy) + Y * 0.005
                    for dx, dy in [(-0.064, 0), (-0.022, 0.023), (0, 0.068), (0.022, 0.023), (0.064, 0)]
                ],
                0.004,
            )
        for a in [-0.931, 0.931]:
            m.thread("brass", [pt(a, b) + V(0, 0.003, 0.003) for b in v], 0.0034)
    for i in range(3):
        trail = []
        for v in np.linspace(0, 1, 41 if detail else 21):
            k = v * (1.14 + 0.139 * i)
            f = t - 4.6 * k - 0.52 * i
            p = V(
                0.194 + 0.17 * k + 0.234 * sin(k * 2.77 - t) * k + 0.257 * wind * k,
                0.048 + k * (0.763 + 0.17 * run + wind * 0.269) + k * 0.068 * sin(f),
                1.611 - (0.455 - 0.27 * run - 0.213 * wind) * k + 0.146 * sin(f) * k - 0.053 * i,
            )
            trail.append(
                [
                    p
                    + V(a * 0.067, 0.031 * a**2 + 0.034 * a, 0.042 * a * cos(f) + 0.044 * a * k)
                    * (1 - 0.724 * v**12)
                    for a in np.linspace(-1, 1, 6)
                ]
            )
        m.patch("ruby" if i != 1 else "velvet", trail)
        if detail:
            m.thread("brass", [r[0] for r in trail], 0.003)


def vesper(m, t, run=0, direction=0, detail=False, cast=0, wind=0, turn=0, bow=0, halo=True):
    sway = 0.039 * run * sin(t)
    rise = 0.023 * sin(t) * (1 - run) - run * (0.131 + 0.041 * cos(2 * t))
    with m.at((sway, 0, 0)):
        for i in [-1, 1]:
            leg(m, i, t + (pi if i < 0 else 0), run, direction)
    with m.at(
        (sway, 0, 0.91 + rise), rx(0.069 + 0.199 * run) @ rz(0.07 - 0.099 * run * cos(t) + 0.1 * cast)
    ):
        with m.at(-Z * 0.91):
            mantle(m, t, run, detail, wind)
            torso(m, detail)
            for i in [-1, 1]:
                arm(m, i, t, run, detail, cast)
            with m.at(
                (0, -0.018, 1.836), rz(turn - 0.091) @ rx(bow - 0.221 - 0.198 * run + 0.046 * sin(t))
            ):
                helm(m, detail)
            if halo:
                with m.at((0, 0.208, 1.916), rx(-0.213 - 0.116 * run)):
                    aureole(m, O, 0.461, 0.014, "gold", 20, detail)
