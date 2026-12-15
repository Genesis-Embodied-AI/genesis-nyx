# Depth of field

A Nyx camera is a pinhole by default: everything is sharp. Depth of field blurs what is in front of and behind a focus plane, with the bokeh of a physical aperture. It is configured in the camera profile (see {doc}`camera_profiles`), not in {py:class}`~gs_nyx_plugin.nyx_camera_options.NyxCameraOptions`.

Depth of field is a post-process on the rendered image. It works in the `Forward`, `FastPathTracer` and `RefPathTracer` render modes.

## Enabling it

Depth of field is off until one of the two bokeh radius multipliers of the aperture is above 0. Build a profile in Python, set the focus and the aperture, and reference the exported file from the camera:

```python
import math
import gs_nyx.nyx_py_sdk as nps
from gs_nyx_plugin.nyx_camera_options import NyxCameraOptions

profile = nps.CameraProfileAsset()
profile.set_fov_y(math.radians(40.0))
profile.colorManagement.toneMapper = nps.EToneMapper.Reinhard

# Focus on what is 1.5 m away
profile.lens.focus.focusManualDistance = 1.5

# Blur the foreground and the background
profile.lens.aperture.nearBokehRadiusMultiplier = 1.0
profile.lens.aperture.farBokehRadiusMultiplier  = 1.0

nps.export_camera_profile_file("dof_profile.nxcp", profile)

cam = scene.add_sensor(NyxCameraOptions(
    res            = (1280, 720),
    pos            = (0.0, -1.5, 0.5),
    lookat         = (0.0, 0.0, 0.3),
    camera_profile = "dof_profile.nxcp",
))
```

A profile built this way starts from the SDK defaults, where the tone mapper is `Off`. The plugin's own default profile uses Reinhard, hence the line that sets it.

## Parameters

### Focus: `lens.focus` ({py:class}`~gs_nyx.nyx_py_sdk.LensFocusData`)

| Field | Default | Meaning |
|---|---|---|
| `focusManualDistance` | `3.5` | Distance from the sensor to the focus plane, in metres. Raised to the closest distance the lens can focus at. |
| `focusDepth` | `0.0` | Depth of the region around the focus plane that stays sharp. |

### Aperture: `lens.aperture` ({py:class}`~gs_nyx.nyx_py_sdk.LensApertureData`)

| Field | Default | Meaning |
|---|---|---|
| `apertureFStops` | `4.0` | Aperture in f-stops. A lower number is a wider aperture and a stronger blur. It also sets the exposure, see below. |
| `nearBokehRadiusMultiplier` | `0.0` | Scale on the blur radius in front of the focus plane. `0` disables the foreground blur, `1` keeps the radius the lens gives. |
| `farBokehRadiusMultiplier` | `0.0` | Same, behind the focus plane. |
| `bladeCount` | `5` | Number of aperture blades, the number of sides of the bokeh polygon. At least 3. |
| `bladeCurvature` | `0.5` | Curvature of the blades: how round the bokeh polygon is. |
| `apertureRotation` | `0.0` | Rotation of the bokeh polygon, in degrees. |

### Optics: `lens.optical`

| Field | Default | Meaning |
|---|---|---|
| `focalLength` | from a 60° field of view | Focal length in millimetres. A longer lens blurs more at the same aperture. |
| `focusBreathing` | `0.0` | How much the field of view shifts with the focus distance, from 0 (none) to 1. |

The size of the blur follows the physical lens: it grows with the focal length, with the aperture (a lower `apertureFStops`), and with the distance to the focus plane.

## Aperture and exposure

The aperture is shared with the exposure of the camera: opening it by one stop doubles the brightness of the image, as on a real camera. To change the blur without changing the brightness, compensate with the shutter speed or the ISO of the profile. See {ref}`Exposure <camera-exposure>`.

## Constraints

- The profile is read at `scene.build()`. The focus distance cannot be changed afterwards.
- There is no autofocus: `focusManualDistance` is the only way to place the focus plane.
- The Genesis camera fields `aperture`, `focal_len` and `focus_dist` are ignored. Use the profile.

## See also

- {doc}`../examples/depth_of_field`: the same shot with no depth of field, then focused far, mid and near.
- {doc}`camera_profiles`: the profile file, its other fields and the tone mappers.
- {doc}`image_quality`: anti-aliasing and sampling.
