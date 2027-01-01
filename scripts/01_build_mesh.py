"""Phase 1 (Stylized 2D-in-3D Redo): Production-quality seamless all-quad subdivision cartoon body (no human anatomy!) + stylized cartoon hands + chunky blank sneaker feet + sphere head + V1 Line + V2 Dots (12 shape keys)."""
import bpy, bmesh, math, json
from mathutils import Vector, Matrix

ROOT = "/workspace/characters/gs-bboy"
WIP = ROOT + "/wip"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ------------------------------------------------------------------ 1. Build Seamless All-Quad Stylized Cartoon Body Cage
# Proportions matched directly to Johnny's reference drawing:
# - Total height ~ 1.52 m, Sphere Head R = 0.215 m (diameter 0.43 m -> ~3.5 heads tall)
# - Boxy-soft rounded-capsule torso (no pecs/chest/waist anatomy)
# - Even-width soft cartoon tube arms (R ~ 0.041 m)
# - Cartoon-proportioned stylized hands (~0.138 m = head_width / 3, smooth palm + 5 slender separated fingers, no knuckles)
# - Baggy-pant-like soft tube legs (R ~ 0.072 -> 0.062 m)
# - Chunky rounded cartoon sneaker-blob blank feet grounded flat at Z = 0.0

bm = bmesh.new()

def make_ring(pts):
    """Create a closed loop of vertices and return list of BMVerts."""
    return [bm.verts.new(Vector(p)) for p in pts]

def bridge_rings(r1, r2):
    """Connect two equal-length rings with quad faces."""
    n = len(r1)
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new((r1[i], r1[j], r2[j], r2[i])))
    return faces

