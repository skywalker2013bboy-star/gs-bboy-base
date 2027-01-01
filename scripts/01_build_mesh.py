"""Phase 1 (v2): Build GS Bboy Base Character Mesh (CC0 Blender Studio stylized body + smooth blank sneaker-like feet + sphere head + crisp V1 Line + V2 Dots with 12 shape keys)."""
import bpy, bmesh, math, json
from mathutils import Vector

ROOT = "/workspace/characters/gs-bboy"
WIP = ROOT + "/wip"
BUNDLE = "/workspace/characters/blue-scarf-stickman/wip-hands/base-bundle/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

with bpy.data.libraries.load(BUNDLE, link=False) as (df, dt):
    dt.objects = ["GEO-body_male_stylized"]

body = dt.objects[0]
body.name = "GS_Bboy_Body"
scene.collection.objects.link(body)
body.modifiers.clear()
if body.animation_data:
    body.animation_data_clear()
body.location = (0, 0, 0)
body.rotation_euler = (0, 0, 0)
body.scale = (1, 1, 1)

HEAD_FS = {44, 37, 28, 27, 29, 45, 47, 48, 46, 49}
NECK_FS = {6}
TORSO_FS = {259, 258, 260}
UPPER_ARM_FS = {263}
FOREARM_FS = {262}
PALM_FS = {273}
THUMB_FS = {359, 285, 284}
INDEX_FS = {278, 283, 282}
MIDDLE_FS = {277, 279, 272}
RING_FS = {280, 274, 275}
PINKY_FS = {281, 286, 276}
HAND_FS = PALM_FS | THUMB_FS | INDEX_FS | MIDDLE_FS | RING_FS | PINKY_FS
THIGH_FS = {256}
CALF_FS = {257, 288}
FOOT_FS = {316, 317, 318, 319, 320, 321, 322}
TOE_FS = {318, 319, 320, 321, 322}

mesh = body.data
fs_attr = mesh.attributes.get(".sculpt_face_set")
vert_fs = [set() for _ in range(len(mesh.vertices))]
poly_fs = []
for p in mesh.polygons:
    fid = int(fs_attr.data[p.index].value) if fs_attr else 0
    poly_fs.append(fid)
    for vi in p.vertices:
        vert_fs[vi].add(fid)

wrist_verts_L = [mesh.vertices[i].co.copy() for i in range(len(mesh.vertices))
                 if (262 in vert_fs[i] and 273 in vert_fs[i] and mesh.vertices[i].co.x > 0)]
wrist_L_orig = sum(wrist_verts_L, Vector()) / len(wrist_verts_L)
shoulder_verts_L = [mesh.vertices[i].co.copy() for i in range(len(mesh.vertices))
                    if (260 in vert_fs[i] and 263 in vert_fs[i] and mesh.vertices[i].co.x > 0)]
shoulder_L_orig = sum(shoulder_verts_L, Vector()) / len(shoulder_verts_L)
elbow_verts_L = [mesh.vertices[i].co.copy() for i in range(len(mesh.vertices))
                 if (263 in vert_fs[i] and 262 in vert_fs[i] and mesh.vertices[i].co.x > 0)]
elbow_L_orig = sum(elbow_verts_L, Vector()) / len(elbow_verts_L)

def project_point_to_segment(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-8)))
    return a + ab * t, t

Z_SCALE = 0.805
new_cos = [v.co.copy() for v in mesh.vertices]

