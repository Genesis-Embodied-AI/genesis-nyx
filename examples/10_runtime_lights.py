"""Runtime lights example for the Nyx renderer plugin.

Three point lights are declared at build, then replaced every frame with
``NyxCameraSensor.set_light``. A white lamp travels on a circle, so its
position changes; a warm lamp and a cold lamp fade in and out in turn, so
their intensity changes, down to 0 when they are off. The scene is dark and
its props are white, so every change of a light shows. The frames are
recorded to one MP4, and one of them is saved as a PNG.

Usage:
    uv run python examples/10_runtime_lights.py
"""

from __future__ import annotations

import math
import os

from PIL import Image

import genesis as gs
import gs_nyx.nyx_py_renderer as npr
import gs_nyx.nyx_py_sdk as nps
from gs_nyx_plugin.nyx_camera_options import NyxCameraOptions


HERE        = os.path.dirname(__file__)
ENV_MAP     = os.path.join(HERE, "assets", "kloppenheim_07_puresky_4k.hdr")
OUTPUT_PATH = os.path.join(HERE, "out", "10_runtime_lights.mp4")
STILL_PATH  = os.path.join(HERE, "out", "10_runtime_lights.png")

# The lights repeat after DURATION seconds, so the video loops.
FPS         = 30
DURATION    = 6.0
STILL_FRAME = 25

CAM_RES = (1280, 720)

# Light colours are linear RGB: these are the sRGB colours #ff8000 and #0080ff.
WARM = (1.0, 0.216, 0.0)
COLD = (0.0, 0.216, 1.0)

# A dim fill light, so the scene stays readable while the lamps are off.
FILL_LIGHT = {
    "type":      "directional",
    "dir":       (0.25, 0.6, -0.75),
    "color":     (0.8, 0.9, 1.0),
    "intensity": 0.35,
}
# The three lamps, in the order of their light indices after the fill light.
MOVING_LAMP = {
    "type":      "point",
    "pos":       (0.0, -1.5, 1.7),
    "color":     (1.0, 1.0, 1.0),
    "intensity": 45.0,
    "range":     12.0,
}
WARM_LAMP = {
    "type":      "point",
    "pos":       (-1.7, -0.7, 1.4),
    "color":     WARM,
    "intensity": 150.0,
    "range":     12.0,
}
COLD_LAMP = {
    "type":      "point",
    "pos":       (1.7, -0.7, 1.4),
    "color":     COLD,
    "intensity": 150.0,
    "range":     12.0,
}

# The circle the moving lamp travels on: centre, radii along x and y, height.
ORBIT_CENTER = (0.0, -1.0)
ORBIT_RADII  = (1.8, 0.9)
ORBIT_HEIGHT = 1.7
# The marker is a glowing ball just above the moving lamp, where it casts no shadow on the scene.
MARKER_OFFSET = 0.12

# White props, so they take the colour of the lamps: (shape, x, y, size).
PROPS = [
    ("box",      -1.5,  0.6, 0.50), ("cylinder", -0.9, -0.1, 0.70), ("sphere", -0.4,  0.7, 0.30),
    ("cylinder",  0.2,  0.1, 1.00), ("box",       0.8,  0.6, 0.70), ("sphere",  1.3, -0.1, 0.25),
    ("box",       1.8,  0.7, 0.40),
]


def lamps_at(time: float) -> tuple[dict, dict, dict]:
    """The three lamps at a time in seconds."""
    phase = 2.0 * math.pi * time / DURATION

    moving = {
        **MOVING_LAMP,
        "pos": (
            ORBIT_CENTER[0] + ORBIT_RADII[0] * math.sin(phase),
            ORBIT_CENTER[1] - ORBIT_RADII[1] * math.cos(phase),
            ORBIT_HEIGHT,
        ),
    }

    # The warm lamp and the cold one fade in opposition, twice per loop. Each reaches 0, which turns it off.
    level = 0.5 - 0.5 * math.cos(2.0 * phase)
    warm  = {**WARM_LAMP, "intensity": WARM_LAMP["intensity"] * level}
    cold  = {**COLD_LAMP, "intensity": COLD_LAMP["intensity"] * (1.0 - level)}

    return moving, warm, cold


def main() -> None:
    gs.init()

    scene = gs.Scene(
        sim_options=gs.options.SimOptions(dt=1.0 / FPS),
        show_viewer=False,
    )

    scene.add_entity(
        morph=gs.morphs.Plane(),
        surface=gs.surfaces.Rough(color=(0.5, 0.5, 0.52), roughness=0.3),
    )

    # A back wall that catches the shadows.
    scene.add_entity(
        morph=gs.morphs.Box(pos=(0.0, 1.6, 2.0), size=(20.0, 0.1, 4.0), fixed=True, collision=False),
        surface=gs.surfaces.Rough(color=(0.6, 0.6, 0.6), roughness=0.8),
    )

    for shape, x, y, size in PROPS:
        if shape == "box":
            morph = gs.morphs.Box(pos=(x, y, size / 2), size=(0.3, 0.3, size), fixed=True, collision=False)
        elif shape == "cylinder":
            morph = gs.morphs.Cylinder(pos=(x, y, size / 2), radius=0.12, height=size, fixed=True, collision=False)
        else:
            morph = gs.morphs.Sphere(pos=(x, y, size), radius=size, fixed=True, collision=False)
        scene.add_entity(morph=morph, surface=gs.surfaces.Rough(color=(0.9, 0.9, 0.9), roughness=0.5))

    # A point light is not visible by itself: this ball shows where the moving lamp is.
    marker = scene.add_entity(
        morph=gs.morphs.Sphere(radius=0.04, fixed=True, collision=False),
        surface=gs.surfaces.Emission(emissive=(8.0, 8.0, 8.0)),
    )

    env_map            = nps.EnvironmentMapAsset()
    env_map.texture    = ENV_MAP
    env_map.layout     = nps.EEnvMapLayout.LongLat
    env_map.multiplier = 0.02

    # Every light is declared at build: their number cannot change afterwards.
    cam = scene.add_sensor(NyxCameraOptions(
        res         = CAM_RES,
        pos         = (0.0, -5.0, 1.8),
        lookat      = (0.0,  0.2, 0.9),
        fov         = 40.0,
        spp         = 64,
        denoise     = True,
        render_mode = npr.ERenderMode.FastPathTracer,
        env_maps    = (env_map,),
        lights      = [FILL_LIGHT, MOVING_LAMP, WARM_LAMP, COLD_LAMP],
    ))

    # Stream the frames to an MP4 file, one per ``scene.step()``.
    scene.add_recorder(
        data_func   = lambda: cam.read().rgb,
        rec_options = gs.recorders.VideoFile(filename=OUTPUT_PATH, fps=FPS),
    )

    scene.build()

    for frame in range(int(DURATION * FPS)):
        # Replace the three lamps. The index is the position of the light in the ``lights`` list.
        moving, warm, cold = lamps_at(frame / FPS)
        cam.set_light(1, moving)
        cam.set_light(2, warm)
        cam.set_light(3, cold)

        x, y, z = moving["pos"]
        marker.set_pos((x, y, z + MARKER_OFFSET))

        scene.step()
        if frame == STILL_FRAME:
            Image.fromarray(cam.read().rgb.cpu().numpy()).save(STILL_PATH)

    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
