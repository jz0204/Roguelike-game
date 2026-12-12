"""Close-detail meshes. In a macro shot the thread of the veil, drops caught
on a ridge, and each panel of the helmet can be resolved separately."""

import random
import numpy as np
from sculpt import O, V, X, Y, Z, arc, rx, ry, rz, xy
from math import cos, pi, sin, tau


def finial(m, p, h, material="brass", lean=0):
    with m.at(p, ry(lean), h):
        m.spin(
            material,
            [
                (-0.04, 0.153),
                (0.054, 0.156),
                (0.074, 0.118),
                (0.283, 0.085),
                (0.304, 0.104),
                (0.34, 0.095),
                (0.76, 0.016),
                (0.812, 0.02),
                (0.882, 0.013),
                (0.984, 0.0003),
            ],
            10,
            False,
        )
        for a in arc(8):
            with m.at(O, rz(a)):
                m.thread(
                    "gold",
                    [
                        (0, -0.164, 0),
                        (0, -0.125, 0.112),
                        (0, -0.094, 0.296),
                        (0, -0.083, 0.393),
                        (0, -0.008, 0.802),
                    ],
                    [0.021, 0.012, 0.018, 0.012, 0.001],
                    6,
                )
                m.segment("brass", (0, -0.153, 0.019), (0, -0.161, 0.255), 0.021, 0.009, 7)
                m.diamond("gold", (0, -0.161, 0.231), 0.019, 0.044)
                m.diamond("black", (0.039, -0.104, 0.157), 0.025, 0.109, 5)
        for z, r in [(0.037, 0.158), (0.094, 0.125), (0.307, 0.111), (0.353, 0.096), (0.782, 0.027)]:
            m.ring("gold", Z * z, r, 0.008, 20)
        m.orb("gold", Z * 0.852, 0.034)
        m.segment("gold", V(-0.053, 0, 0.923), V(0.053, 0, 0.923), 0.008, n=8)


def brooch(m, r):
    with m.at(O, scale=r):
        m.spin("old", [(0, 1), (0.164, 0.97), (0.182, 0.858)], 48)
        for radius, w in [
            (0.99, 0.019),
            (0.944, 0.026),
            (0.843, 0.017),
            (0.639, 0.035),
            (0.312, 0.026),
            (0.24, 0.018),
        ]:
            m.ring("gold", Z * 0.18, radius, w, 60)
        for j, a in enumerate(arc(32)):
            with m.at(O, rz(a)):
                m.orb("brass", -Y * 0.896 + Z * 0.186, 0.043, 6)
                if j % 4:
                    continue
                m.thread(
                    "gold",
                    [
                        (0, -0.241, 0.192),
                        (0.118, -0.55, 0.219),
                        (0, -0.869, 0.202),
                        (-0.118, -0.55, 0.219),
                        (0, -0.241, 0.192),
                    ],
                    0.022,
                    7,
                )
                m.diamond("gold", (0, -0.475, 0.194), 0.051, 0.093)
        m.orb("onyx", Z * 0.185, (0.228, 0.228, 0.133), 16)
        m.deco("brass", Z * 0.311, 0.224, 8, 0.217)


def scroll(m, fn, count=7):
    # fn(u,v) maps a strip of gilded scrollwork to a curved panel
    for j in range(count):
        for flip in [-1, 1]:
            pts = []
            for t in np.linspace(0, 1, 23):
                a = pi * (t * 1.84 - 0.68)
                r = 0.5 * (1 - 0.83 * t)
                u = (j + 0.5 + cos(a) * r) / count
                v = 0.5 + flip * (0.21 + 0.46 * sin(a) * r)
                pts.append(fn(u, v))
            m.thread("brass", pts, np.linspace(0.0014, 0.00037, len(pts)), 5)
            m.orb("gold", pts[-1], 0.00138, 6)
        m.diamond("gold", fn((j + 0.052) / count, 0.5), 0.00243, 0.0043, 5)


