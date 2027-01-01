"""Phase 2 (v2): Crisp 3-Band GS Toon Shaders + Subtle White Skin Texture + Outlines + 56-Bone Rig + Accurate Breaking Rig Tests."""
import bpy, math
from mathutils import Vector, Matrix, Euler

ROOT = "/workspace/characters/gs-bboy"
WIP = ROOT + "/wip"

bpy.ops.wm.open_mainfile(filepath=WIP + "/01_mesh.blend")
scene = bpy.context.scene

body = bpy.data.objects["GS_Bboy_Body"]
head = bpy.data.objects["GS_Bboy_Head"]
face_v1 = bpy.data.objects["Face_V1_Line"]
face_v2 = bpy.data.objects["Face_V2_Dots"]

# ------------------------------------------------------------------ 1. Materials
def make_toon_white_skin():
    mat = bpy.data.materials.new("Toon_White_Skin")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (920, 0)

    # Subtle micro-variation texture (fine tactile grain, not flat plastic)
    tex_coord = nt.nodes.new("ShaderNodeTexCoord"); tex_coord.location = (-860, -240)
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-660, -240)
    noise.inputs["Scale"].default_value = 90.0
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    n_ramp = nt.nodes.new("ShaderNodeValToRGB"); n_ramp.location = (-440, -240)
    n_ramp.color_ramp.elements[0].position = 0.25
    n_ramp.color_ramp.elements[0].color = (0.962, 0.960, 0.972, 1.0)
    n_ramp.color_ramp.elements[1].position = 0.78
    n_ramp.color_ramp.elements[1].color = (1.0, 0.998, 0.995, 1.0)
    nt.links.new(noise.outputs["Fac"], n_ramp.inputs["Fac"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-440, -440)
    bump.inputs["Strength"].default_value = 0.018
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

    # 3-Band Cel/Toon Diffuse -> ShaderToRGB -> Constant ColorRamp
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); dif.location = (-220, 100)
    dif.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(bump.outputs["Normal"], dif.inputs["Normal"])

    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); s2r.location = (0, 100)
    nt.links.new(dif.outputs["BSDF"], s2r.inputs["Shader"])

    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (200, 100)
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.66, 0.70, 0.79, 1.0)   # crisp cool-lavender shadow band
    cr.elements[1].position = 0.36
    cr.elements[1].color = (0.90, 0.915, 0.945, 1.0) # clean mid white band
    e2 = cr.elements.new(0.72)
    e2.color = (1.0, 1.0, 1.0, 1.0)                  # crisp pure white highlight band
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])

    mix_tex = nt.nodes.new("ShaderNodeMix"); mix_tex.data_type = 'RGBA'; mix_tex.blend_type = 'MULTIPLY'
    mix_tex.location = (440, 80)
    mix_tex.inputs["Factor"].default_value = 0.75
    nt.links.new(ramp.outputs["Color"], mix_tex.inputs["A"])
    nt.links.new(n_ramp.outputs["Color"], mix_tex.inputs["B"])

    # Soft glossy rim highlight
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (200, -180)
    lw.inputs["Blend"].default_value = 0.24
    rim_ramp = nt.nodes.new("ShaderNodeValToRGB"); rim_ramp.location = (400, -180)
    rim_ramp.color_ramp.elements[0].position = 0.70
    rim_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rim_ramp.color_ramp.elements[1].position = 0.92
    rim_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(lw.outputs["Facing"], rim_ramp.inputs["Fac"])

    mix_rim = nt.nodes.new("ShaderNodeMix"); mix_rim.data_type = 'RGBA'; mix_rim.blend_type = 'SCREEN'
    mix_rim.location = (640, 40)
    mix_rim.inputs["Factor"].default_value = 0.16
    nt.links.new(mix_tex.outputs["Result"], mix_rim.inputs["A"])
    nt.links.new(rim_ramp.outputs["Color"], mix_rim.inputs["B"])

    emit = nt.nodes.new("ShaderNodeEmission"); emit.location = (780, 40)
    nt.links.new(mix_rim.outputs["Result"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])

    mat.diffuse_color = (0.95, 0.95, 0.97, 1.0)
    return mat

