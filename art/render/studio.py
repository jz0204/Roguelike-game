"""Cycles studio. Called by the turntable and cinematic renderers inside Blender."""

import sys, bpy
from mathutils import Vector
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "art/models"))
import numpy as np

# Values are scene-linear. The HDR environment is CC0 from Poly Haven.
palette = {
    "steel": ((0.24, 0.31, 0.39), 0.86, 0.27),
    "silver": ((0.51, 0.63, 0.75), 0.9, 0.22),
    "black": ((0.032, 0.045, 0.063), 0.8, 0.33),
    "gunmetal": ((0.066, 0.078, 0.084), 0.86, 0.29),
    "rust": ((0.146, 0.058, 0.027), 0.75, 0.45),
    "brass": ((0.52, 0.226, 0.045), 0.83, 0.295),
    "gold": ((0.83, 0.456, 0.146), 0.84, 0.245),
    "old": ((0.19, 0.118, 0.062), 0.87, 0.35),
    "jade": ((0.016, 0.121, 0.127), 0.63, 0.5),
    "bone": ((0.514, 0.395, 0.266), 0.2, 0.425),
    "marble": ((0.63, 0.59, 0.46), 0.19, 0.397),
    "rock": ((0.131, 0.147, 0.149), 0.18, 0.548),
    "granite": ((0.073, 0.082, 0.095), 0.17, 0.62),
    "hide": ((0.061, 0.018, 0.012), 0.075, 0.42),
    "coal": ((0.008, 0.012, 0.022), 0.12, 0.54),
    "velvet": ((0.405, 0.006, 0.014), 0.035, 0.596),
    "ruby": ((0.626, 0.008, 0.024), 0.021, 0.42),
    "lichen": ((0.026, 0.052, 0.023), 0.04, 0.577),
    "iris": ((0.099, 0.021, 0.136), 0.084, 0.41),
    "shroud": ((0.018, 0.047, 0.073), 0.184, 0.592),
    "linen": ((0.413, 0.39, 0.312), 0.14, 0.6),
    "wine": ((0.143, 0.005, 0.009), 0.14, 0.533),
    "onyx": ((0.008, 0.005, 0.012), 0.57, 0.14),
    "glass": ((0.004, 0.12, 0.22), 0.57, 0.14),
}
radiant = {
    "pale": (1.8, 0.91, 0.34),
    "amber": (9, 2.4, 0.18),
    "flame": (18, 1.7, 0.11),
    "azure": (0.18, 6, 16),
    "ice": (1.62, 8.0, 12.0),
    "aqua": (0.162, 4.0, 3.2),
    "plum": (3.35, 0.23, 7.0),
    "rose": (8.0, 0.053, 0.336),
    "red": (6.7, 0.1, 0.017),
    "heat": (2.8, 0.157, 0.011),
    "chalk": (0.75, 0.78, 0.66),
}