def coronet(m):
    m.orb("black", (0, 0, 0.013), (0.184, 0.191, 0.19), 36)
    m.spin("coal", [(-0.178, 0.12, 0.1, 0.029), (-0.103, 0.164, 0.145), (0.081, 0.184, 0.192)])

    # Puffed steel dome, segmented and fluted like the buttresses of the city.
    def up(a, k):
        v = 0.97 * k
        z = 0.226 * sin(v * 1.58)
        r = 0.202 * cos(v * 1.58)
        x = sin(a) * (r + 0.005 * abs(cos(6 * a)) ** 10)
        y = -cos(a) * (r + 0.015 + 0.0016 * cos(a * 12))
        return V(x, y, z)

    for sector in range(12):
        a0 = sector * tau / 12
        q = np.linspace(a0, a0 + tau / 12, 16)
        rows = [[up(a, v) for a in q] for v in np.linspace(-0.19, 1, 21)]
        m.patch("steel", rows)
        m.thread("brass", [r[0] for r in rows], 0.0029, 6)
        for offset in [-0.039, 0.039]:
            m.thread("old", [up(a0 + offset, v) for v in np.linspace(0.13, 0.951, 18)], 0.00106, 5)
        for v in np.linspace(0.362, 0.812, 5):
            m.orb("gold", up(a0, v), 0.0032, 7)
    # Nape plates meet the cheek hinge in a curved fan.
    for j in range(4):

        def pt(a, u):
            rr = 0.198 - 0.008 * j + 0.021 * (1 - u) ** 2
            return V(
                rr * sin(a),
                -(rr + 0.024 + 0.047 * j / 4) * cos(a) + 0.014 * j,
                0.066
                - 0.041 * j
                - 0.094 * (1 - u)
                - 0.029 * cos(a * 4) * (0.5 - 0.5 * cos(a))
                + 0.013 * sin(a * 2),
            )

        aa = np.linspace(0.973, 2 * pi - 0.973, 81)
        rows = [[pt(a, u) for a in aa] for u in np.linspace(0, 1, 7)]
        m.patch("gunmetal" if j == 1 else "steel", rows)
        m.thread("brass", rows[0], 0.0042)
        m.thread("gold", [pt(a, 0.076) for a in aa], 0.001)
        for a in np.linspace(1.37, 4.91, 16):
            m.orb("gold", pt(a, 0.146), 0.0034, 8)
    for i in [-1, 1]:
        finial(m, (0.126 * i, -0.048, 0.151), 0.249, "old", i * 0.074)
        for a in [0.927, 1.832, 2.39]:
            with m.at(up(i * a, 0.171), rz(i * a) @ rx(-0.39)):
                m.thread(
                    "brass", [(0, 0, 0), (0, -0.002, 0.042), (0, 0.009, 0.082)], [0.023, 0.011, 0.001]
                )
    finial(m, (0, -0.049, 0.215), 0.336, "old")