def make_ink_black(name="Ink_Black", shadow_transparent=False, backface_cull=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (400, 0)
    emit = nt.nodes.new("ShaderNodeEmission"); emit.location = (0, 60)
    emit.inputs["Color"].default_value = (0.008, 0.008, 0.012, 1.0)
    if shadow_transparent:
        lp = nt.nodes.new("ShaderNodeLightPath"); lp.location = (-200, 200)
        trans = nt.nodes.new("ShaderNodeBsdfTransparent"); trans.location = (0, -80)
        mix = nt.nodes.new("ShaderNodeMixShader"); mix.location = (220, 0)
        nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
        nt.links.new(emit.outputs["Emission"], mix.inputs[1])
        nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    mat.diffuse_color = (0.01, 0.01, 0.015, 1.0)
    mat.use_backface_culling = backface_cull
    return mat

M_SKIN = make_toon_white_skin()
M_INK = make_ink_black("Ink_Black", shadow_transparent=False, backface_cull=False)
M_OUTLINE = make_ink_black("Outline_Black", shadow_transparent=True, backface_cull=True)

for ob, mat in [(body, M_SKIN), (head, M_SKIN), (face_v1, M_INK), (face_v2, M_INK)]:
    ob.data.materials.clear()
    ob.data.materials.append(mat)

vg_ol = body.vertex_groups.new(name="Outline_Weight")
for v in body.data.vertices:
    if abs(v.co.x) > 0.29 and v.co.z < 0.67:
        w = 0.42
    elif abs(v.co.x) > 0.29 and v.co.z < 0.74:
        w = 0.68
    else:
        w = 1.0
    vg_ol.add([v.index], w, 'REPLACE')

def add_outline(ob, thickness, vgroup=None):
    ob.data.materials.append(M_OUTLINE)
    mod = ob.modifiers.new("Outline", 'SOLIDIFY')
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = 1
    mod.material_offset_rim = 1
    mod.use_quality_normals = True
    if vgroup:
        mod.vertex_group = vgroup
        mod.thickness_vertex_group = 0.35
    return mod

add_outline(head, 0.0105)
add_outline(body, 0.0058, vgroup="Outline_Weight")

# ------------------------------------------------------------------ 2. 56-Bone Mixamo/Unity Humanoid Rig
arm_data = bpy.data.armatures.new("GS_Bboy_Rig")
arm = bpy.data.objects.new("GS_Bboy_Rig", arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones

def add_bone(name, head_pt, tail_pt, parent=None, connect=False, deform=True):
    b = eb.new(name)
    b.head = Vector(head_pt)
    b.tail = Vector(tail_pt)
    b.use_deform = deform
    if parent:
        b.parent = eb[parent]
        b.use_connect = connect
    return b

add_bone("Hips",   (0.0, -0.015, 0.720), (0.0, -0.015, 0.830))
add_bone("Spine",  (0.0, -0.015, 0.830), (0.0, -0.012, 0.935), "Hips", True)
add_bone("Spine1", (0.0, -0.012, 0.935), (0.0, -0.010, 1.040), "Spine", True)
add_bone("Spine2", (0.0, -0.010, 1.040), (0.0, -0.012, 1.135), "Spine1", True)
add_bone("Neck",   (0.0, -0.012, 1.135), (0.0, -0.012, 1.210), "Spine2", True)
add_bone("Head",   (0.0, -0.012, 1.210), (0.0, -0.012, 1.560), "Neck", True)

for side_name, sx in [("Left", 1.0), ("Right", -1.0)]:
    def pt(x, y, z): return (sx * x, y, z)
    add_bone(f"{side_name}Shoulder",     pt(0.040, 0.010, 1.095), pt(0.165, 0.022, 1.080), "Spine2", False)
    add_bone(f"{side_name}Arm",          pt(0.165, 0.022, 1.080), pt(0.292, 0.024, 0.920), f"{side_name}Shoulder", True)
    add_bone(f"{side_name}ArmTwist",     pt(0.228, 0.023, 1.000), pt(0.292, 0.024, 0.920), f"{side_name}Arm", False)
    add_bone(f"{side_name}ForeArm",      pt(0.292, 0.024, 0.920), pt(0.368, 0.008, 0.750), f"{side_name}Arm", True)
    add_bone(f"{side_name}ForeArmTwist", pt(0.330, 0.016, 0.835), pt(0.368, 0.008, 0.750), f"{side_name}ForeArm", False)
    add_bone(f"{side_name}Hand",         pt(0.368, 0.008, 0.750), pt(0.378, -0.005, 0.640), f"{side_name}ForeArm", True)

    fingers = {
        "Thumb":  [(0.352, -0.032, 0.732), (0.340, -0.056, 0.695), (0.330, -0.075, 0.660), (0.318, -0.094, 0.630)],
        "Index":  [(0.378, -0.044, 0.630), (0.370, -0.049, 0.594), (0.360, -0.053, 0.564), (0.346, -0.058, 0.534)],
        "Middle": [(0.385, -0.019, 0.624), (0.381, -0.021, 0.584), (0.373, -0.024, 0.549), (0.360, -0.027, 0.517)],
        "Ring":   [(0.386,  0.008, 0.626), (0.383,  0.007, 0.588), (0.376,  0.007, 0.554), (0.364,  0.007, 0.526)],
        "Pinky":  [(0.383,  0.032, 0.632), (0.378,  0.033, 0.604), (0.371,  0.034, 0.580), (0.362,  0.035, 0.556)],
    }
    for fname, pts in fingers.items():
        add_bone(f"{side_name}Hand{fname}1", pt(*pts[0]), pt(*pts[1]), f"{side_name}Hand", False)
        add_bone(f"{side_name}Hand{fname}2", pt(*pts[1]), pt(*pts[2]), f"{side_name}Hand{fname}1", True)
        add_bone(f"{side_name}Hand{fname}3", pt(*pts[2]), pt(*pts[3]), f"{side_name}Hand{fname}2", True)

    add_bone(f"{side_name}UpLeg",   pt(0.075, -0.012, 0.680), pt(0.084, -0.018, 0.392), "Hips", False)
    add_bone(f"{side_name}Leg",     pt(0.084, -0.018, 0.392), pt(0.092,  0.010, 0.075), f"{side_name}UpLeg", True)
    add_bone(f"{side_name}Foot",    pt(0.092,  0.010, 0.075), pt(0.118, -0.125, 0.022), f"{side_name}Leg", True)
    add_bone(f"{side_name}ToeBase", pt(0.118, -0.125, 0.022), pt(0.125, -0.195, 0.012), f"{side_name}Foot", True)

bpy.ops.armature.select_all(action='SELECT')
bpy.ops.armature.calculate_roll(type='GLOBAL_POS_Y')
bpy.ops.object.mode_set(mode='OBJECT')

# Skin body
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

arm_mod = [m for m in body.modifiers if m.type == 'ARMATURE'][0]
arm_mod.use_deform_preserve_volume = True
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_move_to_index(modifier=arm_mod.name, index=0)

bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_smooth(group_select_mode='BONE_DEFORM', factor=0.35, repeat=2)
bpy.ops.object.vertex_group_limit_total(group_select_mode='BONE_DEFORM', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='BONE_DEFORM', lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')

# Rigid Head skinning for Head, V1 Line, V2 Dots
for ob in (head, face_v1, face_v2):
    vg = ob.vertex_groups.new(name="Head")
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    ob.parent = arm
    am = ob.modifiers.new("Armature", 'ARMATURE')
    am.object = arm
    am.use_deform_preserve_volume = True
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_move_to_index(modifier=am.name, index=0)

bpy.ops.wm.save_as_mainfile(filepath=WIP + "/02_rigged.blend")
print("SAVED wip/02_rigged.blend (v2)")

# ------------------------------------------------------------------ 3. Crisp 3-Band Toon Studio Setup
scene.render.engine = 'BLENDER_EEVEE'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = False

# Light Path World: clean bright light-gray backdrop for camera, LOW ambient (0.14) for lighting so 3-band cel shadows POP!
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
lp = wnt.nodes.new("ShaderNodeLightPath")
bg_cam = wnt.nodes.new("ShaderNodeBackground")
bg_cam.inputs[0].default_value = (0.94, 0.95, 0.97, 1.0)
bg_cam.inputs[1].default_value = 1.0
bg_amb = wnt.nodes.new("ShaderNodeBackground")
bg_amb.inputs[0].default_value = (0.75, 0.80, 0.92, 1.0)
bg_amb.inputs[1].default_value = 0.14
wmix = wnt.nodes.new("ShaderNodeMixShader")
wnt.links.new(lp.outputs["Is Camera Ray"], wmix.inputs["Fac"])
wnt.links.new(bg_amb.outputs["Background"], wmix.inputs[1])
wnt.links.new(bg_cam.outputs["Background"], wmix.inputs[2])
wnt.links.new(wmix.outputs["Shader"], wout.inputs["Surface"])

def add_sun(name, rot_deg, energy):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = energy
    lo = bpy.data.objects.new(name, ld)
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)

add_sun("Key",  (44, 18, -36), 2.1)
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

# Character-space pose helper: converts intuitive character-space Euler (X=pitch forward+, Y=roll right+, Z=yaw left+) into bone local space!
pb = arm.pose.bones
def reset_pose():
    for b in pb:
        b.location = (0, 0, 0)
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (1, 0, 0, 0)
        b.scale = (1, 1, 1)

def pose_char(name, rx=0, ry=0, rz=0, loc=None):
    """Apply rotation in character space (Blender world: +X=character's Left, -Y=Forward, +Z=Up).
    rx>0 pitches forward/up around +X; ry>0 rolls clockwise looking from front; rz>0 yaws counter-clockwise looking from top."""
    b = pb[name]
    b.rotation_mode = 'QUATERNION'
    R_char = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix()
    M_rest = b.bone.matrix_local.to_3x3()
    # Local delta rotation such that M_rest @ R_local == R_char @ M_rest
    R_local = M_rest.transposed() @ R_char @ M_rest
    b.rotation_quaternion = R_local.to_quaternion()
    if loc is not None:
        # Convert character-space translation to bone local space
        b.location = M_rest.transposed() @ Vector(loc)

# Dynamic reference-inspired Hero Bboy Stance!
# Reference image: body angled slightly 3/4, right arm (viewer-left) extended back-down with spread fingers,
# left arm (viewer-right) raised bent forward-up with expressive open hand, knees bent in energetic bboy step!
def apply_hero_stance():
    reset_pose()
    pose_char("Hips", rx=8, ry=-4, rz=-16, loc=(0, 0, -0.08))
    pose_char("Spine", rx=6, ry=2, rz=6)
    pose_char("Spine1", rx=5, ry=2, rz=6)
    pose_char("Spine2", rx=4, ry=2, rz=5)
    pose_char("Head", rx=-10, ry=-3, rz=8)
    # Right arm (character's right = -X) extended outward-back with open stylized hand
    pose_char("RightShoulder", rx=0, ry=-10, rz=-12)
    pose_char("RightArm", rx=-22, ry=34, rz=-18)
    pose_char("RightForeArm", rx=10, ry=8, rz=-8)
    pose_char("RightHand", rx=0, ry=15, rz=-10)
    # Left arm (character's left = +X) raised forward & bent up expressively
    pose_char("LeftShoulder", rx=8, ry=8, rz=10)
    pose_char("LeftArm", rx=42, ry=-48, rz=18)
    pose_char("LeftForeArm", rx=68, ry=-18, rz=15)
    pose_char("LeftHand", rx=10, ry=-12, rz=18)
    # Subtle expressive finger curl
    for s, sg in [("Left", 1), ("Right", -1)]:
        for f in ["Index", "Middle", "Ring", "Pinky"]:
            pose_char(f"{s}Hand{f}1", ry=sg*(18 if s=="Left" else 8))
            pose_char(f"{s}Hand{f}2", ry=sg*(26 if s=="Left" else 12))
            pose_char(f"{s}Hand{f}3", ry=sg*(20 if s=="Left" else 10))
    # Energetic bboy legs (front bent knee, back kick-step)
    pose_char("LeftUpLeg", rx=38, ry=-8, rz=-6)
    pose_char("LeftLeg", rx=-52, ry=0, rz=0)
    pose_char("LeftFoot", rx=14, ry=0, rz=4)
    pose_char("RightUpLeg", rx=-18, ry=12, rz=10)
    pose_char("RightLeg", rx=-48, ry=0, rz=0)
    pose_char("RightFoot", rx=26, ry=0, rz=-6)

# Render V1 & V2 Hero QA
apply_hero_stance()
scene.render.resolution_x = 768; scene.render.resolution_y = 768
look_at(cam, (0.75, -2.95, 0.90), (0.0, 0.0, 0.78))

face_v1.hide_render = False; face_v2.hide_render = True
scene.render.filepath = WIP + "/hero_v1_test.png"
bpy.ops.render.render(write_still=True)

face_v1.hide_render = True; face_v2.hide_render = False
scene.render.filepath = WIP + "/hero_v2_test.png"
bpy.ops.render.render(write_still=True)

# 6 Accurate Extreme Breaking Pose Rig Tests!
cam_d.lens = 50
scene.render.resolution_x = 420; scene.render.resolution_y = 420

def set_pose_baby_freeze():
    reset_pose()
    # Classic Baby Freeze: body pitched sideways/inverted onto right elbow + left hand, legs tucked stylishly
    pose_char("Hips", rx=-40, ry=115, rz=18, loc=(0.0, 0.0, -0.25))
    pose_char("Spine", rx=12, ry=-12, rz=10)
    pose_char("Spine1", rx=12, ry=-10, rz=10)
    pose_char("Head", rx=-22, ry=-20, rz=15)
    pose_char("RightArm", rx=58, ry=42, rz=20)
    pose_char("RightForeArm", rx=78, ry=0, rz=0)
    pose_char("RightHand", rx=-45, ry=0, rz=0)
    pose_char("LeftArm", rx=48, ry=-32, rz=-15)
    pose_char("LeftForeArm", rx=52, ry=0, rz=0)
    pose_char("LeftHand", rx=-50, ry=0, rz=0)
    pose_char("LeftUpLeg", rx=95, ry=-25, rz=15)
    pose_char("LeftLeg", rx=-98, ry=0, rz=0)
    pose_char("RightUpLeg", rx=55, ry=35, rz=-20)
    pose_char("RightLeg", rx=-68, ry=0, rz=0)

def set_pose_headspin():
    reset_pose()
    # Inverted straight on sphere head, legs wide in classic V-splits, arms out for balance!
    pose_char("Hips", rx=180, ry=0, rz=0, loc=(0.0, 0.0, 0.14))
    pose_char("Spine", rx=-6, ry=0, rz=0)
    pose_char("Head", rx=6, ry=0, rz=0)
    pose_char("LeftArm", rx=20, ry=-68, rz=0)
    pose_char("LeftForeArm", rx=40, ry=-15, rz=0)
    pose_char("RightArm", rx=20, ry=68, rz=0)
    pose_char("RightForeArm", rx=40, ry=15, rz=0)
    pose_char("LeftUpLeg", rx=18, ry=-42, rz=0)
    pose_char("LeftLeg", rx=-25, ry=0, rz=0)
    pose_char("RightUpLeg", rx=18, ry=42, rz=0)
    pose_char("RightLeg", rx=-25, ry=0, rz=0)

def set_pose_windmill():
    reset_pose()
    # Windmill mid-sweep: upper back rolling low, wide V-legs whipping in air!
    pose_char("Hips", rx=-105, ry=28, rz=24, loc=(0.0, 0.0, -0.32))
    pose_char("Spine", rx=16, ry=-10, rz=-12)
    pose_char("Head", rx=22, ry=0, rz=0)
    pose_char("LeftArm", rx=55, ry=-48, rz=0)
    pose_char("LeftForeArm", rx=65, ry=0, rz=0)
    pose_char("RightArm", rx=28, ry=62, rz=0)
    pose_char("RightForeArm", rx=38, ry=0, rz=0)
    pose_char("LeftUpLeg", rx=32, ry=-48, rz=0)
    pose_char("LeftLeg", rx=-12, ry=0, rz=0)
    pose_char("RightUpLeg", rx=-12, ry=48, rz=0)
    pose_char("RightLeg", rx=-14, ry=0, rz=0)

def set_pose_deep_squat():
    reset_pose()
    # Deep bboy footwork squat (sixstep ready)
    pose_char("Hips", rx=18, ry=0, rz=0, loc=(0.0, 0.0, -0.30))
    pose_char("Spine", rx=18, ry=0, rz=0)
    pose_char("Head", rx=-24, ry=0, rz=0)
    pose_char("LeftArm", rx=42, ry=-26, rz=0)
    pose_char("LeftForeArm", rx=38, ry=0, rz=0)
    pose_char("RightArm", rx=38, ry=32, rz=0)
    pose_char("RightForeArm", rx=42, ry=0, rz=0)
    pose_char("LeftUpLeg", rx=106, ry=-22, rz=14)
    pose_char("LeftLeg", rx=-118, ry=0, rz=0)
    pose_char("LeftFoot", rx=16, ry=0, rz=0)
    pose_char("RightUpLeg", rx=106, ry=22, rz=-14)
    pose_char("RightLeg", rx=-118, ry=0, rz=0)
    pose_char("RightFoot", rx=16, ry=0, rz=0)

def set_pose_arms_overhead():
    reset_pose()
    # Clean full arms straight overhead (shoulder deformation check!)
    pose_char("Spine", rx=-6, ry=0, rz=0)
    pose_char("LeftShoulder", rx=0, ry=-18, rz=0)
    pose_char("LeftArm", rx=10, ry=-138, rz=0)
    pose_char("LeftForeArm", rx=10, ry=-8, rz=0)
    pose_char("RightShoulder", rx=0, ry=18, rz=0)
    pose_char("RightArm", rx=10, ry=138, rz=0)
    pose_char("RightForeArm", rx=10, ry=8, rz=0)
    pose_char("LeftUpLeg", rx=6, ry=-6, rz=0)
    pose_char("RightUpLeg", rx=6, ry=6, rz=0)

rig_tests = [
    ("Baby Freeze", "baby", set_pose_baby_freeze, (1.2, -2.5, 0.72), (0.0, 0.0, 0.55)),
    ("Headspin (Inverted)", "headspin", set_pose_headspin, (1.0, -2.7, 0.85), (0.0, 0.0, 0.76)),
    ("Windmill Sweep", "windmill", set_pose_windmill, (1.3, -2.5, 0.90), (0.0, 0.0, 0.55)),
    ("Deep Squat (Footwork)", "deep", set_pose_deep_squat, (1.1, -2.4, 0.72), (0.0, 0.0, 0.52)),
    ("Arms Overhead", "arms", set_pose_arms_overhead, (0.4, -3.1, 1.00), (0.0, 0.0, 0.95)),
    ("Toprock Stance", "toprock", apply_hero_stance, (0.8, -2.9, 0.90), (0.0, 0.0, 0.78)),
]

for label, key, fn, cam_pos, tgt in rig_tests:
    fn()
    look_at(cam, cam_pos, tgt)
    scene.render.filepath = f"{WIP}/rt_{key}.png"
    bpy.ops.render.render(write_still=True)

print("PHASE 2 v2 COMPLETE")
