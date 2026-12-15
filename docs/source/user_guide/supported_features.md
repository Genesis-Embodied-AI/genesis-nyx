# Supported features

A quick map of what the Nyx plugin renders and what it doesn't. Use this page to decide whether your Genesis scene will work as-is, need a small tweak, or hit a hard limit.

Legend: ✅ supported · ⚠️ partial / has caveats · ❌ not supported

## Solvers

The plugin reads geometry from five Genesis solvers. Anything else is invisible to Nyx.

| Solver | Status | Notes |
|---|---|---|
| Rigid | ✅ | Drives rigid bodies, URDFs, MJCFs, drones, primitives, terrain. |
| FEM | ✅ | Live vertices, fixed topology (no remeshing). |
| PBD | ✅ | Same path as FEM. Only PBD entities backed by a mesh or primitive morph render — particle-only PBD is filtered out. |
| MPM | ⚠️ | Solids render through a skinned mesh; fluids (liquid/sand/snow) via per-frame marching-cubes reconstruction. `vis_mode="particle"` is unsupported and raises at build with an actionable message. |
| SPH | ⚠️ | Liquids render via the same per-frame surface reconstruction as MPM fluids. `vis_mode="particle"` is unsupported and raises at build. |
| SF (smoke) | ❌ | Eulerian grid not consumed. |
| Tool, Avatar | ❌ | Not consumed. |

```{note}
Genesis's MPM tutorial defaults to `vis_mode="particle"`. Switch it to `"visual"` (solids) or `"recon"` (fluids) when porting that tutorial to Nyx.
```

## Entities and morphs

| Morph | Status | Notes |
|---|---|---|
| `Box`, `Sphere`, `Cylinder`, `Plane` | ✅ | Native Nyx primitives — no mesh triangulation. |
| `Mesh` (`.obj`, `.stl`, `.glb`, `.gltf`) | ✅ | `.glb`/`.gltf` keep their embedded materials. |
| `Mesh` (`.dae`) | ❌ | Passed through, but Nyx has no Collada importer — load will fail. |
| `Mesh` (`.usd*`) | ⚠️ | Not validated. The renderer now ships a USD importer, but the plugin still hands USD morphs over at vgeom level, so embedded USD materials are not preserved. |
| `URDF` | ✅ | Picking works at link-name granularity. |
| `MJCF` | ✅ | Visual geometry is transcoded to OBJ at export time. |
| `Drone` | ✅ | Renders fine; propeller spin shows up only if the rigid solver writes the propeller transforms. |
| `Terrain` | ✅ | Procedural OBJ export per build. |
| Capsule / ellipsoid (URDF/MJCF visual geom) | ⚠️ | Falls back to a triangulated mesh instead of Nyx's native capsule primitive. Renders correctly, just less efficient. |
| `Nowhere` (emitters) | ❌ | No particle visualization. |

For texture files, `.png`, `.jpg`, `.bmp`, `.tga`, `.hdr`, and `.exr` are all supported. `.webp` and `.tiff` will fail to load on the Nyx side.

## Surfaces and materials

The plugin maps `genesis.surfaces.*` to a single Disney-style PBR slot. {doc}`advanced/materials` explains the mapping, {doc}`advanced/gltf_import` what is read from a glTF file.