def faceplate(m):
    rng = random.Random(309)
    for side in [-1, 1]:
        # Folded brow. f runs along one cheek from centreline to hinge.
        def brow(f):
            a = f * 1.325
            return V(0.212 * sin(a), -0.236 * cos(a) - 0.087 * (1 - f) ** 3, -0.056 + 0.172 * f**1.171)

        def roof(f, s):
            a = f * 1.325
            p = brow(f)
            v = V(0.202 * sin(a), -0.21 * cos(a) - 0.032 * (1 - f), 0.079 + 0.071 * f)
            q = p * (1 - s) + v * s
            q += V(0.019 * sin(a), -0.032 * cos(a), 0.006) * sin(pi * s)
            return q

        def slit(f):
            return brow(f) - Z * (0.028 * (1 - f) ** 0.626 + 0.002) + Y * 0.004

        def chin(f, s):
            a = f * 1.288
            top = slit(f)
            end = V(
                0.164 * sin(a),
                -0.181 * cos(a) - 0.172 * (1 - f) ** 2,
                -0.237 + 0.107 * f + 0.034 * sin(pi * f),
            )
            v = top * (1 - s) + end * s
            return v + V(0.029 * sin(a), -0.023 * cos(a), -0.026 * sin(a)) * sin(pi * s)

        def outward(f):
            return V(sin(f * 1.3), -cos(f * 1.3), 0)

        with m.at(O, scale=(side, 1, 1)):
            aa = np.linspace(0, 1, 63)
            m.patch("gunmetal", [[roof(f, u) for f in aa] for u in np.linspace(0, 1, 11)])
            m.thread("gold", [brow(f) for f in aa], np.linspace(0.005, 0.00185, len(aa)))
            m.thread("brass", [roof(f, 0.193) for f in aa], 0.0014)
            m.thread("brass", [roof(f, 0.287) for f in aa], 0.002)
            m.thread("gold", [roof(f, 0.949) for f in aa], 0.0027)
            # An actual sliver of light behind a recessed socket.
            m.patch("onyx", [[slit(f) - Z * 0.004 for f in aa], [brow(f) + Z * 0.003 for f in aa]])
            m.patch(
                "ice",
                [
                    [slit(f) * k + brow(f) * (1 - k) + outward(f) * 0.001 for f in aa]
                    for k in [0.71, 0.29]
                ],
            )
            m.patch("steel", [[chin(f, u) for f in aa] for u in np.linspace(1, 0, 23)])
            m.thread("brass", [slit(f) for f in aa], np.linspace(0.0043, 0.00186, len(aa)))
            m.thread("gold", [chin(f, 0.059) for f in aa], 0.001)
            m.thread("brass", [chin(f, 0.993) for f in aa], 0.004)
            m.thread("gold", [chin(f, 0.948) for f in aa], 0.001)
            # Inscribed leaves and arrow vents.
            for j in range(7):
                f = 0.067 + j * 0.079

                def vent(u, k):
                    return (
                        chin(f + 0.061 * u + 0.014 * k * (sin(pi * u) ** 0.32), 0.354 + 0.542 * u)
                        + outward(f) * 0.00091
                    )

                m.patch("onyx", [[vent(u, k) for k in [-1.0, 1.0]] for u in np.linspace(0, 1, 14)])
                for k in [1, -1]:
                    m.thread("brass", [vent(u, k) for u in np.linspace(0, 1, 14)], 0.00124, 5)
                m.orb("brass", chin(f, 0.267), 0.0031, 8)
            scroll(m, lambda u, v: chin(0.055 + u * 0.601, 0.087 + v * 0.126) + outward(u) * 0.00085, 6)

            def panel(u, v):
                # Long sweep of the temple and cheek hinge.
                f = 0.613 + 0.383 * v - 0.06 * sin(pi * u)
                q = chin(f, u)
                end = V(0.206 + 0.009 * (1 - v), 0.026 + v * 0.029, -0.117 + 0.157 * (1 - u))
                w = v**1.77
                return q * (1 - w) + end * w + outward(f) * (0.007 + 0.013 * sin(pi * v))

            m.patch(
                "gunmetal", [[panel(u, v) for v in np.linspace(0, 1, 22)] for u in np.linspace(0, 1, 27)]
            )
            for d, r in [(0, 0.0054), (0.046, 0.00141), (0.136, 0.0012), (0.926, 0.00142), (1, 0.0041)]:
                m.thread("brass", [panel(u, d) for u in np.linspace(0, 1, 19)], r)
            for d in [0.081, 0.943]:
                for k in np.linspace(0.126, 0.884, 11):
                    m.orb("gold", panel(k, d), 0.00237, 6)
            scroll(m, lambda u, v: panel(u, 0.215 + v * 0.436) + X * 0.00063, 5)
            m.thread("gold", [panel(1.0, v) for v in np.linspace(0, 1, 20)], 0.0054)
            m.thread("brass", [panel(0, v) for v in np.linspace(0, 1, 20)], 0.0032)
            # Gold-overlaid steel nose guard, arching up over the crown.
            spine = [
                V(0, -0.331, -0.053),
                V(0, -0.314, -0.009),
                V(0, -0.288, 0.025),
                V(0, -0.255, 0.079),
                V(0, -0.219, 0.127),
                V(0, -0.171, 0.181),
                V(0, -0.107, 0.216),
            ]
            wing = [
                brow(0.026),
                roof(0.036, 0.221),
                roof(0.052, 0.44),
                roof(0.144, 0.823),
                V(0.048, -0.211, 0.127),
                V(0.016, -0.163, 0.183),
                V(0.008, -0.105, 0.222),
            ]
            m.patch("old", [[a, b] for a, b in zip(spine, wing)])
            m.thread("gold", wing, [0.002, 0.003, 0.003, 0.005, 0.004, 0.003, 0.002])
            m.thread("brass", spine, 0.004)
            m.thread(
                "brass",
                [chin(0.014, u) for u in np.linspace(0, 1, 27)],
                [0.005 - 0.004 * j / 26 for j in range(27)],
            )
            for k in [0.26, 0.636, 0.89]:
                p = roof(k, 0.362)
                q = roof(k - 0.062, 0.951)
                m.thread("brass", [p, (p + q) * 0.5 + outward(k) * 0.011, q], [0.001, 0.003, 0.001])
            with m.at((0.212, -0.039, 0.009), rz(1.351) @ rx(pi / 2)):
                brooch(m, 0.061)
            # Beaded edge of the brow.
            for f in np.linspace(0.081, 0.873, 23):
                m.orb("gold", roof(f, 0.238), 0.0021, 6)
            for j in range(220):
                f = rng.random()
                p = (chin if j % 2 else roof)(f, rng.random())
                m.orb(
                    "rain",
                    p + outward(f) * 0.000143,
                    rng.uniform(0.00031, 0.00179) * V(1, 0.789, 1.533),
                    6,
                )
    with m.at((0, -0.259, 0.085), rx(1.033)):
        brooch(m, 0.0333)


