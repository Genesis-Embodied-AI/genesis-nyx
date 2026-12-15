# Dynamic textures

A `gs.textures.DynamicTexture` is a texture whose content changes after `scene.build()`: a screen, a display, a label, or a pattern randomized per environment. The plugin maps each one to a Nyx texture with one layer per image, so a change costs an upload of the changed images and nothing else.

Dynamic textures need Genesis World 1.6.0 or later.

## Declaring a dynamic texture

Put the texture in the `diffuse_texture` or the `emissive_texture` slot of a surface. Its `variants` are the images it starts from:

```python
import genesis as gs

# One image per environment, white until written
canvas_texture = gs.textures.DynamicTexture(
    resolution = (256, 256),
    variants   = (gs.textures.ColorTexture(color=(1.0, 1.0, 1.0)),),
    is_batched = True,
)

canvas = scene.add_entity(
    morph   = gs.morphs.Plane(plane_size=(1.0, 1.0), tile_size=(1.0, 1.0), fixed=True),
    surface = gs.surfaces.Rough(diffuse_texture=canvas_texture),
)
```

There are two ways to use it, which can be combined:

| Use | Declaration | At runtime |
|---|---|---|
| Write pixels | `is_batched=True`: every environment holds its own image | `entity.set_texture(images)` |
| Switch between prepared images | several `variants` | `entity.set_texture(variant=...)` |

## Writing pixels

`set_texture` takes one image per environment, or the images of the environments listed in `envs_idx`:

```python
import torch

# (n_envs, height, width, 4) RGBA images
images = torch.zeros((scene.n_envs, 256, 256, 4), dtype=torch.uint8, device=gs.device)
images[..., 0] = 255   # red
images[..., 3] = 255   # opaque

canvas.set_texture(images)                          # every environment
canvas.set_texture(images[[0, 2]], envs_idx=[1, 3]) # environments 1 and 3 only

scene.step()
rgb = cam.read().rgb
```

| Slot | Texel format |
|---|---|
| `diffuse_texture` | sRGB, 8 bits per channel (`torch.uint8`) |
| `emissive_texture` | linear, 16-bit float per channel (`torch.float16`); values above 1 glow |

The new pixels show in the next render. Only the images of the environments written are uploaded.

## Switching variants

Each variant is a layer of the texture. Picking one switches the layer an environment samples, with no upload:

```python
screen_texture = gs.textures.DynamicTexture(
    resolution = (256, 256),
    variants   = (
        gs.textures.ImageTexture(image_path="screen_off.png"),
        gs.textures.ImageTexture(image_path="screen_menu.png"),
        gs.textures.ImageTexture(image_path="screen_alert.png"),
    ),
)

# After the build: one variant index per environment
screen.set_texture(variant=[0, 2, 1, 1])
```

`scene.reset()` shows the first variant again in every environment.

## Transparency

The alpha written to a dynamic texture does not by itself make its surface transparent: the opacity mode of the material is decided at build, before any pixel exists (see {doc}`materials`).

| Surface | Result |
|---|---|
| `opacity="transparent"` | Blends by the alpha written. |
| An `opacity` below 1 | Blends; Genesis multiplies the opacity into the alpha it writes. |
| `opacity="opaque"` | The alpha is discarded. |
| None of these | Stays opaque whatever alpha is written. |

## Constraints

- **Rigid entities only.** A dynamic texture on an FEM, PBD, MPM or SPH entity is dropped: the entity draws without it.
- **The mesh needs texture coordinates.** Genesis rejects a dynamic texture on a mesh without them, which includes the `Box` primitive. A `Plane` has them.
- **`diffuse_texture` and `emissive_texture` only.**
- **An emissive dynamic texture makes its surface a pure emitter**, like a static one: its albedo is black. Use two surfaces for a lit canvas and a glowing one.
- **Which material receives the texture:**
  - On a `.glb` / `.gltf` mesh, the material of the visual geometry the surface is set on. Every primitive of the mesh that shares this material shows the texture.
  - On any other geometry (`.obj`, `.stl`, primitives), every material of the entity.
  - On a URDF link with several `<visual>` elements, the texture may land on another visual of the link.
- **No mip maps.** A dynamic texture seen from far away aliases.
- **The first frame after the first write** can differ by a few pixels along the edges of the textured surface. The following frames are stable.

## See also

- {doc}`../examples/dynamic_texture`: an albedo screen and an emissive screen written every frame.
- {doc}`materials`: opacity modes.
- {doc}`../supported_features`: status of every texture slot.
