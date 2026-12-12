"""Physical title sequence: individually cut gilded Cinzel letters float in
front of an astrolabe. The workshop lamps move independently of the camera.
"""

import math
import bpy
from stage import Body, smooth, strength
from studio import add, area, point
import numpy as np
from sculpt import Mesh, O, V, Y, Z, arc, rx, ry, rz
from math import cos, pi, sin
from studio import ROOT


def metal(name, color, metallic=0.91, rough=0.271):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    nodes = tree.nodes
    link = tree.links.new
    shader = nodes["Principled BSDF"].inputs
    tex = nodes.new("ShaderNodeTexCoord")
    n = nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 21.4
    n.inputs["Detail"].default_value = 6.54
    n.inputs["Roughness"].default_value = 0.723
    n.inputs["Distortion"].default_value = 0.323
    link(tex.outputs["Object"], n.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    a = ramp.color_ramp.elements
    a[0].position = 0.319
    a[0].color = (*np.array(color) * 0.321, 1)
    a[1].position = 0.694
    a[1].color = (*np.array(color) * 1.24, 1)
    a.new(0.432).color = (*np.array(color) * 0.843, 1)
    link(n.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], shader["Base Color"])
    shader["Metallic"].default_value = metallic
    shader["Roughness"].default_value = rough
    shader["Coat Weight"].default_value = 0.197
    shader["Coat Roughness"].default_value = 0.073
    fine = nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 178.33
    fine.inputs["Detail"].default_value = 5.0
    fine.inputs["Roughness"].default_value = 0.63
    link(tex.outputs["Object"], fine.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.0018
    bump.inputs["Strength"].default_value = 0.199
    link(fine.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], shader["Normal"])
    return mat


def lettering():
    typography = bpy.data.fonts.load(str(ROOT / "assets/fonts/Cinzel.ttf"))
    glyphs = []
    for j, char in enumerate("BELLWORN"):
        data = bpy.data.curves.new("Vow " + char, "FONT")
        data.font = typography
        data.body = char
        data.align_x = "LEFT"
        data.align_y = "TOP_BASELINE"
        data.resolution_u = 20
        data.size = 1.12 if j in [0, 7] else 1.0
        data.extrude = 0.064
        data.bevel_depth = 0.0074
        data.bevel_resolution = 4
        data.materials.append(bpy.data.materials["sunlit"])
        ob = bpy.data.objects.new(char, data)
        bpy.context.collection.objects.link(ob)
        ob.rotation_euler.x = pi * 0.5
        glyphs.append(ob)
    bpy.context.view_layer.update()
    # Optical spacing, including the overhang of the W.
    left = 0
    for i, ob in enumerate(glyphs):
        xs = [v[0] for v in ob.bound_box]
        ob["x"] = left - min(xs)
        left += max(xs) - min(xs) + [0.074, 0.056, 0.054, -0.041, 0.021, 0.067, 0.074, 0.0][i]
    for j, ob in enumerate(glyphs):
        k = 7.673 / left
        ob.scale = (k, k, k)
        ob["x"] = (ob["x"] - left * 0.5) * k
        ob["base"] = -0.563
    return glyphs


def star(m):
    # Eight points over an unbroken hour ring, matching the title screen.
    for i, r in enumerate([0.772, 0.811, 0.924]):
        m.ring("sunlit", Z * (0.019 * i), r, [0.013, 0.011, 0.005][i], 128)
    for i, a in enumerate(arc(64)):
        with m.at(O, rz(a)):
            if i % 16 == 0:
                m.diamond("sunlit", (0, -0.856, 0.02), 0.053, 0.177, 4)
                m.thread(
                    "sunlit",
                    [(0, -0.754, 0.022), (0, -0.923, 0.022), (0, -1.163, 0.022)],
                    [0.006, 0.019, 0.002],
                    7,
                )
            elif i % 8 == 0:
                m.segment("gold", (0, -0.694, 0), (0, -1.017, 0), 0.009, 0.006, 8)
                m.orb("sunlit", (0, -0.912, 0.019), 0.022, 7)
            else:
                m.segment("sunlit", (0, -0.869, 0), (0, -0.925 if i % 4 else -0.977, 0), 0.004, 0.007, 7)
    ps = [
        (0, 0.723),
        (0.113, 0.203),
        (0.428, 0.499),
        (0.211, 0.057),
        (0.664, 0),
        (0.196, -0.079),
        (0, -0.736),
        (-0.196, -0.079),
        (-0.664, 0),
        (-0.211, 0.057),
        (-0.428, 0.499),
        (-0.113, 0.203),
        (0, 0.723),
    ]
    for i in range(len(ps) - 1):
        a, b = (V(x, y, 0.035) for x, y in ps[i : i + 2])
        m.segment("sunlit", a, b, 0.015, 0.012, 7)
        m.orb("sunlit", a, 0.0148, 8)
        m.patch("brass" if i % 2 else "sunlit", [[a, b], [Z * 0.161, Z * 0.161]], smooth=False)
    with m.at(Z * 0.118, rx(pi * 0.5)):
        m.diamond("sunlit", O, 0.097, 0.413, 4)
    m.orb("pale", Z * 0.241, 0.046, 24)


