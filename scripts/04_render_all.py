"""Phase 4: Render All Final Deliverables (Heroes, Views, Face Comparison, V2 Expression Sheet, Rig Test Sheet, 360 Turntable, Transparent Sprites)."""
import bpy, math, os
from mathutils import Vector, Euler

ROOT = "/workspace/characters/gs-bboy"
WIP = ROOT + "/wip"
MODELS = ROOT + "/models"
RENDERS = ROOT + "/renders"
SPRITES = ROOT + "/sprites"
os.makedirs(WIP + "/tt", exist_ok=True)
os.makedirs(WIP + "/spr", exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=MODELS + "/gs_bboy_base.blend")
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.view_settings.view_transform = 'Standard'

arm = bpy.data.objects["GS_Bboy_Rig"]
face_v1 = bpy.data.objects["Face_V1_Line"]
face_v2 = bpy.data.objects["Face_V2_Dots"]
pb = arm.pose.bones
REST_M = {b.name: b.bone.matrix_local.to_3x3() for b in pb}

# Ensure StudioWorld, Key, Fill, Cam exist cleanly
world = bpy.data.worlds.new("FinalStudioWorld")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
lp = wnt.nodes.new("ShaderNodeLightPath")
bg_cam = wnt.nodes.new("ShaderNodeBackground")
bg_cam.inputs[0].default_value = (0.945, 0.955, 0.975, 1.0)
bg_cam.inputs[1].default_value = 1.0
bg_amb = wnt.nodes.new("ShaderNodeBackground")
bg_amb.inputs[0].default_value = (0.75, 0.80, 0.92, 1.0)
bg_amb.inputs[1].default_value = 0.14
wmix = wnt.nodes.new("ShaderNodeMixShader")
wnt.links.new(lp.outputs["Is Camera Ray"], wmix.inputs["Fac"])
wnt.links.new(bg_amb.outputs["Background"], wmix.inputs[1])
wnt.links.new(bg_cam.outputs["Background"], wmix.inputs[2])
wnt.links.new(wmix.outputs["Shader"], wout.inputs["Surface"])

for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'):
        bpy.data.objects.remove(o, do_unlink=True)

def add_sun(name, rot_deg, energy):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = energy
    lo = bpy.data.objects.new(name, ld)
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)

add_sun("Key",  (44, 18, -36), 2.15)
add_sun("Fill", (65, 0,  140), 0.30)

