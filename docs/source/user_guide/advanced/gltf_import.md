# glTF import

A `gs.morphs.Mesh` that points at a `.glb` or `.gltf` file is handed to Nyx as the file itself, so Nyx reads its geometry and its materials with its own importer. This page lists what that importer reads. It applies whenever the Genesis surface does not override the property, see {doc}`materials`.

Other mesh formats (`.obj`, `.stl`) and the visual geometry of MJCF models do not go through this importer.

## Materials

| glTF feature | Status | Notes |
|---|---|---|
| `baseColorFactor`, `baseColorTexture` | ✅ | |
| `metallicFactor`, `roughnessFactor`, `metallicRoughnessTexture` | ✅ | |
| `normalTexture` | ✅ | `scale` is not read. |
| `occlusionTexture` | ⚠️ | Not read as a separate texture: `Forward` takes the occlusion from the red channel of `metallicRoughnessTexture`, as in a packed occlusion-roughness-metalness map. The path traced modes compute occlusion themselves and ignore it. |
| `emissiveFactor`, `emissiveTexture` | ✅ | An emissive texture without a factor emits at full strength. |
| `KHR_materials_emissive_strength` | ✅ | Multiplies the emission, texture included. Values above 1 are kept, negative ones clamp to 0. |
| `alphaMode` | ✅ | `BLEND` makes the material transparent. `MASK` keeps it opaque and clips below `alphaCutoff`. |
| `doubleSided` | ✅ | Decides the sidedness unless the Genesis surface sets `double_sided=True`. |
| `KHR_materials_transmission` | ✅ | `transmissionFactor` makes the material transmissive. A fully metallic material stays opaque. `transmissionTexture` is not read. |
| `KHR_materials_volume` | ✅ | `thicknessFactor` selects the transmission model with `doubleSided`, see {ref}`Transmission models <transmission-models>`. `attenuationDistance` and `attenuationColor` give the absorption. `thicknessTexture` is not read. |
| `KHR_materials_ior` | ✅ | Values below 1 are raised to 1. |
| `KHR_materials_anisotropy` | ⚠️ | See [Anisotropy](#anisotropy). |
| `KHR_texture_transform` | ❌ | |
| Other material extensions (clearcoat, sheen, specular, iridescence, ...) | ❌ | Ignored: the material renders with its base PBR properties. |

### Anisotropy

`anisotropyStrength` is read and clamped to 0.95. Nyx stores the anisotropy as one signed value, along the tangent or along the bitangent: an `anisotropyRotation` of ±90° flips it, any other rotation is ignored. `anisotropyTexture` is not read.

## Samplers

| glTF feature | Status | Notes |
|---|---|---|
| `wrapS` / `wrapT` | ✅ | `REPEAT`, `CLAMP_TO_EDGE` and `MIRRORED_REPEAT`, per axis. |
| `magFilter` / `minFilter` | ✅ | All six minification filters map exactly. `NEAREST` and `LINEAR` minification name no mip mode and stay on the first mip. A sampler without filters is linear with linear mips. |
| One sampler per texture | ⚠️ | A Nyx material has a single sampler. The importer takes the one of the base colour texture, else of the normal, metallic-roughness or emissive texture, in that order, without a warning when the other textures use a different one. |

## Geometry

| glTF feature | Status | Notes |
|---|---|---|
| `POSITION`, `NORMAL`, `TEXCOORD_0` | ✅ | |
| `COLOR_0` | ⚠️ | Imported, and shown by the `VertexColor` debug view. |
| `TANGENT`, `TEXCOORD_1` and above | ❌ | Not read. |
| Cameras, lights (`KHR_lights_punctual`), skins, animations | ❌ | Not imported. Cameras and lights come from {py:class}`~gs_nyx_plugin.nyx_camera_options.NyxCameraOptions`. |

## Textures

Embedded images (in a `.glb`) and external image files are both loaded. The supported image formats are those listed in {doc}`../supported_features`.

## See also

- {doc}`materials`: what a Genesis surface overrides on a glTF material.
- {doc}`../supported_features`: mesh and texture formats.
