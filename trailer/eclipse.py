"""The Saint's apotheosis. Six independently folding wings and four articulated
arms frame the rotating eclipse. Robes continue to billow after the ascent.
"""

import math
import bpy
from stage import Body, caustic, chain_drops, dial, mix, smooth, strength
from studio import add, area
from props import arch
import random
from finery import brooch, finial
import numpy as np
from sculpt import Mesh, O, V, Y, Z, arc, axis, rx, ry, rz, seal, spire, unit, xy
from math import cos, pi, sin, tau
from vesper import pauldron


def corona(m):
    # A black disc with a broken granular rim. The spaces between the rings
    # catch white-hot reflections on the surrounding mechanism.
    m.orb("onyx", O, (0.991, 0.991, 0.079), 96)
    m.spin("coal", [(0.017, 0.981), (0.055, 0.983), (0.059, 0.912)], 96)
    m.ring("flame", O, 0.998, 0.052, 185, 12)
    m.ring("amber", Z * 0.037, 0.976, 0.02, 161, 8)
    m.ring("pale", Z * 0.063, 0.961, 0.008, 161, 8)
    rng = random.Random(1432)
    for j in range(320):
        a = rng.random() * tau
        l = rng.uniform(0.006, 0.071) + 0.03 * sin(a * 7.41)
        m.thread(
            "flame" if j % 2 else "amber",
            [xy(a) * 0.977, xy(a - 0.008) * (1.0 + l * 0.6), xy(a + 0.016) * (1.02 + l)],
            [0.014, 0.007, 0.0004],
            5,
        )


def rays(m):
    dial(m, 1.228, "brass", True)
    for j, a in enumerate(arc(48)):
        with m.at(O, rz(a)):
            length = 0.359 + 0.187 * cos(a * 6) + 0.069 * sin(a * 17)
            if j % 4 == 0:
                m.thread(
                    "brass",
                    [(-0.041, -1.042, 0.003), (0, -1.358, 0.018), (0.04, -1.042, 0)],
                    [0.003, 0.014, 0.002],
                    7,
                )
                m.diamond("pale", (0, -1.35, 0.052), 0.023, 0.071, 6)
            m.thread(
                "gold" if j % 2 else "brass",
                [(0, -1.123, 0.071), (0, -1.289, 0.067), (0, -1.26 - length, 0.087)],
                [0.011, 0.027, 0.0004],
                8,
            )
            if j % 4 == 0:
                m.orb("gold", (0, -1.411 - length, 0.089), 0.016, 8)
    for a in arc(24):
        with m.at(O, rz(a)):
            m.thread(
                "old",
                [
                    (-0.131, -1.121, 0),
                    (-0.06, -1.234, 0.006),
                    (0, -1.256, 0.016),
                    (0.06, -1.232, 0.006),
                    (0.131, -1.121, 0),
                ],
                [0.003, 0.012, 0.018, 0.012, 0.003],
                7,
            )


