"""Phase 4 (Stylized 2D-in-3D Redo): Render All Final Deliverables with Flat 2-Band Graphic Toon Look, Polished Hero Stance, Fixed Windmill, and Matched 360 Turntable."""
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

# Clean flat-graphic 2D studio world (bright neutral light backdrop for camera, low 0.12 ambient so 2-band cel shadow pops!)
world = bpy.data.worlds.new("Flat2DStudioWorld")
scene.world = world
world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
lp = wnt.nodes.new("ShaderNodeLightPath")
bg_cam = wnt.nodes.new("ShaderNodeBackground")
bg_cam.inputs[0].default_value = (0.955, 0.96, 0.975, 1.0); bg_cam.inputs[1].default_value = 1.0
bg_amb = wnt.nodes.new("ShaderNodeBackground")
bg_amb.inputs[0].default_value = (0.75, 0.80, 0.90, 1.0); bg_amb.inputs[1].default_value = 0.12
wmix = wnt.nodes.new("ShaderNodeMixShader")
wnt.links.new(lp.outputs["Is Camera Ray"], wmix.inputs["Fac"])
wnt.links.new(bg_amb.outputs["Background"], wmix.inputs[1])
wnt.links.new(bg_cam.outputs["Background"], wmix.inputs[2])
wnt.links.new(wmix.outputs["Shader"], wout.inputs["Surface"])

for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'):
        bpy.data.objects.remove(o, do_unlink=True)

ld = bpy.data.lights.new("Key", 'SUN'); ld.energy = 2.05
lo = bpy.data.objects.new("Key", ld)
lo.rotation_euler = (math.radians(42), math.radians(16), math.radians(-34))
scene.collection.objects.link(lo)

cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 55
cam = bpy.data.objects.new("Cam", cam_d)
scene.collection.objects.link(cam); scene.camera = cam

def look_at(obj, loc, target):
    obj.location = Vector(loc)
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def reset_pose():
    if arm.animation_data: arm.animation_data.action = None
    for b in pb:
        b.location = (0, 0, 0)
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (1, 0, 0, 0)
        b.scale = (1, 1, 1)

def pose_char(name, rx=0.0, ry=0.0, rz=0.0, loc=None):
    b = pb[name]; b.rotation_mode = 'QUATERNION'
    R_char = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix()
    M = REST_M[name]
    b.rotation_quaternion = (M.transposed() @ R_char @ M).to_quaternion()
    if loc is not None: b.location = M.transposed() @ Vector(loc)

def curl_fingers(side, amount=0.30):
    sg = 1.0 if side == "Left" else -1.0
    for f in ["Index", "Middle", "Ring", "Pinky"]:
        pose_char(f"{side}Hand{f}1", ry=-sg * 14 * amount)
        pose_char(f"{side}Hand{f}2", ry=-sg * 22 * amount)
        pose_char(f"{side}Hand{f}3", ry=-sg * 16 * amount)
    pose_char(f"{side}HandThumb1", rx=-10 * amount, ry=-sg * 10 * amount)
    pose_char(f"{side}HandThumb2", rx=-10 * amount)

def set_face(ver):
    face_v1.hide_render = (ver != "V1"); face_v1.hide_viewport = (ver != "V1")
    face_v2.hide_render = (ver != "V2"); face_v2.hide_viewport = (ver != "V2")

def set_v2_expr(expr_name):
    for kb in face_v2.data.shape_keys.key_blocks:
        if kb.name != "Basis":
            kb.value = 1.0 if kb.name == expr_name else 0.0