for i, co in enumerate(new_cos):
    fset = vert_fs[i]
    p = co.copy()
    sx = 1.0 if p.x >= 0 else -1.0

    # 1) Slim stylized arms
    if (fset & UPPER_ARM_FS) and not (fset & TORSO_FS):
        s_pt = Vector((sx * shoulder_L_orig.x, shoulder_L_orig.y, shoulder_L_orig.z))
        e_pt = Vector((sx * elbow_L_orig.x, elbow_L_orig.y, elbow_L_orig.z))
        proj, t = project_point_to_segment(p, s_pt, e_pt)
        slim = 0.93 - 0.16 * math.sin(min(1.0, t * 1.2) * math.pi * 0.5)
        p = proj + (p - proj) * slim
    elif (fset & FOREARM_FS) and not (fset & HAND_FS):
        e_pt = Vector((sx * elbow_L_orig.x, elbow_L_orig.y, elbow_L_orig.z))
        w_pt = Vector((sx * wrist_L_orig.x, wrist_L_orig.y, wrist_L_orig.z))
        proj, t = project_point_to_segment(p, e_pt, w_pt)
        slim = 0.77 + 0.06 * t
        p = proj + (p - proj) * slim

    # 2) Expressive slender stylized hands (~1.28x)
    if fset & HAND_FS:
        w_pt = Vector((sx * wrist_L_orig.x, wrist_L_orig.y, wrist_L_orig.z))
        rel = p - w_pt
        hand_dir = Vector((sx * 0.18, 0.0, -0.98)).normalized()
        along = rel.dot(hand_dir)
        perp = rel - hand_dir * along
        is_finger = bool(fset & (THUMB_FS | INDEX_FS | MIDDLE_FS | RING_FS | PINKY_FS))
        len_s = 1.32 if is_finger else 1.20
        rad_s = 1.08 if is_finger else 1.14
        p = w_pt + hand_dir * (along * len_s) + perp * rad_s

    # 3) Youth/cartoon torso silhouette
    if (fset & TORSO_FS) and not (fset & UPPER_ARM_FS):
        if 0.85 <= p.z <= 1.25:
            w_fac = math.exp(-((p.z - 1.04) / 0.15) ** 2)
            p.x *= (1.0 + 0.10 * w_fac)
            p.y *= (1.0 + 0.11 * w_fac)
        if p.z > 1.22:
            s_fac = min(1.0, (p.z - 1.22) / 0.18)
            p.x *= (1.0 - 0.08 * s_fac)

    # 4) Sturdy cartoon lower legs
    if fset & CALF_FS:
        calf_fac = max(0.0, min(1.0, (0.48 - p.z) / 0.38))
        leg_cx = sx * 0.095
        p.x = leg_cx + (p.x - leg_cx) * (1.0 + 0.16 * calf_fac)
        p.y *= (1.0 + 0.16 * calf_fac)

    # 5) Smooth subtly sneaker-shaped blank feet (eliminate toe clefts cleanly!)
    if fset & FOOT_FS:
        foot_cx = sx * 0.130
        p.x = foot_cx + (p.x - foot_cx) * 1.14
        p.y = p.y * 1.16 - 0.014
        p.z = max(0.0, p.z * 1.38)  # fuller sneaker-like instep volume
        # For toe region (y < -0.105), project cleanly onto a smooth rounded toe-box envelope!
        if p.y < -0.100:
            # Elliptical sneaker toe box centered at (foot_cx, -0.100)
            dx = (p.x - foot_cx) / 0.056
            dy = (p.y - (-0.100)) / 0.115
            rad = math.sqrt(dx * dx + dy * dy)
            if rad > 0.001:
                # Pull inner toe-cleft vertices outward toward smooth rounded toe-box silhouette
                target_r = min(1.0, max(rad, 0.92 if (fset & TOE_FS) else rad))
                if rad < 0.98 and (fset & TOE_FS):
                    scale_out = (0.70 * target_r + 0.30 * rad) / rad
                    p.x = foot_cx + (p.x - foot_cx) * scale_out
                    p.y = -0.100 + (p.y - (-0.100)) * scale_out
            # Smooth domed toe cap height
            r_box = min(1.0, math.sqrt(((p.x - foot_cx) / 0.058) ** 2 + ((p.y + 0.100) / 0.118) ** 2))
            if p.z > 0.008:
                dome_z = 0.052 * math.sqrt(max(0.05, 1.0 - 0.72 * r_box * r_box))
                p.z = 0.55 * dome_z + 0.45 * p.z

    # 6) Global cartoon scaling
    p.x *= 0.90
    p.y *= 0.92
    p.z *= Z_SCALE

    if (fset & FOOT_FS) and p.z < 0.004:
        p.z = 0.0

    new_cos[i] = p

for i, v in enumerate(mesh.vertices):
    v.co = new_cos[i]

bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()

fs_layer = bm.faces.layers.int.new("orig_fs")
for i, f in enumerate(bm.faces):
    f[fs_layer] = poly_fs[i]

foot_smooth_verts = set()
torso_limb_verts = set()
for f in bm.faces:
    fid = f[fs_layer]
    if fid in (TOE_FS | {317}):
        for v in f.verts:
            foot_smooth_verts.add(v)
    if fid in (TORSO_FS | THIGH_FS | CALF_FS | UPPER_ARM_FS | FOREARM_FS | NECK_FS):
        for v in f.verts:
            torso_limb_verts.add(v)

# Delete individual toe faces (318..322) and cap each foot cleanly into a smooth rounded blank sneaker toe-box!
toe_faces = [f for f in bm.faces if f[fs_layer] in TOE_FS]
bmesh.ops.delete(bm, geom=toe_faces, context='FACES')
bm.edges.ensure_lookup_table()
bm.verts.ensure_lookup_table()

# Close left and right toe openings with smooth rounded 3-ring sneaker toe domes
for sx in (-1.0, 1.0):
    foot_b_edges = [e for e in bm.edges if e.is_boundary and ((e.verts[0].co.x > 0) == (sx > 0)) and e.verts[0].co.z < 0.15]
    if not foot_b_edges:
        continue
    b_verts = list({v for e in foot_b_edges for v in e.verts})
    cx = sum(v.co.x for v in b_verts) / len(b_verts)
    cy = sum(v.co.y for v in b_verts) / len(b_verts)
    cz = sum(v.co.z for v in b_verts) / len(b_verts)
    curr_edges = foot_b_edges
    # Extrude 3 smooth tapering rings forward (-Y) to form a sleek blank sneaker toe box
    for scale_xz, dy, z_drop in [(0.86, -0.024, 0.002), (0.60, -0.044, 0.005), (0.28, -0.056, 0.008)]:
        ext = bmesh.ops.extrude_edge_only(bm, edges=curr_edges)
        nvs = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
        nes = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMEdge) and all(v in nvs for v in g.verts)]
        for v in nvs:
            v.co.x = cx + (v.co.x - cx) * scale_xz
            v.co.y = cy + dy
            v.co.z = max(0.0, cz + (v.co.z - cz) * scale_xz - z_drop)
            if v.co.z < 0.005:
                v.co.z = 0.0
        curr_edges = nes
    tip_v = bm.verts.new(Vector((cx, cy - 0.062, max(0.010, cz * 0.45))))
    for e in curr_edges:
        try:
            bm.faces.new((e.verts[0], e.verts[1], tip_v))
        except ValueError:
            pass

# Smooth the entire foot instep/toe area (keeping flat sole at Z=0)
foot_all_verts = [v for v in bm.verts if v.co.z < 0.085 and v.co.y < -0.03]
sole_vs = {v for v in foot_all_verts if v.co.z < 0.005}
upper_vs = [v for v in foot_all_verts if v not in sole_vs]
for _ in range(8):
    bmesh.ops.smooth_vert(bm, verts=upper_vs, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
for v in sole_vs:
    v.co.z = 0.0

# Smooth torso & limbs into clean sleek cartoon surface
for _ in range(6):
    bmesh.ops.smooth_vert(bm, verts=list(torso_limb_verts), factor=0.45, use_axis_x=True, use_axis_y=True, use_axis_z=True)

# Delete head faces + top neck above Z=1.20
del_faces = [f for f in bm.faces if f[fs_layer] in HEAD_FS or (f[fs_layer] in NECK_FS and f.calc_center_median().z > 1.205)]
bmesh.ops.delete(bm, geom=del_faces, context='FACES')

bm.edges.ensure_lookup_table()
b_edges = [e for e in bm.edges if e.is_boundary]
if b_edges:
    b_verts = list({v for e in b_edges for v in e.verts})
    c = sum((v.co for v in b_verts), Vector()) / len(b_verts)
    cap_v = bm.verts.new(Vector((c.x, c.y, c.z + 0.025)))
    for e in b_edges:
        try:
            bm.faces.new((e.verts[0], e.verts[1], cap_v))
        except ValueError:
            pass

bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

# Extract transformed landmarks
lm = {}
for f in bm.faces:
    fid = f[fs_layer]
    c = f.calc_center_median()
    side = "L" if c.x > 0.002 else ("R" if c.x < -0.002 else "C")
    lm.setdefault(f"{fid}_{side}", []).append(c.copy())

landmarks = {}
for k, pts in lm.items():
    avg = sum(pts, Vector()) / len(pts)
    landmarks[k] = {
        "avg": [avg.x, avg.y, avg.z],
        "min": [min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)],
        "max": [max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)],
        "n": len(pts),
    }

