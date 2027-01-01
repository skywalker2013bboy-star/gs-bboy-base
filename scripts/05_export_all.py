"""Phase 5: Export All Formats (.glb, .gltf+.bin, .fbx, .obj+.mtl) for Combined Base, V1 Line, and V2 Dots — with clean PBR materials (no emission) & GLB verification."""
import bpy, os, struct, json

ROOT = "/workspace/characters/gs-bboy"
MODELS = ROOT + "/models"

def swap_to_export_pbr_materials():
    """Replace EEVEE ShaderToRGB Emission toon shaders with clean PBR Principled BSDF (0 emission!) so engines never get washed-out white glow."""
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        if "White" in mat.name or "Skin" in mat.name:
            bsdf.inputs["Base Color"].default_value = (0.95, 0.955, 0.97, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.42
            bsdf.inputs["Metallic"].default_value = 0.0
        else:
            bsdf.inputs["Base Color"].default_value = (0.01, 0.01, 0.015, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.92
            bsdf.inputs["Metallic"].default_value = 0.0
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 0.0
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        if "Outline" in mat.name:
            mat.use_backface_culling = True

def remove_non_model_objects():
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)

def export_bundle(blend_path, prefix):
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    remove_non_model_objects()
    # Ensure all meshes are visible for export (including both faces in combined base!)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_viewport = False
            o.hide_render = False
    swap_to_export_pbr_materials()
    # Apply Outline Solidify on Body & Head (which have no shape keys) so the inverted-hull black outline survives into GLB/glTF/FBX while keeping Armature + Face_V2_Dots morph targets intact!
    for o in bpy.data.objects:
        if o.type == 'MESH' and "Outline" in o.modifiers and not o.data.shape_keys:
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier="Outline")

    # Count evaluated triangles (including Solidify outlines)
    dg = bpy.context.evaluated_depsgraph_get()
    total_tris = 0
    for o in bpy.data.objects:
        if o.type == 'MESH':
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            me.calc_loop_triangles()
            total_tris += len(me.loop_triangles)
            ev.to_mesh_clear()

    # 1) GLB (embedded binary, skins + morph targets + all 7 actions!)
    glb_path = f"{MODELS}/{prefix}.glb"
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        export_cameras=False,
        export_lights=False,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_skins=True,
        export_morph=True,
        export_yup=True,
        export_apply=False,
    )

    # 2) glTF Separate (.gltf + .bin)
    gltf_path = f"{MODELS}/{prefix}.gltf"
    bpy.ops.export_scene.gltf(
        filepath=gltf_path,
        export_format='GLTF_SEPARATE',
        export_cameras=False,
        export_lights=False,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_skins=True,
        export_morph=True,
        export_yup=True,
        export_apply=False,
    )

    # 3) FBX (armature + mesh + all actions + shape keys)
    fbx_path = f"{MODELS}/{prefix}.fbx"
    bpy.ops.export_scene.fbx(
        filepath=fbx_path,
        use_selection=False,
        object_types={'ARMATURE', 'MESH'},
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_actions=True,
        bake_anim_use_nla_strips=False,
        path_mode='AUTO',
    )

    # 4) OBJ + MTL (clean posed/rest static mesh with outlines)
    obj_path = f"{MODELS}/{prefix}.obj"
    bpy.ops.wm.obj_export(
        filepath=obj_path,
        export_materials=True,
        export_uv=True,
        export_normals=True,
        apply_modifiers=True,
    )

    # Verify GLB JSON
    with open(glb_path, "rb") as f:
        magic, ver, length = struct.unpack("<4sII", f.read(12))
        chunk_len, chunk_type = struct.unpack("<I4s", f.read(8))
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))

    emissive_mats = [m.get("name") for m in gltf.get("materials", []) if m.get("emissiveFactor") not in (None, [0, 0, 0], [0.0, 0.0, 0.0])]
    morph_counts = [len(p.get("targets", [])) for m in gltf.get("meshes", []) for p in m.get("primitives", []) if p.get("targets")]
    joint_counts = [len(s.get("joints", [])) for s in gltf.get("skins", [])]
    anim_names = [a.get("name") for a in gltf.get("animations", [])]
    print(f"=== EXPORTED {prefix} ===")
    print(f"  eval_tris={total_tris} | glb={os.path.getsize(glb_path)//1024}KB | fbx={os.path.getsize(fbx_path)//1024}KB | obj={os.path.getsize(obj_path)//1024}KB")
    print(f"  GLB meshes={len(gltf.get('meshes', []))} skins={joint_counts} morph_targets={morph_counts} anims={len(anim_names)} ({anim_names})")
    print(f"  GLB emissive_mats={emissive_mats}")

export_bundle(MODELS + "/gs_bboy_base.blend", "gs_bboy_base")
export_bundle(MODELS + "/gs_bboy_v1_line.blend", "gs_bboy_v1_line")
export_bundle(MODELS + "/gs_bboy_v2_dots.blend", "gs_bboy_v2_dots")
print("PHASE 5 EXPORTS COMPLETE")