def sanctum(m):
    m.orb("onyx", O, (0.254, 0.262, 0.369), 44)
    m.spin(
        "gunmetal", [(-0.301, 0.091), (-0.173, 0.252), (0.027, 0.28), (0.289, 0.222), (0.372, 0.137)], 44
    )
    for j, a in enumerate(arc(20)):
        with m.at(O, rz(a)):
            bend = 0.081 * sin(a * 7)
            ps = [
                V(0, -0.074, -0.341),
                V(0.016, -0.193, -0.294),
                V(0.008, -0.293, -0.136),
                V(-0.012, -0.316, 0.059),
                V(0, -0.253, 0.273),
                V(0, -0.24, 0.374),
                V(bend, -0.331, 0.596 + 0.127 * cos(a * 4)),
            ]
            m.thread(
                "brass" if j % 2 == 0 else "old", ps, [0.006, 0.031, 0.029, 0.021, 0.034, 0.02, 0.0005], 8
            )
            m.thread("gold", [v - Y * 0.024 for v in ps], 0.0052, 6)
            for k in range(3):
                m.orb("gold", ps[2 + k] - Y * 0.019, 0.012 if k == 1 else 0.008, 7)
            if j % 2 == 0:
                with m.at((0, -0.219, 0.297), rx(0.073)):
                    finial(m, O, 0.447 + 0.107 * cos(4 * a), "brass")
    finial(m, (0, -0.036, 0.351), 0.761, "old")
    for z, r, w, k in [
        (-0.27, 0.223, 0.016, "old"),
        (-0.239, 0.252, 0.011, "gold"),
        (0.018, 0.317, 0.032, "flame"),
        (0.056, 0.319, 0.009, "brass"),
        (0.236, 0.275, 0.012, "gold"),
        (0.255, 0.266, 0.009, "old"),
        (0.286, 0.271, 0.018, "brass"),
    ]:
        m.ring(k, Z * z, r, w, 63, 7)
    # The only opening in the face runs from the jaw to the brow.
    with m.at((0, -0.338, 0.025), rx(-0.031)):
        m.diamond("brass", O, 0.101, 0.312, 4)
        m.diamond("black", -Y * 0.039, 0.083, 0.273, 4)
        m.diamond("flame", -Y * 0.083, 0.052, 0.242, 4)
        m.diamond("amber", -Y * 0.11, 0.021, 0.164, 4)
    for side in [-1, 1]:
        with m.at((side * 0.247, -0.071, 0.086), rz(side * 1.221) @ rx(pi / 2)):
            brooch(m, 0.111)
        for j in range(5):
            a = V(side * 0.222, 0.014 + j * 0.042, 0.082)
            b = V(side * 0.354, 0.092 + j * 0.163, -0.141 - j * 0.073)
            c = V(side * (0.173 + 0.039 * j), 0.293 + j * 0.153, -0.387 - j * 0.091)
            m.thread("gold", [a, b, c], [0.03, 0.041, 0.00032], 8)


def body(m):
    m.spin(
        "black",
        [
            (-0.319, 0.398, 0.316),
            (0.012, 0.322, 0.229),
            (0.389, 0.463, 0.312),
            (0.647, 0.524, 0.358),
            (0.779, 0.298, 0.222),
            (0.817, 0.211, 0.127),
            (0.982, 0.136, 0.144),
        ],
        56,
    )
    for j, a in enumerate(arc(24)):
        with m.at(O, rz(a)):
            ps = [
                V(0, -0.391, -0.255),
                V(0, -0.424, -0.161),
                V(0, -0.327, 0.022),
                V(0, -0.414, 0.314),
                V(0, -0.484, 0.552),
                V(0.014, -0.511, 0.636),
                V(0.017, -0.302, 0.731),
                V(0.006, -0.182, 0.893),
            ]
            m.thread(
                "gold" if j % 2 == 0 else "old",
                ps,
                [0.012, 0.072, 0.071, 0.063, 0.099, 0.073, 0.069, 0.014],
                8,
            )
            m.thread("brass", [p + V(0.033, -0.053, 0.001) for p in ps], 0.014, 7)
            if j % 2 == 0:
                for k in range(1, 7):
                    m.orb("gold", ps[k] - Y * 0.067, 0.031, 10)
    for i in range(4):
        m.ring("old" if i % 2 else "flame", Z * (0.021 + i * 0.077), 0.412 + 0.023 * i, 0.018, 62, 7)
        m.ring("gold", Z * (0.034 + i * 0.077), 0.419 + 0.023 * i, 0.007, 62, 6)
    for s in [-1, 1]:
        with m.at((s * 0.469, 0.063, 0.629), ry(s * 0.173), 1.398):
            pauldron(m, s, "gold", "brass", True)
            finial(m, Z * 0.162, 0.523, "brass")
            for a in [-0.961, 0, 0.961]:
                finial(m, xy(a) * 0.138 + Z * 0.077, 0.373, "old")
            with m.at((0, -0.222, 0.046), rx(pi / 2)):
                brooch(m, 0.088)
        for j in range(6):
            chain_drops(
                m,
                V(0.534 * s, -0.137, 0.623 - 0.093 * j),
                V(0.067 * s, -0.511, 0.406 - 0.103 * j),
                22,
                0.281 + 0.021 * j,
                0.008,
            )
        with m.at((s * 0.314, -0.155, -0.04), rz(s * 0.481) @ rx(1.352)):
            brooch(m, 0.126)
    with m.at((0, -0.521, 0.492), rx(pi / 2 + 0.094)):
        caustic(m, Z * 0.073, 0.177)
        dial(m, 0.248, "gold", False)
        m.ring("gold", Z * 0.083, 0.197, 0.024, 52, 8)


