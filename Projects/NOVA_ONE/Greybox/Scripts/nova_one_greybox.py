import math
import resource
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

VERSION = "v003"

# ---------------------------------------------------------------------------
# Product & Studio Parameters (1 Blender unit = 1 meter)
# ---------------------------------------------------------------------------
CASE_HALF_X = 0.0330       # 66.0 mm width
CASE_HALF_Y = 0.0150       # 30.0 mm depth
CASE_SUPERELLIPSE_P = 3.2
CASE_SEGMENTS = 64

BASE_HEIGHT = 0.0308       # 30.8 mm
LID_START_Z = 0.0312       # 0.4 mm functional gap
CASE_TOTAL_Z = 0.0480      # 48.0 mm closed height
WALL_THICKNESS = 0.0026    # 2.6 mm wall

HINGE_POS = Vector((0.0, 0.0150, 0.0315))
LID_OPEN_ANGLE_DEG = -102.0  # Negative X-rotation opens backward (+Y) & upward (+Z)

EARBUD_CENTER_X = 0.0155   # +/- 15.5 mm (31 mm center-to-center spacing)

RENDER_RES_X = 640
RENDER_RES_Y = 360
CYCLES_SAMPLES = 48


# ---------------------------------------------------------------------------
# Helpers: Collections, Materials, Geometry
# ---------------------------------------------------------------------------
def get_or_create_collection(name: str, parent: bpy.types.Collection) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        parent.children.link(col)
    return col


def link_to_collection(obj: bpy.types.Object, col: bpy.types.Collection) -> None:
    for existing in list(obj.users_collection):
        existing.objects.unlink(obj)
    col.objects.link(obj)


def make_grey_material(name: str, rgb: tuple[float, float, float], roughness: float) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def superellipse_ring(
    rx: float,
    ry: float,
    z: float,
    p: float = CASE_SUPERELLIPSE_P,
    segments: int = CASE_SEGMENTS,
) -> list[Vector]:
    pts: list[Vector] = []
    exp = 2.0 / p
    for i in range(segments):
        t = (2.0 * math.pi * i) / segments
        c = math.cos(t)
        s = math.sin(t)
        x = rx * math.copysign(abs(c) ** exp, c)
        y = ry * math.copysign(abs(s) ** exp, s)
        pts.append(Vector((x, y, z)))
    return pts


def rounded_rect_ring(
    rx: float,
    ry: float,
    z: float,
    p: float = 3.0,
    segments: int = 32,
    center: Vector = Vector((0.0, 0.0, 0.0)),
) -> list[Vector]:
    pts: list[Vector] = []
    exp = 2.0 / p
    for i in range(segments):
        t = (2.0 * math.pi * i) / segments
        c = math.cos(t)
        s = math.sin(t)
        x = center.x + rx * math.copysign(abs(c) ** exp, c)
        y = center.y + ry * math.copysign(abs(s) ** exp, s)
        pts.append(Vector((x, y, z)))
    return pts


def loft_closed_profile(
    bm: bmesh.types.BMesh,
    rings_spec: list[tuple[list[Vector], bool]],
    cap_start: bool = True,
    cap_end: bool = True,
) -> None:
    """Loft closed rings into a watertight or open tube and cap ends if requested."""
    bm_rings: list[list[bmesh.types.BMVert]] = []
    for pts, _ in rings_spec:
        bm_rings.append([bm.verts.new(p) for p in pts])

    n_seg = len(bm_rings[0])
    for r_idx in range(len(bm_rings) - 1):
        r0 = bm_rings[r_idx]
        r1 = bm_rings[r_idx + 1]
        for i in range(n_seg):
            j = (i + 1) % n_seg
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    if cap_start:
        bm.faces.new(list(reversed(bm_rings[0])))
    if cap_end:
        bm.faces.new(bm_rings[-1])


def create_mesh_object(
    name: str,
    bm: bmesh.types.BMesh,
    col: bpy.types.Collection,
    materials: list[bpy.types.Material],
    smooth: bool = True,
) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    for mat in materials:
        obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# Case Geometry Builders
