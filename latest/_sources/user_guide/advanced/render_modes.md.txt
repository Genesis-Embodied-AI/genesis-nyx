# Render modes

Nyx renders a frame in one of four modes, selected by the `render_mode` field of {py:class}`~gs_nyx_plugin.nyx_camera_options.NyxCameraOptions`. All the Nyx cameras of a scene must use the same mode.

```python
import gs_nyx.nyx_py_renderer as npr
from gs_nyx_plugin.nyx_camera_options import NyxCameraOptions

cam = scene.add_sensor(NyxCameraOptions(
    res         = (1280, 720),
    render_mode = npr.ERenderMode.FastPathTracer,
))
```

| Mode | What it is | Use it for |
|---|---|---|
| {py:attr}`~gs_nyx.nyx_py_renderer.ERenderMode.Forward` | Rasterizer. Direct lighting, shadows and the environment map, no light bouncing between surfaces. | The highest frame rate, when indirect lighting does not matter. |
| {py:attr}`~gs_nyx.nyx_py_renderer.ERenderMode.FastPathTracer` | Hybrid: rasterized visibility and direct lighting, path traced indirect lighting. The default. | Training data and most renders. |
| {py:attr}`~gs_nyx.nyx_py_renderer.ERenderMode.RefPathTracer` | Reference path tracer. Renders the scene as authored, without the approximations of the other two. | Ground truth to compare the other modes against, and final images. |
| {py:attr}`~gs_nyx.nyx_py_renderer.ERenderMode.Debug` | Replaces the image with the view picked by `debug_view` ({py:class}`~gs_nyx.nyx_py_renderer.EDebugView`): albedo, normals, roughness, ... | Inspecting what the renderer received. |

## What each mode honours

| | `Forward` | `FastPathTracer` | `RefPathTracer` |
|---|---|---|---|
| Indirect lighting | ❌ | ✅ | ✅ |
| `spp` | ignored | samples of the indirect lighting | samples of the whole image |
| `denoise` | ignored | denoises the indirect lighting | denoises the whole image |
| `anti_aliasing` MSAA modes | ✅ | ✅ | ❌ the image is not multisampled |
| Camera profile (lens, depth of field, exposure, tone mapping) | ✅ | ✅ | ✅ |
| Gaussian splats and light fields | ✅ | ✅ | ✅ |

A scene with no geometry renders through the `Forward` path whatever the mode.

## Transparency and glass

The modes differ most on transparent and transmissive surfaces (see {doc}`materials`):

| | `Forward` and `FastPathTracer` | `RefPathTracer` |
|---|---|---|
| How they are rendered | In a pass of their own, over the image of the opaque surfaces. | By the path tracer, like any other surface. |
| Layers | One per pixel, the closest. A transparent surface behind another one does not show through it. | Every surface a path crosses. |
| What is seen through glass | Opaque surfaces only. | Everything. |
| Shadow of a transparent or transmissive surface | Opaque. | Lets through the light the surface lets through, with its tint. |
| Indirect lighting | In `FastPathTracer`, the bounces do not see transparent and transmissive surfaces. | Paths bounce on them and cross them. |

In every mode the colour of a `Glass` surface tints what is seen through it.

## Back faces

The back of a single sided surface is culled in `Forward` and `FastPathTracer`: the surface is invisible from behind. In `RefPathTracer` it renders black. Set `double_sided=True` on the surface to see both sides in every mode.

## Choosing a mode

- Start with `FastPathTracer`. It is the default and the mode the examples use.
- Switch to `Forward` when the frame rate matters more than indirect lighting, for instance with many environments. Scenes lit mostly by an environment map lose the least.
- Use `RefPathTracer` to check whether an artefact comes from an approximation of the fast modes, and for scenes that rely on stacked transparent surfaces or coloured shadows through glass. It needs many more samples for a clean image, see {doc}`image_quality`.

## See also

- {doc}`image_quality`: `spp`, denoising and anti-aliasing.
- {doc}`materials`: opacity modes and transmission.
- {doc}`sensor_lifecycle`: why all cameras share one mode.