# Final Polished Hero Bboy Stance (reference-matched silhouette, BOTH hands & fingers clearly readable!)
def pose_hero_final():
    reset_pose()
    pose_char("Hips", rx=-6, ry=-2, rz=-16, loc=(0, 0, -0.06))
    pose_char("Spine", rx=6, ry=2, rz=6)
    pose_char("Spine1", rx=5, ry=2, rz=6)
    pose_char("Spine2", rx=4, ry=2, rz=4)
    pose_char("Head", rx=-8, ry=-2, rz=8)
    # Right arm (-X, viewer-left) extended outward-down cleanly with all 5 fingers readable
    pose_char("RightShoulder", ry=8, rz=-8)
    pose_char("RightArm", rx=12, ry=32, rz=-12)
    pose_char("RightForeArm", rx=-10, ry=8, rz=-6)
    pose_char("RightHand", rx=18, ry=10)
    # Left arm (+X, viewer-right) raised out & bent up expressively with palm/fingers cleanly silhouetted
    pose_char("LeftShoulder", ry=-10, rz=8)
    pose_char("LeftArm", rx=-22, ry=-40, rz=12)
    pose_char("LeftForeArm", rx=-72, ry=-10, rz=14)
    pose_char("LeftHand", rx=-12, ry=-14, rz=12)
    curl_fingers("Left", 0.28); curl_fingers("Right", 0.18)
    # Energetic bboy stance legs
    pose_char("LeftUpLeg", rx=-32, ry=-8, rz=-6)
    pose_char("LeftLeg", rx=46)
    pose_char("LeftFoot", rx=-14)
    pose_char("RightUpLeg", rx=14, ry=12, rz=10)
    pose_char("RightLeg", rx=40)
    pose_char("RightFoot", rx=-18)

# ------------------------------------------------------------------ 1. Hero Shots (1024x1024) + Transparent Hero Sprites
pose_hero_final()
set_v2_expr("Neutral")
scene.render.resolution_x = 1024; scene.render.resolution_y = 1024
cam_d.lens = 55
look_at(cam, (0.55, -2.95, 0.84), (0.0, 0.0, 0.74))

for ver, fname in [("V1", "hero_v1_line.png"), ("V2", "hero_v2_dots.png")]:
    set_face(ver)
    scene.render.film_transparent = False
    scene.render.filepath = f"{RENDERS}/{fname}"
    bpy.ops.render.render(write_still=True)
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
look_at(cam, (0.12, -1.06, 1.315), (0.0, -0.008, 1.305))

set_face("V1")
scene.render.filepath = WIP + "/fc_v1.png"
bpy.ops.render.render(write_still=True)

set_face("V2"); set_v2_expr("Neutral")
scene.render.filepath = WIP + "/fc_v2.png"
bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ 3. 4-View Sheets (Front, 3/4, Side, Back) for V1 & V2
reset_pose()
scene.render.resolution_x = 512; scene.render.resolution_y = 768
cam_d.lens = 58
views = [("front", (0.0, -3.15, 0.78)), ("34", (1.78, -2.58, 0.82)), ("side", (3.15, 0.0, 0.78)), ("back", (0.0, 3.15, 0.78))]
for ver in ("V1", "V2"):
    set_face(ver)
    for vname, cpos in views:
        look_at(cam, cpos, (0.0, 0.0, 0.76))
        scene.render.filepath = f"{WIP}/view_{ver}_{vname}.png"
        bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ 4. V2 Expression Sheet (12 Minimalist Dot-Eye Expressions)
reset_pose(); set_face("V2")
scene.render.resolution_x = 400; scene.render.resolution_y = 400
cam_d.lens = 72
look_at(cam, (0.12, -1.08, 1.315), (0.0, -0.008, 1.305))
expr_names = ["Neutral", "Happy", "Blink", "Focused", "Surprised", "Sad",
              "Angry", "Wink", "Cool", "Dizzy", "Excited", "Confused"]
for ex in expr_names:
    set_v2_expr(ex)
    scene.render.filepath = f"{WIP}/final_ex_{ex}.png"
    bpy.ops.render.render(write_still=True)
set_v2_expr("Neutral")

# ------------------------------------------------------------------ 5. Extreme Breaking Rig Test Sheet (6 Poses, FIXED Windmill + Arms Overhead + Headspin!)
set_face("V2")
scene.render.resolution_x = 480; scene.render.resolution_y = 480
cam_d.lens = 50

def set_act_frame(act_name, frame):
    arm.animation_data.action = bpy.data.actions[act_name]
    scene.frame_set(frame)

