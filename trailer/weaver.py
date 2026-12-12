"""Second guardian. Porcelain funerary mask, silver thread and eight moving legs."""

import math
import bpy
from stage import Body, arches, caustic, chain_drops, dial, mix, smooth, strength
from studio import add, area, point
import random
from finery import brooch, finial
import numpy as np
from sculpt import Mesh, O, V, Y, Z, arc, axis, rx, ry, rz, unit, xy
from math import cos, pi, sin


def porcelain(m):
    sections = [
        (-0.502, 0.009),
        (-0.469, 0.072),
        (-0.409, 0.126),
        (-0.341, 0.177),
        (-0.294, 0.215),
        (-0.221, 0.259),
        (-0.13, 0.306),
        (-0.059, 0.331),
        (0.012, 0.342),
        (0.123, 0.346),
        (0.216, 0.334),
        (0.281, 0.308),
        (0.34, 0.253),
        (0.389, 0.191),
        (0.428, 0.111),
        (0.456, 0.004),
    ]

    def radius(z):
        return np.interp(z, [u for u, r in sections], [r for u, r in sections])

    def v(x, z, out=0):
        q = abs(x)
        r = radius(z)
        depth = 0.285 * (0.966 + 0.043 * cos(z * 8))
        y = -math.sqrt(max(0.002, 1 - (x / r) ** 2)) * depth

        def fall(a, b):
            return math.exp(-a * a - b * b)

        # sockets, bridge, tip, brow ridge, cheeks, upper lip, and chin
        y += 0.058 * fall((q - 0.162) / 0.103, (z - 0.028) / 0.058)
        y -= 0.023 * fall((q - 0.132) / 0.143, (z - 0.129 - 0.14 * q) / 0.049)
        y -= 0.057 * fall(x / 0.047, (z + 0.035) / 0.178)
        y -= 0.052 * fall(x / 0.049, (z + 0.131) / 0.054)
        y -= 0.027 * fall((q - 0.041) / 0.036, (z + 0.151) / 0.026)
        y -= 0.027 * fall((q - 0.179) / 0.103, (z + 0.099) / 0.059)
        y += 0.014 * fall((q - 0.152) / 0.081, (z + 0.218) / 0.069)
        y -= 0.017 * fall(x / 0.095, (z + 0.234) / 0.051)
        y -= 0.009 * fall(x / 0.109, (z + 0.353) / 0.074)
        y -= 0.022 * fall(x / 0.074, (z + 0.402) / 0.07)
        return V(x, y - out, z)

    zs = np.linspace(-0.501, 0.455, 102)
    m.patch("marble", [[v(radius(z) * sin(a), z) for a in np.linspace(-1.571, 1.571, 98)] for z in zs])
    m.patch(
        "onyx",
        [[V(-radius(z) * sin(a), 0.237 * cos(a), z) for a in np.linspace(-1.571, 1.571, 46)] for z in zs],
    )
    rng = random.Random(782)
    for side in [-1, 1]:
        with m.at(O, scale=(side, 1, 1)):
            for k, delta in enumerate([0, 0.018, 0.036]):
                m.thread(
                    "brass" if k == 1 else "silver",
                    [v(radius(z) * (0.971 - delta), z, 0.004) for z in np.linspace(-0.492, 0.42, 51)],
                    0.006 if k == 0 else 0.0034,
                    6,
                )

            def eye(u, w):
                x = 0.058 + 0.225 * u
                z = -0.009 + 0.083 * u + 0.0543 * math.sin(u * pi) ** 0.813 * w
                return v(x, z, 0.009)

            m.patch("onyx", [[eye(u, w) for u in np.linspace(0, 1, 26)] for w in np.linspace(-1, 1, 9)])
            for k in [-1, 1]:
                m.thread(
                    "brass" if k > 0 else "old",
                    [eye(u, k) for u in np.linspace(0, 1, 36)],
                    [0.0014 + 0.0087 * sin(u * pi) ** 0.61 for u in np.linspace(0, 1, 36)],
                    7,
                )
            for j in range(10):
                u = 0.336 + j * 0.068
                p = eye(u, 1)
                m.thread(
                    "gold",
                    [p, p + V(0.016, -0.005, 0.026), p + V(0.012 + 0.026 * u, 0.021, 0.061 * u)],
                    [0.0032, 0.0021, 0.00031],
                    5,
                )
            with m.at(v(0.159, 0.031, 0.027), rz(0.376) @ ry(0.21)):
                m.orb("black", O, (0.049, 0.017, 0.048), 24)
                with m.at(-Y * 0.013, rx(pi / 2), (0.94, 1.126, 1.0)):
                    caustic(m, O, 0.036, "amethyst", "rose", 117, "plum")
            m.thread(
                "old",
                [
                    v(x, z, 0.006)
                    for x, z in [
                        (0.031, 0.058),
                        (0.096, 0.13),
                        (0.167, 0.155),
                        (0.274, 0.137),
                        (0.316, 0.169),
                    ]
                ],
                [0.001, 0.012, 0.019, 0.009, 0.001],
                8,
            )
            m.thread(
                "gold",
                [
                    v(x, z, 0.008)
                    for x, z in [(0.047, 0.115), (0.152, 0.174), (0.231, 0.163), (0.31, 0.183)]
                ],
                [0.002, 0.006, 0.002, 0.001],
                7,
            )
            m.thread(
                "old",
                [v(0.019, -0.158, 0.0017), v(0.033, -0.153, 0.0017), v(0.046, -0.155, 0.0017)],
                [0.0014, 0.0031, 0.0007],
                6,
            )
            # Rose-gold tear tracks running over the glazed cheeks.
            for i in range(4):
                length = [0.263, 0.314, 0.148, 0.217][i]
                start = eye(0.35 + i * 0.15, -1)

                def tear(u):
                    z = start[2] - 0.016 - length * u
                    x = start[0] + 0.004 * sin(u * 11.31 + i) - 0.036 * u * u + 0.011 * sin(u * pi + i)
                    return v(min(0.91 * radius(z), x), z, 0.0077)

                pp = [tear(u) for u in np.linspace(0, 1, 31)]
                m.thread("old" if i == 1 else "gold", pp, np.linspace(0.0061, 0.0014, len(pp)), 6)
                m.orb("plum" if i % 2 else "gold", tear(0.742), 0.005, 6)
                m.orb("brass", pp[-1], (0.005, 0.006, 0.012), 7)
            for i in range(27):
                z = rng.uniform(-0.397, 0.287)
                x = radius(z) * rng.uniform(0.1, 0.962)
                ps = []
                for _ in range(5):
                    ps.append(v(min(x, radius(z) * 0.94), z, 0.000876))
                    x += rng.uniform(-0.019, 0.009)
                    z += rng.uniform(-0.021, 0.006)
                m.thread("old", ps, 0.00073, 5)
            for j in range(10):
                x = 0.044 + j * 0.022
                z = 0.251 - 0.08 * sin(j / 9 * pi)
                m.orb("gold", v(x, z, 0.003), 0.0045, 7)
            for j in range(7):
                d = j / 6
                p = V(0.31 - 0.097 * d, -0.111 + 0.067 * d, -0.086 - 0.223 * d)
                q = p + V(0.106 + 0.028 * d, 0.049, -0.143 - 0.124 * d)
                m.thread(
                    "brass", [p, (p + q) / 2 + V(0.016, -0.014, 0.009), q], [0.022, 0.012, 0.0003], 7
                )
            with m.at((0.326, -0.04, 0.107), rz(1.29) @ rx(pi / 2)):
                brooch(m, 0.081)
            with m.at((0.342, -0.057, -0.074)):
                m.orb("gold", O, 0.038)
                for i in range(8):
                    m.orb("silver", (0, -0.013, -i * 0.037), 0.021 if not i % 2 else 0.014, 10)
                m.diamond("plum", (0, -0.013, -0.321), 0.026, 0.081, 6)
    # A narrow, mournful mouth.
    xs = np.linspace(-1, 1, 32)

    def lip(u, w):
        z = -0.258 + 0.007 * sin(abs(u) * 4) + 0.017 * (1 - u * u) * w - 0.014 * u * u
        return v(u * 0.105, z, 0.007 + 0.006 * (1 - u * u))

    m.patch("old", [[lip(u, w) for u in xs] for w in [-1.0, 0.0, 1.0]])
    m.thread("onyx", [lip(u, 0) - Y * 0.002 for u in xs], 0.005, 6)
    m.thread("brass", [lip(u, -1) for u in xs], 0.0018, 6)
    m.diamond("gold", v(0, -0.374, 0.011), 0.019, 0.059)
    m.diamond("old", v(0, 0.188, 0.012), 0.039, 0.141)
    m.diamond("plum", v(0, 0.186, 0.042), 0.016, 0.071)
    for j in range(9):
        a = (j - 4) * 0.362
        p = V(0.321 * sin(a), -0.331 * cos(a) + 0.014, 0.256 + 0.021 * cos(a * 4))
        with m.at(p, rz(a) @ rx(0.301)):
            width = 0.51 if j == 4 else 0.365 - 0.031 * abs(j - 4)
            finial(m, O, width, "silver")
            m.diamond("brass", Y * -0.036 - Z * 0.011, 0.041, 0.087)
            m.diamond("plum", Y * -0.074 - Z * 0.024, 0.011, 0.036)
    for r, z in [(0.343, 0.278), (0.352, 0.312), (0.33, 0.253)]:
        m.ring("brass", Z * z, r, 0.009, 72)


