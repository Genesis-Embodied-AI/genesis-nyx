"""Depth of field example for the Nyx renderer plugin.

Four cameras share one pose and differ only by their camera profile: the
first has no depth of field, the others open the aperture and focus on the
pillars far behind, on the subject, then on the prop close to the camera. The
scene has these three depth layers so each focus distance has something to
show. The four renders are tiled into one PNG.

Usage:
    uv run python examples/11_depth_of_field.py
"""

from __future__ import annotations

import math
import os

import torch
from PIL import Image

import genesis as gs
import gs_nyx.nyx_py_renderer as npr
import gs_nyx.nyx_py_sdk as nps
from gs_nyx_plugin.nyx_camera_options import NyxCameraOptions


HERE        = os.path.dirname(__file__)
ENV_MAP     = os.path.join(HERE, "assets", "kloppenheim_07_puresky_4k.hdr")
OUT_DIR     = os.path.join(HERE, "out")
OUTPUT_PATH = os.path.join(OUT_DIR, "11_depth_of_field.png")

# The shot: the camera looks along +y, past the near prop, at the subject, with the pillars and the garland far
# behind. It stands a little to the side, so the three layers overlap without hiding each other.
CAM_POS    = (0.40, -3.6, 1.05)
CAM_LOOKAT = (0.0,   0.0, 1.05)
CAM_RES    = (800, 450)
CAM_FOV    = 30.0

NEAR_PROP_POS   = (0.20, -2.55)
PEDESTAL_HEIGHT = 0.80
FAR_Y           = 5.0
WALL_Y          = 9.0

# Far layer, columns of different metals, whose highlights show the blur: (x, y, height, surface).
PILLARS = [
    (-2.3, 5.8, 1.0, lambda: gs.surfaces.Copper(roughness=0.25)),
    (-1.0, 4.6, 1.5, lambda: gs.surfaces.Aluminium(roughness=0.20)),
    ( 0.4, 5.4, 0.9, lambda: gs.surfaces.Gold(roughness=0.25)),
    ( 1.5, 4.7, 1.3, lambda: gs.surfaces.Iron(roughness=0.30)),
    ( 2.6, 5.9, 1.1, lambda: gs.surfaces.Aluminium(roughness=0.35)),
]

# Far layer, garland: swags of bulbs hanging across the top of the frame and past its edges, in a cycle of colours.
GARLAND_SWAGS      = 3
GARLAND_BULBS      = 37
GARLAND_CENTER_X   = -0.55
GARLAND_HALF_WIDTH = 5.1
GARLAND_TOP        = 2.95
GARLAND_SAG        = 0.45
BULB_COLORS = [(12.0, 0.6, 0.4), (12.0, 5.0, 0.3), (0.8, 10.0, 1.0), (0.6, 3.0, 12.0), (10.0, 0.6, 7.0)]

# The lens of the three cameras with depth of field.
F_STOPS     = 1.4
BOKEH_SCALE = 2.0

# Focus distance of each camera in metres, None for no depth of field: top left, top right, bottom left, bottom right.
FOCUS_DISTANCES = (
    None,
    FAR_Y - CAM_POS[1],
    -CAM_POS[1],
    NEAR_PROP_POS[1] - CAM_POS[1],
)


def write_camera_profile(name: str, focus_distance: float | None) -> str:
    """Write a camera profile, with depth of field when a focus distance is given, and return its path."""
    profile = nps.CameraProfileAsset()
    profile.colorManagement.toneMapper = nps.EToneMapper.Reinhard

    if focus_distance is not None:
        default_f_stops = profile.lens.aperture.apertureFStops

        # Depth of field is on as soon as a bokeh multiplier is above 0.
        profile.lens.focus.focusManualDistance         = focus_distance
        profile.lens.aperture.apertureFStops           = F_STOPS
        profile.lens.aperture.nearBokehRadiusMultiplier = BOKEH_SCALE
        profile.lens.aperture.farBokehRadiusMultiplier  = BOKEH_SCALE

        # Opening the aperture lets more light in: bring the exposure back to the one of the default aperture.
        profile.sensor.exposure.exposureCompensation = -2.0 * math.log2(default_f_stops / F_STOPS)

    profile.set_fov_y(math.radians(CAM_FOV))

    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"11_depth_of_field_{name}.nxcp")
    nps.export_camera_profile_file(path, profile)
    return path


