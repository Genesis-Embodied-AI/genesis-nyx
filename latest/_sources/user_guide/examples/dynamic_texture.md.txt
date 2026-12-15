# Dynamic texture

Two screens written every frame with `set_texture`, in four parallel environments. One is an albedo screen, the other an emissive screen: the dark scene shows what separates them.

{{ example_09_dynamic_texture_screenshot }}

{{ example_09_dynamic_texture_video }}

## What it shows

Each of the four tiles is one environment. They share the same scene, and every environment has its own image on both screens, in a hue of its own.

| Screen | Surface | Texels written | What to look for |
|---|---|---|---|
| Left | `Rough(diffuse_texture=DynamicTexture(...))` | sRGB, `torch.uint8` | The rings are dim: the screen only shows as much as the scene lights it, and the scene is dark. |
| Right | `Rough(emissive_texture=DynamicTexture(...))` | linear, `torch.float16` | The bands glow whatever the lighting, and they light the floor and the spheres in front of the screen. |

A few things worth noting:

- **`is_batched=True` gives every environment its own image.** `set_texture` takes a `(n_envs, height, width, 4)` tensor, built on the GPU with `torch` and written without leaving it.
- **A new image every frame.** The loop calls `set_texture` on both screens before each `scene.step()`. The pixels written show in the next render.
- **The emissive values are not limited to 1.** The script multiplies the image by `EMISSION_INTENSITY`. This is what turns the screen into a light source: the coloured light on the floor is indirect lighting computed by `FastPathTracer`.
- **An emissive surface is a pure emitter.** It has no albedo, which is why the example uses one screen per behaviour. A screen that is both lit and glowing needs two surfaces.
- **The screens are `Plane` morphs.** A dynamic texture needs texture coordinates, which a `Plane` has and a `Box` does not. Setting `tile_size` to `plane_size` shows the image once instead of tiling it.
- **The recorder takes any function.** `scene.add_recorder` calls `tiled_frame` after each step, which reads the batched `(N_ENVS, H, W, 3)` tensor of the camera and tiles it 2 x 2 into one frame of the video.

## Source

```{literalinclude} ../../../../examples/09_dynamic_texture.py
:language: python
:linenos:
```

Run it:

```bash
uv run python examples/09_dynamic_texture.py
```

The MP4 is written to `examples/out/09_dynamic_texture.mp4`, and one frame of it to `examples/out/09_dynamic_texture.png`. The Sphinx build copies both to `_static/generated/examples/` and embeds them at the top of this page.

## See also

- {doc}`../advanced/dynamic_textures` — Declaring a dynamic texture, texel formats, variants, transparency and constraints.
- {doc}`multi_camera_multi_env` — Reading batched frames from several environments.
- {doc}`attached_camera` — Recording an MP4 with `scene.add_recorder`.