def mantle_close(m, t):
    # Long biased strips, several layers pulled across one another, not a torus.
    for layer in range(6):

        def p(a, w):
            fold = sin(3 * a + layer * 0.57 + 0.214 * t) + cos(6 * a + w * 0.47 + layer * 0.43) * 0.32
            radius = 0.339 - layer * 0.023 + sin(w * 3.4) * 0.021 + 0.024 * fold
            rr = 0.279 - layer * 0.017 + sin(w * 3.42) * 0.028 + 0.021 * fold
            z = 1.433 + layer * 0.027 + w * 0.074 - 0.056 * cos(a) + 0.038 * sin(a * 2.16 + layer * 0.57)
            return V(radius * sin(a), -rr * cos(a), z + 0.004 * cos(37 * a + w * 1.33))

        aa = np.linspace(-pi, pi, 111)
        m.patch("velvet", [[p(a, w) for a in aa] for w in np.linspace(0, 1, 13)])
        if layer in [1, 4]:
            m.thread("wine", [p(a, 0.117) for a in aa], 0.003)
    # Cloth streams away from the camera. Wind advects creases down the length.
    for i in range(3):
        rows = []
        for u in np.linspace(0, 1, 94):
            row = []
            for v in np.linspace(-1, 1, 36):
                a = 11 * u - 1.176 * t + 0.83 * i + 0.571 * v
                width = 0.146 + 0.03 * i + 0.12 * u
                f = 0.113 * sin(a) + 0.06 * sin(16 * u + t * 0.672 + v * 3)
                q = V(
                    0.14 + 1.32 * u + width * v * 0.646,
                    0.089 + 1.582 * u + f + 0.086 * cos(v * 7 + a * 0.477),
                    1.54
                    - 0.179 * i
                    + 0.261 * u
                    + u**0.67 * (0.253 * sin(9 * u - t + i * 0.636) + 0.126 * f)
                    + v * width
                    + 0.061 * sin(v * 3 + 0.2 * a),
                )
                row.append(q)
            rows.append(row)
        m.patch("ruby" if i == 0 else "velvet", rows)
        m.thread("brass", [r[-3] for r in rows], 0.003, 5)
        m.thread("wine", [r[-1] for r in rows], 0.006)
    for s in [-1, 1]:
        with m.at((s * 0.283, -0.151, 1.562), rz(s * 0.569) @ rx(1.276)):
            brooch(m, 0.078)
    for j in range(3):
        m.chain(
            "old" if j == 1 else "brass",
            (-0.24, -0.226, 1.521),
            (0.238, -0.224, 1.532),
            0.168 + 0.064 * j,
            0.023,
            0.004,
        )


def mantle_halo(m):
    with m.at((0, 0.32, 1.973), rx(pi / 2 - 0.131)):
        for r, w, mat in [(0.474, 0.0042, "brass"), (0.465, 0.0017, "gold"), (0.447, 0.0011, "brass")]:
            m.ring(mat, O, r, w, 144, 7)
        for j, a in enumerate(arc(72)):
            with m.at(xy(a) * 0.465, rz(a)):
                length = 0.056 if j % 9 == 0 else 0.027 if not j % 3 else 0.013
                m.segment("gold", -Y * length, Y * (length * 0.46), 0.00162, 0.0011, 6)
                if j % 9 == 0:
                    m.deco("brass", Z * 0.00367, 0.032, 4, 0.173)
                    m.orb("gold", Z * 0.003, 0.0056)