def pose_deep_squat():
    reset_pose()
    pose_char("Hips", rx=16, loc=(0, 0, -0.30))
    pose_char("Spine", rx=16)
    pose_char("Head", rx=-24)
    pose_char("LeftArm", rx=-44, ry=-26); pose_char("LeftForeArm", rx=-34)
    pose_char("RightArm", rx=-38, ry=32); pose_char("RightForeArm", rx=-38)
    curl_fingers("Left", 0.2); curl_fingers("Right", 0.2)
    pose_char("LeftUpLeg", rx=-100, ry=-20, rz=12); pose_char("LeftLeg", rx=112); pose_char("LeftFoot", rx=-14)
    pose_char("RightUpLeg", rx=-100, ry=20, rz=-12); pose_char("RightLeg", rx=112); pose_char("RightFoot", rx=-14)

def pose_arms_overhead():
    reset_pose()
    pose_char("Spine", rx=-5)
    pose_char("LeftShoulder", ry=-14); pose_char("LeftArm", rx=-8, ry=-74); pose_char("LeftForeArm", rx=-6, ry=-8)
    pose_char("RightShoulder", ry=14); pose_char("RightArm", rx=-8, ry=74); pose_char("RightForeArm", rx=-6, ry=8)
    curl_fingers("Left", 0.15); curl_fingers("Right", 0.15)
    pose_char("LeftUpLeg", rx=-6, ry=-6); pose_char("RightUpLeg", rx=-6, ry=6)

rig_shots = [
    ("Baby Freeze",           lambda: set_act_frame("Freeze_Baby", 1),  (1.25, -2.55, 0.68), (0.0, 0.0, 0.50)),
    ("Headspin (Inverted)",   lambda: set_act_frame("Headspin", 1),     (0.95, -2.80, 0.80), (0.0, 0.0, 0.72)),
    ("Windmill Sweep",        lambda: set_act_frame("Windmill", 7),     (1.35, -2.65, 0.88), (0.0, 0.0, 0.58)),
    ("Deep Squat (Footwork)", pose_deep_squat,                          (1.15, -2.45, 0.70), (0.0, 0.0, 0.48)),
    ("Arms Overhead",         pose_arms_overhead,                       (0.30, -3.15, 0.96), (0.0, 0.0, 0.90)),
    ("Toprock Stance",        pose_hero_final,                          (0.55, -2.95, 0.84), (0.0, 0.0, 0.74)),
]
for idx, (label, fn, cpos, tgt) in enumerate(rig_shots):
    fn()
    look_at(cam, cpos, tgt)
    scene.render.filepath = f"{WIP}/final_rt_{idx}.png"
    bpy.ops.render.render(write_still=True)

# Transparent sprites: Baby Freeze, Headspin, Idle sheet, Toprock sheet
scene.render.film_transparent = True
scene.render.resolution_x = 640; scene.render.resolution_y = 640
set_act_frame("Freeze_Baby", 1)
look_at(cam, (1.25, -2.55, 0.68), (0.0, 0.0, 0.50))
scene.render.filepath = SPRITES + "/freeze_baby.png"
bpy.ops.render.render(write_still=True)

set_act_frame("Headspin", 1)
look_at(cam, (0.95, -2.80, 0.80), (0.0, 0.0, 0.72))
scene.render.filepath = SPRITES + "/headspin.png"
bpy.ops.render.render(write_still=True)

look_at(cam, (0.55, -2.95, 0.84), (0.0, 0.0, 0.74))
scene.render.resolution_x = 512; scene.render.resolution_y = 512
for act_name, tag in [("Idle", "idle"), ("Toprock", "toprock")]:
    for fi, fr in enumerate([1, 13, 25, 37]):
        set_act_frame(act_name, fr)
        scene.render.filepath = f"{WIP}/spr/{tag}_{fi}.png"
        bpy.ops.render.render(write_still=True)

scene.render.film_transparent = False

# ------------------------------------------------------------------ 6. 360 Turntable in FINAL POLISHED HERO POSE (24 frames)
pose_hero_final()
set_face("V2")
scene.render.resolution_x = 512; scene.render.resolution_y = 512
cam_d.lens = 55
R_CAM = 2.95
for i in range(24):
    ang = math.radians(i * 15.0)
    look_at(cam, (R_CAM * math.sin(ang), -R_CAM * math.cos(ang), 0.84), (0.0, 0.0, 0.74))
    scene.render.filepath = f"{WIP}/tt/frame_{i:02d}.png"
    bpy.ops.render.render(write_still=True)

print("PHASE 4 (STYLIZED 2D-IN-3D) RENDERS COMPLETE")
