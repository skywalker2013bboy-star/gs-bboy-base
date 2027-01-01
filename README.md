# GS Bboy Base Model

A blank, smooth, white-skinned 3D breakdancing (**bboy**) base character model built in the **GS house cel-shaded style**, designed so game engines and other bots can dress, customize, retarget, and animate it freely for breaking games (toprock, footwork, freezes, windmills, headspins).

| V1 — Clean Horizontal Line | V2 — Stylized Dot Eyes |
| :---: | :---: |
| ![GS Bboy V1 Line Hero](renders/hero_v1_line.png) | ![GS Bboy V2 Dots Hero](renders/hero_v2_dots.png) |

---

## Face Versions

Both versions share the exact same blank base body, proportions, smooth white skin shader, inverted-hull black ink outline, and 56-bone humanoid rig. The combined file (`gs_bboy_base.*`) includes both face meshes (`Face_V1_Line` and `Face_V2_Dots`) so you can toggle between them in one asset, and each version is also exported standalone.

![Face Comparison](renders/face_comparison.png)

- **V1 (`Face_V1_Line`)**: A single crisp, minimalist horizontal ink line across eye level. **No expressions** (intentionally clean and minimal).
- **V2 (`Face_V2_Dots`)**: Minimalist stylized black dot eyes sitting flush on the sphere surface, with **12 expressions** exported as Blender shape keys / glTF & FBX morph targets.

### V2 Dot-Eye Expressions (12)

![V2 Expression Sheet](renders/v2_expression_sheet.png)

| # | Expression Name | Shape Key / Morph Target | Description |
| :-: | :--- | :--- | :--- |
| 1 | **Neutral** | `Basis` (all keys `0.0`) | Clean vertical oval dot eyes sitting flush on the sphere |
| 2 | **Happy** | `Happy` | Crisp upward `^ ^` happy arcs |
| 3 | **Blink** | `Blink` | Clean horizontal closed-eye slits |
| 4 | **Focused** | `Focused` | Determined inward-slanted eyes |
| 5 | **Surprised** | `Surprised` | Larger wide-open dot eyes |
| 6 | **Sad** | `Sad` | Outer-drooping slanted dots |
| 7 | **Angry** | `Angry` | Sharply V-angled intense strokes |
| 8 | **Wink** | `Wink` | Left eye closed arc, right eye open dot |
| 9 | **Cool** | `Cool` | Half-lidded flat-top relaxed eyes |
| 10 | **Dizzy** | `Dizzy` | Crisp minimalist `X  X` eyes |
| 11 | **Excited** | `Excited` | Tall, bright wide-open dots |
| 12 | **Confused** | `Confused` | Asymmetric raised/lowered dots |

---

## Model Specifications

| Variant | Triangles (with outlines) | Bones | Morph Targets | Animations | Emissive Materials (glTF/GLB) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Combined Base** (`gs_bboy_base.*`) | 53,176 | 56 | 11 + Basis (on `Face_V2_Dots`) | 7 | None (0) |
| **V1 Line** (`gs_bboy_v1_line.*`) | 50,712 | 56 | 0 | 7 | None (0) |
| **V2 Dots** (`gs_bboy_v2_dots.*`) | 52,128 | 56 | 11 + Basis | 7 | None (0) |

- **Height**: ~1.52 m (sphere head radius `0.215 m`, feet grounded cleanly at `Z = 0.0`)
- **Skinning**: Max 4 bone influences per vertex (glTF/Unity standard), normalized, smooth deformation across shoulders, elbows, hips, knees, wrists, and all 5 fingers. Head and face meshes are rigidly weighted 100% to `Head` so the sphere and facial markings never distort during headspins or freezes.
- **Shaders & Outlines**:
  - In `.blend` source files: 2-band flat graphic EEVEE cel/toon shader (`Toon_White_Flat2D`: pure white base + one crisp cool-gray shadow band, zero bump/gradients for a 2D-from-all-angles look), and shadow-transparent inverted-hull `Outline_Black` Solidify shell (tapered on fingers via `Outline_Weight`).
  - In `.glb`, `.gltf`, `.fbx`, and `.obj` exports: clean PBR Principled BSDF materials with **zero emission** so models never wash out in engines, with the inverted-hull black outline baked into the skinned mesh.

---

## Rig & Extreme Breaking Pose Tests

![Extreme Pose Rig Test Sheet](renders/rig_test_sheet.png)

### 56-Bone Mixamo / Unity-Humanoid Skeleton (`GS_Bboy_Rig`)

- **Core (6)**: `Hips`, `Spine`, `Spine1`, `Spine2`, `Neck`, `Head`
- **Left Arm & Hand (21)**: `LeftShoulder`, `LeftArm`, `LeftArmTwist`, `LeftForeArm`, `LeftForeArmTwist`, `LeftHand`, `LeftHandThumb1..3`, `LeftHandIndex1..3`, `LeftHandMiddle1..3`, `LeftHandRing1..3`, `LeftHandPinky1..3`
- **Right Arm & Hand (21)**: `RightShoulder`, `RightArm`, `RightArmTwist`, `RightForeArm`, `RightForeArmTwist`, `RightHand`, `RightHandThumb1..3`, `RightHandIndex1..3`, `RightHandMiddle1..3`, `RightHandRing1..3`, `RightHandPinky1..3`
- **Legs & Feet (8)**: `LeftUpLeg`, `LeftLeg`, `LeftFoot`, `LeftToeBase`, `RightUpLeg`, `RightLeg`, `RightFoot`, `RightToeBase`