# ---------------------------------------------------------------------------
def build_case_base(col: bpy.types.Collection, mat_outer: bpy.types.Material) -> bpy.types.Object:
    """Build hollow rounded charging case lower shell without booleans."""
    # (z, inset_from_outer)
    profile = [
        # Bottom flat + soft rounded transition
        (0.0000, 0.0050),
        (0.0004, 0.0032),
        (0.0014, 0.0016),
        (0.0032, 0.0006),
        (0.0060, 0.0001),
        (0.0100, 0.0000),
        (0.0200, -0.0002),  # Subtle ergonomic belly
        (0.0294, 0.0000),
        (0.0305, 0.0003),
        # Top parting rim
        (0.0308, 0.0008),
        (0.0308, 0.0021),
        (0.0303, 0.0026),
        # Inner cavity wall down to deep bottom floor (clears stem wells)
        (0.0100, 0.0026),
        (0.0055, 0.0036),
        (0.0048, 0.0052),
    ]
    rings = [
        (superellipse_ring(CASE_HALF_X - ins, CASE_HALF_Y - ins, z), True)
        for z, ins in profile
    ]
    bm = bmesh.new()
    loft_closed_profile(bm, rings, cap_start=True, cap_end=True)
    return create_mesh_object("NOVA_Case_Base", bm, col, [mat_outer], smooth=True)


def build_case_lid(col: bpy.types.Collection, mat_outer: bpy.types.Material) -> bpy.types.Object:
    """Build hollow rounded charging case lid pivoted at HINGE_POS."""
    # Defined in world-closed Z, then shifted relative to HINGE_POS
    z0 = LID_START_Z
    z_top = CASE_TOTAL_Z
    profile = [
        # Inner vault ceiling -> inner rim -> parting rim -> outer dome
        (z_top - 0.0028, 0.0055),
        (z_top - 0.0033, 0.0034),
        (z_top - 0.0050, 0.0026),
        (z0 + 0.0005, 0.0026),
        (z0, 0.0021),
        (z0, 0.0008),
        (z0 + 0.0003, 0.0003),
        (z0 + 0.0014, 0.0000),
        (z_top - 0.0075, 0.0000),
        (z_top - 0.0045, 0.0005),
        (z_top - 0.0020, 0.0018),
        (z_top - 0.0006, 0.0038),
        (z_top, 0.0062),
    ]
    rings = []
    for z, ins in profile:
        pts = [
            p - HINGE_POS
            for p in superellipse_ring(CASE_HALF_X - ins, CASE_HALF_Y - ins, z)
        ]
        rings.append((pts, True))

    bm = bmesh.new()
    loft_closed_profile(bm, rings, cap_start=True, cap_end=True)
    obj = create_mesh_object("NOVA_Case_Lid", bm, col, [mat_outer], smooth=True)
    obj.location = HINGE_POS
    obj.rotation_euler = (math.radians(LID_OPEN_ANGLE_DEG), 0.0, 0.0)
    return obj


def build_case_hinge(col: bpy.types.Collection, mat_hinge: bpy.types.Material) -> bpy.types.Object:
    """Build rear mechanical hinge bar."""
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=28,
        radius1=0.0019,
        radius2=0.0019,
        depth=0.0320,
        matrix=Matrix.Rotation(math.radians(90.0), 4, "Y"),
    )
    bevel_edges = [e for e in bm.edges if not e.smooth]
    bmesh.ops.bevel(bm, geom=bevel_edges, offset=0.0004, segments=2, affect="EDGES")
    obj = create_mesh_object("NOVA_Case_Hinge", bm, col, [mat_hinge], smooth=True)
    obj.location = Vector((0.0, HINGE_POS.y - 0.0003, HINGE_POS.z - 0.0003))
    return obj