def mantle(m, t, opening):
    # A layered, asymmetric skirt made from long individual panels.
    for j, a in enumerate(arc(24)):
        end = 1.294 + 0.261 * sin(j * 6.737) + 0.168 * cos(a * 3.0)

        def v(u, w):
            angle = a + w * (0.183 + 0.271 * u) + (sin(t * 1.72 + u * 6 + j) * 0.21 + 0.361) * u
            r = 0.345 + (0.174 + 0.046 * cos(3 * a)) * u + 0.193 * u * u
            r += u * u * (0.179 * opening + 0.173 * sin(t * 2.548 + j * 0.92 + u * 3.42))
            r += 0.071 * cos(w * 3.01) + 0.013 * cos(w * 11.921 + j + u * 11.0)
            return xy(angle) * r + Z * (
                0.011
                - end * u
                - 0.117 * cos(w * 1.34) * (u**1.371)
                + 0.118 * sin(u * 5.0 + t * 1.27 + a) * u
            )

        rows = [[v(u, w) for w in np.linspace(-1, 1, 14)] for u in np.linspace(0, 1, 24)]
        m.patch(["linen", "marble", "shroud", "marble", "linen", "ruby"][j % 6], rows)
        m.thread("gold", [r[0] for r in rows], 0.009, 6)
        m.thread("old", [r[1] for r in rows], 0.006, 6)
        m.thread("gold", rows[-1], 0.009, 6)
        m.diamond("brass", rows[-1][6] - Z * 0.073, 0.037, 0.104, 5)
    for side in [-1, 1]:
        for i in range(3):

            def banner(u, v):
                a = u * 10.0 - t * 2.36 + 0.691 * i
                return V(
                    side * (0.392 + u * (0.831 + 0.201 * i) + 0.139 * u * cos(a)),
                    0.147 + u * u * 0.741 + 0.087 * v + 0.219 * sin(a) * u,
                    0.214
                    - 0.343 * i
                    - u * 0.523
                    + 0.184 * cos(a * 0.549)
                    + 0.039 * cos(a + v * 6)
                    + v * (0.106 + 0.041 * i),
                )

            rows = [[banner(u, v) for v in np.linspace(-1, 1, 11)] for u in np.linspace(0, 1, 34)]
            m.patch("linen" if i != 1 else "ruby", rows)
            m.thread("brass", [r[0] for r in rows], 0.008, 6)
            m.thread("brass", [r[-1] for r in rows], 0.008, 6)


def feather(m, a, b, width, material, k):
    d = b - a
    side = unit(np.cross(d, Y))

    def pt(u, w):
        # A keel divides two differently curved metal vanes.
        taper = max(0, 1 - u**1.88) ** 0.665
        w0 = (w * (1 - 0.134 * w)) * width * taper
        offset = w0 + 0.197 * sin(pi * u) - 0.174 * (u**2.4)
        return a + u * d + side * offset + Y * (0.044 * w * w + 0.076 * u**3 - 0.069 * sin(u * pi))

    rows = [
        [pt(u, w) for w in [-1.0, -0.7, -0.48, -0.24, -0.031, 0.031, 0.259, 0.5, 0.75, 1.0]]
        for u in np.linspace(0, 1, 22)
    ]
    m.patch(material, rows)
    m.thread("gold", [pt(u, 0) for u in np.linspace(0, 1, 26)], np.linspace(0.024, 0.002, 26), 6)
    for j in [0, -1]:
        m.thread("brass", [p[j] for p in rows], 0.007, 5)
    for j, u in enumerate(np.linspace(0.093, 0.818, 11)):
        for sign in [-1, 1]:
            if j % 3 == 0 and sign == 1 and k % 3 == 0:
                continue
            m.thread(
                "old" if j % 2 == 0 else "gold",
                [pt(u + 0.127 * s, sign * s) - Y * 0.003 for s in np.linspace(0, 0.917, 6)],
                [0.007, 0.0053, 0.004, 0.003, 0.001, 0.0005],
                5,
            )
    m.thread("gold", [pt(u, -0.72) - Y * 0.001 for u in np.linspace(0.03, 0.98, 17)], 0.0043, 5)


