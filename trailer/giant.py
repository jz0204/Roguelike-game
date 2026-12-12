"""First guardian. The lid turns like the leaf shutter of a camera."""

import math
import bpy
from stage import Body, arches, caustic, dial, mix, smooth, strength
from studio import add, area, point
from finery import brooch, finial
import numpy as np
from sculpt import Mesh, O, V, Y, Z, arc, rx, ry, rz, seal, xy
from math import cos, pi, sin
from tower import bellshell
from vesper import pauldron


def molten():
    mat = bpy.data.materials.new("kiln")
    mat.use_nodes = True
    mat.cycles.emission_sampling = "NONE"
    n = mat.node_tree.nodes
    link = mat.node_tree.links.new
    coord = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 11.97
    noise.inputs["Detail"].default_value = 8.76
    noise.inputs["Roughness"].default_value = 0.677
    noise.inputs["Distortion"].default_value = 0.64
    link(coord.outputs["Object"], noise.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    a = ramp.color_ramp.elements
    a[0].position = 0.247
    a[0].color = (0.08, 0.003, 0.001, 1)
    a[1].position = 0.733
    a[1].color = (12.0, 3.272, 0.42, 1)
    a.new(0.388).color = (0.47, 0.023, 0.011, 1)
    a.new(0.493).color = (4.763, 0.244, 0.0093, 1)
    a.new(0.625).color = (10.43, 1.851, 0.085, 1)
    link(noise.outputs[0], ramp.inputs[0])
    shader = n.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (0.007, 0.002, 0.001, 1)
    shader.inputs["Metallic"].default_value = 0.81
    shader.inputs["Roughness"].default_value = 0.297
    link(ramp.outputs[0], shader.inputs["Emission Color"])


def keeper_body(m):
    with m.at((0, 0, 1.899), scale=0.686):
        bellshell(m)
    m.orb("heat", Z * 1.138, (0.634, 0.591, 0.639), 32)
    m.spin(
        "gunmetal",
        [(1.194, 0.686), (1.414, 0.697), (1.568, 0.637), (1.811, 0.528), (1.959, 0.346), (1.982, 0.241)],
        48,
    )
    for i, a in enumerate(arc(24)):
        with m.at(O, rz(a)):
            pts = [
                V(0, -r, z)
                for z, r in [
                    (0.493, 0.625),
                    (0.676, 0.641),
                    (0.832, 0.663),
                    (1.183, 0.707),
                    (1.389, 0.7),
                    (1.563, 0.642),
                    (1.781, 0.536),
                    (1.943, 0.353),
                    (1.993, 0.231),
                ]
            ]
            m.thread(
                "black" if i % 2 else "brass",
                pts,
                [0.041, 0.067, 0.062, 0.081, 0.086, 0.066, 0.057, 0.033, 0.021],
                8,
            )
            m.thread("brass" if i % 2 else "gold", [p - Y * 0.069 for p in pts], 0.012, 6)
            for j in [1, 3, 4, 6, 7]:
                m.orb("gold", pts[j] - Y * 0.071, 0.024, 8)
            m.diamond("flame", (0, -0.686, 1.632), 0.033, 0.085)
            if i % 3 == 0:
                with m.at((0, -0.468, 1.792), rx(0.184)):
                    finial(m, O, 0.496, "old")
    for j, z in enumerate([0.168, 0.274, 0.614, 0.702, 0.749, 1.296, 1.351, 1.432, 1.488, 1.913, 1.957]):
        m.ring(
            "gold" if j % 3 == 0 else "old",
            Z * z,
            [0.88, 0.782, 0.672, 0.696, 0.687, 0.744, 0.738, 0.721, 0.713, 0.421, 0.367][j],
            0.021,
            80,
            7,
        )
    with m.at((0, 0.042, 2.047)):
        m.orb("black", O, (0.368, 0.397, 0.336), 32)
        finial(m, Z * 0.197, 0.943, "old")
        for j, a in enumerate(arc(12)):
            with m.at(xy(a) * 0.313, rz(a)):
                finial(m, -Z * 0.109, 0.543 + 0.142 * cos(a * 4), "brass")
                m.diamond("flame", (0, -0.106, 0.117), 0.024, 0.089, 7)
                m.chain("old", (0, 0, 0.24), (0.158, 0.047, 0.25), 0.19, 0.041, 0.011)
    for side in [-1, 1]:
        for j in range(3):
            h = 0.456 + j * 0.437
            with m.at((side * (0.523 + 0.169 * j), 0, h), ry(0.618 * side), 1.94):
                pauldron(m, side, "gunmetal" if j != 1 else "old", "brass", True)
                if j == 2:
                    finial(m, (0, 0, 0.131), 0.491, "brass")
                    for k in [-1, 1]:
                        finial(m, (0, 0.132 * k, 0.147), 0.361, "old")
                with m.at((0, -0.201, 0.069), rx(pi / 2)):
                    brooch(m, 0.063)
    for j in range(3):
        m.chain(
            "brass" if j else "old",
            (-0.998, -0.617, 1.18 - j * 0.093),
            (0.984, -0.685, 1.246 - j * 0.087),
            0.721 + 0.098 * j,
            0.074,
            0.014,
        )


def keeper_glove(m, side):
    m.spin(
        "gunmetal",
        [
            (-0.302, 0.275),
            (-0.26, 0.369),
            (-0.143, 0.398),
            (0.111, 0.402),
            (0.387, 0.241),
            (0.472, 0.192),
        ],
        32,
    )
    for j in range(6):
        m.ring(
            ["brass", "old", "flame", "gold", "black", "brass"][j],
            Z * (j * 0.05 + 0.034),
            0.416 - 0.021 * j,
            0.021,
            42,
            8,
        )
    for j, a in enumerate(arc(12)):
        with m.at(xy(a) * 0.385, rz(a)):
            m.diamond("brass", Z * -0.121, 0.083, 0.193, 5)
            m.diamond("old", Z * -0.106 - Y * 0.061, 0.059, 0.148, 5)
            m.orb("gold", Z * -0.126 - Y * 0.103, 0.037, 8)
    for j in range(4):
        with m.at((0.16 * (j - 1.5), -0.21, -0.316), ry(-0.075 * side)):
            m.orb("brass", O, (0.103, 0.166, 0.148), 16)
            m.orb("black", (0, 0.196, -0.051), (0.083, 0.174, 0.097), 14)
            for u in [-0.033, 0.034]:
                m.thread("gold", [(u, -0.13, 0.054), (u, -0.154, -0.064), (u, -0.046, -0.137)], 0.009, 6)
    with m.at((0.234 * side, -0.228, -0.248), rz(0.626 * side)):
        m.orb("old", O, (0.131, 0.182, 0.174), 12)
    with m.at((0, -0.341, -0.033), rx(1.7)):
        seal(m, O, 0.162, "gold", "flame")


def iris_rim(m):
    m.spin("black", [(-0.279, 0.392), (-0.077, 0.562), (0.052, 0.584), (0.083, 0.469)], 64)
    for i, (r, z, w) in enumerate(
        [
            (0.592, 0.054, 0.037),
            (0.56, 0.094, 0.026),
            (0.532, 0.103, 0.013),
            (0.484, 0.119, 0.019),
            (0.451, 0.116, 0.009),
            (0.423, 0.129, 0.024),
            (0.397, 0.174, 0.008),
        ]
    ):
        m.ring(["brass", "old", "gold", "gold", "brass", "old", "heat"][i], Z * z, r, w, 96, 8)
    dial(m, 0.613, "brass", False)
    for j, a in enumerate(arc(30)):
        with m.at(O, rz(a)):
            point = V(0, -0.559, 0.124)
            m.orb("gold", point, (0.026, 0.026, 0.016), 10)
            m.segment(
                "black", point + V(-0.017, 0.007, 0.015), point + V(0.017, -0.007, 0.015), 0.0034, n=5
            )
            if j % 2 == 0:
                m.deco("brass", (0, -0.63, 0.059), 0.08, 4, 0.29)
                m.orb("flame", (0, -0.63, 0.086), 0.017, 6)
            else:
                m.thread(
                    "brass",
                    [(-0.177, -0.616, 0), (0, -0.734, 0.017), (0.177, -0.616, 0)],
                    [0.003, 0.026, 0.002],
                    8,
                )


def shutter(m, i):
    # Tapered metal petals are pivoted about a point on the rim.
    def v(r, u):
        a = u * 0.762 + 0.819 * r
        return xy(a) * r + V(0, 0.411, 0.016 * cos(r * 11) + 0.023 * u + 0.003 * i)

    aa = np.linspace(0.003, 0.425, 19)
    pts = [[v(r, u) for r in aa] for u in np.linspace(-0.53, 0.53, 9)]
    m.patch("gunmetal", pts)
    for row in [pts[0], pts[-1]]:
        m.thread("old", row, 0.006)
    m.thread("gold", pts[1], 0.0021)
    m.diamond("gold", v(0.306, -0.01), 0.022, 0.016)


class Giant(Body):
    def __init__(self, scene):
        super().__init__()
        self.scene = scene
        scene.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.086
        scene.sc.view_settings.exposure = -1.429
        scene.backdrop([(0.047, 0.007, 0.001), (0.238, 0.03, 0.009), (2.84, 0.611, 0.065)], 14)
        arches(scene, True)
        molten()
        m = Mesh()
        for side in [-1, 1]:
            for j in range(3):
                x = side * (2.531 + j * 0.34)
                m.chain("gunmetal", (x, 1.383, 7.441), (x * 0.651, -1.028, -2.36), 0.088, 0.216, 0.041)
        add(m, "Suspension")
        self.build("keeper", keeper_body)
        self.build("bezel", iris_rim)
        self.build("iris", caustic, O, 0.384, "kiln", "flame")
        self.build("dial", dial, 0.5, "brass", False)
        self.build("halo", dial, 1.202, "gold", True)
        for i in range(11):
            self.build("leaf" + str(i), shutter, i)
        for side in [-1, 1]:
            self.build("fist" + str(side), keeper_glove, side)
        area((-0.432, -3.407, 4.598), 1.78, 127, (0.512, 0.766, 1.0), at=(0, 0, 1.96), tall=0.505)
        area((2.473, -1.557, 2.98), 0.482, 167, (0.471, 0.755, 0.982), at=(0, 0, 1.941), tall=4.92)
        area((-2.44, 1.71, 3.926), 1.341, 1471, (1.0, 0.327, 0.039), at=(0, 0, 1.93), tall=2.77)
        area((1.417, 1.228, 4.19), 0.93, 997, (1.0, 0.428, 0.119), at=(0, 0, 2.232), tall=2.651)
        self.key = area(
            (-0.902, -2.21, 0.059), 1.667, 368, (1.0, 0.348, 0.077), at=(0, 0, 1.418), tall=0.416
        )
        point((-2.741, 1.859, 1.974), 0.38, 333, (1.0, 0.223, 0.014))
        point((2.361, 2.006, 2.133), 0.38, 407, (1.0, 0.226, 0.051))

    def step(self, u):
        sc = self.scene
        t = u * 3.031
        rise = smooth((u - 0.214) / 0.603)
        turn = smooth((u - 0.083) * 1.633)
        opened = smooth((u - 0.072) * 3.31)
        heat = 0.017 + 0.983 * opened
        q = rx(0.164 - 0.193 * rise) @ rz(0.288 * turn - 0.303) @ ry(0.063 * sin(t * 1.89 - 0.24))
        center = V(0, 0, 0.436 + 0.32 * rise + 0.055 * sin(t * 2.762))
        ring = rx(pi / 2 - 0.042)
        self.place("keeper", center, q)
        self.place("halo", center + q @ V(0, 0.447, 1.713), q @ ring @ rz(t * 0.42))
        origin = center + q @ V(0, -0.774, 1.222)
        c = q @ ring
        self.place("bezel", origin, c)
        self.place("iris", origin + c @ (Z * 0.115), c @ rz(-0.296 + t * 0.162))
        self.place("dial", origin + c @ (Z * 0.131), c @ rz(-t * 0.68))
        for i, a in enumerate(arc(11)):
            at = xy(a) * 0.411 + Z * 0.309
            self.place("leaf" + str(i), origin + c @ at, c @ rz(a) @ rz(-1.486 * opened))
        glow = math.exp(-(((u - 0.398) * 17.236) ** 2))
        strength("kiln", heat * (0.956 + glow * 0.521))
        strength("flame", 0.01 + 0.821 * heat)
        strength("amber", 0.018 + 0.087 * heat)
        strength("pale", 0.164)
        strength("heat", 0.038 + 0.129 * heat)
        sc.light(
            "Soul", origin + c @ (Z * 0.361), 0.237, 0.03 + heat * 13 + 32 * glow, (1.0, 0.142, 0.019)
        )
        self.key.data.energy = 56 + heat * (143 + 187 * glow + 27 * sin(27 * t))
        for side in [-1, 1]:
            m = Mesh()
            extend = smooth((u - (0.364 if side == 1 else 0.269)) * 2.461)
            a = V(0.881 * side, 0.166, 1.213)
            b = V(side * (1.268 + 0.236 * extend), 0.029 - 0.29 * extend, 1.051 - 0.469 * extend)
            d = V(
                side * (1.151 + 0.332 * extend),
                -0.541 - 0.134 * extend,
                0.433 + 0.811 * (1 - extend) + 0.08 * sin(t * 3 + side),
            )
            m.orb("brass", b, 0.213, 24)
            m.segment("black", a, b, 0.239, 0.175, 16)
            m.segment("gunmetal", b, d, 0.19, 0.146, 16)
            m.chain("old", a, d, 0.457, 0.106, 0.022)
            m.chain("brass", a + V(0, -0.273, 0.054), d, 0.411, 0.077, 0.013)
            self.drape("joints" + str(side), m)
            self.place("joints" + str(side), center, q)
            self.place(
                "fist" + str(side), center + q @ d, q @ ry(0.349 * side) @ rx(0.331 - 0.591 * extend)
            )
        eye = origin + c @ (Z * 0.209)
        pull = smooth((u - 0.183) * 1.21)
        radius = 1.562 + 4.441 * pull
        angle = -0.241 + 0.428 * u
        focus = mix(eye, center + V(0.021, -0.72, 1.304), pull)
        cam = focus + V(radius * sin(angle), -radius * cos(angle), -0.11 - 1.12 * pull)
        aim = mix(eye, center + V(-0.01, -0.001, 1.293), pull)
        sc.shoot(cam, aim, 51.0 - 14.3 * pull, focus, 2.98 - 2.157 * pull, 0.094 - 0.128 * u)
