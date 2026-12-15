# Depth of field

The same shot through four cameras that differ only by their camera profile: one without depth of field, three with the aperture open and the focus at three distances.

{{ example_11_depth_of_field_screenshot }}

## What it shows

The scene has three depth layers: a gold ball close to the camera, a copper ball on a pillar in the middle, and metal columns under a garland of small bulbs far behind. The four cameras share one pose:

| Tile | Profile | What to look for |
|---|---|---|
| Top left | No depth of field | Everything is sharp, as with the plugin's default profile. |
| Top right | f/1.4, focused on the columns | The far layer is sharp, the gold ball is blurred. |
| Bottom left | f/1.4, focused on the subject | The subject is sharp, the gold ball is blurred, the far layer is slightly soft. |
| Bottom right | f/1.4, focused on the gold ball | The gold ball is sharp, everything behind it is blurred, and the bulbs and highlights turn into pentagons. |

A few things worth noting:

- **Depth of field comes from the camera profile.** `write_camera_profile` builds a {py:class}`~gs_nyx.nyx_py_sdk.CameraProfileAsset`, writes it with {py:func}`~gs_nyx.nyx_py_sdk.export_camera_profile_file`, and the camera takes the path in `camera_profile`. The profile is read at build: the focus cannot change afterwards.
- **It is off until a bokeh multiplier is above 0.** `nearBokehRadiusMultiplier` and `farBokehRadiusMultiplier` are 0 by default. The example sets both to `BOKEH_SCALE`, which also scales the size of the blur.
- **Opening the aperture brightens the image.** The aperture is part of the exposure, so f/1.4 lets in about eight times more light than the default f/4. The script lowers `exposureCompensation` by the same number of stops, which is why the four tiles have the same brightness. See {ref}`Exposure <camera-exposure>`.
- **The shape of the blur is the shape of the aperture.** The pentagons come from the default five blades (`bladeCount`).
- **Small bright things show the blur best.** The bulbs are `Emission` surfaces, and the balls are metals so they carry a sharp highlight. Large matte surfaces only get softer.
- **One scene, several profiles.** Each camera has its own profile; the lights and the environment map are the same for all four.

## Source

```{literalinclude} ../../../../examples/11_depth_of_field.py
:language: python
:linenos:
```

Run it:

```bash
uv run python examples/11_depth_of_field.py
```

The PNG is written to `examples/out/11_depth_of_field.png`, next to the four profile files the script writes. The Sphinx build copies the PNG to `_static/generated/examples/11_depth_of_field.png` and embeds it at the top of this page.

## See also

- {doc}`../advanced/depth_of_field` — Focus, aperture and bokeh parameters.
- {doc}`../advanced/camera_profiles` — The profile file, exposure and tone mapping.
- {doc}`multi_camera_multi_env` — Several cameras in one scene.