def abdomen(m):
    with m.at((0, 0, 0), rx(0.182)):
        m.orb("iris", (0, 0.492, 0.149), (0.696, 0.982, 0.591), 32)
        for j in range(6):
            with m.at((0, 0.424 + j * 0.173, 0.166), rx(0.217 * j)):
                m.orb(
                    "marble" if j % 2 == 0 else "old",
                    O,
                    (0.694 - 0.041 * j, 0.432, 0.699 - 0.038 * j),
                    24,
                )
                m.diamond("plum", (0, 0, 0.621 - 0.033 * j), 0.116, 0.228)
                for a in [-0.12, 0.086]:
                    with m.at(Y * a - Z * 0.060, rx(pi / 2), (0.944, 0.932, 1.0)):
                        m.ring("brass", O, 0.719 - 0.039 * j, 0.021, 41)
        for a in arc(16):
            with m.at((0, 0.558, 0.033), ry(a)):
                m.thread(
                    "gold",
                    [(0, -0.446, 0.47), (0, 0.125, 0.726), (0, 0.66, 0.696), (0, 0.931, 0.218)],
                    [0.005, 0.036, 0.029, 0.069],
                    7,
                )
        m.orb("gunmetal", (0, -0.313, 0.198), (0.617, 0.734, 0.51), 32)
        for s in [-1, 1]:
            with m.at((0.472 * s, -0.34, 0.546), ry(s * 0.442)):
                finial(m, O, 0.944, "silver")
                m.chain("brass", O, (-0.624 * s, -0.073, 0.41), 0.412, 0.058, 0.011)
            for j in range(3):
                o = V(s * (0.368 + j * 0.062), -0.884 + j * 0.097, 0.274 + 0.077 * j)
                with m.at(o, rz(s * (0.42 + j * 0.21)) @ rx(1.53), 0.117):
                    m.orb("gunmetal", O, (1.12, 1.12, 0.57), 21)
                    caustic(m, Z * 0.446, 0.819, "amethyst", "rose", 37, "plum")
                    m.ring("brass", Z * 0.419, 0.866, 0.092, 36, 7)
        for s in [-1, 1]:
            with m.at((s * 0.451, -0.763, 0.099), ry(-s * 0.074)):
                m.thread(
                    "brass",
                    [
                        (0, 0, 0),
                        (s * 0.066, -0.164, -0.16),
                        (s * 0.026, -0.316, -0.231),
                        (-s * 0.273, -0.483, -0.41),
                    ],
                    [0.152, 0.141, 0.079, 0.001],
                    14,
                )
                for q in [-1, 1]:
                    m.thread(
                        "marble",
                        [
                            (q * 0.109, -0.086, 0),
                            (s * 0.049 + q * 0.11, -0.199, -0.161),
                            (s * 0.021 + q * 0.051, -0.386, -0.211),
                            (-s * 0.214, -0.478, -0.36),
                        ],
                        [0.036, 0.053, 0.03, 0.001],
                        9,
                    )
                for j in range(3):
                    with m.at((s * 0.051, -0.214 - j * 0.048, -0.173 - j * 0.041), rx(0.931)):
                        m.ring("gold", O, 0.132 - 0.018 * j, 0.011, 22)
    for s in [-1, 1]:
        for j in range(4):
            chain_drops(
                m,
                V(s * 0.639, -0.576, 0.768 - j * 0.142),
                V(s * 0.247, -1.042, 0.56),
                17,
                0.42 + j * 0.091,
                0.008,
                "silver",
            )


