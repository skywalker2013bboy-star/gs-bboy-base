"""Phase 2 (Stylized 2D-in-3D Redo): Flat 2-Band Graphic Toon Shader + Uniform Black Outline + 56-Bone Mixamo/Unity Rig + QA Renders."""
import bpy, math, json
from mathutils import Vector, Euler

ROOT = "/workspace/characters/gs-bboy"
WIP = ROOT + "/wip"

bpy.ops.wm.open_mainfile(filepath=WIP + "/01_mesh.blend")
scene = bpy.context.scene

body = bpy.data.objects["GS_Bboy_Body"]
head = bpy.data.objects["GS_Bboy_Head"]
face_v1 = bpy.data.objects["Face_V1_Line"]
face_v2 = bpy.data.objects["Face_V2_Dots"]

with open(WIP + "/rig_joints.json") as f:
    RJ = json.load(f)

# ------------------------------------------------------------------ 1. Flat Graphic 2-Band Toon Shader (2D-in-all-angles look!)
def make_flat_2band_white():
    mat = bpy.data.materials.new("Toon_White_Flat2D")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (650, 0)
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); dif.location = (-200, 0)
    dif.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); s2r.location = (0, 0)
    nt.links.new(dif.outputs["BSDF"], s2r.inputs["Shader"])

    # STRICT 2-BAND CONSTANT RAMP: crisp pure white base + ONE crisp graphic shadow band, zero gradients, zero bump!
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (220, 0)
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.78, 0.81, 0.87, 1.0)  # single crisp cool-gray graphic shadow band
    cr.elements[1].position = 0.36
    cr.elements[1].color = (1.0, 1.0, 1.0, 1.0)    # crisp pure white base
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])

    emit = nt.nodes.new("ShaderNodeEmission"); emit.location = (460, 0)
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    mat.diffuse_color = (1.0, 1.0, 1.0, 1.0)
    return mat