bm.to_mesh(mesh)
bm.free()
for p in mesh.polygons:
    p.use_smooth = True

# ------------------------------------------------------------------ 3. Sphere Head (with clean neck clearance)
HEAD_CENTER = Vector((0.0, -0.012, 1.370))
HEAD_RADIUS = 0.215

bpy.ops.mesh.primitive_cube_add(size=1.0, location=HEAD_CENTER)
head = bpy.context.active_object
head.name = "GS_Bboy_Head"
sub = head.modifiers.new("Subdiv", 'SUBSURF')
sub.levels = 4
sub.render_levels = 4
cast = head.modifiers.new("ToSphere", 'CAST')
cast.cast_type = 'SPHERE'
cast.factor = 1.0
cast.radius = HEAD_RADIUS
cast.use_radius_as_size = True

dg = bpy.context.evaluated_depsgraph_get()
head_mesh = bpy.data.meshes.new_from_object(head.evaluated_get(dg), depsgraph=dg)
old_m = head.data
head.modifiers.clear()
head.data = head_mesh
bpy.data.meshes.remove(old_m)

for v in head.data.vertices:
    v.co = v.co.normalized() * HEAD_RADIUS
for p in head.data.polygons:
    p.use_smooth = True

bpy.context.view_layer.objects.active = head
head.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
head.select_set(False)

def sphere_pt(az_deg, el_deg, r_offset=0.0015):
    az = math.radians(az_deg)
    el = math.radians(el_deg)
    r = HEAD_RADIUS + r_offset
    x = r * math.cos(el) * math.sin(az)
    y = -r * math.cos(el) * math.cos(az)
    z = r * math.sin(el)
    return HEAD_CENTER + Vector((x, y, z))

# ------------------------------------------------------------------ 4. V1 Face: Single Crisp Clean Horizontal Line (NO expressions)
def build_v1_line():
    bm_l = bmesh.new()
    NU = 64
    NV = 6
    AZ_SPAN = 42.0
    EL_CENTER = -3.8
    HALF_H = 1.35
    FRONT_OFF = 0.0014
    BACK_OFF = -0.0018

    front_grid, back_grid = [], []
    for iu in range(NU + 1):
        u = (iu / NU) * 2.0 - 1.0
        az = u * AZ_SPAN
        tip = max(0.0, (abs(u) - 0.90) / 0.10)
        h_scale = math.sqrt(max(0.04, 1.0 - tip * tip))
        row_f, row_b = [], []
        for iv in range(NV + 1):
            v = (iv / NV) * 2.0 - 1.0
            el = EL_CENTER + v * HALF_H * h_scale
            r_extra = FRONT_OFF * (0.88 + 0.12 * math.cos(v * math.pi * 0.5))
            row_f.append(bm_l.verts.new(sphere_pt(az, el, r_extra)))
            row_b.append(bm_l.verts.new(sphere_pt(az, el, BACK_OFF)))
        front_grid.append(row_f)
        back_grid.append(row_b)

    for iu in range(NU):
        for iv in range(NV):
            bm_l.faces.new((front_grid[iu][iv], front_grid[iu+1][iv], front_grid[iu+1][iv+1], front_grid[iu][iv+1]))
    for iu in range(NU):
        bm_l.faces.new((back_grid[iu][0], back_grid[iu+1][0], front_grid[iu+1][0], front_grid[iu][0]))
        bm_l.faces.new((front_grid[iu][NV], front_grid[iu+1][NV], back_grid[iu+1][NV], back_grid[iu][NV]))
    for iv in range(NV):
        bm_l.faces.new((front_grid[0][iv], front_grid[0][iv+1], back_grid[0][iv+1], back_grid[0][iv]))
        bm_l.faces.new((back_grid[NU][iv], back_grid[NU][iv+1], front_grid[NU][iv+1], front_grid[NU][iv]))

    bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces[:])
    m = bpy.data.meshes.new("Face_V1_Line_Mesh")
    bm_l.to_mesh(m)
    bm_l.free()
    for p in m.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("Face_V1_Line", m)
    scene.collection.objects.link(ob)
    return ob