def main() -> None:
    gs.init()

    scene = gs.Scene(
        sim_options=gs.options.SimOptions(dt=0.01),
        show_viewer=False,
    )

    # The checker of the ground plane shows the blur growing away from the focus distance.
    scene.add_entity(morph=gs.morphs.Plane())
    scene.add_entity(
        morph=gs.morphs.Box(pos=(0.0, WALL_Y, 3.0), size=(30.0, 0.1, 6.0), fixed=True, collision=False),
        surface=gs.surfaces.Rough(color=(0.10, 0.10, 0.12)),
    )

    # Near layer: a gold ball on a pedestal, close to the camera.
    near_x, near_y = NEAR_PROP_POS
    scene.add_entity(
        morph=gs.morphs.Box(
            pos=(near_x, near_y, PEDESTAL_HEIGHT / 2), size=(0.1, 0.1, PEDESTAL_HEIGHT), fixed=True, collision=False,
        ),
        surface=gs.surfaces.Rough(color=(0.2, 0.2, 0.2)),
    )
    scene.add_entity(
        morph=gs.morphs.Sphere(pos=(near_x, near_y, PEDESTAL_HEIGHT + 0.07), radius=0.07, fixed=True, collision=False),
        surface=gs.surfaces.Gold(),
    )

    # Middle layer: the subject, a copper ball on a pillar.
    scene.add_entity(
        morph=gs.morphs.Box(pos=(0.0, 0.0, 0.45), size=(0.4, 0.4, 0.9), fixed=True, collision=False),
        surface=gs.surfaces.Plastic(color=(0.85, 0.85, 0.85)),
    )
    scene.add_entity(
        morph=gs.morphs.Sphere(pos=(0.0, 0.0, 1.15), radius=0.25, fixed=True, collision=False),
        surface=gs.surfaces.Copper(),
    )

    # Far layer: metal columns with a ball on top, and a garland of small glowing bulbs above them.
    # Out of focus, each bulb becomes a disc with the shape of the aperture.
    for x, y, height, surface in PILLARS:
        scene.add_entity(
            morph=gs.morphs.Cylinder(pos=(x, y, height / 2), radius=0.25, height=height, fixed=True, collision=False),
            surface=surface(),
        )
        scene.add_entity(
            morph=gs.morphs.Sphere(pos=(x, y, height + 0.2), radius=0.2, fixed=True, collision=False),
            surface=surface(),
        )
    for index in range(GARLAND_BULBS):
        # Position along the garland: each unit is one swag, a parabola hanging from its two ends.
        along = GARLAND_SWAGS * index / (GARLAND_BULBS - 1)
        swag  = along % 1.0
        scene.add_entity(
            morph=gs.morphs.Sphere(
                pos=(
                    GARLAND_CENTER_X + GARLAND_HALF_WIDTH * (2.0 * along / GARLAND_SWAGS - 1.0),
                    FAR_Y,
                    GARLAND_TOP - GARLAND_SAG * 4.0 * swag * (1.0 - swag),
                ),
                radius=0.035, fixed=True, collision=False,
            ),
            surface=gs.surfaces.Emission(emissive=BULB_COLORS[index % len(BULB_COLORS)]),
        )

    env_map            = nps.EnvironmentMapAsset()
    env_map.texture    = ENV_MAP
    env_map.layout     = nps.EEnvMapLayout.LongLat
    env_map.multiplier = 0.3

    key_light = {
        "type":      "directional",
        "dir":       (0.4, 0.6, -0.7),
        "color":     (1.0, 0.97, 0.92),
        "intensity": 2.0,
    }

    # The four cameras share everything but their profile.
    cams = []
    for index, focus_distance in enumerate(FOCUS_DISTANCES):
        cams.append(scene.add_sensor(NyxCameraOptions(
            res            = CAM_RES,
            pos            = CAM_POS,
            lookat         = CAM_LOOKAT,
            camera_profile = write_camera_profile(str(index), focus_distance),
            spp            = 64,
            denoise        = True,
            render_mode    = npr.ERenderMode.FastPathTracer,
            env_maps       = (env_map,),
            lights         = [key_light],
        )))

    scene.build()
    scene.step()

    # Tile the cameras into a 2 x 2 grid.
    frames = [cam.read().rgb for cam in cams]
    top    = torch.cat([frames[0], frames[1]], dim=1)
    bottom = torch.cat([frames[2], frames[3]], dim=1)
    grid   = torch.cat([top, bottom], dim=0).cpu().numpy()

    Image.fromarray(grid).save(OUTPUT_PATH)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