def walking_leg(m, start, knee, heel, tip):
    # Broad, layered ivory shells under silver bands. The end point remains
    # stationary in world space through the entire supporting phase.
    def section(a, b, size):
        with m.at(a, axis(b - a)):
            z = np.linalg.norm(b - a)
            m.spin(
                "old",
                [
                    (0, 0.166 * size),
                    (0.38 * z, 0.118 * size),
                    (0.947 * z, 0.093 * size),
                    (z, 0.08 * size),
                ],
                16,
            )
            m.spin(
                "marble",
                [
                    (-0.124 * z, 0.011),
                    (0.166 * z, 0.194 * size),
                    (0.214 * z, 0.195 * size),
                    (0.642 * z, 0.151 * size),
                    (0.91 * z, 0.116 * size),
                    (0.93 * z, 0.091 * size),
                ],
                18,
            )
            for j, (k, r) in enumerate(
                [
                    (0.168, 0.201),
                    (0.192, 0.202),
                    (0.26, 0.194),
                    (0.663, 0.156),
                    (0.79, 0.133),
                    (0.84, 0.126),
                ]
            ):
                m.ring(
                    "plum" if j == 2 else "brass" if j % 2 else "gold",
                    Z * (k * z),
                    r * size,
                    0.014 * size,
                    24,
                    7,
                )
            for j in range(8):
                with m.at(O, rz(j * pi / 4)):
                    m.thread(
                        "brass",
                        [
                            (0, -0.019 * size, -0.101 * z),
                            (0, -0.191 * size, 0.137 * z),
                            (0, -0.204 * size, 0.21 * z),
                            (0, -0.154 * size, 0.646 * z),
                            (0, -0.107 * size, 0.914 * z),
                        ],
                        [0.002, 0.019, 0.016, 0.008, 0.003],
                        6,
                    )
                    m.orb("old", (0, -0.189 * size, 0.324 * z), 0.025, 7)
                    if j % 2 == 0:
                        m.diamond("silver", (0, -0.179 * size, 0.43 * z), 0.023, 0.099, 5)

    section(start, knee, 0.937)
    m.orb("gunmetal", knee, 0.173, 16)
    section(knee, heel, 1.038)
    m.orb("old", heel, 0.132, 16)
    leg = tip - heel

    def pt(u):
        return heel + leg * u + Z * (0.212 * sin(u * pi)) + unit(leg * V(1, 1, 0)) * (0.128 * sin(u * pi))

    ps = [pt(u) for u in np.linspace(0, 1, 18)]
    m.thread("marble", ps, [0.004 + 0.121 * (1 - u**1.716) for u in np.linspace(0, 1, 18)], 13)
    for j in range(4):
        offset = V(0.096 * sin(j * pi / 2), -0.096 * cos(j * pi / 2), 0.023)
        m.thread(
            "brass",
            [q + offset * (1 - (k / 18) ** 1.31) for k, q in enumerate(ps)],
            np.linspace(0.019, 0.001, len(ps)),
            7,
        )
    m.thread("old", [heel, heel - leg * 0.137, heel - leg * 0.233 + Z * 0.089], [0.099, 0.041, 0.0004], 9)
    chain_drops(m, knee, heel, 22, 0.31, 0.011, "silver")