face_v1 = build_v1_line()

# ------------------------------------------------------------------ 5. V2 Face: Minimalist Crisp Dot Eyes + 12 Shape Keys
V2_EXPRESSIONS = [
    "Neutral", "Happy", "Blink", "Focused", "Surprised", "Sad",
    "Angry", "Wink", "Cool", "Dizzy", "Excited", "Confused",
]

def eval_eye_patch(u, v, side, patch_idx, expr):
    az0 = side * 18.0
    el0 = -3.8
    xd = u * math.sqrt(max(0.0, 1.0 - 0.5 * v * v))
    yd = v * math.sqrt(max(0.0, 1.0 - 0.5 * u * u))

    rx, ry = 3.5, 6.5
    rot = 0.0
    d_az, d_el = 0.0, 0.0
    r_ex = 0.0 if patch_idx == 0 else -0.0003

    if expr == "Neutral":
        pass
    elif expr == "Happy":
        t = u
        tip = max(0.0, (abs(t) - 0.86) / 0.14)
        thick = 1.45 * math.sqrt(max(0.08, 1.0 - tip * tip))
        if patch_idx == 1: thick *= 0.84
        arc_x = t * 7.0
        arc_y = 4.4 * (1.0 - t * t) - 1.5
        dy_dx = (-8.8 * t) / 7.0
        inv_len = 1.0 / math.sqrt(1.0 + dy_dx * dy_dx)
        nx, ny = -dy_dx * inv_len, inv_len
        return az0 + arc_x + nx * v * thick, el0 + 1.2 + arc_y + ny * v * thick, r_ex
    elif expr == "Blink":
        rx, ry, d_el = 6.5, 1.15, -0.8
    elif expr == "Focused":
        rx, ry, rot, d_el = 5.0, 3.3, side * math.radians(16.0), -0.5
    elif expr == "Surprised":
        rx, ry, d_el = 5.4, 8.0, 1.4
    elif expr == "Sad":
        rx, ry, rot, d_el = 4.8, 3.5, -side * math.radians(22.0), -1.8
    elif expr == "Angry":
        rx, ry, rot, d_el = 5.8, 2.5, side * math.radians(26.0), -0.8
    elif expr == "Wink":
        if side > 0:
            t = u
            tip = max(0.0, (abs(t) - 0.86) / 0.14)
            thick = 1.35 * math.sqrt(max(0.08, 1.0 - tip * tip))
            if patch_idx == 1: thick *= 0.84
            return az0 + t * 6.5, el0 - 0.2 + 1.9 * (1.0 - t * t) + v * thick, r_ex
        else:
            rx, ry, d_el = 3.7, 6.8, 0.5
    elif expr == "Cool":
        rx, ry = 5.5, 4.3
        yd_cool = yd if yd < 0.0 else yd * 0.16
        if patch_idx == 1: rx *= 0.88; ry *= 0.88
        return az0 + xd * rx, el0 - 0.6 + yd_cool * ry, r_ex
    elif expr == "Dizzy":
        ang = math.radians(45.0) if patch_idx == 0 else math.radians(-45.0)
        t = u
        tip = max(0.0, (abs(t) - 0.88) / 0.12)
        thick = 1.25 * math.sqrt(max(0.10, 1.0 - tip * tip))
        lx, ly = t * 6.6, v * thick
        return az0 + (lx * math.cos(ang) - ly * math.sin(ang)), el0 + (lx * math.sin(ang) + ly * math.cos(ang)), (0.0 if patch_idx == 0 else 0.00015)
    elif expr == "Excited":
        rx, ry, d_el = 4.5, 8.8, 1.6
    elif expr == "Confused":
        if side < 0:
            rx, ry, d_el = 4.6, 7.6, 2.0
        else:
            rx, ry, d_el, rot = 4.4, 3.2, -1.6, math.radians(-14.0)

    if patch_idx == 1:
        rx *= 0.88; ry *= 0.88
    lx, ly = xd * rx, yd * ry
    return az0 + d_az + (lx * math.cos(rot) - ly * math.sin(rot)), el0 + d_el + (lx * math.sin(rot) + ly * math.cos(rot)), r_ex

