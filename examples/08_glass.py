"""Glass example for the Nyx renderer plugin.

Renders two rows of glass objects in front of a striped backdrop. The back row shows
the three transmission models Nyx picks from the thickness and the sidedness
of a material, the front row the same absorbing glass at three depths. The
stripes seen through each object show whether it refracts the light that
crosses it.

Usage:
    uv run python examples/08_glass.py
"""

from __future__ import annotations

import os
from PIL import Image

import genesis as gs
import gs_nyx.nyx_py_renderer as npr
import gs_nyx.nyx_py_sdk as nps
from gs_nyx_plugin.nyx_camera_options import NyxCameraOptions


HERE        = os.path.dirname(__file__)
ENV_MAP     = os.path.join(HERE, "assets", "kloppenheim_07_puresky_4k.hdr")
GLASS_QUAD  = os.path.join(HERE, "assets", "glass_quad.gltf")
GLASS_BLOCK = os.path.join(HERE, "assets", "glass_block.gltf")
CHECKER     = os.path.join(HERE, "assets", "Textures", "light_checker.png")
OUTPUT_PATH = os.path.join(HERE, "out", "08_glass.png")

TINT     = (0.55, 0.90, 0.65)
SPACING  = 1.2
OBJECT_Z = 0.45
BACK_Y   = 0.6

SPHERE_RADIUS = 0.4
PANE_SIZE     = 0.8
PANE_YAW      = 30.0

# The blocks share one material and differ by their depth along the view axis.
BLOCK_DEPTHS = (0.1, 0.3, 0.7)
BLOCK_FRONT  = -1.9
BLOCK_WIDTH  = 0.5
BLOCK_HEIGHT = 0.55

STRIPE_WIDTH = 0.12
STRIPE_COUNT = 91
BACKDROP_Y   = 1.8

CAM_POS    = (0.0, -6.5, 3.4)
CAM_LOOKAT = (0.0, -0.5, 0.3)
CAM_RES    = (1600, 900)
CAM_FOV    = 27.0


def main() -> None:
    gs.init()

    scene = gs.Scene(
        sim_options=gs.options.SimOptions(dt=0.01),
        show_viewer=False,
    )

    # A light floor, so the absorption of the blocks reads against it.
    scene.add_entity(
        morph=gs.morphs.Plane(plane_size=(12.0, 12.0)),
        surface=gs.surfaces.Rough(diffuse_texture=gs.textures.ImageTexture(image_path=CHECKER)),
    )

    # Striped backdrop: straight stripes show where the light is refracted.
    for i in range(STRIPE_COUNT):
        scene.add_entity(
            morph=gs.morphs.Box(
                pos=((i - STRIPE_COUNT // 2) * STRIPE_WIDTH, BACKDROP_Y, 0.6),
                size=(STRIPE_WIDTH, 0.05, 1.2),
                fixed=True,
                collision=False,
            ),
            surface=gs.surfaces.Rough(color=(0.85, 0.15, 0.15) if i % 2 else (0.90, 0.90, 0.90)),
        )

    # Back row: the transmission models. Front row: absorption.
    x       = [(i - 1.5) * SPACING for i in range(4)]
    x_block = [(i - 1.0) * SPACING for i in range(3)]

    # Closed volume: a transmissive surface on a closed mesh.
    scene.add_entity(
        morph=gs.morphs.Sphere(pos=(x[0], BACK_Y, OBJECT_Z), radius=SPHERE_RADIUS, fixed=True, collision=False),
        surface=gs.surfaces.Glass(color=TINT),
    )

    # Thin wall: the same sphere, double sided. It is a bubble, not a ball.
    scene.add_entity(
        morph=gs.morphs.Sphere(pos=(x[1], BACK_Y, OBJECT_Z), radius=SPHERE_RADIUS, fixed=True, collision=False),
        surface=gs.surfaces.Glass(color=TINT, double_sided=True),
    )

    # Thin wall: a double sided Glass on an open mesh, here a quad.
    scene.add_entity(
        morph=gs.morphs.Mesh(
            file=GLASS_QUAD, pos=(x[2], BACK_Y, OBJECT_Z), euler=(0.0, 0.0, PANE_YAW), scale=PANE_SIZE,
            fixed=True, collision=False,
        ),
        surface=gs.surfaces.Glass(color=TINT, double_sided=True),
    )

    # Thick wall: the same quad with the material of its file, which has a thickness and is double sided.
    scene.add_entity(
        morph=gs.morphs.Mesh(
            file=GLASS_QUAD, pos=(x[3], BACK_Y, OBJECT_Z), euler=(0.0, 0.0, PANE_YAW), scale=PANE_SIZE,
            fixed=True, collision=False,
        ),
    )

    # Absorption: the material of the file darkens the light with the distance crossed.
    for i, depth in enumerate(BLOCK_DEPTHS):
        scene.add_entity(
            morph=gs.morphs.Mesh(
                file=GLASS_BLOCK, pos=(x_block[i], BLOCK_FRONT + depth / 2, BLOCK_HEIGHT / 2),
                scale=(BLOCK_WIDTH, depth, BLOCK_HEIGHT),
                fixed=True, collision=False,
            ),
        )

    env_map            = nps.EnvironmentMapAsset()
    env_map.texture    = ENV_MAP
    env_map.layout     = nps.EEnvMapLayout.LongLat
    env_map.multiplier = 2.0

    key_light = {
        "type":      "directional",
        "dir":       (-0.3, 0.6, -1.0),
        "color":     (1.0, 1.0, 1.0),
        "intensity": 3.0,
    }

    cam = scene.add_sensor(NyxCameraOptions(
        res         = CAM_RES,
        pos         = CAM_POS,
        lookat      = CAM_LOOKAT,
        fov         = CAM_FOV,
        spp         = 64,
        denoise     = True,
        render_mode = npr.ERenderMode.FastPathTracer,
        env_maps    = (env_map,),
        lights      = [key_light],
    ))

    scene.build(n_envs=1)
    scene.step()

    rgb = cam.read().rgb[0].cpu().numpy()
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    Image.fromarray(rgb).save(OUTPUT_PATH)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