def material(name, quality):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    sock = shader.inputs
    if name in radiant:
        col = radiant[name]
        sock["Base Color"].default_value = (*np.minimum(col, 0.85), 1)
        sock["Emission Color"].default_value = (*col, 1)
        sock["Emission Strength"].default_value = 1.0
        return mat
    col, metal, rough = palette[name]
    sock["Base Color"].default_value = (*col, 1)
    sock["Roughness"].default_value = rough
    sock["Metallic"].default_value = metal
    if metal < 0.19:
        sock["Sheen Weight"].default_value = 0.29
        sock["Sheen Tint"].default_value = (*np.sqrt(col), 1)
    if quality or metal > 0.3 or name in ["velvet", "linen", "rock", "granite"]:
        tc = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 29.0 if metal > 0.32 else 12.0
        noise.inputs["Detail"].default_value = 5.0 if quality else 2.0
        noise.inputs["Roughness"].default_value = 0.64
        link(tc.outputs["Object"], noise.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        t = ramp.color_ramp.elements
        t[0].position = 0.31
        t[1].position = 0.66
        t[0].color = (*np.multiply(col, 0.265), 1)
        t[1].color = (*np.multiply(col, 1.14), 1)
        link(noise.outputs[0], ramp.inputs[0])
        link(ramp.outputs[0], sock["Base Color"])
        rg = nodes.new("ShaderNodeMapRange")
        rg.inputs[1].default_value = 0.34
        rg.inputs[2].default_value = 0.625
        rg.inputs[3].default_value = rough + 0.215
        rg.inputs[4].default_value = rough * 0.625
        link(noise.outputs[0], rg.inputs[0])
        link(rg.outputs[0], sock["Roughness"])
        if quality:
            bump = nodes.new("ShaderNodeBump")
            fine = nodes.new("ShaderNodeTexNoise")
            fine.inputs["Scale"].default_value = 354 if name not in ["granite", "rock"] else 19
            fine.inputs["Detail"].default_value = 3.0
            fine.inputs["Roughness"].default_value = 0.677
            link(tc.outputs["Object"], fine.inputs["Vector"])
            bump.inputs["Strength"].default_value = 0.258
            bump.inputs["Distance"].default_value = (
                0.00112 if metal > 0.3 else 0.0035 if name not in ["granite", "rock"] else 0.028
            )
            link(fine.outputs[0], bump.inputs["Height"])
            link(bump.outputs[0], sock["Normal"])
    return mat


def link_obj(name, data):
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    return ob


def mesh_data(m, name):
    data = bpy.data.meshes.new(name)
    data.from_pydata(np.concatenate(m.vertices).tolist(), [], m.faces)
    mats = list(dict.fromkeys(m.material))
    idx = {mat: i for i, mat in enumerate(mats)}
    for mat in mats:
        data.materials.append(bpy.data.materials[mat])
    data.polygons.foreach_set("material_index", np.array([idx[q] for q in m.material], dtype=np.int32))
    data.polygons.foreach_set("use_smooth", np.array(m.smooth, dtype=np.bool_))
    data.update()
    return data


def add(m, name="Figure"):
    return link_obj(name, mesh_data(m, name))


def replace(ob, m):
    old = ob.data
    ob.data = mesh_data(m, ob.name)
    bpy.data.meshes.remove(old)


def look(ob, p, at):
    ob.location = p
    ob.rotation_euler = (Vector(at) - Vector(p)).to_track_quat("-Z", "Y").to_euler()


def area(p, size, power, color, at=(0, 0, 1.1), tall=1.0):
    lamp = bpy.data.lights.new("Softbox", "AREA")
    lamp.energy = power
    lamp.shape = "RECTANGLE"
    lamp.size = size
    lamp.size_y = size * tall
    lamp.color = color
    ob = link_obj("Softbox", lamp)
    look(ob, p, at)
    return ob


def point(p, size, power, color):
    lamp = bpy.data.lights.new("Lens", "POINT")
    lamp.energy = power
    lamp.shadow_soft_size = size
    lamp.color = color
    ob = link_obj("Lens", lamp)
    ob.location = p
    return ob


def studio():
    area((-3.8, -2, 5.8), 2.75, 570, (0.71, 0.862, 1.0), tall=0.59)
    area((2.2, -3.4, 2.1), 1, 105, (0.58, 0.75, 1.0), tall=3.0)
    area((2.1, 2.0, 2.95), 1.0, 535, (1.0, 0.47, 0.175), tall=3.0)
    area((-1.5, 2.0, 2.37), 1.5, 488, (0.33, 0.684, 1.0), tall=0.67)
    area((0, -4.0, -0.2), 2.0, 52, (0.89, 0.43, 0.194), tall=0.25)


def setup(w, h, samples=6, quality=False, world=0.36):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.use_denoising = False
    scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 4 if quality else 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 3 if quality else 1
    scene.cycles.sample_clamp_indirect = 3.5
    scene.cycles.sample_clamp_direct = 24.0
    scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
    scene.cycles.filter_width = 1.22
    scene.render.use_persistent_data = True
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    env = bpy.data.worlds.new("Vespers")
    scene.world = env
    env.use_nodes = True
    bg = env.node_tree.nodes["Background"]
    tex = env.node_tree.nodes.new("ShaderNodeTexEnvironment")
    tex.image = bpy.data.images.load(str(ROOT / "art/models/small_cathedral_1k.hdr"))
    env.node_tree.links.new(tex.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = world
    for key in [*palette, *radiant]:
        material(key, quality)
    cam = link_obj("Camera", bpy.data.cameras.new("Camera"))
    scene.camera = cam
    return scene, cam


def render(scene, target):
    scene.render.filepath = str(target)
    bpy.ops.render.render(write_still=True)