| Surface | Status | Notes |
|---|---|---|
| `Plastic`, `Rough`, `Smooth`, `Default`, `BSDF` | ✅ | Generic PBR. A `BSDF` with `specular_trans > 0` transmits with that factor and its `ior`, unless its `metallic` is 1; `diffuse_trans` is dropped. |
| `Metal` (incl. `Gold`, `Copper`, `Iron`, …) | ✅ | 8 named metals via a color lookup; no spectral complex IOR. |
| `Emission` | ⚠️ | Emission is set, but the surface's base albedo is forced to black and metalness to 1.0 — emissive geometry reads as self-lit only. |
| `Glass`, `Water` | ⚠️ | Transmissive: full transmission with the surface `ior` and roughness, the colour tints the transmitted light. A closed mesh transmits as a solid volume, a `Plane` or a `double_sided` surface as a thin wall, see [Transmission models](#transmission-models). `subsurface` and `thickness` are dropped, and no absorption is derived from the colour. |
| `Collision` | ✅ | Treated as plastic. |

(transmission-models)=
### Transmission models

Nyx picks how a transmissive material transmits light from its thickness and its sidedness. An open mesh (a quad, a plane) is a wall, thin or thick; a closed mesh is a volume.

| Model | Thickness | Sidedness | Genesis surface | glTF material |
|---|---|---|---|---|
| Thin wall: a sheet with no inside, light crosses it without being refracted | 0 or unset | either | `Glass`, `Water` or a transmissive `BSDF` on a `Plane`, or with `double_sided=True` | `KHR_materials_transmission` without a `KHR_materials_volume` `thicknessFactor` |
| Thick wall: the surface transmits as a slab of that thickness, so a quad behaves like a box built on it | > 0 | double | ❌ no Genesis surface produces it | `thicknessFactor` > 0 and `doubleSided` |
| Closed volume: the mesh bounds the medium, light is refracted at the entry face and at the exit face, which Nyx finds by tracing and derives the thickness from | > 0 | single | Any other `Glass`, `Water` or transmissive `BSDF` | `thicknessFactor` > 0, single sided |

- A closed volume needs a closed mesh: on an open one the exit trace misses.
- A transmissive Genesis surface set on a `.glb` / `.gltf` mesh replaces the thickness and the sidedness of the file, so the model of the file is lost.

### PBR properties

| Property | Status |
|---|---|
| `color` (RGBA) | ✅ |
| `opacity` | ✅ albedo alpha, and a transparent material when below 1; `opacity="transparent"` and `opacity="opaque"` force the mode. Not applied to `Glass`, `Water` or `Emission` |
| `roughness`, `metallic`, `emissive` | ✅ |
| `double_sided` | ⚠️ `True` makes a mesh double sided; unset or `False` keeps the sidedness of the mesh file's own materials. On `Glass` / `Water` it selects the thin-wall transmission. `Forward` and `FastPathTracer` cull the back face of a single-sided mesh, `RefPathTracer` renders it black |
| `ior` | ✅ on transmissive surfaces |
| `smooth` flag | ❌ |

### Textures

| Slot | Status |
|---|---|
| `diffuse_texture` | ✅ `image_color` tints the texture |
| `normal_texture` | ✅ |
| `emissive_texture` | ✅ `image_color` tints the emission |
| `opacity_texture` | ⚠️ a constant sets the albedo alpha and makes the material transparent below 1; an alpha image makes it transparent too, its alpha comes from the albedo texture |
| `transmission_texture` | ⚠️ a constant scales the transmission; an image is ignored |
| `roughness` / `metallic` / `specular` / `thickness` textures | ❌ — only the scalar values |
| `ColorTexture` (single-color "texture") | ⚠️ used as `diffuse_texture` or `emissive_texture`; ignored in the other slots |
| `DynamicTexture` (`diffuse_texture` / `emissive_texture`) | ⚠️ see {doc}`advanced/dynamic_textures`. Rigid entities only. On a glTF mesh it targets the material of its visual geometry; on any other mesh it replaces the texture of every material. Its alpha blends only when the surface sets `opacity="transparent"` or an `opacity` below 1 |
| `BatchTexture` | ❌ |

## Lighting and environment

```{important}
Lighting is configured through {py:class}`~gs_nyx_plugin.nyx_camera_options.NyxCameraOptions`, **not** Genesis `VisOptions`. Any lights you set on `gs.options.VisOptions(lights=...)` are ignored by Nyx — see {doc}`advanced/lights`.
```

| Feature | Status |
|---|---|
| Point light | ✅ |
| Directional light | ✅ |
| Spot light | ✅ |
| Ambient light | ❌ |
| Shadow toggle | ✅ |
| Runtime light update | ✅ {py:meth}`~gs_nyx_plugin.nyx_camera_sensor.NyxCameraSensor.set_light` replaces a light after the build; lights cannot be added or removed |
| HDRI environment map | ✅ via `NyxCameraOptions.env_maps`; per-env switching supported for domain randomization; optional box parallax correction (see {doc}`advanced/environment_maps`) |
| Light fields (gaussian splats) | ✅ |
| Area lights (rectangle / sphere / disc / tube) | ❌ |

## Cameras

| Property | Status |
|---|---|
| Pinhole model | ✅ |
| Depth of field | ⚠️ through a `camera_profile` file only, as a post-process. See {doc}`advanced/depth_of_field` |
| Fisheye / orthographic | ❌ |
| `res`, `pos`, `lookat`, `up`, `fov`, `near`, `far` | ✅ |
| `spp`, `denoise`, `anti_aliasing` | ✅ see {doc}`advanced/image_quality` |
| Tone mapper (`Off` / `Reinhard` / `Neutral` / `ACES_1_3` / `LUT`) | ✅ through a `camera_profile` file; Reinhard by default. See {doc}`advanced/camera_profiles` |
| Lens model (focal length, f-stop, distortion, chromatic aberration, vignette) and sensor model (exposure, noise) | ⚠️ through a `camera_profile` file only; `fov` is ignored when a profile is set |
| `gpu_vendor` (NVIDIA / AMD GPU selection) | ✅ applies to the shared renderer |
| Render mode ({py:attr}`~gs_nyx.nyx_py_renderer.ERenderMode.Forward` / {py:attr}`~gs_nyx.nyx_py_renderer.ERenderMode.FastPathTracer` / {py:attr}`~gs_nyx.nyx_py_renderer.ERenderMode.RefPathTracer` / {py:attr}`~gs_nyx.nyx_py_renderer.ERenderMode.Debug`) | ✅ — must be the **same across all cameras** in the scene. See {doc}`advanced/render_modes` |
| Attached camera (mount on entity/link with offset) | ✅ — see {doc}`examples/attached_camera` |
| Runtime pose update | ✅ |
| Genesis `aperture`, `focal_len` fields | ❌ ignored; use the camera profile's `lens.aperture` / `lens.optical` instead |

## Sensors / output channels

| Channel | Status |
|---|---|
| RGB (`uint8`, `(B, H, W, 3)` on the renderer's GPU, a CUDA, ROCm or Metal torch device) | ✅ |
| Depth | ❌ |
| Segmentation | ❌ |
| Normals / world-position / optical-flow passes | ❌ |

Non-visual sensors (IMU, contact, force, proximity, temperature grid) are unaffected — they run through Genesis directly.

## Multi-environment

Multi-env (`n_envs > 1`) is batched: the plugin uploads the state of every environment in one copy and Nyx renders every (env, camera) pair in a single native call, with no per-env Python work, synchronization or memcpy. GPU render time still grows with the number of (env, camera) pairs. Each environment can show a different HDRI for domain randomization. Heterogeneous morphs (a different mesh per env) are not supported, see {doc}`examples/multi_camera_multi_env`.

## GPUs

| Vendor | Status |
|---|---|
| NVIDIA (CUDA torch build) | ✅ |
| AMD (ROCm torch build) | ✅ see {doc}`advanced/gpu_backends` |
| Apple silicon (default torch build, macOS 26+) | ✅ through Metal, new in `gs-nyx` 0.1.11; see {doc}`advanced/gpu_backends` |
| Intel / other | ❌ no matching torch compute backend |
| CPU-only torch (Windows, Linux) | ❌ Nyx has no CPU renderer |

## Bottom line

You're on the well-trodden path if your scene uses **rigid bodies, articulated robots (URDF/MJCF), FEM/PBD cloth, MPM solids, PBR materials including glass, point/directional/spot lights, and HDRI environments**.

Expect rough edges if you rely on **fluids/smoke, particle rendering, area lights, depth or segmentation passes, ambient lighting from Genesis `VisOptions`, or runtime topology changes**.

The bugs and missing features that matter most in practice are listed in {doc}`known_limitations`. For the operational details behind these caveats (scene lifecycle, GPU backend requirement, multi-camera constraints), continue to {doc}`advanced/sensor_lifecycle` and {doc}`advanced/gpu_backends`.