cam_d = bpy.data.cameras.new("Cam")
cam_d.lens = 55
cam = bpy.data.objects.new("Cam", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam

def look_at(obj, loc, target):
    obj.location = Vector(loc)
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def clear_action():
    if arm.animation_data:
        arm.animation_data.action = None

def reset_pose():
    clear_action()
    for b in pb:
        b.location = (0, 0, 0)
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (1, 0, 0, 0)
        b.scale = (1, 1, 1)

def pose_char(name, rx=0.0, ry=0.0, rz=0.0, loc=None):
    b = pb[name]
    b.rotation_mode = 'QUATERNION'
    R_char = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix()
    M = REST_M[name]
    b.rotation_quaternion = (M.transposed() @ R_char @ M).to_quaternion()
    if loc is not None:
        b.location = M.transposed() @ Vector(loc)

def curl_fingers(side, amount=0.4):
    sg = 1.0 if side == "Left" else -1.0
    for f in ["Index", "Middle", "Ring", "Pinky"]:
        pose_char(f"{side}Hand{f}1", ry=-sg * 16 * amount)
        pose_char(f"{side}Hand{f}2", ry=-sg * 24 * amount)
        pose_char(f"{side}Hand{f}3", ry=-sg * 18 * amount)
    pose_char(f"{side}HandThumb1", rx=-10 * amount, ry=-sg * 12 * amount)
    pose_char(f"{side}HandThumb2", rx=-12 * amount)

def set_face(version):
    face_v1.hide_render = (version != "V1")
    face_v1.hide_viewport = (version != "V1")
    face_v2.hide_render = (version != "V2")
    face_v2.hide_viewport = (version != "V2")

def set_v2_expr(expr_name):
    for kb in face_v2.data.shape_keys.key_blocks:
        if kb.name != "Basis":
            kb.value = 1.0 if kb.name == expr_name else 0.0

# Reference-inspired dynamic Hero Bboy Stance (right arm extended back-down, left hand raised clearly out in front!)
def pose_hero():
    reset_pose()
    pose_char("Hips", rx=-6, ry=-3, rz=-18, loc=(0, 0, -0.07))
    pose_char("Spine", rx=6, ry=2, rz=6)
    pose_char("Spine1", rx=5, ry=2, rz=6)
    pose_char("Spine2", rx=4, ry=2, rz=5)
    pose_char("Head", rx=-8, ry=-2, rz=8)
    # Right arm (-X) extended back-outward with open stylized hand
    pose_char("RightShoulder", rx=0, ry=-8, rz=-10)
    pose_char("RightArm", rx=18, ry=-34, rz=-16)
    pose_char("RightForeArm", rx=-10, ry=-8, rz=-8)
    pose_char("RightHand", rx=0, ry=-12, rz=-8)
    # Left arm (+X) raised out to the side-front with open stylized cartoon hand clearly silhouetted!
    pose_char("LeftShoulder", rx=-4, ry=10, rz=8)
    pose_char("LeftArm", rx=-36, ry=52, rz=14)
    pose_char("LeftForeArm", rx=-68, ry=26, rz=12)
    pose_char("LeftHand", rx=-8, ry=14, rz=10)
    curl_fingers("Left", 0.35)
    curl_fingers("Right", 0.25)
    # Dynamic grounded bboy stance legs
    pose_char("LeftUpLeg", rx=-36, ry=8, rz=-6)
    pose_char("LeftLeg", rx=50)
    pose_char("LeftFoot", rx=-14)
    pose_char("RightUpLeg", rx=16, ry=-12, rz=10)
    pose_char("RightLeg", rx=44)
    pose_char("RightFoot", rx=-22)

# ------------------------------------------------------------------ 1. Hero Shots (1024x1024) + Transparent Hero Sprites
pose_hero()
set_v2_expr("Neutral")
scene.render.resolution_x = 1024; scene.render.resolution_y = 1024
cam_d.lens = 55
look_at(cam, (0.65, -2.95, 0.90), (0.0, 0.0, 0.78))

for ver, fname in [("V1", "hero_v1_line.png"), ("V2", "hero_v2_dots.png")]:
    set_face(ver)
    scene.render.film_transparent = False
    scene.render.filepath = f"{RENDERS}/{fname}"
    bpy.ops.render.render(write_still=True)
    # Transparent sprite version (768x768)
    scene.render.resolution_x = 768; scene.render.resolution_y = 768
    scene.render.film_transparent = True
    scene.render.filepath = f"{SPRITES}/{fname}"
    bpy.ops.render.render(write_still=True)
    scene.render.resolution_x = 1024; scene.render.resolution_y = 1024

scene.render.film_transparent = False

# ------------------------------------------------------------------ 2. Face Comparison Close-Ups (V1 vs V2)
reset_pose()
scene.render.resolution_x = 640; scene.render.resolution_y = 640
cam_d.lens = 75
look_at(cam, (0.12, -1.06, 1.38), (0.0, -0.01, 1.37))

set_face("V1")
scene.render.filepath = WIP + "/fc_v1.png"
bpy.ops.render.render(write_still=True)

set_face("V2")
set_v2_expr("Neutral")
scene.render.filepath = WIP + "/fc_v2.png"
bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ 3. Orthographic / 4-View Sheets (Front, 3/4, Side, Back) for V1 & V2
reset_pose()
scene.render.resolution_x = 512; scene.render.resolution_y = 768
cam_d.lens = 58
views = [
    ("front", (0.0, -3.25, 0.82)),
    ("34",    (1.85, -2.65, 0.88)),
    ("side",  (3.25, 0.0, 0.82)),
    ("back",  (0.0, 3.25, 0.82)),
]
for ver in ("V1", "V2"):
    set_face(ver)
    for vname, cpos in views:
        look_at(cam, cpos, (0.0, 0.0, 0.80))
        scene.render.filepath = f"{WIP}/view_{ver}_{vname}.png"
        bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ 4. V2 Expression Sheet (12 Minimalist Dot-Eye Expressions, 400x400 each)
reset_pose()
set_face("V2")
scene.render.resolution_x = 400; scene.render.resolution_y = 400
cam_d.lens = 72
look_at(cam, (0.12, -1.08, 1.38), (0.0, -0.01, 1.37))
expr_names = ["Neutral", "Happy", "Blink", "Focused", "Surprised", "Sad",
              "Angry", "Wink", "Cool", "Dizzy", "Excited", "Confused"]
for ex in expr_names:
    set_v2_expr(ex)
    scene.render.filepath = f"{WIP}/final_ex_{ex}.png"
    bpy.ops.render.render(write_still=True)
set_v2_expr("Neutral")

# ------------------------------------------------------------------ 5. Extreme Breaking Rig Test Sheet (6 Poses, FIXED axes!)
set_face("V2")
scene.render.resolution_x = 480; scene.render.resolution_y = 480
cam_d.lens = 50

def pose_arms_overhead():
    reset_pose()
    pose_char("Spine", rx=-6)
    pose_char("LeftShoulder", ry=18)
    pose_char("LeftArm", rx=-10, ry=138)
    pose_char("LeftForeArm", rx=-8, ry=8)
    pose_char("RightShoulder", ry=-18)
    pose_char("RightArm", rx=-10, ry=-138)
    pose_char("RightForeArm", rx=-8, ry=-8)
    curl_fingers("Left", 0.15); curl_fingers("Right", 0.15)
    pose_char("LeftUpLeg", rx=-6, ry=6)
    pose_char("RightUpLeg", rx=-6, ry=-6)

def pose_deep_squat():
    reset_pose()
    pose_char("Hips", rx=16, loc=(0, 0, -0.32))
    pose_char("Spine", rx=18)
    pose_char("Head", rx=-26)
    pose_char("LeftArm", rx=-46, ry=28)
    pose_char("LeftForeArm", rx=-36)
    pose_char("RightArm", rx=-40, ry=-34)
    pose_char("RightForeArm", rx=-42)
    curl_fingers("Left", 0.2); curl_fingers("Right", 0.2)
    pose_char("LeftUpLeg", rx=-104, ry=22, rz=14)
    pose_char("LeftLeg", rx=116)
    pose_char("LeftFoot", rx=-14)
    pose_char("RightUpLeg", rx=-104, ry=-22, rz=-14)
    pose_char("RightLeg", rx=116)
    pose_char("RightFoot", rx=-14)

def set_act_frame(act_name, frame):
    arm.animation_data.action = bpy.data.actions[act_name]
    scene.frame_set(frame)

rig_shots = [
    ("Baby Freeze",           lambda: set_act_frame("Freeze_Baby", 1),  (1.25, -2.55, 0.72), (0.0, 0.0, 0.52)),
    ("Headspin (Inverted)",   lambda: set_act_frame("Headspin", 1),     (1.05, -2.75, 0.85), (0.0, 0.0, 0.76)),
    ("Windmill Sweep",        lambda: set_act_frame("Windmill", 7),     (1.30, -2.55, 0.90), (0.0, 0.0, 0.55)),
    ("Deep Squat (Footwork)", pose_deep_squat,                          (1.15, -2.45, 0.74), (0.0, 0.0, 0.50)),
    ("Arms Overhead",         pose_arms_overhead,                       (0.35, -3.20, 1.00), (0.0, 0.0, 0.94)),
    ("Toprock Stance",        pose_hero,                                (0.65, -2.95, 0.90), (0.0, 0.0, 0.78)),
]
for idx, (label, fn, cpos, tgt) in enumerate(rig_shots):
    fn()
    look_at(cam, cpos, tgt)
    scene.render.filepath = f"{WIP}/final_rt_{idx}.png"
    bpy.ops.render.render(write_still=True)

# Transparent sprites of Baby Freeze & Headspin
scene.render.film_transparent = True
scene.render.resolution_x = 640; scene.render.resolution_y = 640
set_act_frame("Freeze_Baby", 1)
look_at(cam, (1.25, -2.55, 0.72), (0.0, 0.0, 0.52))
scene.render.filepath = SPRITES + "/freeze_baby.png"
bpy.ops.render.render(write_still=True)

set_act_frame("Headspin", 1)
look_at(cam, (1.05, -2.75, 0.85), (0.0, 0.0, 0.76))
scene.render.filepath = SPRITES + "/headspin.png"
bpy.ops.render.render(write_still=True)

# Transparent 4-frame sprite strip frames for Toprock & Idle
look_at(cam, (0.65, -2.95, 0.90), (0.0, 0.0, 0.78))
scene.render.resolution_x = 512; scene.render.resolution_y = 512
for act_name, tag in [("Idle", "idle"), ("Toprock", "toprock")]:
    for fi, fr in enumerate([1, 13, 25, 37]):
        set_act_frame(act_name, fr)
        scene.render.filepath = f"{WIP}/spr/{tag}_{fi}.png"
        bpy.ops.render.render(write_still=True)

scene.render.film_transparent = False

# ------------------------------------------------------------------ 6. 360 Turntable (24 smooth frames for MP4/GIF, every 3rd frame = 8 angles for turntable_sheet.png!)
pose_hero()
set_face("V2")
scene.render.resolution_x = 512; scene.render.resolution_y = 512
cam_d.lens = 55
R_CAM = 3.05
for i in range(24):
    ang = math.radians(i * 15.0)
    cx = R_CAM * math.sin(ang)
    cy = -R_CAM * math.cos(ang)
    look_at(cam, (cx, cy, 0.90), (0.0, 0.0, 0.78))
    scene.render.filepath = f"{WIP}/tt/frame_{i:02d}.png"
    bpy.ops.render.render(write_still=True)

print("PHASE 4 RENDERS COMPLETE")