class Weaver(Body):
    def __init__(self, scene):
        super().__init__()
        self.scene = scene
        scene.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.086
        scene.sc.view_settings.exposure = -1.486
        mat = bpy.data.materials.new("amethyst")
        mat.use_nodes = True
        mat.cycles.emission_sampling = "NONE"
        n = mat.node_tree.nodes
        link = mat.node_tree.links.new
        coord = n.new("ShaderNodeTexCoord")
        noise = n.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 136.0
        noise.inputs["Detail"].default_value = 7.0
        noise.inputs["Roughness"].default_value = 0.692
        noise.inputs["Distortion"].default_value = 0.413
        link(coord.outputs["Object"], noise.inputs["Vector"])
        ramp = n.new("ShaderNodeValToRGB")
        st = ramp.color_ramp.elements
        st[0].position = 0.306
        st[0].color = (0.01, 0.002, 0.037, 1)
        st[1].position = 0.723
        st[1].color = (4.631, 0.712, 7.434, 1)
        st.new(0.496).color = (0.373, 0.0141, 2.61, 1)
        link(noise.outputs[0], ramp.inputs[0])
        shader = n.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (0.003, 0.001, 0.021, 1)
        shader.inputs["Metallic"].default_value = 0.74
        shader.inputs["Roughness"].default_value = 0.169
        link(ramp.outputs[0], shader.inputs["Emission Color"])
        scene.backdrop([(0.003, 0.012, 0.029), (0.037, 0.123, 0.32), (0.62, 1.744, 3.631)], 16)
        arches(scene)
        m = Mesh()
        m.patch("glass", [[(-12.0, -14.0, 0), (12.0, -14.0, 0)], [(-12.0, 13.0, 0), (12.0, 13.0, 0)]])
        rng = random.Random(627)
        for j in range(272):
            x = rng.uniform(2.91, 6.4) * (-1 if j % 2 else 1)
            y = rng.uniform(-5.39, 6.63)
            with m.at((x, y, 0), ry(rng.uniform(-0.47, 0.47))):
                m.diamond(
                    "silver" if j % 2 else "glass",
                    O,
                    rng.uniform(0.079, 0.281),
                    rng.uniform(0.11, 0.941),
                    5,
                )
        for j in range(30):
            a = rng.uniform(-1.28, 1.28)
            m.thread(
                "silver",
                [V(4.3 * a, 1.98, 7.0), V(3.8 * a, 1.96, 2.21), V(2.533 * a, 3.42, -0.03)],
                0.0041,
                5,
            )
        add(m, "Black ice")
        self.build("thorax", abdomen)
        self.build("mask", porcelain)
        self.build("lace", dial, 0.747, "silver", True)
        self.build("lace2", dial, 0.822, "old", False)
        area((-2.76, 1.297, 3.394), 0.64, 682, (0.173, 0.518, 1.0), at=(0, 0, 1.32), tall=2.93)
        area((1.952, 1.584, 3.046), 1.27, 576, (0.681, 0.413, 0.984), at=(0, 0, 1.51), tall=2.54)
        area((0.214, -2.427, 3.548), 1.81, 113, (0.49, 0.716, 1.0), at=(0, -0.8, 1.3), tall=0.53)
        area((-1.481, -2.127, 1.633), 0.414, 44, (1.0, 0.67, 0.412), at=(0, -0.731, 1.31), tall=2.16)
        point((2.551, -1.42, 0.741), 0.217, 51, (0.134, 0.476, 1.0))
        point((-2.381, -0.362, 0.686), 0.248, 33, (0.434, 0.164, 1.0))
        self.rim = area(
            (2.28, -1.68, 1.399), 0.33, 47, (0.449, 0.751, 1.0), at=(0, -0.811, 1.379), tall=2.6
        )
        strength("azure", 0.058)
        strength("pale", 0.163)

    def step(self, u):
        t = u * 3.71
        turn = smooth((u - 0.418) * 3.61)
        movement = u * 0.71 + smooth(u) * 0.29
        travel = mix(0.361, -0.931, movement)
        p = V(0.079 * sin(t * 2.0), travel, 0.914 + 0.073 * cos(10.41 * movement) + 0.143 * turn)
        q = rz(-0.082 + 0.091 * sin(t * 1.64)) @ ry(0.042 * sin(movement * 10))
        self.place("thorax", p, q)
        mask = p + q @ V(0, -0.938, 0.68)
        self.place(
            "mask",
            mask,
            q @ ry(0.109 - 0.239 * turn) @ rz(-0.117 + 0.239 * turn) @ rx(0.239 - 0.278 * turn),
            1.117,
        )
        halo = p + q @ V(0, -0.413, 0.868)
        self.place("lace", halo, q @ rx(1.412) @ rz(0.322 * t))
        self.place("lace2", halo + Y * 0.038, q @ rx(1.412) @ rz(-0.14 * t))
        m = Mesh()
        for k in range(8):
            side = 1 if k % 2 else -1
            a = (0.554 + 0.691 * (k // 2)) * side
            vec = xy(a)
            phase = (k // 2 + k % 2) * 0.5 + movement * 1.7
            shift = phase % 1
            swing = smooth((shift - 0.537) / 0.463)
            contact = V(0, travel + 0.76 * (shift - 0.267 - swing), 0)
            lift = sin(swing * pi)
            tip = vec * (2.128 + 0.117 * cos(k)) + contact + Z * (0.452 * lift + 0.004)
            heel = (
                vec * (1.541 + 0.211 * abs(vec[1])) + 0.4 * contact + 0.6 * p + Z * (0.947 + 0.316 * lift)
            )
            knee = vec * 0.99 + p + Z * 0.09 + (heel - p) * 0.073
            start = p + q @ (vec * 0.374)
            walking_leg(m, start, knee, heel, tip)
        self.drape("Legs", m)
        strength("plum", 0.032 + 0.223 * turn)
        strength("amethyst", 0.087 + 1.214 * turn)
        strength("rose", 0.167 + 0.697 * turn)
        self.rim.data.energy = 35 + 39 * turn
        self.scene.light(
            "Eyes", mask + V(-0.044, -0.431, -0.026), 0.094, 0.47 + 1.28 * turn, (0.65, 0.119, 1.0)
        )
        zoom = smooth(u * 0.922 + 0.061)
        focal = mix(p + Z * 0.234, mask, zoom)
        a = 0.241 - 0.293 * zoom
        radius = mix(6.593, 2.019, zoom)
        camera = focal + V(radius * sin(a), -radius * cos(a), -0.854 + 0.761 * zoom)
        look_at = focal + V(-0.017, 0, zoom * 0.057 - 0.019)
        focus = mix(p + V(0, -0.87, 0.46), mask + V(0.041, -0.296, 0.043), zoom)
        self.scene.shoot(
            camera, look_at, 34.7 + 21.28 * zoom, focus, 0.896 + 3.093 * zoom, -0.036 + 0.068 * zoom
        )
