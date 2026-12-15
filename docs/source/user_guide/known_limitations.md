# Known limitations

Bugs and missing features that change what you see or what you can do, with the workaround when there is one. For harmless log messages, see {doc}`known_issues`. For the full feature matrix, see {doc}`supported_features`.

Issue numbers link to the [issue tracker](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues), where you can follow the fix or add details.

## Robots and meshes

| Limitation | Workaround | Issue |
|---|---|---|
| **OBJ with several materials or sub-objects.** An `.obj` mesh that Genesis splits into several visual geometries is drawn once per geometry, each copy whole and in a single colour. The copies overlap, and only one follows the entity. | Convert the mesh to `.glb`, which is loaded whole with its materials, or merge it into one object with one material. | [#13](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/13) |
| **URDF links with several `<visual>` elements.** Only the first visual of a link is rendered. | Merge the visuals of a link into one mesh, so each link has a single `<visual>`. | [#23](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/23) |
| **MJCF unnamed bodies.** Unnamed bodies can share one name in the exported scene: one of them is posed, the others stay at the world origin. | Name every body of the model. | [#25](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/25) |
| **Several textured MJCF entities.** The textured MJCF entities of one scene all render with the texture of one of them. | | [#22](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/22) |
| **GLB materials with the same name.** Two `.glb` files whose embedded materials have the same name can end up sharing one material. | Give the materials distinct names. | [#17](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/17) |
| **Collada.** `.dae` meshes are not loaded. | Convert to `.glb` or `.obj`. | |
| **`.webp` and `.tiff` textures** are not loaded. | Convert to `.png` or `.jpg`. | |
| **Capsules and ellipsoids** of URDF and MJCF models render as triangle meshes. Correct, but slower than a native primitive. | | |

## Cameras and outputs

| Limitation | Workaround | Issue |
|---|---|---|
| **RGB only.** No depth, segmentation, normal or optical flow output. | | [#21](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/21) |
| **Pinhole only.** No fisheye, orthographic or custom lens model. Radial distortion is available through a {doc}`camera profile <advanced/camera_profiles>`. | | [#27](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/27) |
| **`scene.add_camera()` cameras are not rendered by Nyx.** Only cameras added with `scene.add_sensor(NyxCameraOptions(...))` are. | | |
| **No debug shapes.** Genesis debug drawing (frames, lines, contact arrows) does not appear in Nyx images. | | [#9](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/9) |

## Lighting and materials

| Limitation | Workaround | Issue |
|---|---|---|
| **One transparent layer per pixel** in `Forward` and `FastPathTracer`. | Use `RefPathTracer`, see {doc}`advanced/render_modes`. | |
| **Opaque shadows under glass** in `Forward` and `FastPathTracer`. | Use `RefPathTracer`. | |
| **No area lights, no ambient light.** | Use an environment map for ambient lighting, see {doc}`advanced/environment_maps`. | |
| **Emissive meshes are costly** as the main light source of a path traced scene. | Light the scene with explicit lights, see {doc}`advanced/image_quality`. | [#28](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/28) |
| **No participating media.** Smoke, fog and volumetric scattering are not rendered. | | |
| **No particle rendering.** Fluids render as a reconstructed surface (`vis_mode="recon"`); `vis_mode="particle"` raises at build. | | |

## Scene lifecycle

| Limitation | Workaround | Issue |
|---|---|---|
| **The scene is fixed at `scene.build()`.** Entities, materials, environment maps and camera options cannot be added or changed afterwards. | Camera poses, light parameters and dynamic textures can: see {doc}`advanced/sensor_lifecycle`, {doc}`advanced/lights` and {doc}`advanced/dynamic_textures`. | |
| **Fixed topology for FEM and PBD.** Tearing and remeshing are not followed. | | |
| **All cameras share one render mode and one set of lights.** | | |

## Platform and scale

| Limitation | Workaround | Issue |
|---|---|---|
| **No aarch64 Linux wheels.** | | [#16](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/16) |
| **Very large Gaussian splat scenes** can crash at load. Reproduced with 30 million Gaussians. | Reduce the splat count. | [#29](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/29) |
| **Images are not bit-identical across processes.** The same state rendered in two processes can give different pixels in some images of larger scenes, with or without the denoiser. | Compare images with a tolerance. | [#26](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues/26) |
| **No CPU rendering.** Nyx needs a GPU with hardware ray tracing, see {doc}`installation`. | | |

## Reporting a problem

If you hit something that is not on this page, open an issue on the [tracker](https://github.com/Genesis-Embodied-AI/genesis-nyx/issues) with the script, the versions of `gs-nyx`, `gs-nyx-plugin` and `genesis-world`, and your GPU and driver.