def build_front_notch(col: bpy.types.Collection, mat_interior: bpy.types.Material) -> bpy.types.Object:
    """Build subtle front thumb-notch / orientation indicator."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.0120, 0.0012, 0.0016), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.00045, segments=3, affect="EDGES")
    obj = create_mesh_object("NOVA_Case_FrontNotch", bm, col, [mat_interior], smooth=True)
    obj.location = Vector((0.0, -CASE_HALF_Y + 0.0001, BASE_HEIGHT - 0.0020))
    return obj


def build_interior_deck(col: bpy.types.Collection, mat_interior: bpy.types.Material) -> bpy.types.Object:
    """Build planar interior deck with clean boolean pockets for left/right cradles."""
    z_bot = 0.0245
    z_top = 0.0296
    inset = WALL_THICKNESS - 0.0001
    rings = [
        (superellipse_ring(CASE_HALF_X - inset, CASE_HALF_Y - inset, z_bot), True),
        (superellipse_ring(CASE_HALF_X - inset, CASE_HALF_Y - inset, z_top - 0.0004), True),
        (superellipse_ring(CASE_HALF_X - inset - 0.0003, CASE_HALF_Y - inset - 0.0003, z_top), True),
    ]
    bm = bmesh.new()
    loft_closed_profile(bm, rings, cap_start=True, cap_end=True)
    deck = create_mesh_object("NOVA_Case_Interior_Deck", bm, col, [mat_interior], smooth=False)

    # Create temporary cylindrical cutters for the two earbud cradle wells
    cutters: list[bpy.types.Object] = []
    for side_idx, sx in enumerate((-EARBUD_CENTER_X, EARBUD_CENTER_X)):
        cbm = bmesh.new()
        bmesh.ops.create_cone(
            cbm,
            cap_ends=True,
            cap_tris=False,
            segments=40,
            radius1=0.0074,
            radius2=0.0074,
            depth=0.012,
        )
        bmesh.ops.scale(cbm, vec=(1.05, 0.96, 1.0), verts=cbm.verts)
        cutter = create_mesh_object(f"_tmp_cutter_{side_idx}", cbm, col, [], smooth=False)
        cutter.location = Vector((sx, 0.0, 0.027))
        cutters.append(cutter)

        mod = deck.modifiers.new(name=f"PocketCut_{side_idx}", type="BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = cutter

    # Apply booleans cleanly and delete temporary cutters
    bpy.context.view_layer.objects.active = deck
    for mod in list(deck.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)

    for cutter in cutters:
        mesh_data = cutter.data
        bpy.data.objects.remove(cutter, do_unlink=True)
        bpy.data.meshes.remove(mesh_data)

    return deck


def build_interior_cradle(
    name: str,
    center_x: float,
    col: bpy.types.Collection,
    mat_interior: bpy.types.Material,
) -> bpy.types.Object:
    """Build molded cradle cup and vertical stem well for one earbud."""
    # Profile: (z, outer_rx, outer_ry, inner_rx, inner_ry)
    # Constructed as closed cross-section loft from deep stem well bottom up to lip and outer wall
    profile = [
        # Deep stem well floor & inner tube
        (0.0068, 0.0020),
        (0.0075, 0.0033),
        (0.0225, 0.0036),
        (0.0255, 0.0052),
        (0.0282, 0.0071),
        # Upper beveled cradle rim flush/slightly proud of deck (0.0296)
        (0.0297, 0.0074),
        (0.0299, 0.0082),
        (0.0296, 0.0086),
        # Outer wall down to deck underside
        (0.0245, 0.0082),
        (0.0215, 0.0050),
        (0.0072, 0.0044),
        (0.0058, 0.0026),
    ]
    rings = []
    for z, rad in profile:
        pts = rounded_rect_ring(
            rx=rad * 1.05,
            ry=rad * 0.96,
            z=z,
            p=2.3,
            segments=40,
            center=Vector((center_x, 0.0, 0.0)),
        )
        rings.append((pts, True))

    bm = bmesh.new()
    loft_closed_profile(bm, rings, cap_start=True, cap_end=True)
    return create_mesh_object(name, bm, col, [mat_interior], smooth=True)


# ---------------------------------------------------------------------------
# Earbud Geometry Builder
# ---------------------------------------------------------------------------
def build_earbud(
    name: str,
    side_sign: float,  # -1.0 for Left, +1.0 for Right
    col: bpy.types.Collection,
    mat_body: bpy.types.Material,
    mat_tip: bpy.types.Material,
) -> bpy.types.Object:
    """Build ergonomic in-ear wireless earbud (head + short stem + angled tip)."""
    bm = bmesh.new()

    # 1. Short sculpted blade-stem sitting inside the interior well (z = 0.010 -> 0.034)
    stem_x = side_sign * (EARBUD_CENTER_X + 0.0008)
    stem_y = -0.0006
    stem_specs = [
        (0.0100, 0.0008, 0.0007, 0.0000, 0.0000),
        (0.0108, 0.0017, 0.0014, 0.0000, 0.0000),
        (0.0140, 0.0021, 0.0017, 0.0000, 0.0000),
        (0.0220, 0.0022, 0.0018, 0.0000, 0.0000),
        (0.0290, 0.0024, 0.0020, 0.0002 * side_sign, 0.0001),
        (0.0335, 0.0027, 0.0024, 0.0006 * side_sign, 0.0003),
        (0.0365, 0.0020, 0.0018, 0.0004 * side_sign, 0.0003),
    ]
    stem_rings = []
    for z, rx, ry, dx, dy in stem_specs:
        pts = rounded_rect_ring(
            rx=rx,
            ry=ry,
            z=z,
            p=2.8,
            segments=28,
            center=Vector((stem_x + dx, stem_y + dy, 0.0)),
        )
        stem_rings.append((pts, True))
    loft_closed_profile(bm, stem_rings, cap_start=True, cap_end=True)

    # 2. Sculpted acoustic head rising above case rim (z = 0.0305 -> 0.0445)
    head_bm = bmesh.new()
    bmesh.ops.create_uvsphere(head_bm, u_segments=32, v_segments=20, radius=1.0)
    for v in head_bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Elongate vertically & slightly front-to-back into an ergonomic pebble
        x *= 0.0052
        y *= 0.0063
        z *= 0.0072
        # Subtle inward curvature toward the ear canal and flattened outer tactile facet
        if x * side_sign > 0.0036:
            x = side_sign * (0.0036 + (abs(x) - 0.0036) * 0.25)
        if z < 0.0:
            y += 0.0008 * (z / -0.0072)
        v.co = Vector((x, y, z))

    head_rot = Matrix.Rotation(math.radians(-12.0 * side_sign), 4, "Y") @ Matrix.Rotation(
        math.radians(10.0 * side_sign), 4, "Z"
    )
    bmesh.ops.transform(
        head_bm,
        matrix=Matrix.Translation(Vector((side_sign * (EARBUD_CENTER_X - 0.0006), 0.0002, 0.0376)))
        @ head_rot,
        verts=head_bm.verts,
    )

    # 3. Acoustic nozzle + silicone ear tip (material index 1)
    tip_bm = bmesh.new()
    # Build along +Z then orient inward (-X * side_sign) and slightly forward (-Y)
    tip_profile = [
        (0.0000, 0.0022),  # Base inside head
        (0.0025, 0.0024),  # Nozzle neck
        (0.0030, 0.0042),  # Silicone umbrella skirt
        (0.0046, 0.0049),  # Max dome width
        (0.0062, 0.0040),  # Dome taper
        (0.0072, 0.0024),  # Front tip rim
        (0.0073, 0.0014),  # Bore lip
        (0.0055, 0.0013),  # Acoustic bore recess
    ]
    tip_rings = []
    for tz, trad in tip_profile:
        pts = rounded_rect_ring(rx=trad, ry=trad * 0.94, z=tz, p=2.0, segments=28)
        tip_rings.append((pts, True))
    loft_closed_profile(tip_bm, tip_rings, cap_start=True, cap_end=True)

    aim_dir = Vector((-side_sign * 0.92, -0.36, 0.14)).normalized()
    tip_rot = aim_dir.to_track_quat("Z", "Y").to_matrix().to_4x4()
    tip_origin = Vector((side_sign * (EARBUD_CENTER_X - 0.0036), -0.0006, 0.0376))
    bmesh.ops.transform(
        tip_bm,
        matrix=Matrix.Translation(tip_origin) @ tip_rot,
        verts=tip_bm.verts,
    )
    for f in tip_bm.faces:
        f.material_index = 1

    # Merge head_bm and tip_bm into main bm
    tmp_mesh_head = bpy.data.meshes.new("_tmp_head")
    head_bm.to_mesh(tmp_mesh_head)
    head_bm.free()
    bm.from_mesh(tmp_mesh_head)
    bpy.data.meshes.remove(tmp_mesh_head)

    tmp_mesh_tip = bpy.data.meshes.new("_tmp_tip")
    tip_bm.to_mesh(tmp_mesh_tip)
    tip_bm.free()
    bm.from_mesh(tmp_mesh_tip)
    bpy.data.meshes.remove(tmp_mesh_tip)

    return create_mesh_object(name, bm, col, [mat_body, mat_tip], smooth=True)


# ---------------------------------------------------------------------------
# Studio & Rendering Setup
# ---------------------------------------------------------------------------
def build_studio_and_camera(
    col_studio: bpy.types.Collection,
    col_cameras: bpy.types.Collection,
    mat_floor: bpy.types.Material,
) -> bpy.types.Object:
    # Dark neutral matte studio floor
    fbm = bmesh.new()
    bmesh.ops.create_grid(fbm, x_segments=1, y_segments=1, size=0.6)
    floor = create_mesh_object("Studio_Floor", fbm, col_studio, [mat_floor], smooth=False)
    floor.location = Vector((0.0, 0.0, 0.0))

    target = Vector((0.0, 0.005, 0.030))

    # 3-point neutral clay-reading lighting (calibrated for dark studio floor)
    lights_spec = [
        ("Light_Key", Vector((-0.24, -0.24, 0.30)), (0.28, 0.20), 0.50, 90.0),
        ("Light_Fill", Vector((0.30, -0.20, 0.16)), (0.38, 0.26), 0.16, 110.0),
        ("Light_Rim", Vector((-0.06, 0.30, 0.25)), (0.30, 0.10), 0.60, 80.0),
    ]
    for lname, lpos, (sx, sy), energy, spread_deg in lights_spec:
        ldata = bpy.data.lights.new(name=lname, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = energy
        ldata.spread = math.radians(spread_deg)
        ldata.color = (1.0, 1.0, 1.0)
        lobj = bpy.data.objects.new(name=lname, object_data=ldata)
        link_to_collection(lobj, col_studio)
        lobj.location = lpos
        lobj.rotation_euler = (target - lpos).to_track_quat("-Z", "Y").to_euler()

    # Main 3/4 Camera (generous framing margin)
    cdata = bpy.data.cameras.new(name="Camera_Main_3Q")
    cdata.lens = 85.0
    cdata.sensor_width = 36.0
    cdata.clip_start = 0.005
    cdata.clip_end = 50.0
    cobj = bpy.data.objects.new(name="Camera_Main_3Q", object_data=cdata)
    link_to_collection(cobj, col_cameras)
    cam_pos = Vector((0.198, -0.342, 0.202))
    cobj.location = cam_pos
    cobj.rotation_euler = (target - cam_pos).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cobj
    return cobj


def configure_render(scene: bpy.types.Scene) -> str:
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
        for d in cp.devices:
            d.use = d.type == "METAL"
        if metal_devices:
            scene.cycles.device = "GPU"
            device_used = f"METAL ({', '.join(d.name for d in metal_devices)})"
        else:
            scene.cycles.device = "CPU"
    else:
        scene.cycles.device = "CPU"

    scene.cycles.samples = CYCLES_SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2

    scene.render.resolution_x = RENDER_RES_X
    scene.render.resolution_y = RENDER_RES_Y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    return device_used


def main() -> None:
    t0 = time.perf_counter()

    base_dir = Path(__file__).resolve().parent.parent
    blend_path = base_dir / "Blender" / f"NOVA_ONE_Greybox_{VERSION}.blend"
    png_path = base_dir / "Renders" / f"NOVA_ONE_Greybox_{VERSION}.png"

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    # Collections
    root_col = scene.collection
    col_case = get_or_create_collection("PRODUCT_CASE", root_col)
    col_earbuds = get_or_create_collection("PRODUCT_EARBUDS", root_col)
    col_studio = get_or_create_collection("STUDIO", root_col)
    col_cameras = get_or_create_collection("CAMERAS", root_col)

    # Neutral grey materials (no Silver/Graphite LookDev yet)
    mat_case_outer = make_grey_material("Greybox_Case_Outer", (0.20, 0.20, 0.21), 0.42)
    mat_case_interior = make_grey_material("Greybox_Case_Interior", (0.06, 0.06, 0.065), 0.58)
    mat_case_hinge = make_grey_material("Greybox_Case_Hinge", (0.13, 0.13, 0.14), 0.44)
    mat_earbud_body = make_grey_material("Greybox_Earbud_Body", (0.58, 0.58, 0.60), 0.34)
    mat_earbud_tip = make_grey_material("Greybox_Earbud_Tip", (0.14, 0.14, 0.15), 0.68)
    mat_floor = make_grey_material("Greybox_Studio_Floor", (0.014, 0.014, 0.016), 0.78)

    # Dark neutral world
    world = bpy.data.worlds.new(name="DarkNeutralWorld")
    if world.node_tree is None:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs["Color"].default_value = (0.008, 0.008, 0.010, 1.0)
        bg.inputs["Strength"].default_value = 0.35
    scene.world = world

    # Case objects
    build_case_base(col_case, mat_case_outer)
    build_case_lid(col_case, mat_case_outer)
    build_case_hinge(col_case, mat_case_hinge)
    build_front_notch(col_case, mat_case_interior)
    build_interior_deck(col_case, mat_case_interior)
    build_interior_cradle("NOVA_Interior_Left", -EARBUD_CENTER_X, col_case, mat_case_interior)
    build_interior_cradle("NOVA_Interior_Right", EARBUD_CENTER_X, col_case, mat_case_interior)

    # Earbuds
    build_earbud("NOVA_Earbud_Left", -1.0, col_earbuds, mat_earbud_body, mat_earbud_tip)
    build_earbud("NOVA_Earbud_Right", 1.0, col_earbuds, mat_earbud_body, mat_earbud_tip)

    # Studio & camera
    build_studio_and_camera(col_studio, col_cameras, mat_floor)

    # Render setup
    device_used = configure_render(scene)
    t_setup = time.perf_counter() - t0

    # Save .blend
    t1 = time.perf_counter()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    t_save = time.perf_counter() - t1

    # Render PNG
    t2 = time.perf_counter()
    scene.render.filepath = str(png_path)
    bpy.ops.render.render(write_still=True)
    t_render = time.perf_counter() - t2

    t_total = time.perf_counter() - t0
    peak_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024.0 * 1024.0)

    # Scene stats
    bpy.context.view_layer.update()
    total_polys = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("=== NOVA ONE GREYBOX REPORT ===")
    print(f"VERSION: {VERSION}")
    print(f"BLEND_PATH: {blend_path}")
    print(f"PNG_PATH: {png_path}")
    print(f"ENGINE: {scene.render.engine}")
    print(f"DEVICE: {device_used}")
    print(f"RESOLUTION: {RENDER_RES_X}x{RENDER_RES_Y} @ {CYCLES_SAMPLES} samples")
    print(f"TOTAL_POLYGONS: {total_polys}")
    for col in root_col.children:
        print(f"COLLECTION [{col.name}]: {[o.name for o in col.objects]}")
    for obj in bpy.data.objects:
        if obj.name.startswith("NOVA_"):
            dims = obj.dimensions
            print(
                f"OBJ {obj.name}: dims_mm=({dims.x*1000:.1f}, {dims.y*1000:.1f}, {dims.z*1000:.1f}) "
                f"polys={len(obj.data.polygons) if obj.type == 'MESH' else 0}"
            )
    print(f"TIME_SETUP_S: {t_setup:.3f}")
    print(f"TIME_SAVE_S: {t_save:.3f}")
    print(f"TIME_RENDER_S: {t_render:.3f}")
    print(f"TIME_TOTAL_S: {t_total:.3f}")
    print(f"PEAK_RSS_MB: {peak_rss_mb:.2f}")


if __name__ == "__main__":
    main()