def make_ink_black(name="Ink_Black", shadow_transparent=False, backface_cull=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (400, 0)
    emit = nt.nodes.new("ShaderNodeEmission"); emit.location = (0, 60)
    emit.inputs["Color"].default_value = (0.006, 0.006, 0.010, 1.0)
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

M_SKIN = make_flat_2band_white()
M_INK = make_ink_black("Ink_Black", shadow_transparent=False, backface_cull=False)
M_OUTLINE = make_ink_black("Outline_Black", shadow_transparent=True, backface_cull=True)

for ob, mat in [(body, M_SKIN), (head, M_SKIN), (face_v1, M_INK), (face_v2, M_INK)]:
    ob.data.materials.clear()
    ob.data.materials.append(mat)

# Strong uniform black outline on Head & Body, tapering cleanly ONLY on the slender fingers so they stay crisp & separated!
wr_x = abs(RJ["Left"]["wrist"][0])
vg_ol = body.vertex_groups.new(name="Outline_Weight")
for v in body.data.vertices:
    # Distance past wrist outward along X
    if abs(v.co.x) > wr_x + 0.040:
        w = 0.42  # crisp thinner outline on fingers
    elif abs(v.co.x) > wr_x + 0.005:
        w = 0.70  # palm
    else:
        w = 1.0   # uniform bold cartoon outline on torso, arms, legs, sneaker feet!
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
        mod.thickness_vertex_group = 0.38
    return mod

add_outline(head, 0.0110)
add_outline(body, 0.0088, vgroup="Outline_Weight")

# ------------------------------------------------------------------ 2. 56-Bone Mixamo / Unity-Humanoid Rig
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

# Core spine & head
add_bone("Hips",   (0.0, 0.0, 0.66), (0.0, 0.0, 0.76))
add_bone("Spine",  (0.0, 0.0, 0.76), (0.0, 0.0, 0.87), "Hips", True)
add_bone("Spine1", (0.0, 0.0, 0.87), (0.0, 0.0, 0.97), "Spine", True)
add_bone("Spine2", (0.0, 0.0, 0.97), (0.0, 0.0, 1.06), "Spine1", True)
add_bone("Neck",   (0.0, 0.0, 1.06), (0.0, 0.0, 1.14), "Spine2", True)
add_bone("Head",   (0.0, 0.0, 1.14), (0.0, 0.0, 1.50), "Neck", True)

for side_name, sx in [("Left", 1.0), ("Right", -1.0)]:
    sd = RJ[side_name]
    sh = Vector(sd["shoulder"])
    el = Vector(sd["elbow"])
    wr = Vector(sd["wrist"])
    ht = Vector(sd["hand_tip"])

    add_bone(f"{side_name}Shoulder",     (sx * 0.04, 0.0, 1.02), sh, "Spine2", False)
    add_bone(f"{side_name}Arm",          sh, el, f"{side_name}Shoulder", True)
    add_bone(f"{side_name}ArmTwist",     sh.lerp(el, 0.5), el, f"{side_name}Arm", False)
    add_bone(f"{side_name}ForeArm",      el, wr, f"{side_name}Arm", True)
    add_bone(f"{side_name}ForeArmTwist", el.lerp(wr, 0.5), wr, f"{side_name}ForeArm", False)
    add_bone(f"{side_name}Hand",         wr, ht, f"{side_name}ForeArm", True)

    for fname in ["Thumb", "Index", "Middle", "Ring", "Pinky"]:
        pts = [Vector(p) for p in sd["fingers"][fname]]
        add_bone(f"{side_name}Hand{fname}1", pts[0], pts[1], f"{side_name}Hand", False)
        add_bone(f"{side_name}Hand{fname}2", pts[1], pts[2], f"{side_name}Hand{fname}1", True)
        add_bone(f"{side_name}Hand{fname}3", pts[2], pts[3], f"{side_name}Hand{fname}2", True)

    # Legs & Chunky Sneaker Feet
    add_bone(f"{side_name}UpLeg",   (sx * 0.088, 0.000, 0.63), (sx * 0.096, -0.004, 0.35), "Hips", False)
    add_bone(f"{side_name}Leg",     (sx * 0.096, -0.004, 0.35), (sx * 0.100,  0.004, 0.09), f"{side_name}UpLeg", True)
    add_bone(f"{side_name}Foot",    (sx * 0.100,  0.004, 0.09), (sx * 0.105, -0.095, 0.03), f"{side_name}Leg", True)
    add_bone(f"{side_name}ToeBase", (sx * 0.105, -0.095, 0.03), (sx * 0.105, -0.165, 0.02), f"{side_name}Foot", True)

bpy.ops.armature.select_all(action='SELECT')
bpy.ops.armature.calculate_roll(type='GLOBAL_POS_Y')
bpy.ops.object.mode_set(mode='OBJECT')
print(f"GS_Bboy_Rig created: {len(arm_data.bones)} bones")

# ------------------------------------------------------------------ 3. Clean Skinning
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

arm_mod = [m for m in body.modifiers if m.type == 'ARMATURE'][0]
arm_mod.use_deform_preserve_volume = True
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_move_to_index(modifier=arm_mod.name, index=0)

bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_smooth(group_select_mode='BONE_DEFORM', factor=0.38, repeat=2)
bpy.ops.object.vertex_group_limit_total(group_select_mode='BONE_DEFORM', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='BONE_DEFORM', lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')

# Verify 0 unweighted vertices
deform_names = {b.name for b in arm_data.bones if b.use_deform}
deform_indices = {vg.index for vg in body.vertex_groups if vg.name in deform_names}
unweighted = sum(1 for v in body.data.vertices if sum(g.weight for g in v.groups if g.group in deform_indices) < 0.01)
print(f"GS_Bboy_Body unweighted vertices: {unweighted}")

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
print("SAVED wip/02_rigged.blend (Stylized 2D-in-3D)")

# ------------------------------------------------------------------ 4. Quick 4-View + Hero QA Render
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = False

world = bpy.data.worlds.new("FlatStudioWorld")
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

ld = bpy.data.lights.new("Key", 'SUN'); ld.energy = 2.0
lo = bpy.data.objects.new("Key", ld)
lo.rotation_euler = (math.radians(42), math.radians(16), math.radians(-34))
scene.collection.objects.link(lo)

cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 58
cam = bpy.data.objects.new("Cam", cam_d)
scene.collection.objects.link(cam); scene.camera = cam

def look_at(obj, loc, target):
    obj.location = Vector(loc)
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

face_v1.hide_render = True; face_v2.hide_render = False
scene.render.resolution_x = 480; scene.render.resolution_y = 640
for vn, cp in [("front", (0.0, -3.1, 0.78)), ("34", (1.75, -2.55, 0.82)), ("side", (3.1, 0.0, 0.78)), ("back", (0.0, 3.1, 0.78))]:
    look_at(cam, cp, (0.0, 0.0, 0.76))
    scene.render.filepath = f"{WIP}/qa2d_{vn}.png"
    bpy.ops.render.render(write_still=True)

print("QA 4-VIEW DONE")