def rounded_rect_ring(cx, cy, z, rx, ry, n_per_quadrant=2):
    """8-vertex rounded rectangle ring (CCW looking from +Z, starting at front-center-right)."""
    # 8 evenly placed points around a superellipse (power 2.6 -> soft boxy cartoon tee silhouette!)
    pts = []
    for i in range(8):
        # Angles chosen so vertices sit cleanly for front/back/left/right branching:
        # 0: front-right, 1: right-front, 2: right-back, 3: back-right, 4: back-left, 5: left-back, 6: left-front, 7: front-left
        ang = math.radians(-67.5 + i * 45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        # Superellipse exponent 0.72 gives soft boxy cartoon corners!
        sx = math.copysign(abs(ca) ** 0.72, ca)
        sy = math.copysign(abs(sa) ** 0.72, sa)
        pts.append((cx + rx * sx, cy + ry * sy, z))
    return make_ring(pts)

# Torso vertical rings (8 verts each: clean boxy-soft cartoon capsule!)
# Indices on each 8-vert ring:
#   idx 0: (+X, -Y) front-right-side -> Left side is +X, Right side is -X!
#   Wait: let's check angle -67.5 deg: cos > 0 (+X = Left), sin < 0 (-Y = Front)!
#   idx 0: (-67.5 deg) -> (+X, -Y) front-left
#   idx 1: (-22.5 deg) -> (+X, -Y) left-front  __ Left (+X) side face = edge (1, 2)
#   idx 2: (+22.5 deg) -> (+X, +Y) left-back   /
#   idx 3: (+67.5 deg) -> (+X, +Y) back-left
#   idx 4: (+112.5 deg)-> (-X, +Y) back-right
#   idx 5: (+157.5 deg)-> (-X, +Y) right-back  __ Right (-X) side face = edge (5, 6)
#   idx 6: (+202.5 deg)-> (-X, -Y) right-front /
#   idx 7: (+247.5 deg)-> (-X, -Y) front-right

torso_specs = [
    # (z, rx, ry) — clean boxy cartoon tee silhouette, zero chest/pec bulges!
    (0.64, 0.148, 0.098),  # 0: pelvis bottom
    (0.71, 0.152, 0.102),  # 1: hip
    (0.80, 0.148, 0.100),  # 2: lower torso
    (0.90, 0.146, 0.099),  # 3: mid torso
    (0.96, 0.145, 0.098),  # 4: lower shoulder (armpit level)
    (1.05, 0.150, 0.098),  # 5: upper shoulder (clean boxy cartoon shoulder)
    (1.09, 0.132, 0.088),  # 6: rounded shoulder top
    (1.11, 0.062, 0.058),  # 7: neck base
    (1.16, 0.056, 0.054),  # 8: neck top (tucks cleanly into sphere head!)
]

t_rings = [rounded_rect_ring(0.0, 0.0, z, rx, ry) for (z, rx, ry) in torso_specs]
for k in range(len(t_rings) - 1):
    bridge_rings(t_rings[k], t_rings[k + 1])

# Cap top of neck cleanly with 2 quads (inside sphere head)
r_top = t_rings[-1]
# 8-vert ring -> clean grid cap: (0,1,2,3) & (4,5,6,7) bridged via center verts
c_front = bm.verts.new(Vector((0.0, -0.02, 1.175)))
c_back  = bm.verts.new(Vector((0.0,  0.02, 1.175)))
bm.faces.new((r_top[7], r_top[0], c_front, r_top[6]))
bm.faces.new((r_top[0], r_top[1], r_top[2], c_front))
bm.faces.new((c_front, r_top[2], r_top[3], c_back))
bm.faces.new((r_top[6], c_front, c_back, r_top[5]))
bm.faces.new((c_back, r_top[3], r_top[4], r_top[5]))

# Clean all-quad crotch bridge leaving two 6-sided leg loops
r_bot = t_rings[0]
cf_L = bm.verts.new(Vector(( 0.018, -0.065, 0.620)))
cf_R = bm.verts.new(Vector((-0.018, -0.065, 0.620)))
cb_L = bm.verts.new(Vector(( 0.018,  0.065, 0.620)))
cb_R = bm.verts.new(Vector((-0.018,  0.065, 0.620)))
bm.faces.new((r_bot[7], r_bot[0], cf_L, cf_R))
bm.faces.new((cf_R, cf_L, cb_L, cb_R))
bm.faces.new((cb_R, cb_L, r_bot[3], r_bot[4]))

leg_loop_L = [r_bot[0], r_bot[1], r_bot[2], r_bot[3], cb_L, cf_L]
leg_loop_R = [r_bot[7], cf_R, cb_R, r_bot[4], r_bot[5], r_bot[6]]

def build_leg_and_foot(start_ring, sx):
    """Build baggy-pant-like soft cartoon tube leg + chunky rounded sneaker-blob blank foot (100% ALL QUADS!)."""
    # Leg rings from hip (Z=0.58) down to ankle (Z=0.095), 6 verts per ring
    # Extra joint loops around hip & knee for buttery-smooth breaking deformation!
    leg_specs = [
        # (z, cx, cy, rx, ry) — wide baggy-pant-like soft cartoon tubes!
        (0.57, sx * 0.090, 0.000, 0.084, 0.084),  # upper thigh (baggy soft tube)
        (0.47, sx * 0.094, 0.000, 0.082, 0.082),  # mid thigh
        (0.40, sx * 0.096, -0.004, 0.080, 0.080), # above knee
        (0.35, sx * 0.097, -0.006, 0.079, 0.079), # knee center
        (0.30, sx * 0.098, -0.002, 0.078, 0.078), # below knee
        (0.20, sx * 0.100, 0.002, 0.076, 0.076),  # calf (baggy soft tube, minimal taper)
        (0.11, sx * 0.101, 0.004, 0.072, 0.072),  # ankle cuff
    ]
    # Note ring vertex order around leg:
    # For Left (+1): 0=front-outer(-60°), 1=outer-front(-15°), 2=outer-back(+15°), 3=back-outer(+60°), 4=back-inner(+135°), 5=front-inner(-135°)
    # Wait: let's match start_ring's actual angles so there's ZERO twist!
    center_0 = sum((v.co for v in start_ring), Vector()) / len(start_ring)
    angles = [math.atan2(v.co.y - center_0.y, v.co.x - center_0.x) for v in start_ring]

    prev = start_ring
    for (z, cx, cy, rx, ry) in leg_specs:
        pts = [(cx + rx * math.cos(a), cy + ry * math.sin(a), z) for a in angles]
        nxt = make_ring(pts)
        bridge_rings(prev, nxt)
        prev = nxt

    # Chunky rounded cartoon sneaker-blob blank foot! (flat sole at Z = 0.0, rounded toe extending forward -Y)
    # 3 foot rings descending from ankle to sole, shifting forward (-Y) and widening slightly into chunky sneaker shape!
    foot_cx = sx * 0.105
    foot_specs = [
        # (z, y_front, y_back, half_w)
        (0.082, -0.120, 0.084, 0.072),  # chunky sneaker collar / instep
        (0.046, -0.188, 0.094, 0.076),  # chunky rounded cartoon sneaker body
        (0.014, -0.194, 0.092, 0.074),  # sole bevel edge
        (0.000, -0.176, 0.082, 0.064),  # flat grounded sole outer rim
    ]
    for (z, yf, yb, hw) in foot_specs:
        ymid = 0.5 * (yf + yb)
        ry_f = 0.5 * (yb - yf)
        pts = []
        for a in angles:
            ca, sa = math.cos(a), math.sin(a)
            # Slightly boxy-rounded sneaker silhouette (superellipse)
            px = foot_cx + hw * math.copysign(abs(ca) ** 0.80, ca)
            py = ymid + ry_f * math.copysign(abs(sa) ** 0.80, sa)
            pts.append((px, py, z))
        nxt = make_ring(pts)
        bridge_rings(prev, nxt)
        prev = nxt

    # Clean all-quad sole cap at Z = 0.0 (6-vert ring -> 2 quads!)
    # prev has 6 verts: (0,1,2,3,4,5) -> quads (0,1,2,5) & (2,3,4,5)
    bm.faces.new((prev[0], prev[1], prev[2], prev[5]))
    bm.faces.new((prev[2], prev[3], prev[4], prev[5]))

build_leg_and_foot(leg_loop_L,  1.0)
build_leg_and_foot(leg_loop_R, -1.0)

# ------------------------------------------------------------------ 2. Seamless Cartoon Arms + Stylized 5-Finger Cartoon Hands
# On torso: shoulder side quad is between t_rings[4] (Z=0.96) and t_rings[5] (Z=1.04):
# Left (+X) side face uses t_rings[4][1], t_rings[4][2], t_rings[5][2], t_rings[5][1].
# Right (-X) side face uses t_rings[4][5], t_rings[4][6], t_rings[5][6], t_rings[5][5].
# Let's delete those two side quads and extrude clean 4->8-sided? Even simpler: subdivide that shoulder socket cleanly into an 8-vert loop or extrude 4-sided?
# Wait: a 4-sided tube under Subsurf 2 is a 16-sided smooth round cylinder! Even better, let's check:
# If we delete the 2 adjacent side quads or inset the shoulder quad:
# Wait: an 8-vert arm tube is WAY better for connecting a 5-finger cartoon hand!
# How do we get an 8-vert arm socket from the torso cleanly?
# Take the 2 vertical side quads between t_rings[3] (0.90), t_rings[4] (0.96), t_rings[5] (1.04):
# That's 6 boundary verts, OR inset the single quad (4 verts) -> wait, 6 verts around an arm -> 24 segments after Subsurf 2!
# Even better: let's build the arms as clean 8-vert tubes starting right inside the rounded shoulder (seamless smooth junction!) OR branch cleanly from a 6-vert shoulder socket (t_rings[3..5])!
# Let's check: branching from t_rings[3..5] (6 verts: 3 front-side, 3 back-side) is 100% seamless ALL-QUAD!
# Let's find the two side faces on Left (+X: verts 1,2 on rings 3,4,5) and Right (-X: verts 5,6 on rings 3,4,5) and delete them!

def find_face_by_verts(vset):
    for f in bm.faces:
        if set(f.verts) == vset:
            return f
    return None

def build_arm_and_hand(sx):
    """Build even-width soft cartoon tube arm + cartoon-proportioned 5-finger stylized hand (head_width/3 ~ 0.138m, NO knuckles!)."""
    if sx > 0:
        # Left (+X) side faces between rings 3-4 and 4-5 (indices 1 and 2)
        f1 = find_face_by_verts({t_rings[3][1], t_rings[3][2], t_rings[4][2], t_rings[4][1]})
        f2 = find_face_by_verts({t_rings[4][1], t_rings[4][2], t_rings[5][2], t_rings[5][1]})
        socket = [t_rings[3][1], t_rings[3][2], t_rings[4][2], t_rings[5][2], t_rings[5][1], t_rings[4][1]]
    else:
        # Right (-X) side faces between rings 3-4 and 4-5 (indices 5 and 6)
        f1 = find_face_by_verts({t_rings[3][5], t_rings[3][6], t_rings[4][6], t_rings[4][5]})
        f2 = find_face_by_verts({t_rings[4][5], t_rings[4][6], t_rings[5][6], t_rings[5][5]})
        socket = [t_rings[3][5], t_rings[3][6], t_rings[4][6], t_rings[5][6], t_rings[5][5], t_rings[4][5]]

    bm.faces.remove(f1)
    bm.faces.remove(f2)

    # Arm centerline in clean cartoon A-pose (shoulder -> elbow -> wrist):
    p_sh = Vector((sx * 0.155, 0.000, 0.990))
    p_el = Vector((sx * 0.295, 0.012, 0.870))
    p_wr = Vector((sx * 0.415, 0.000, 0.745))

    # Build orthonormal frame along arm direction
    arm_dir = (p_wr - p_sh).normalized()
    up_ref = Vector((0.0, 0.0, 1.0))
    # Front-back axis is roughly world -Y/+Y
    fwd_axis = Vector((0.0, -1.0, 0.0))
    up_axis = arm_dir.cross(fwd_axis).normalized()
    if up_axis.z < 0:
        up_axis = -up_axis
    fwd_axis = up_axis.cross(arm_dir).normalized()

    # Match socket vertex angles around p_sh in (fwd_axis, up_axis) plane so ZERO twist!
    sock_c = sum((v.co for v in socket), Vector()) / len(socket)
    sock_angs = [math.atan2((v.co - sock_c).dot(up_axis), (v.co - sock_c).dot(fwd_axis)) for v in socket]

    # Even-width soft cartoon tube arm (R ~ 0.043 m, zero realistic muscle taper!)
    arm_pts = [
        (p_sh.lerp(p_el, 0.18), 0.048, 0.048),  # shoulder blend
        (p_sh.lerp(p_el, 0.50), 0.046, 0.046),  # mid upper arm (even cartoon tube)
        (p_sh.lerp(p_el, 0.84), 0.045, 0.045),  # above elbow
        (p_el,                  0.045, 0.045),  # elbow center
        (p_el.lerp(p_wr, 0.18), 0.045, 0.045),  # below elbow
        (p_el.lerp(p_wr, 0.58), 0.044, 0.044),  # mid forearm
        (p_el.lerp(p_wr, 0.90), 0.042, 0.042),  # wrist cuff (even width!)
        (p_wr,                  0.040, 0.036),  # wrist crease
    ]

    prev = socket
    for (ctr, rf, ru) in arm_pts:
        pts = [ctr + fwd_axis * (rf * math.cos(a)) + up_axis * (ru * math.sin(a)) for a in sock_angs]
        nxt = make_ring(pts)
        bridge_rings(prev, nxt)
        prev = nxt

    # Smooth rounded cartoon palm (flattens gently into palm plane: dorsal +up_axis, palm -up_axis, thumb toward +fwd_axis!)
    # Total hand length ~ 0.138 m (head_width / 3 = 0.143 m -> EXACT cartoon proportion!)
    palm_specs = [
        (0.022, 0.042, 0.024),  # heel of palm
        (0.048, 0.046, 0.020),  # mid palm
        (0.068, 0.044, 0.017),  # knuckle edge (smooth cartoon curve, no anatomical bumps!)
    ]
    for (dist, rf, ru) in palm_specs:
        ctr = p_wr + arm_dir * dist
        pts = [ctr + fwd_axis * (rf * math.cos(a)) + up_axis * (ru * math.sin(a)) for a in sock_angs]
        nxt = make_ring(pts)
        bridge_rings(prev, nxt)
        prev = nxt

    # Cap distal edge of palm cleanly with 2 quads
    bm.faces.new((prev[0], prev[1], prev[2], prev[5]))
    bm.faces.new((prev[2], prev[3], prev[4], prev[5]))

    # 5 Clean, Slender, Separated Stylized Cartoon Fingers + Thumb (smooth quad tubes -> Subsurf 2 -> zero knuckles/wrinkles!)
    # Each finger is a clean 6-sided smooth rounded capsule emerging cleanly from the rounded palm edge!
    def add_cartoon_finger(base_pt, f_dir, length, r_base, r_tip):
        fd = f_dir.normalized()
        # Local frame for finger
        ref = up_axis if abs(fd.dot(up_axis)) < 0.9 else fwd_axis
        u1 = fd.cross(ref).normalized()
        u2 = u1.cross(fd).normalized()
        # 5 rings along finger (embedded 5mm inside palm for watertight smooth look + 3 joint loops + rounded tip)
        rings_f = []
        fracs = [(-0.08, r_base * 1.05), (0.08, r_base), (0.36, r_base * 0.94), (0.66, r_base * 0.88), (0.90, r_tip), (1.0, r_tip * 0.45)]
        for (fr, rad) in fracs:
            c = base_pt + fd * (length * fr)
            pts = [c + u1 * (rad * math.cos(i * math.pi / 3.0)) + u2 * (rad * math.sin(i * math.pi / 3.0)) for i in range(6)]
            rings_f.append(make_ring(pts))
        for k in range(len(rings_f) - 1):
            bridge_rings(rings_f[k], rings_f[k + 1])
        # Cap base & tip cleanly with 2 quads each
        r0 = rings_f[0]; rN = rings_f[-1]
        bm.faces.new((r0[5], r0[2], r0[1], r0[0]))
        bm.faces.new((r0[5], r0[4], r0[3], r0[2]))
        bm.faces.new((rN[0], rN[1], rN[2], rN[5]))
        bm.faces.new((rN[2], rN[3], rN[4], rN[5]))

    # Note: fwd_axis points toward front (-Y, thumb side), -fwd_axis toward back (+Y, pinky side)
    # Verify fwd_axis points forward (-Y):
    thumb_dir_sign = 1.0 if fwd_axis.y < 0 else -1.0
    f_thumb_axis = fwd_axis * thumb_dir_sign

    palm_end = p_wr + arm_dir * 0.066
    # 4 fingers gently fanned out like the reference's expressive cartoon hand!
    finger_defs = [
        # (name, fwd_offset, length, spread_angle_deg, r_base, r_tip)
        ("Index",   0.030, 0.070,  12.0, 0.0102, 0.0080),
        ("Middle",  0.010, 0.078,   2.0, 0.0104, 0.0080),
        ("Ring",   -0.010, 0.072,  -6.0, 0.0100, 0.0078),
        ("Pinky",  -0.030, 0.058, -15.0, 0.0092, 0.0072),
    ]
    finger_joints = {}
    for fname, f_off, flen, sp_deg, rb, rt in finger_defs:
        sp = math.radians(sp_deg)
        fdir = (arm_dir * math.cos(sp) + f_thumb_axis * math.sin(sp) - up_axis * 0.08).normalized()
        bpt = palm_end + f_thumb_axis * f_off
        add_cartoon_finger(bpt, fdir, flen, rb, rt)
        finger_joints[fname] = [
            list(bpt),
            list(bpt + fdir * (flen * 0.36)),
            list(bpt + fdir * (flen * 0.68)),
            list(bpt + fdir * flen),
        ]

    # Thumb emerging cleanly from front-side of palm, angled forward-outward
    t_base = p_wr + arm_dir * 0.028 + f_thumb_axis * 0.036 - up_axis * 0.004
    t_dir = (arm_dir * 0.62 + f_thumb_axis * 0.76 - up_axis * 0.16).normalized()
    t_len = 0.056
    add_cartoon_finger(t_base, t_dir, t_len, 0.0105, 0.0082)
    finger_joints["Thumb"] = [
        list(t_base),
        list(t_base + t_dir * (t_len * 0.36)),
        list(t_base + t_dir * (t_len * 0.68)),
        list(t_base + t_dir * t_len),
    ]
    return p_sh, p_el, p_wr, arm_dir, finger_joints

sh_L, el_L, wr_L, adir_L, fj_L = build_arm_and_hand( 1.0)
sh_R, el_R, wr_R, adir_R, fj_R = build_arm_and_hand(-1.0)

bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
body_mesh = bpy.data.meshes.new("GS_Bboy_Body_Mesh")
bm.to_mesh(body_mesh)
bm.free()

body = bpy.data.objects.new("GS_Bboy_Body", body_mesh)
scene.collection.objects.link(body)

# Apply Catmull-Clark Subdivision Surface level 2 -> buttery-smooth, seamless cartoon topology!
sub_b = body.modifiers.new("Subsurf", 'SUBSURF')
sub_b.levels = 2
sub_b.render_levels = 2
dg = bpy.context.evaluated_depsgraph_get()
eval_body = bpy.data.meshes.new_from_object(body.evaluated_get(dg), depsgraph=dg)
old_bm = body.data
body.modifiers.clear()
body.data = eval_body
bpy.data.meshes.remove(old_bm)

# Clamp bottom of feet cleanly to Z = 0.0 so sneaker soles sit 100% flat on the floor
for v in body.data.vertices:
    if v.co.z < 0.006:
        v.co.z = 0.0
for p in body.data.polygons:
    p.use_smooth = True

print(f"Stylized GS_Bboy_Body: verts={len(body.data.vertices)} polys={len(body.data.polygons)}")

# ------------------------------------------------------------------ 3. Sphere Head (same crisp subdivided quad sphere!)
HEAD_CENTER = Vector((0.0, -0.008, 1.305))
HEAD_RADIUS = 0.215

bpy.ops.mesh.primitive_cube_add(size=1.0, location=HEAD_CENTER)
head = bpy.context.active_object
head.name = "GS_Bboy_Head"
sub_h = head.modifiers.new("Subdiv", 'SUBSURF')
sub_h.levels = 4; sub_h.render_levels = 4
cast = head.modifiers.new("ToSphere", 'CAST')
cast.cast_type = 'SPHERE'; cast.factor = 1.0; cast.radius = HEAD_RADIUS; cast.use_radius_as_size = True

dg = bpy.context.evaluated_depsgraph_get()
hm = bpy.data.meshes.new_from_object(head.evaluated_get(dg), depsgraph=dg)
old_hm = head.data; head.modifiers.clear(); head.data = hm; bpy.data.meshes.remove(old_hm)
for v in head.data.vertices:
    v.co = v.co.normalized() * HEAD_RADIUS
for p in head.data.polygons:
    p.use_smooth = True

bpy.context.view_layer.objects.active = head
head.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
head.select_set(False)

def sphere_pt(az_deg, el_deg, r_offset=0.0015):
    az = math.radians(az_deg); el = math.radians(el_deg)
    r = HEAD_RADIUS + r_offset
    return HEAD_CENTER + Vector((r * math.cos(el) * math.sin(az), -r * math.cos(el) * math.cos(az), r * math.sin(el)))

# ------------------------------------------------------------------ 4. V1 Face: Single Clean Crisp Horizontal Line (NO expressions)
def build_v1_line():
    bm_l = bmesh.new()
    NU, NV = 64, 6
    AZ_SPAN, EL_CENTER, HALF_H = 42.0, -3.8, 1.38
    FRONT_OFF, BACK_OFF = 0.0014, -0.0018
    fg, bg = [], []
    for iu in range(NU + 1):
        u = (iu / NU) * 2.0 - 1.0
        az = u * AZ_SPAN
        tip = max(0.0, (abs(u) - 0.90) / 0.10)
        hs = math.sqrt(max(0.04, 1.0 - tip * tip))
        rf, rb = [], []
        for iv in range(NV + 1):
            v = (iv / NV) * 2.0 - 1.0
            el = EL_CENTER + v * HALF_H * hs
            rf.append(bm_l.verts.new(sphere_pt(az, el, FRONT_OFF * (0.88 + 0.12 * math.cos(v * math.pi * 0.5)))))
            rb.append(bm_l.verts.new(sphere_pt(az, el, BACK_OFF)))
        fg.append(rf); bg.append(rb)
    for iu in range(NU):
        for iv in range(NV):
            bm_l.faces.new((fg[iu][iv], fg[iu+1][iv], fg[iu+1][iv+1], fg[iu][iv+1]))
    for iu in range(NU):
        bm_l.faces.new((bg[iu][0], bg[iu+1][0], fg[iu+1][0], fg[iu][0]))
        bm_l.faces.new((fg[iu][NV], fg[iu+1][NV], bg[iu+1][NV], bg[iu][NV]))
    for iv in range(NV):
        bm_l.faces.new((fg[0][iv], fg[0][iv+1], bg[0][iv+1], bg[0][iv]))
        bm_l.faces.new((bg[NU][iv], bg[NU][iv+1], fg[NU][iv+1], fg[NU][iv]))
    bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces[:])
    m = bpy.data.meshes.new("Face_V1_Line_Mesh")
    bm_l.to_mesh(m); bm_l.free()
    for p in m.polygons: p.use_smooth = True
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
    az0, el0 = side * 18.0, -3.8
    xd = u * math.sqrt(max(0.0, 1.0 - 0.5 * v * v))
    yd = v * math.sqrt(max(0.0, 1.0 - 0.5 * u * u))
    rx, ry, rot, d_az, d_el = 3.5, 6.5, 0.0, 0.0, 0.0
    r_ex = 0.0 if patch_idx == 0 else -0.0003
    if expr == "Neutral": pass
    elif expr == "Happy":
        t = u; tip = max(0.0, (abs(t) - 0.86) / 0.14)
        thick = 1.45 * math.sqrt(max(0.08, 1.0 - tip * tip)) * (0.84 if patch_idx == 1 else 1.0)
        arc_x, arc_y = t * 7.0, 4.4 * (1.0 - t * t) - 1.5
        dy_dx = (-8.8 * t) / 7.0; inv = 1.0 / math.sqrt(1.0 + dy_dx * dy_dx)
        return az0 + arc_x - dy_dx * inv * v * thick, el0 + 1.2 + arc_y + inv * v * thick, r_ex
    elif expr == "Blink": rx, ry, d_el = 6.5, 1.15, -0.8
    elif expr == "Focused": rx, ry, rot, d_el = 5.0, 3.3, side * math.radians(16.0), -0.5
    elif expr == "Surprised": rx, ry, d_el = 5.4, 8.0, 1.4
    elif expr == "Sad": rx, ry, rot, d_el = 4.8, 3.5, -side * math.radians(22.0), -1.8
    elif expr == "Angry": rx, ry, rot, d_el = 5.8, 2.5, side * math.radians(26.0), -0.8
    elif expr == "Wink":
        if side > 0:
            t = u; tip = max(0.0, (abs(t) - 0.86) / 0.14)
            thick = 1.35 * math.sqrt(max(0.08, 1.0 - tip * tip)) * (0.84 if patch_idx == 1 else 1.0)
            return az0 + t * 6.5, el0 - 0.2 + 1.9 * (1.0 - t * t) + v * thick, r_ex
        else: rx, ry, d_el = 3.7, 6.8, 0.5
    elif expr == "Cool":
        rx, ry = 5.5, 4.3
        yd_c = yd if yd < 0.0 else yd * 0.16
        if patch_idx == 1: rx *= 0.88; ry *= 0.88
        return az0 + xd * rx, el0 - 0.6 + yd_c * ry, r_ex
    elif expr == "Dizzy":
        ang = math.radians(45.0) if patch_idx == 0 else math.radians(-45.0)
        t = u; tip = max(0.0, (abs(t) - 0.88) / 0.12)
        thick = 1.25 * math.sqrt(max(0.10, 1.0 - tip * tip))
        lx, ly = t * 6.6, v * thick
        return az0 + (lx * math.cos(ang) - ly * math.sin(ang)), el0 + (lx * math.sin(ang) + ly * math.cos(ang)), (0.0 if patch_idx == 0 else 0.00015)
    elif expr == "Excited": rx, ry, d_el = 4.5, 8.8, 1.6
    elif expr == "Confused":
        if side < 0: rx, ry, d_el = 4.6, 7.6, 2.0
        else: rx, ry, d_el, rot = 4.4, 3.2, -1.6, math.radians(-14.0)
    if patch_idx == 1: rx *= 0.88; ry *= 0.88
    lx, ly = xd * rx, yd * ry
    return az0 + d_az + (lx * math.cos(rot) - ly * math.sin(rot)), el0 + d_el + (lx * math.sin(rot) + ly * math.cos(rot)), r_ex