def build_v2_dots():
    bm_e = bmesh.new()
    NU, NV = 24, 10
    FRONT_OFF = 0.0015
    BACK_OFF = -0.0018
    vert_meta = []

    for side in (-1, 1):
        for patch_idx in (0, 1):
            f_grid, b_grid = [], []
            for iu in range(NU + 1):
                u = (iu / NU) * 2.0 - 1.0
                row_f, row_b = [], []
                for iv in range(NV + 1):
                    v = (iv / NV) * 2.0 - 1.0
                    az, el, r_ex = eval_eye_patch(u, v, side, patch_idx, "Neutral")
                    row_f.append(bm_e.verts.new(sphere_pt(az, el, FRONT_OFF + r_ex)))
                    vert_meta.append((u, v, side, patch_idx, True))
                    row_b.append(bm_e.verts.new(sphere_pt(az, el, BACK_OFF)))
                    vert_meta.append((u, v, side, patch_idx, False))
                f_grid.append(row_f)
                b_grid.append(row_b)

            for iu in range(NU):
                for iv in range(NV):
                    bm_e.faces.new((f_grid[iu][iv], f_grid[iu+1][iv], f_grid[iu+1][iv+1], f_grid[iu][iv+1]))
            for iu in range(NU):
                bm_e.faces.new((b_grid[iu][0], b_grid[iu+1][0], f_grid[iu+1][0], f_grid[iu][0]))
                bm_e.faces.new((f_grid[iu][NV], f_grid[iu+1][NV], b_grid[iu+1][NV], b_grid[iu][NV]))
            for iv in range(NV):
                bm_e.faces.new((f_grid[0][iv], f_grid[0][iv+1], b_grid[0][iv+1], b_grid[0][iv]))
                bm_e.faces.new((b_grid[NU][iv], b_grid[NU][iv+1], f_grid[NU][iv+1], f_grid[NU][iv]))

    bmesh.ops.recalc_face_normals(bm_e, faces=bm_e.faces[:])
    m = bpy.data.meshes.new("Face_V2_Dots_Mesh")
    bm_e.to_mesh(m)
    bm_e.free()
    for p in m.polygons:
        p.use_smooth = True

    ob = bpy.data.objects.new("Face_V2_Dots", m)
    scene.collection.objects.link(ob)
    ob.shape_key_add(name="Basis", from_mix=False)
    for expr in V2_EXPRESSIONS[1:]:
        sk = ob.shape_key_add(name=expr, from_mix=False)
        for vi, (u, v, side, patch_idx, is_front) in enumerate(vert_meta):
            az, el, r_ex = eval_eye_patch(u, v, side, patch_idx, expr)
            sk.data[vi].co = sphere_pt(az, el, (FRONT_OFF + r_ex) if is_front else BACK_OFF)
        sk.value = 0.0
    return ob

face_v2 = build_v2_dots()

meta = {
    "head_center": [HEAD_CENTER.x, HEAD_CENTER.y, HEAD_CENTER.z],
    "head_radius": HEAD_RADIUS,
    "landmarks": landmarks,
}
with open(WIP + "/landmarks.json", "w") as f:
    json.dump(meta, f, indent=2)

bpy.ops.wm.save_as_mainfile(filepath=WIP + "/01_mesh.blend")
print(f"PHASE 1 v2 SAVED: Body={len(body.data.polygons)}p Head={len(head.data.polygons)}p V1={len(face_v1.data.polygons)}p V2={len(face_v2.data.polygons)}p")