def wing(m, j):
    m.thread(
        "brass",
        [(0, 0, 0), (0.397, 0, 0.547), (0.824, 0, 0.873), (1.196, 0.018, 1.121)],
        [0.149, 0.147, 0.127, 0.011],
        12,
    )
    for k in range(12):
        u = k / 11
        a = V(0.071 + 0.692 * u, -0.127 + 0.022 * k, 0.785 * u)
        b = V(
            1.366 + 0.138 * j + 0.373 * sin(u * pi) + 0.052 * cos(k * 1.471),
            0.329 - 0.267 * u + 0.157 * j,
            2.091 * u - 0.274 - 0.368 * j * u - 0.074 * cos(2 * k),
        )
        feather(m, a, b, 0.183, "marble" if j != 1 else "brass", k)
    for row in range(2):
        for k in range(8):
            u = k / 7
            a = V(0.044 + 0.571 * u, -0.156 - 0.107 * row, 0.827 * u)
            b = V(
                1.162 - 0.344 * row + 0.327 * u + 0.084 * cos(k),
                -0.072 - 0.166 * row,
                1.257 * u + 0.131 - 0.186 * row,
            )
            feather(m, a, b, 0.116, "gold" if row == 0 else "old", k)
    for k in range(5):
        p = V(0.091 + 0.135 * k, -0.293, 0.071 + 0.164 * k)
        m.orb("brass", p, (0.168, 0.134, 0.161), 14)
        with m.at(p - Y * 0.13, rx(pi / 2)):
            brooch(m, 0.092)
    for i in range(5):
        chain_drops(
            m,
            V(0.184 + i * 0.142, -0.313, 0.182 + 0.155 * i),
            V(0.468 + i * 0.165, -0.273, 0.127 + 0.162 * i),
            16,
            0.224 + 0.077 * i,
            0.007,
        )


def limb(m, start, elbow, wrist, side, opening, j):
    m.segment("old", start, elbow, 0.177, 0.112, 18)
    m.along(
        "gunmetal",
        start,
        elbow,
        [(0, 0.181), (0.14, 0.188), (0.24, 0.136), (0.646, 0.129), (0.811, 0.112)],
        20,
    )
    m.orb("black", elbow, 0.154, 24)
    arm = axis(wrist - elbow)
    with m.at(elbow, arm):
        h = np.linalg.norm(wrist - elbow)
        m.spin(
            "old",
            [
                (0, 0.141),
                (0.121 * h, 0.163),
                (0.221 * h, 0.178),
                (0.593 * h, 0.131),
                (0.872 * h, 0.1),
                (h, 0.078),
            ],
            28,
        )
        for i, a in enumerate(arc(12)):
            with m.at(O, rz(a)):
                m.thread(
                    "gold" if i % 2 == 0 else "brass",
                    [
                        (0, -0.162, 0.136 * h),
                        (0, -0.183, 0.261 * h),
                        (0, -0.107, 0.846 * h),
                        (0, -0.094, h),
                    ],
                    [0.021, 0.031, 0.008, 0.021],
                    6,
                )
                m.diamond("brass", (0, -0.171, 0.31 * h), 0.019, 0.076)
        for k, r, mat in [
            (0.038, 0.154, "brass"),
            (0.13, 0.183, "gold"),
            (0.186, 0.178, "flame"),
            (0.691, 0.126, "gold"),
            (0.799, 0.109, "old"),
            (0.84, 0.107, "gold"),
            (0.93, 0.098, "gold"),
        ]:
            m.ring(mat, Z * (k * h), r, 0.012, 27)
    # Palm, knuckles and three separately posed phalanges for each finger.
    with m.at(
        wrist, arm @ ry(-side * (0.336 - 0.283 * j)) @ rz(-side * (0.143 + 0.78 * opening)), (side, 1, 1)
    ):
        m.spin(
            "marble",
            [(-0.026, 0.061, 0.057), (0.019, 0.072, 0.041), (0.117, 0.102, 0.043), (0.181, 0.084, 0.04)],
            22,
        )
        m.orb("marble", (0.034, -0.023, 0.086), (0.057, 0.038, 0.094), 16)
        for digit in range(4):
            length = [0.182, 0.199, 0.178, 0.141][digit]
            u = digit - 1.5
            a = V(u * 0.045, -0.004, 0.174 - 0.013 * abs(u))
            q = ry(0.053 * u + 0.167 * u * opening) @ rx(0.521 - 0.406 * opening + 0.136 * u)
            for k, f in enumerate([0.456, 0.333, 0.217]):
                b = a + q @ (Z * (length * f))
                r = 0.027 - 0.0044 * k
                m.orb("marble", a, r, 10)
                m.segment("marble", a, b, r, r * 0.799, 12)
                if k == 0:
                    m.along(
                        "gold",
                        a,
                        b,
                        [(0.231, r * 1.06), (0.287, r * 1.14), (0.436, r * 1.14), (0.487, r * 1.02)],
                        10,
                    )
                if k == 2:
                    m.orb("gold", b, r * 0.786, 10)
                q = q @ rx(0.641 - 0.398 * opening + 0.083 * cos(digit * 2))
                a = b
        a = V(-0.066, -0.021, 0.038)
        for k, v in enumerate(
            [V(-0.059, -0.046, 0.047), V(-0.048, -0.041, 0.059), V(-0.008, -0.028, 0.045)]
        ):
            b = a + v
            m.segment("marble", a, b, 0.038 - 0.005 * k, 0.031 - 0.005 * k, 12)
            m.orb("marble", b, 0.032 - 0.005 * k, 12)
            a = b
        with m.at((0, -0.064, 0.102), rx(1.57)):
            seal(m, O, 0.049, "brass", "flame")
    chain_drops(m, start - Y * 0.134, wrist, 35, 0.429 - 0.139 * j, 0.011, "gold")


