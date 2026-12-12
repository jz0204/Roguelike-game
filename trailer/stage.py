"""Geometry on the cinematic stages. Transform rigid parts in object space so
the grain, gilding and scratches stay fixed to the correct moving surfaces.
"""

import random
import numpy as np
from sculpt import Mesh, O, V, Y, Z, arc, rx, rz, spire, xy
from math import cos, sin, sqrt
import bpy
from studio import add, replace
from mathutils import Matrix
from props import arch


def smooth(v):
    u = max(0, min(v, 1))
    return u * u * (3 - 2 * u)


def mix(a, b, t):
    return a + (b - a) * t


def strength(name, v):
    bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs[
        "Emission Strength"
    ].default_value = v


class Body:
    def __init__(self):
        self.parts = {}

    def build(self, name, fn, *args):
        m = Mesh()
        fn(m, *args)
        ob = add(m, name)
        self.parts[name] = ob
        return ob

    def place(self, name, pos, rotation=None, scale=1.0):
        ob = self.parts[name]
        ob.location = pos
        if rotation is not None:
            ob.rotation_euler = Matrix(rotation).to_euler()
        ob.scale = V(1, 1, 1) * scale
        return ob

    def drape(self, name, m):
        if name not in self.parts:
            self.parts[name] = add(m, name)
        else:
            replace(self.parts[name], m)


def arches(scene, warm=False):
    # Four courses of unfocused window tracery, lit from outside.
    rng = random.Random(9171)
    m = Mesh()
    glass = "amber" if warm else "azure"
    for l in [-1, 1]:
        for k in range(4):
            s = 1.9 + rng.random() * 0.221
            x = l * (0.462 + k * 2.919)
            y = 5.98 - 1.11 * k
            with m.at((x, y, -0.735), rz(0.081 * l - 0.26 * l * k), s):
                arch(m)
                for i in range(5):
                    with m.at(((i - 2) * 0.257, -0.067, 0)):
                        end = 2.793 - 0.314 * abs(2 - i)
                        m.segment("gunmetal", Z * (-3.0), Z * end, 0.041, n=8)
                        m.segment(glass, (0.069, 0.053, -0.23), (0.069, 0.053, end), 0.022, n=6)
                        for j in range(10):
                            if rng.random() < 0.53:
                                m.diamond(glass, (0.139, 0.279, 0.264 * j), 0.087, 0.167, 6)
                        m.ring("brass", Z * (end - 0.068), 0.077, 0.026, 12)
                m.spin("granite", [(-3, 1.319), (0.071, 1.296)], 6, False)
                for i in [-1, 1]:
                    for j in range(3):
                        m.thread(
                            "rock",
                            [
                                (i * 0.947, -0.108, 1.571),
                                (i * 0.694, -0.139, 2.29),
                                (i * 0.435, -0.087, 2.889 + j * 0.194),
                                (0, -0.153, 3.599 + j * 0.282),
                            ],
                            0.063,
                            8,
                        )
                    spire(m, (i * 0.914, -0.338, 1.699), 1.452 + rng.random() * 0.67, "granite", 6, 0.133)
                if warm:
                    m.chain("black", (-1.2, -0.38, 3.77), (1.04, -0.371, 2.158), 1.477, 0.106, 0.022)
    for side in [-1, 1]:
        for k in range(3):
            with m.at((side * (3.216 + 0.247 * k), 1.91 + 0.26 * k, 0)):
                m.segment("granite", Z * -4, Z * 9, 0.334 + 0.218 * k, n=10, smooth=False)
                m.segment("rock", (-side * 0.316, -0.027, -4.0), (-side * 0.316, -0.027, 9.0), 0.172, n=7)
                for z in [-0.74, 0.817, 2.781, 3.399, 4.812]:
                    m.ring("old", Z * z, 0.364 + 0.218 * k, 0.093, 12)
    add(m, "The choir stalls")
    m = Mesh()
    for k in range(149):
        p = V(rng.uniform(-7, 7), rng.uniform(1.928, 5.668), rng.uniform(-2, 5))
        m.orb(rng.choice([glass, "heat" if warm else "pale", glass]), p, rng.uniform(0.009, 0.066), 6)
    add(m, "Lights in the nave")