def dividers(m):
    for side in [-1, 1]:
        with m.at(O, scale=(side, 1, 1)):
            for y, w, x, r in [(1.158, 2.661, 0.462, 0.0055), (-0.914, 3.598, 0.066, 0.0063)]:
                m.thread(
                    "sunlit", [(x, y, 0), (x + (w - x) * 0.22, y, 0), (w, y, 0)], [r, 0.0041, 0.00021], 7
                )
                m.thread(
                    "gold",
                    [(x, y + 0.013, 0), (x + 0.422, y + 0.013, 0), (x + 0.879, y + 0.013, 0)],
                    [0.0021, 0.0017, 0.0003],
                    6,
                )
                m.orb("sunlit", (x + 0.078, y, 0), 0.015, 12)
                m.orb("sunlit", (x + 0.145, y, 0), 0.01, 10)
            m.thread(
                "sunlit", [(0, -0.853, 0), (0.068, -0.914, 0), (0, -0.975, 0)], [0.007, 0.006, 0.007], 8
            )
            m.segment("gold", (0.078, -0.914, 0), (0.351, -0.914, 0), 0.023, 0.001, 4)
    with m.at((0, -0.914, 0), rx(pi * 0.5)):
        m.diamond("pale", O, 0.012, 0.028, 5)


def clockwork(m):
    for r, w in [
        (1.785, 0.006),
        (1.794, 0.009),
        (1.863, 0.005),
        (2.201, 0.009),
        (2.266, 0.013),
        (2.314, 0.016),
        (2.401, 0.007),
        (2.482, 0.013),
        (2.615, 0.0068),
        (2.677, 0.014),
        (3.671, 0.011),
        (3.711, 0.004),
    ]:
        m.ring("etching", O, r, w, 312)
    for j, a in enumerate(arc(192)):
        with m.at(O, rz(a)):
            m.segment("etching", -Y * 2.481, -Y * (2.546 if j % 4 else 2.628), 0.006, 0.004, 6)
            if j % 4 == 0:
                m.orb("etching", -Y * 2.38, 0.022, 8)
            if j % 8 == 0:
                m.thread(
                    "etching",
                    [(0, -1.81, 0), (0, -2.358, 0.048), (0, -2.902, 0)],
                    [0.003, 0.023, 0.003],
                    8,
                )
            if j % 24 == 0:
                m.ring("etching", -Y * 2.227, 0.294, 0.007, 52)
                m.ring("etching", -Y * 2.227, 0.324, 0.004, 52)
                m.thread(
                    "etching",
                    [
                        (0, -1.308, 0),
                        (-0.184, -2.227, 0.023),
                        (0, -3.634, 0),
                        (0.184, -2.227, 0.023),
                        (0, -1.308, 0),
                    ],
                    [0.003, 0.018, 0.004, 0.018, 0.003],
                    7,
                )
                m.orb("etching", -Y * 2.227, (0.102, 0.187, 0.04), 10)
    for j, a in enumerate(arc(12)):
        with m.at(O, rz(a)):
            m.ring("etching", (0, -2.916, 0), 1.021, 0.0042, 114)