class Eclipse(Body):
    def __init__(self, scene):
        super().__init__()
        self.scene = scene
        scene.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.121
        scene.sc.view_settings.exposure = -1.314
        scene.backdrop([(0.002, 0.004, 0.013), (0.026, 0.053, 0.088), (3.75, 2.268, 1.03)], 17.0)
        scene.skyline(False, True)
        m = Mesh()
        rng = random.Random(1753)
        for side in [-1, 1]:
            with m.at((6.89 * side, 4.288, -7.906), ry(-0.169 * side), 3.251):
                arch(m)
            for j in range(12):
                x = side * rng.uniform(3.378, 9.0)
                y = rng.uniform(1.757, 7.3)
                z = rng.uniform(0.124, 3.647)
                m.segment("granite", (x, y, -7.5), (x, y, z), 0.284, 0.127, 8, False)
                spire(m, (x, y, z), rng.uniform(0.541, 2.129), "granite")
        add(m, "Ruins")
        self.build("disc", corona)
        self.build("radiance", rays)
        self.build("chest", body)
        self.build("face", sanctum)
        for j in range(3):
            wing_name = "wing" + str(j)
            ob = self.build(wing_name, wing, j)
            twin = ob.copy()
            bpy.context.collection.objects.link(twin)
            self.parts[wing_name + "m"] = twin
        self.key = area(
            (-2.74, -2.61, 4.647), 2.07, 134, (0.284, 0.598, 1.0), at=(0, 0, 2.16), tall=0.266
        )
        self.fill = area(
            (1.81, -2.581, 2.231), 0.621, 75, (0.438, 0.682, 1.0), at=(0, 0, 2.381), tall=2.931
        )
        self.light = area(
            (0.787, -3.441, 0.667), 1.743, 168, (1.0, 0.43, 0.109), at=(0, 0, 2.94), tall=0.671
        )
        self.rims = []
        for side in [-1, 1]:
            self.rims.append(
                area(
                    (side * 1.912, 2.137, 4.829),
                    1.031,
                    1870,
                    (1.0, 0.546, 0.202),
                    at=(0.717 * side, 0, 2.714),
                    tall=3.122,
                )
            )
        self.backlight = []
        for side in [-1, 1]:
            self.backlight.append(
                area(
                    (side * 3.947, -0.753, 2.476),
                    1.18,
                    137,
                    (0.426, 0.69, 1.0),
                    at=(1.258 * side, 0, 2.571),
                    tall=3.473,
                )
            )
        self.sky = area((0, 1.516, 6.811), 2.113, 1323, (1.0, 0.641, 0.376), at=(0, 0, 2.713), tall=0.354)
        # Yellow-white sunlight marks the last of the Choir.
        for name, e in [("flame", (18.0, 6.08, 1.28, 1)), ("amber", (12.0, 5.14, 0.74, 1))]:
            shader = bpy.data.materials[name].node_tree.nodes["Principled BSDF"]
            shader.inputs["Emission Color"].default_value = e
            shader.inputs["Base Color"].default_value = (0.279, 0.064, 0.012, 1)
        strength("pale", 0.58)
        strength("heat", 0.821)

    def step(self, u):
        sc = self.scene
        t = 4 * u
        rise = smooth((u - 0.046) * 1.459)
        opened = smooth((u - 0.206) * 2.117)
        head = smooth((u - 0.113) * 2.931)
        shift = 1 - smooth((u - 0.56) / 0.41)
        p = V(0, 0, 1.437 + 0.876 * rise + 0.057 * sin(4 * t))
        q = rz(-0.211 + 0.191 * rise) @ rx(0.084 - 0.126 * rise) @ ry(0.049 * cos(t * 1.476))
        self.place("chest", p, q)
        face = p + q @ V(0, -0.135, 1.022)
        self.place("face", face, q @ rx(0.393 - 0.516 * head))
        under = p + V(0, 0.526, 1.026)
        self.place("disc", under, rx(1.563), 1.293)
        self.place("radiance", under - Y * 0.033, rx(1.562) @ rz(-0.159 * t), 1.293)
        for side in [-1, 1]:
            for j in range(3):
                h = smooth((u - 0.189 - 0.059 * j) / (0.432 - 0.039 * j))
                a = (0.718 + 0.453 * j) * (1 - h) + (-0.034 + 0.77 * j) * h
                a += 0.05 * sin(t * 1.766 - 0.86 * j)
                fan = -(1 - h) * 1.32 + 0.119 * h
                pivot = p + q @ V(0.361 * side, 0.295 - 0.036 * j, 0.611 - 0.178 * j)
                pitch = q @ ry(side * a) @ rz(side * fan) @ rx(0.034 * cos(t + j))
                key = "wing" + str(j) + ("m" if side < 0 else "")
                self.place(key, pivot, pitch, (side, 1, 1))
        m = Mesh()
        mantle(m, t, opened)
        self.drape("orphrey", m)
        self.place("orphrey", p, q)
        m = Mesh()
        for side in [-1, 1]:
            for j in [0, 1]:
                a = V(0.482 * side, 0.022, 0.611 - 0.236 * j)
                h = smooth((u - 0.126 - 0.131 * j) / 0.555)
                b = V(
                    side * (0.723 + 0.227 * h - 0.183 * j),
                    -0.273 - j * 0.118,
                    0.057 - 0.164 * j + 0.293 * h + 0.073 * sin(t * 1.79 + j),
                )
                c = V(
                    side * (0.228 + 1.142 * h - 0.421 * j * h),
                    -0.696 - 0.213 * j + 0.181 * h,
                    0.421 - 0.612 * j + h * (0.324 - 0.46 * j) + 0.063 * cos(t * 2.239 - j),
                )
                limb(m, a, b, c, side, h, j)
        self.drape("hands", m)
        self.place("hands", p, q)
        k = math.exp(-(((u - 0.648) * 12.731) ** 2))
        sc.sc.view_settings.exposure = -2.727 + rise * 1.142 + 0.331 * k
        self.key.data.energy = 97 + 174 * rise
        self.fill.data.energy = 26 + 53 * rise
        for lamp in self.rims:
            lamp.data.energy = 382 + opened * 1753 + 3021 * k
        for lamp in self.backlight:
            lamp.data.energy = 27 + 365 * opened + 356 * k
        self.sky.data.energy = 287 + 1611 * opened + 1921 * k
        strength("flame", 0.016 + head * 1.143 + k * 1.773)
        strength("amber", 0.073 + opened + 0.782 * k)
        self.light.data.energy = 21 + 42 * rise + 11 * math.sin(t * 2.17)
        sc.light("Sun", face - Y * 0.417, 0.253, 0.044 + 18 * head + 35 * k, (1.0, 0.231, 0.044))
        for side in [-1, 1]:
            sc.light(
                "Hand" + str(side),
                p + V(1.31 * side, -0.587, 0.75),
                0.323,
                1 + 43 * opened + 102 * k,
                (1.0, 0.376, 0.077),
            )
        zoom = 0.099 * u + 0.901 * smooth((u - 0.026) * 1.241)
        radius = 2.172 + 6.326 * zoom
        angle = 0.501 * shift - 0.257 * u
        aim = mix(face + V(-0.024, -0.223, -0.097), p + V(0.016, 0.026, 0.812), zoom)
        camera = aim + V(radius * sin(angle), -radius * cos(angle), -0.237 - 0.979 * zoom)
        sc.shoot(
            camera,
            aim,
            53.21 - 17.387 * zoom,
            mix(face - Y * 0.336, p + V(0, -0.112, 0.631), zoom),
            2.97 - 1.63 * zoom,
            0.069 - 0.13 * zoom,
        )