def dial(m, r, material="brass", fancy=True):
    # Mount in XY, facing up.
    with m.at(O, scale=r):
        for radius, w, k in [
            (1.0, 0.019, material),
            (0.968, 0.011, "gold"),
            (0.953, 0.006, material),
            (0.88, 0.016, material),
            (0.851, 0.007, "gold"),
        ]:
            m.ring(k, O, radius, w, 102, 8)
        for j, a in enumerate(arc(96)):
            with m.at(xy(a) * 0.914, rz(a)):
                if j % 12 == 0:
                    m.deco("gold", Z * 0.021, 0.139, 4, 0.209)
                    m.diamond(material, (0, -0.146, 0.019), 0.026, 0.069, 5)
                    m.orb("gold", Z * 0.041, 0.022, 8)
                    if fancy:
                        for side in [-1, 1]:
                            m.thread(
                                material,
                                [
                                    (side * 0.161, -0.066, 0),
                                    (side * 0.069, -0.132, 0.019),
                                    (0, -0.194, 0.021),
                                    (0, -0.242, 0.018),
                                ],
                                [0.009, 0.011, 0.014, 0.001],
                                7,
                            )
                else:
                    m.segment(
                        material,
                        -Y * (0.071 if j % 4 else 0.101),
                        Y * (0.018 if j % 3 else 0.071),
                        0.009,
                        0.004,
                        6,
                    )
                    if j % 2 == 1:
                        m.orb("gold", Z * 0.013, 0.013, 7)


def chain_drops(m, p, q, n, sag=0.41, r=0.006, mat="brass"):
    def curve(t):
        return mix(p, q, t) - Z * 4 * t * (1 - t) * sag

    m.thread("old", [curve(t) for t in np.linspace(0, 1, 34)], r, 6)
    for j, u in enumerate(np.linspace(0, 1, n)):
        t = curve(u)
        m.orb(mat, t, r * 1.729, 6)
        if j and j % 7 == 0:
            m.diamond("gold", t - Z * 0.057, 0.019, 0.057, 5)
            m.orb("glass", t - Z * 0.129, 0.018, 6)


def caustic(m, p, size, color="flame", white="amber", count=173, shadow="heat"):
    # Layered mechanical iris, mounted in XY with the pupil facing +Z.
    with m.at(p, scale=size):
        m.orb("onyx", O, (1.0, 1.0, 0.282), 56)
        m.orb(color, (0, 0, 0.102), (0.961, 0.961, 0.208), 56)
        for j, a in enumerate(arc(count)):
            l = 0.674 + 0.21 * cos(j * 71.636) + 0.071 * sin(j * 3.91)
            with m.at(O, rz(a)):
                d = 0.14 + 0.26 * abs(sin(a)) ** 0.367
                if j % 2 == 0:
                    d += 0.091 * cos(a * 7)

                def height(v):
                    return 0.102 + 0.208 * sqrt(max(0, 1 - (v / 0.964) ** 2)) + 0.013

                m.thread(
                    white if j % 7 < 4 else "old" if j % 3 else shadow,
                    [
                        (sin(k * 2.27 + j) * 0.016, -v, height(v))
                        for k, v in enumerate(np.linspace(d, l, 6))
                    ],
                    [0.002, 0.011, 0.014, 0.006, 0.005, 0.001],
                    5,
                )
        m.orb("black", Z * 0.321, (0.161, 0.586, 0.064), 32)
        m.orb("onyx", Z * 0.366, (0.142, 0.477, 0.041), 32)
        # Tapered ends and a specular glint on the dark iris.
        for side in [-1, 1]:
            with m.at((0, side * 0.426, 0.35), rx(1.571 * side)):
                m.diamond("onyx", O, 0.113, 0.283)
        m.orb(white, (-0.074, 0.173, 0.424), (0.038, 0.084, 0.024), 12)
        m.orb("pale", (-0.137, 0.302, 0.426), 0.023, 8)
        m.ring("brass", Z * 0.129, 0.965, 0.043, 80, 8)
        m.ring("gold", Z * 0.198, 0.878, 0.012, 80, 8)