def build_v2_dots():
    bm_e = bmesh.new()
    NU, NV = 24, 10
    FRONT_OFF, BACK_OFF = 0.0015, -0.0018
    vert_meta = []
    for side in (-1, 1):
        for patch_idx in (0, 1):
            fg, bg = [], []
            for iu in range(NU + 1):
                u = (iu / NU) * 2.0 - 1.0
                rf, rb = [], []
                for iv in range(NV + 1):
                    v = (iv / NV) * 2.0 - 1.0
                    az, el, r_ex = eval_eye_patch(u, v, side, patch_idx, "Neutral")
                    rf.append(bm_e.verts.new(sphere_pt(az, el, FRONT_OFF + r_ex)))
                    vert_meta.append((u, v, side, patch_idx, True))
                    rb.append(bm_e.verts.new(sphere_pt(az, el, BACK_OFF)))
                    vert_meta.append((u, v, side, patch_idx, False))
                fg.append(rf); bg.append(rb)
            for iu in range(NU):
                for iv in range(NV):
                    bm_e.faces.new((fg[iu][iv], fg[iu+1][iv], fg[iu+1][iv+1], fg[iu][iv+1]))
            for iu in range(NU):
                bm_e.faces.new((bg[iu][0], bg[iu+1][0], fg[iu+1][0], fg[iu][0]))
                bm_e.faces.new((fg[iu][NV], fg[iu+1][NV], bg[iu+1][NV], bg[iu][NV]))
            for iv in range(NV):
                bm_e.faces.new((fg[0][iv], fg[0][iv+1], bg[0][iv+1], bg[0][iv]))
                bm_e.faces.new((bg[NU][iv], bg[NU][iv+1], fg[NU][iv+1], fg[NU][iv]))
    bmesh.ops.recalc_face_normals(bm_e, faces=bm_e.faces[:])
    m = bpy.data.meshes.new("Face_V2_Dots_Mesh")
    bm_e.to_mesh(m); bm_e.free()
    for p in m.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("Face_V2_Dots", m)