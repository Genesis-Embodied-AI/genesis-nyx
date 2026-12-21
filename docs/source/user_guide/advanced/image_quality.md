# Image quality and performance

Three fields of {py:class}`~gs_nyx_plugin.nyx_camera_options.NyxCameraOptions` trade image quality against render time: `spp`, `denoise` and `anti_aliasing`. This page explains what each one does and how to choose it. What they apply to depends on the render mode, see {doc}`render_modes`.

```python
import gs_nyx.nyx_py_renderer as npr
import gs_nyx.nyx_py_sdk as nps
from gs_nyx_plugin.nyx_camera_options import NyxCameraOptions

cam = scene.add_sensor(NyxCameraOptions(
    res           = (1280, 720),
    render_mode   = npr.ERenderMode.FastPathTracer,
    spp           = 32,
    denoise       = True,
    anti_aliasing = nps.EAntiAliasing.MSAA_8X,
))
```

All three are read at `scene.build()` and cannot be changed afterwards.

## Samples per pixel

`spp` (default `16`) is the number of light paths traced per pixel. More samples give less noise and cost more time.

| Render mode | What `spp` samples |
|---|---|
| `Forward` | Nothing: the field is ignored. |
| `FastPathTracer` | The path traced indirect lighting. |
| `RefPathTracer` | The whole image, direct lighting included, so it usually needs more samples than `FastPathTracer` for the same noise level. |

## Denoising

`denoise` (default `True`) runs a denoiser on the path traced part of the image: the indirect lighting in `FastPathTracer`, the whole image in `RefPathTracer`. `Forward` ignores it.

- With the denoiser, a low `spp` gives a clean image, at the price of some smoothing of fine indirect detail.
- Without it, the noise is the true sampling noise. Turn it off for reference images rendered at a high `spp`, or when the downstream model should see sensor-like noise.

## Anti-aliasing

`anti_aliasing` takes a value of {py:class}`~gs_nyx.nyx_py_sdk.EAntiAliasing`:

| Value | Technique | Notes |
|---|---|---|
| `Off` | No anti-aliasing. | |
| `FXAA` | Post-process edge smoothing. | |
| `SMAA` | Post-process edge smoothing. | |
| `MSAA_2X`, `MSAA_4X`, `MSAA_8X` | Multisampling: geometry is rasterized at 2, 4 or 8 samples per pixel. | `MSAA_8X` is the default. Memory and time grow with the sample count. `Forward` and `FastPathTracer` only: `RefPathTracer` renders without multisampling. |

## What makes a frame slow

- **Resolution and the number of (environment, camera) pairs.** Render time grows with both. Every camera renders into a buffer of the largest resolution among the cameras of the scene, so one large camera raises the memory used by all.
- **`spp`**, in the path traced modes.
- **Emissive meshes.** Emissive surfaces light the scene in the path traced modes, but they are found by the bounces of the paths rather than sampled as lights. A scene lit mainly by emissive meshes, such as an interior lit by emissive panels, is noisier and slower to render than the same scene lit by point, spot or directional lights. Prefer explicit lights (see {doc}`lights`) for the main lighting, and keep emissive surfaces for what must be seen glowing.
- **Fluids.** MPM and SPH fluids are meshed again on the CPU at every step.
- **Genesis on the CPU.** When Genesis simulates on the CPU, the state of the scene is copied to the GPU at every step.

Rendering is lazy: a frame is rendered when {py:meth}`~gs_nyx_plugin.nyx_camera_sensor.NyxCameraSensor.read` is called, not at `scene.step()`. Steps that are not read cost no render time.

## Suggested settings

| Goal | Settings |
|---|---|
| Fastest | `Forward`, `SMAA` |
| Training data | `FastPathTracer`, `spp` 16 to 64, `denoise=True`, `MSAA_8X` |
| Reference image | `RefPathTracer`, a high `spp`, `denoise=False` |

## See also

- {doc}`render_modes`: what each mode computes.
- {doc}`sensor_lifecycle`: when a frame is rendered.
