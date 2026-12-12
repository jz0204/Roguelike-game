"""Offline close-ups for the launch film. Blender bpy 5.1 with OIDN.
Each camera moves through real geometry independently of the game's sprite sheets.
"""

import math, sys, argparse, time, random
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art/render"))
import bpy
from studio import add, area, look, point, render, replace, setup
import numpy as np
from sculpt import Mesh, O, V, Z, arc, rx, ry, rz, spire, unit, xy
from math import cos, pi, sin, tau
from finery import coronet, faceplate, mantle_close, mantle_halo
from vesper import torso, arm


def smooth(v):
    u = max(0, min(v, 1))
    return u * u * (3 - 2 * u)


class Set:
    def __init__(self, w, samples, threads):
        sc, cam = setup(w, w // 2, samples, True, world=0.077)
        self.sc = sc
        self.cam = cam
        sc.render.threads_mode = "FIXED"
        sc.render.threads = threads
        sc.render.film_transparent = False
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        sc.cycles.max_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.sample_clamp_direct = 12
        sc.cycles.sample_clamp_indirect = 1.75
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.adaptive_threshold = 0.11 if samples > 5 else 0.25
        sc.cycles.adaptive_min_samples = 4
        sc.cycles.filter_width = 1.43
        sc.view_settings.look = "AgX - Medium High Contrast"
        sc.render.image_settings.color_depth = "8"
        sc.render.image_settings.compression = 22
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_blades = 9
        cam.data.dof.aperture_ratio = 1.32
        self.actors = {}
        self.rng = random.Random(29283)
        for name in ["ice", "azure", "flame", "amber", "pale", "heat", "rose", "plum", "red"]:
            bpy.data.materials[name].cycles.emission_sampling = "NONE"
        for k in ["gold", "brass", "steel", "silver", "gunmetal", "black", "velvet", "ruby"]:
            mat = bpy.data.materials[k]
            sock = mat.node_tree.nodes["Principled BSDF"].inputs
            sock["Coat Weight"].default_value = 0.132 if k not in ["velvet", "ruby"] else 0.014
            sock["Coat Roughness"].default_value = 0.21
        for k, col in {
            "rain": (0.53, 0.609, 0.756),
            "silk": (0.16, 0.05, 0.039),
            "moon": (0.91, 0.723, 0.447),
        }.items():
            mat = bpy.data.materials.new(k)
            mat.use_nodes = True
            sock = mat.node_tree.nodes.get("Principled BSDF").inputs
            sock["Base Color"].default_value = (*col, 1)
            sock["Roughness"].default_value = 0.092
            sock["Metallic"].default_value = 0.873
        for k in ["velvet", "ruby", "wine"]:
            mat = bpy.data.materials[k]
            nodes = mat.node_tree.nodes
            sock = nodes.get("Principled BSDF").inputs
            sock["Specular IOR Level"].default_value = 0.218
            sock["Sheen Weight"].default_value = 0.418
            for node in nodes:
                if node.type == "MAP_RANGE":
                    node.inputs[3].default_value = 0.84
                    node.inputs[4].default_value = 0.53
        self.lamps = {}

    def place(self, name, m):
        if name in self.actors:
            replace(self.actors[name], m)
        else:
            self.actors[name] = add(m, name)
        return self.actors[name]

    def light(self, name, p, r, power, col):
        if name not in self.lamps:
            self.lamps[name] = point(p, r, power, col)
        ob = self.lamps[name]
        ob.location = p
        ob.data.energy = power
        return ob

    def shoot(self, p, aim, mm, focus, f=3.5, roll=0):
        look(self.cam, p, aim)
        self.cam.rotation_euler.rotate_axis("Z", roll)
        self.cam.data.lens = mm
        self.cam.data.dof.aperture_fstop = f
        self.cam.data.dof.focus_distance = np.dot(unit(np.array(aim) - p), np.array(focus) - p)

    def backdrop(self, colors, distance=9):
        # Backlit cloud bank and carved masonry seen through a long lens.
        mat = bpy.data.materials.new("clouds")
        mat.use_nodes = True
        mat.cycles.emission_sampling = "NONE"
        n = mat.node_tree.nodes
        l = mat.node_tree.links.new
        noise = n.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 5.74
        noise.inputs["Detail"].default_value = 9.0
        noise.inputs["Roughness"].default_value = 0.696
        noise.inputs["Distortion"].default_value = 0.34
        ramp = n.new("ShaderNodeValToRGB")
        a = ramp.color_ramp.elements
        a[0].position = 0.293
        a[1].position = 0.726
        a[0].color = (*colors[0], 1)
        a[1].color = (*colors[2], 1)
        a.new(0.489).color = (*colors[1], 1)
        l(noise.outputs[0], ramp.inputs[0])
        shader = n.new("ShaderNodeEmission")
        l(ramp.outputs[0], shader.inputs[0])
        l(shader.outputs[0], n["Material Output"].inputs[0])
        m = Mesh()
        m.patch(
            "clouds",
            [[(-46, distance, -16), (46, distance, -16)], [(-46, distance, 28), (46, distance, 28)]],
        )
        ob = add(m, "Sky")
        ob.visible_shadow = False
        ob.visible_diffuse = False

    def skyline(self, cool=True, fire=False):
        m = Mesh()
        for j in range(28):
            x = self.rng.uniform(-15, 9)
            y = self.rng.uniform(4.3, 8.1)
            h = self.rng.uniform(0.91, 4.92)
            r = self.rng.uniform(0.386, 0.917)
            if abs(x + 2.22) < 2.71:
                h *= 0.56
            with m.at((x, y, h), rz(self.rng.uniform(0, tau)), r):
                m.spin(
                    "granite",
                    [(-8, 0.58), (-0.083, 0.58), (0, 0.64), (0.251, 0.65), (0.364, 0.549)],
                    8,
                    False,
                )
                for a in arc(8):
                    with m.at(xy(a) * 0.55, rz(a)):
                        spire(m, (0, 0, 0), 0.876, "granite")
                        m.segment("granite", (0, 0, -6), (0, 0, 0.222), 0.121, 0.121, 7, False)
                        for z in [-0.24, -0.96, -1.82, -2.62]:
                            if self.rng.random() < 0.57:
                                m.orb(
                                    "heat" if not fire and z < -1 else "amber",
                                    (0.207, -0.038, z),
                                    (0.042, 0.028, 0.234),
                                    6,
                                )
                spire(m, Z * 0.21, 1.95, "gunmetal", 8, 0.217)
        for j in range(91):
            x = self.rng.uniform(-9, 7)
            y = self.rng.uniform(1.34, 5.482)
            z = self.rng.uniform(-1.36, 3.6 if fire else 1.8)
            m.orb(
                self.rng.choice(["heat", "amber", "flame"]), (x, y, z), self.rng.uniform(0.014, 0.053), 6
            )
        add(m, "The drowned city")

    def title_set(self):
        from inscription import Inscription

        self.figure = Inscription(self)

    def title(self, u):
        self.figure.step(u)

    def saint_set(self):
        from eclipse import Eclipse

        self.figure = Eclipse(self)

    def saint(self, u):
        self.figure.step(u)

    def widow_set(self):
        from weaver import Weaver

        self.figure = Weaver(self)

    def widow(self, u):
        self.figure.step(u)

    def keeper_set(self):
        from giant import Giant

        self.figure = Giant(self)

    def keeper(self, u):
        self.figure.step(u)

    def portrait_set(self):
        self.backdrop([(0.002, 0.004, 0.006), (0.013, 0.039, 0.065), (0.573, 0.886, 1.36)])
        self.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.015
        self.sc.view_settings.exposure = -0.947
        self.skyline()
        area((-2.48, -2.1, 3.66), 1.48, 31, (0.59, 0.773, 1.0), at=(0, 0, 1.71), tall=0.31)
        area((1.71, -1.33, 2.171), 0.74, 7, (0.49, 0.76, 1.0), at=(0, 0, 1.612), tall=1.42)
        area((-0.481, 1.755, 3.318), 0.657, 432, (0.48, 0.791, 1.0), at=(0, 0, 1.611), tall=2.68)
        area((2.49, 0.493, 2.131), 0.642, 41, (1.0, 0.453, 0.15), at=(0, 0, 1.771), tall=1.878)
        area((-1.0, -2.0, 0.38), 0.52, 8, (1.0, 0.436, 0.14), at=(0, 0, 1.619), tall=0.479)
        self.flash = area((-0.545, -1.41, 3.54), 1.36, 0, (0.536, 0.84, 1.0), at=(0, 0, 1.64), tall=0.31)
        self.cold = area((-1.45, -0.84, 2.087), 0.138, 15, (0.31, 0.61, 1.0), at=(0, 0, 1.681), tall=1.92)
        armor = Mesh()
        coronet(armor)
        faceplate(armor)
        self.visor = add(armor, "The last keeper")
        m = Mesh()
        with m.at((0, 0, 0.312), scale=0.838):
            m.segment("black", Z * 1.461, Z * 1.938, 0.14)
            torso(m, True)
            for side in [-1, 1]:
                arm(m, side, 0, 0, True, 0)
        m.material = ["glass" if mat in ["azure", "ice"] else mat for mat in m.material]
        for j in range(15):
            z = 1.577 + j * 0.0142
            for k in range(36):
                a = -pi * 0.39 + (k + 0.5 * (j % 2)) * tau / 48
                with m.at(
                    xy(a) * (0.136 + 0.007 * sin(z * 18)) + Z * z,
                    rz(a) @ rx(1.56) @ ry(0.634 * (-1) ** (k + j)),
                    (1, 0.85, 1),
                ):
                    m.ring("gunmetal" if j % 6 else "old", O, 0.011, 0.0026, 12, 5)
        mantle_halo(m)
        add(m, "Cuirass")
        # The spell hasn't awakened yet.
        for k in ["azure", "ice"]:
            bpy.data.materials[k].node_tree.nodes["Principled BSDF"].inputs[
                "Emission Strength"
            ].default_value = 0

    def portrait(self, u, macro=False):
        t = 0.274 + u * 3.113
        m = Mesh()
        turn = lerp(-0.36, -0.11, smooth(u * 1.431 - 0.11)) if not macro else -0.2
        bow = 0.412 - 0.409 * smooth(1.7 * u - 0.381)
        self.visor.location = (0, 0, 1.918 + 0.011 * sin(t))
        self.visor.rotation_euler = (bow * 0.874 - 0.046, 0, turn)
        with m.at((0, 0, 0.086)):
            mantle_close(m, t)
        self.place("Vesper", m)
        # Backlit in the storm, tipping the helmet into the light.
        a = 0.794 - 0.127 * u
        target = V(0.033, -0.106, 1.934 + 0.011 * sin(t))
        cam = target + V(2.11 * sin(a), -2.11 * cos(a), -0.311 - 0.101 * u) * (1 - u * 0.198)
        aim = target + V(-0.129 + 0.078 * u, 0.016, 0.018 - 0.023 * u)
        if macro:
            cam = target + V(0.48 - 0.19 * u, -0.84 + u * 0.18, -0.138)
            aim = target + V(-0.096, -0.182, 0.017)
        self.shoot(
            cam,
            aim,
            37.6 + 12 * u if not macro else 74.0,
            target + V(0.091, -0.161, 0.011),
            2.85 if not macro else 6.2,
            0.044 - 0.052 * u,
        )
        intensity = 0.001 + smooth((u - 0.43) * 7) * 0.849
        bpy.data.materials["ice"].node_tree.nodes["Principled BSDF"].inputs[
            "Emission Strength"
        ].default_value = intensity
        self.light(
            "visor", target + V(-0.104, -0.286, 0.042), 0.074, 0.742 * intensity, (0.035, 0.494, 1.0)
        )
        self.flash.data.energy = 412 * (
            math.exp(-(((u - 0.438) * 87) ** 2)) + 0.564 * math.exp(-(((u - 0.47) * 41) ** 2))
        )
        self.cold.data.energy = 4.0 + intensity * 6.0
        self.light("ember", (-0.314, -0.546, 0.846), 0.086, 2.481, (1, 0.313, 0.036))

    def belfry_set(self):
        from tower import bellshell, pendant, colonnade

        self.backdrop([(0.002, 0.004, 0.009), (0.041, 0.095, 0.133), (0.893, 1.592, 2.84)], 17.0)
        self.skyline()
        self.sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.043
        self.sc.view_settings.exposure = -0.834
        m = Mesh()
        colonnade(m)
        add(m, "Towers")
        m = Mesh()
        bellshell(m)
        self.shell = add(m, "The passing bell")
        m = Mesh()
        pendant(m)
        self.pendulum = add(m, "Clapper")
        area((-3.46, -2.03, 2.64), 1.22, 273, (0.451, 0.697, 1.0), at=(0, 0, 1.91), tall=3.4)
        area((1.28, 1.921, 1.859), 1.22, 394, (0.392, 0.63, 1.0), at=(0, 0, 1.64), tall=2.3)
        area((0.728, -2.286, 3.611), 1.869, 57, (0.535, 0.806, 1.0), at=(0.463, -0.759, 2.022), tall=0.37)
        self.kicker = area(
            (1.85, -2.798, 1.486), 0.181, 61, (1.0, 0.498, 0.14), at=(0, 0, 1.211), tall=12.36
        )
        self.lightning = area((-1.572, 2.41, 4.83), 2.75, 0, (0.53, 0.818, 1.0), at=(0, 0, 1.611))
        for side in [-1, 1]:
            point((2.636 * side, -0.613, 0.012), 0.061, 121, (1.0, 0.241, 0.037))
        bpy.data.materials["pale"].node_tree.nodes["Principled BSDF"].inputs[
            "Emission Strength"
        ].default_value = 0.086
        self.shell_embers = [
            bpy.data.materials[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            for k in ["heat", "flame"]
        ]

    def belfry(self, u):
        # The frame-60 strike is the downbeat of the score. The clapper
        # catches the lip on the upswing and rebounds inside the housing.
        from mathutils import Matrix

        t = u * 4
        impact = 0.5
        dt = t - 4 * impact
        ring = 0 if dt < 0 else (1 - math.exp(-dt * 34)) * math.exp(-dt * 0.89)
        flare = 0 if dt < 0 else math.exp(-dt * 7.48)
        sway = 0.334 * math.sin(t * 1.241 - 0.26)
        tilt = -0.136 * sin(t * 0.897 + 0.72)
        swing = (
            0.424 * math.sin(t * 1.263 - 0.957)
            if dt < 0
            else -0.076 + 0.5 * math.exp(-0.384 * dt) * cos(3.236 * dt)
        )
        q = rx(tilt) @ ry(sway) @ rz(0.095)
        bearing = V(0, 0, 3.55)
        self.shell.location = bearing
        self.shell.rotation_euler = Matrix(q).to_euler()
        self.pendulum.location = bearing + q @ V(0, 0, -0.537)
        self.pendulum.rotation_euler = Matrix(q @ ry(swing)).to_euler()
        intensity = 0.015 + ring * 1.23 + flare * 2.729
        for intensity_socket in self.shell_embers:
            intensity_socket.default_value = intensity
        self.light(
            "Voice",
            bearing + q @ V(0.03, -0.033, -2.321),
            0.342,
            2 + intensity * 224,
            (1.0, 0.223, 0.022),
        )
        self.light(
            "Rim",
            bearing + q @ V(0.016, -0.647, -3.017),
            0.28,
            0.043 + intensity * 84,
            (1.0, 0.352, 0.066),
        )
        self.kicker.data.energy = 48 + 0.03 * intensity + 12 * sin(t * 3.1)
        self.lightning.data.energy = 1818 * (
            math.exp(-(((u - 0.146) / 0.019) ** 2)) + 0.634 * math.exp(-(((u - 0.182) / 0.011) ** 2))
        )
        k = 0.18 * u + 0.82 * smooth(u * 1.281)
        a = lerp(-0.685, 0.31, u)
        dist = lerp(3.05, 6.976, k)
        eye = V(dist * sin(a), -dist * cos(a), 0.721 - 1.39 * k)
        aim = V(-0.341 + 0.22 * k, -0.334 + 0.4 * k, 1.516 + 0.103 * k)
        focus = bearing + q @ V(-0.41, -1.029, -2.073)
        self.shoot(eye, aim, lerp(54.0, 36.1, k), focus, 2.13 - 1.23 * k, -0.113 + 0.164 * u)


def lerp(a, b, t):
    return a + (b - a) * t


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("shot")
    parser.add_argument("--out", type=Path, default=Path("/tmp/bell/studio"))
    parser.add_argument("--frame", type=int, default=-1)
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--size", type=int, default=960)
    parser.add_argument("--samples", type=int, default=7)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    scene = Set(args.size, args.samples, args.threads)
    folder = args.out / args.shot
    folder.mkdir(parents=True, exist_ok=True)
    getattr(scene, args.shot + "_set")()
    for frame in [args.frame] if args.frame >= 0 else range(args.start, args.count, args.step):
        target = folder / f"{frame:04d}.png"
        if args.resume and target.exists() and target.stat().st_size > 16:
            with target.open("rb") as previous:
                previous.seek(-12, 2)
                if previous.read()[4:8] == b"IEND":
                    continue
        start = time.time()
        getattr(scene, args.shot)(frame / (args.count - 1))
        render(scene.sc, target)
        print(args.shot, frame, "rendered in", round(time.time() - start, 2), "seconds", flush=True)


if __name__ == "__main__":
    main()