class Inscription(Body):
    def __init__(self, scene):
        super().__init__()
        self.scene = scene
        scene.sc.view_settings.exposure = -1.467
        scene.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.093
        metal("sunlit", (0.833, 0.537, 0.219), 0.847, 0.298)
        # The dial recedes into unlit stone. Keep only a faint amber line
        # behind the reflective letter faces so the counters remain clean.
        metal("etching", (0.062, 0.041, 0.017), 0.724, 0.493)
        emboss = bpy.data.materials["etching"].node_tree.nodes["Principled BSDF"].inputs
        emboss["Coat Weight"].default_value = 0.012
        emboss["Specular IOR Level"].default_value = 0.045
        wall = bpy.data.materials.new("night")
        wall.use_nodes = True
        wall.cycles.emission_sampling = "NONE"
        n = wall.node_tree.nodes
        glow = n.new("ShaderNodeEmission")
        glow.inputs[0].default_value = (0.003, 0.007, 0.014, 1)
        wall.node_tree.links.new(glow.outputs[0], n.get("Material Output").inputs[0])
        self.type = lettering()
        m = Mesh()
        m.patch("night", [[(-32, 6.0, -19), (32, 6.0, -19)], [(-32, 6.0, 19), (32, 6.0, 19)]])
        add(m, "Night")
        self.build("star", star)
        self.build("dials", clockwork)
        self.build("pins", dividers)
        self.key = area((-3.0, -3.0, 2.891), 4.2, 691, (1.0, 0.831, 0.547), at=(0, 0, 0), tall=0.198)
        self.glimmer = area(
            (0.814, -3.74, 1.302), 1.681, 341, (1.0, 0.978, 0.914), at=(0, 0, 0), tall=2.634
        )
        self.heel = area((0, -2.242, -2.443), 5.3, 321, (0.647, 0.81, 1.0), at=(0, 0, 0.183), tall=0.116)
        self.edge = area((2.3, -0.719, -3.74), 1.33, 198, (1.0, 0.359, 0.061), at=(0, 0, 0), tall=0.497)
        self.seat = area((0, -5.882, -0.16), 7.81, 976, (1.0, 0.844, 0.617), at=(0, 0, 0), tall=0.374)
        self.fill = area(
            (0.0, 0.677, 2.7), 2.815, 35, (0.287, 0.626, 1.0), at=(0, 3.0, 0.196), tall=0.198
        )
        self.fire = point((0, 1.342, 0.653), 0.244, 7.6, (1.0, 0.39, 0.053))
        strength("pale", 1.93)
        self.start = 1.048

    def step(self, u):
        t = u * 8.4
        arrive = max(0, t - self.start)
        landing = math.exp(-arrive * 1.747)
        flare = math.exp(-arrive * 4.38)
        glow = smooth((t - 0.73) * 2.61)
        for j, ob in enumerate(self.type):
            ob.location = (ob["x"], 0, ob["base"])
        self.place("dials", V(0, 2.871, 0), rx(pi * 0.5) @ rz(-0.235 + 0.053 * t), 1.422)
        self.place("star", V(0, -0.124, 1.158), rx(pi * 0.5) @ ry(landing * 1.34), 0.432)
        self.place("pins", V(0, -0.117, 0), rx(pi * 0.5))
        self.seat.data.energy = (673 + 117 * sin(0.79 * t)) * glow
        self.key.data.energy = (726 + 615 * landing) * glow
        self.key.location.x = -4.14 + 1.21 * min(t, 6.9)
        self.key.location.z = 2.111 + 0.518 * cos(0.85 * t)
        self.glimmer.data.energy = (395 + 478 * flare) * glow
        self.glimmer.location.x = -6.6 + 12.8 * smooth((t - 0.979) / 5.266)
        self.heel.data.energy = 241 * glow
        self.edge.data.energy = 221 * glow
        self.fill.data.energy = 48 + 74 * landing
        self.fire.data.energy = 4 + 31 * flare
        loc = V(
            -0.691 * landing - 0.371 * u,
            -13.782 + 2.13 * landing - 0.951 * u,
            -0.679 * landing + 0.02 * u,
        )
        aim = V(0, -0.046, -0.031)
        self.scene.shoot(loc, aim, 50.04, aim, 3.12 - 1.4 * landing, -0.053 * landing)
