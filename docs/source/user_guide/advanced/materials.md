# Materials

The plugin has no material type of its own: every entity takes a stock `genesis.surfaces.*` value, and the plugin translates it to a Nyx {py:class}`~gs_nyx.nyx_py_sdk.MaterialAsset` at `scene.build()`. This page explains that translation: what a surface overrides on a mesh that has its own materials, how transparency is decided, and how glass transmits light.

For the status of each surface, property and texture slot, see {doc}`../supported_features`.

## Override or full material

What a surface does depends on the geometry it is set on:

| Geometry | What the surface does |
|---|---|
| A `.glb` / `.gltf` mesh | Overrides only the properties the surface sets. The others keep the value of the materials embedded in the file, see {doc}`gltf_import`. |
| Any other rigid geometry (primitive, `.obj`, `.stl`, URDF, MJCF, terrain) | Same override, over the default Nyx material when the file carries none. |
| A deformable mesh (FEM, PBD, MPM, SPH) | Becomes the whole material: there is no file to fall back on. |

A plain surface such as `gs.surfaces.Default()` therefore leaves a glTF model as its author made it, while `gs.surfaces.Plastic(color=...)` replaces its colour and textures.

## Opacity modes

A Nyx material is in one of three opacity modes. Nyx decides how a surface covers what is behind it from that mode, never from the alpha of its colour alone.

| Mode | The surface | From a Genesis surface | From a glTF material |
|---|---|---|---|
| Opaque | Hides what is behind it. | The default. `opacity="opaque"` forces it. | `alphaMode` `OPAQUE`, or `MASK`, which also clips below `alphaCutoff` |
| Transparent | Blends over what is behind it by its alpha. | An `opacity` below 1, an `opacity_texture`, or `opacity="transparent"` | `alphaMode` `BLEND` |
| Transmissive | Transmits the light of what is behind it, refracted or not depending on the transmission model. | `Glass`, `Water`, or a `BSDF` with `specular_trans > 0` | `KHR_materials_transmission` |

- `opacity` applies to the surfaces with a diffuse lobe. `Glass`, `Water` and `Emission` ignore it.
- `opacity="transparent"` blends by the alpha of the texture, which is how a {doc}`dynamic texture <dynamic_textures>` becomes see-through. `opacity="opaque"` discards that alpha.
- A constant `opacity_texture` sets the alpha. With an image, the alpha comes from the alpha channel of the `diffuse_texture`.
- `Forward` and `FastPathTracer` shade one transparent or transmissive layer per pixel, the closest one. See {doc}`render_modes`.

## Transmission

`Glass`, `Water` and a `BSDF` with `specular_trans > 0` are exported transmissive:

| Property | Value |
|---|---|
| Transmission | 1 for `Glass` and `Water`, `specular_trans` for a `BSDF`. A constant `transmission_texture` scales it by the mean of its channels; an image is ignored. |
| Index of refraction | The surface `ior`, 1.5 when unset. Values below 1 are raised to 1. |
| Tint | The surface colour tints the light that crosses. |
| Roughness | The surface `roughness` blurs the transmitted image. |
| Metalness | Only the dielectric part transmits: a `metallic` of 1 keeps the surface opaque. |

Three things a Genesis surface cannot express:

- **Absorption.** The colour is a tint at the interface, not a density: a thick piece of glass is not darker than a thin one. Absorption over distance only comes from a glTF material (`attenuationDistance` and `attenuationColor` of `KHR_materials_volume`).
- **Subsurface.** The `subsurface` and `thickness` of `Glass` are dropped.
- **Emissive glass.** A surface that emits is a pure emitter and does not transmit.

### Thin wall, thick wall or closed volume

Nyx picks one of three transmission models from the thickness and the sidedness of the material. The table is in {ref}`Transmission models <transmission-models>`; in short:

- A closed mesh (a sphere, a box, a bottle) with a transmissive surface is a **closed volume**: light is refracted when entering, crosses the inside, and is refracted again at the exit face Nyx finds by tracing.
- A `Plane`, or any surface with `double_sided=True`, is a **thin wall**: a sheet with no inside, such as a window pane or a soap bubble. Light crosses it without being refracted: what is behind it is tinted, not displaced.
- A **thick wall**, an open surface that transmits as a slab of a given thickness, is only reachable from a glTF material.

The {doc}`glass example <../examples/glass>` renders the three models side by side.

Set `double_sided=True` on glass that is modelled as an open surface (a windscreen made of one layer of triangles). Left single sided, it is treated as a closed volume and the exit trace finds nothing.

### Glass on a glTF mesh

When the mesh file already has a transmissive material, the result depends on the Genesis surface:

| Genesis surface | Effect on the file's glass |
|---|---|
| Transmissive (`Glass`, `Water`, `BSDF` with `specular_trans`) | Replaces the thickness and the sidedness: the transmission model of the file is lost. |
| Not transmissive, with a `color` or a `diffuse_texture` | Replaces the visuals and forces the opaque mode: the mesh no longer transmits. |
| Anything else (a bare `Default`, `Plastic` or `Rough`, a `roughness` alone, a metal preset) | Keeps the file's model. `double_sided=True` still sets the sidedness, which turns a closed volume from the file into a thick wall. |

## Sidedness

`double_sided=True` makes a surface visible from both sides. Unset or `False`, a mesh keeps the sidedness of its file's own materials, single sided by default. The back of a single sided surface is culled in `Forward` and `FastPathTracer`, and renders black in `RefPathTracer`.

## Emission

`gs.surfaces.Emission`, or any surface with an `emissive` colour or an `emissive_texture`, is exported as a pure emitter: its albedo is set to black and its metalness to 1, so it shows its emission only. Emissive surfaces light the scene in the path traced modes, at a cost described in {doc}`image_quality`.

## Lifecycle

```{warning}
Materials are read at `scene.build()`. Changing a surface afterwards has no effect. The exceptions are the texels of a {doc}`dynamic texture <dynamic_textures>`.
```

## See also

- {doc}`../supported_features`: status of each surface, property and texture slot.
- {doc}`gltf_import`: what is read from the materials of a glTF file.
- {doc}`../examples/materials`: the common surfaces side by side.
