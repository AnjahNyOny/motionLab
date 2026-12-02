import math
import resource
import time
from pathlib import Path

import bpy
from mathutils import Vector

# Parameters (modified between Run 1 and Run 2)
VERSION = "v002"
CAMERA_TARGET_OFFSET_X = 0.0  # Fixed in v002: centered framing on SilverBlock


def configure_cycles_metal(scene: bpy.types.Scene) -> str:
    """Configure Cycles on Metal GPU if available, otherwise fall back to CPU."""
    scene.render.engine = "CYCLES"
    device_used = "CPU"

    prefs = bpy.context.preferences
    if "cycles" not in prefs.addons:
        try:
            bpy.ops.preferences.addon_enable(module="cycles")
        except Exception:
            pass

    if "cycles" in prefs.addons:
        cp = prefs.addons["cycles"].preferences
        cp.compute_device_type = "METAL"
        cp.refresh_devices()
        metal_devices = [d for d in cp.devices if d.type == "METAL"]
        for dev in cp.devices:
            dev.use = dev.type == "METAL"
        if metal_devices:
            scene.cycles.device = "GPU"
            device_used = f"METAL ({', '.join(d.name for d in metal_devices)})"
        else:
            scene.cycles.device = "CPU"
    else:
        scene.cycles.device = "CPU"

    scene.cycles.samples = 32
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    return device_used


def main() -> None:
    t0 = time.perf_counter()

    base_dir = Path(__file__).resolve().parent.parent
    blend_path = base_dir / "Blender" / f"smoke_test_{VERSION}.blend"
    png_path = base_dir / "Renders" / f"smoke_test_{VERSION}.png"

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # Simple geometric object
    bpy.ops.mesh.primitive_cube_add(size=1.1, location=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = "SilverBlock"
    obj.rotation_euler = (math.radians(12.0), math.radians(-10.0), math.radians(32.0))

    bevel = obj.modifiers.new(name="Bevel", type="BEVEL")
    bevel.width = 0.09
    bevel.segments = 3
    bpy.ops.object.shade_smooth()

    # Silver metallic material (Blender 5.1 compatible)
    mat = bpy.data.materials.new(name="SilverMetal")
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (0.86, 0.88, 0.91, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.88
        bsdf.inputs["Roughness"].default_value = 0.28
    obj.data.materials.append(mat)

    # Dark studio background
    world = bpy.data.worlds.new(name="DarkStudioWorld")
    if world.node_tree is None:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs["Color"].default_value = (0.018, 0.020, 0.028, 1.0)
        bg.inputs["Strength"].default_value = 1.0
    scene.world = world

    # Single area light source aimed at origin
    light_data = bpy.data.lights.new(name="KeySoftbox", type="AREA")
    light_data.shape = "RECTANGLE"
    light_data.size = 5.0
    light_data.size_y = 3.5
    light_data.energy = 350.0
    light_data.color = (0.95, 0.97, 1.0)
    light_obj = bpy.data.objects.new(name="KeySoftbox", object_data=light_data)
    scene.collection.objects.link(light_obj)
    light_pos = Vector((2.8, -3.2, 3.2))
    light_obj.location = light_pos
    light_obj.rotation_euler = (Vector((0.0, 0.0, 0.0)) - light_pos).to_track_quat("-Z", "Y").to_euler()

    # Camera
    cam_data = bpy.data.cameras.new(name="MainCamera")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new(name="MainCamera", object_data=cam_data)
    scene.collection.objects.link(cam_obj)
    cam_pos = Vector((0.0, -4.5, 1.8))
    cam_target = Vector((CAMERA_TARGET_OFFSET_X, 0.0, 0.0))
    cam_obj.location = cam_pos
    cam_obj.rotation_euler = (cam_target - cam_pos).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    # Render settings: 320x180 PNG
    device_used = configure_cycles_metal(scene)
    scene.render.resolution_x = 320
    scene.render.resolution_y = 180
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"

    t_setup = time.perf_counter() - t0

    t1 = time.perf_counter()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    t_save = time.perf_counter() - t1

    t2 = time.perf_counter()
    scene.render.filepath = str(png_path)
    bpy.ops.render.render(write_still=True)
    t_render = time.perf_counter() - t2

    t_total = time.perf_counter() - t0
    peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0)

    print("=== SMOKE TEST REPORT ===")
    print(f"VERSION: {VERSION}")
    print(f"CAMERA_TARGET_OFFSET_X: {CAMERA_TARGET_OFFSET_X}")
    print(f"BLEND_PATH: {blend_path}")
    print(f"PNG_PATH: {png_path}")
    print(f"ENGINE: {scene.render.engine}")
    print(f"DEVICE: {device_used}")
    print(f"TIME_SETUP_S: {t_setup:.3f}")
    print(f"TIME_SAVE_S: {t_save:.3f}")
    print(f"TIME_RENDER_S: {t_render:.3f}")
    print(f"TIME_TOTAL_S: {t_total:.3f}")
    print(f"PEAK_RSS_MB: {peak_rss_mb:.2f}")


if __name__ == "__main__":
    main()

