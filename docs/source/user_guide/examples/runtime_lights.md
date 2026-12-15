# Runtime lights

Three point lights replaced every frame with {py:meth}`~gs_nyx_plugin.nyx_camera_sensor.NyxCameraSensor.set_light`, after `scene.build()`: one moves, two fade in and out.

{{ example_10_runtime_lights_screenshot }}

{{ example_10_runtime_lights_video }}

## What it shows

The scene is a floor, a back wall and a few white props, which take the colour of the light they receive. The camera declares four lights at build: a dim directional fill light, then three point lamps. The loop then calls `set_light` three times per frame:

| Light index | Lamp | What changes | What to look for |
|---|---|---|---|
| 1 | White | `pos` | The lamp travels on a circle, and the shadows on the wall turn with it. |
| 2 | Warm | `intensity` | Fades in and out, down to 0. |
| 3 | Cold | `intensity` | Fades in opposition to the warm lamp. |

A few things worth noting:

- **The index is the position in the `lights` list.** The fill light is light 0 and is never touched, so the lamps are lights 1, 2 and 3.
- **`set_light` replaces the light as a whole.** A key left out takes its default, not its previous value. This is why `lamps_at` starts from the full dictionary of each lamp (`{**WARM_LAMP, "intensity": ...}`) and overrides one key.
- **The number of lights is fixed at build.** A light is turned off with an `intensity` of 0, as the warm and cold lamps are twice per loop.
- **Light colours are linear RGB.** `WARM` and `COLD` are the sRGB colours `#ff8000` and `#0080ff` converted to linear values.
- **A point light is not visible by itself.** The glowing ball that follows the white lamp is a separate entity with an `Emission` surface, moved with `set_pos`. It sits just above the lamp, where it casts no shadow on the scene.
- **Lights are shared by every environment.** With `n_envs` above 1, a `set_light` call changes the light in all of them: two environments cannot have different lights in the same frame.

## Source

```{literalinclude} ../../../../examples/10_runtime_lights.py
:language: python
:linenos:
```

Run it:

```bash
uv run python examples/10_runtime_lights.py
```

The MP4 is written to `examples/out/10_runtime_lights.mp4`, and one frame of it to `examples/out/10_runtime_lights.png`. The Sphinx build copies both to `_static/generated/examples/` and embeds them at the top of this page.

## See also

- {doc}`../advanced/lights` — Light types, parameters, units, and updating a light at runtime.
- {doc}`light_types` — Point, directional and spot lights side by side.
- {doc}`attached_camera` — Recording an MP4 with `scene.add_recorder`.