### Included In-Place Actions (7)

| Action Name | Frames (24 fps) | Type | Description |
| :--- | :---: | :--- | :--- |
| `APose_Rest` | 1–2 | Rest | Neutral A-pose for Mixamo / Unity / Godot retargeting |
| `Idle` | 1–49 | Loop | Bboy rhythm bounce & loose stylized hands |
| `Toprock` | 1–49 | Loop | Classic Indian-step toprock groove |
| `Sixstep` | 1–49 | Loop | Low crouch footwork sweep cycle |
| `Freeze_Baby` | 1–25 | Loop/Hold | Side-supported Baby Freeze balance |
| `Windmill` | 1–49 | Loop | Full 360° rolling windmill with wide V-legs |
| `Headspin` | 1–37 | Loop | Full 360° inverted headspin on the sphere head |

---

## Views & 360° Turntable

![V2 Four Views](renders/views_v2_dots.png)

![360 Turntable Sheet](renders/turntable_sheet.png)

---

## Repository Contents

```text
gs-bboy-base/
├── models/
│   ├── gs_bboy_base.{blend,glb,gltf,bin,fbx,obj,mtl}     # Combined (both toggleable faces)
│   ├── gs_bboy_v1_line.{blend,glb,gltf,bin,fbx,obj,mtl}  # V1 Clean Horizontal Line
│   └── gs_bboy_v2_dots.{blend,glb,gltf,bin,fbx,obj,mtl}  # V2 Stylized Dot Eyes (12 expressions)
├── renders/
│   ├── hero_v1_line.png, hero_v2_dots.png                # 1024x1024 studio hero shots
│   ├── face_comparison.png                               # V1 vs V2 close-up comparison
│   ├── views_v1_line.png, views_v2_dots.png              # Front, 3/4, Side, Back
│   ├── v2_expression_sheet.png                           # All 12 V2 minimalist dot expressions
│   ├── rig_test_sheet.png                                # 6 extreme breaking pose tests
│   └── turntable_sheet.png, turntable_360.{mp4,gif}      # 360-degree turnaround
├── sprites/
│   ├── hero_v1_line.png, hero_v2_dots.png                # Transparent PNG hero sprites
│   ├── freeze_baby.png, headspin.png                     # Transparent PNG action sprites
│   └── idle_sheet.png, toprock_sheet.png                 # 4-frame transparent sprite strips
└── scripts/
    ├── 01_build_mesh.py
    ├── 02_rig_and_mats.py
    ├── 03_animate_and_polish.py
    ├── 04_render_all.py
    └── 05_export_all.py
```

---

## Engine Usage

### Unity (Humanoid)
1. Import `models/gs_bboy_v2_dots.fbx` (or `.glb` via glTFast).
2. In the **Rig** tab, set **Animation Type** to `Humanoid` and click **Apply** — standard Mixamo/Unity bone names auto-map cleanly (including all 30 finger bones).
3. For V2 expressions, drive the `SkinnedMeshRenderer` blendshapes (`Happy`, `Blink`, `Focused`, `Surprised`, `Sad`, `Angry`, `Wink`, `Cool`, `Dizzy`, `Excited`, `Confused`) on `Face_V2_Dots`.

### Godot 4
1. Drop `models/gs_bboy_base.glb` (or `v1_line` / `v2_dots`) into your project.
2. In the combined model, toggle `Face_V1_Line.visible` / `Face_V2_Dots.visible`.
3. Play actions via `AnimationPlayer` and drive V2 expressions via `blend_shapes/<Name>` on `Face_V2_Dots`.

### Three.js
```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

const loader = new GLTFLoader();
loader.load('models/gs_bboy_base.glb', (gltf) => {
  scene.add(gltf.scene);
  // Toggle face version:
  gltf.scene.getObjectByName('Face_V1_Line').visible = false;
  const dots = gltf.scene.getObjectByName('Face_V2_Dots');
  dots.visible = true;
  // Blend V2 expression (e.g. Happy):
  dots.morphTargetInfluences[dots.morphTargetDictionary['Happy']] = 1.0;
  // Play breaking animation:
  const mixer = new THREE.AnimationMixer(gltf.scene);
  mixer.clipAction(gltf.animations.find(a => a.name === 'Toprock')).play();
});
```

---

## Credits & License
- Minimalist stylized all-quad cartoon body built with clean Catmull-Clark subdivision modeling in Blender for a 2D-from-all-angles graphic silhouette (boxy-soft torso, even-width tube arms, cartoon 5-finger hands, baggy-pant-like soft tube legs, chunky rounded blank sneaker feet).
