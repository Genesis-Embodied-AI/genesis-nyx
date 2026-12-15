"""Dynamic texture example for the Nyx renderer plugin.

Two screens stand in a dark scene, in four parallel environments. The left
screen has a dynamic ``diffuse_texture``: it only shows as much as the scene
lights it. The right screen has a dynamic ``emissive_texture``: it lights the
scene, white props included. Both are
written every frame with ``set_texture``, one image per environment, each
environment in a hue of its own. The four renders are tiled into one MP4,
and one frame of it is saved as a PNG.

Usage:
    uv run python examples/09_dynamic_texture.py
"""

from __future__ import annotations

import math
import os

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont

import genesis as gs
import gs_nyx.nyx_py_renderer as npr
import gs_nyx.nyx_py_sdk as nps
from gs_nyx_plugin.nyx_camera_options import NyxCameraOptions


HERE        = os.path.dirname(__file__)
ENV_MAP     = os.path.join(HERE, "assets", "kloppenheim_07_puresky_4k.hdr")
OUTPUT_PATH = os.path.join(HERE, "out", "09_dynamic_texture.mp4")
STILL_PATH  = os.path.join(HERE, "out", "09_dynamic_texture.png")

# The patterns repeat after DURATION seconds, so the video loops.
FPS         = 30
DURATION    = 4.0
STILL_FRAME = 45

N_ENVS  = 4
CAM_RES = (640, 360)

# Screens: size in metres, texture resolution, and where they stand.
SCREEN_SIZE = (1.76, 0.99)
SCREEN_RES  = (512, 288)
SCREEN_X    = 0.95
SCREEN_Y    = 1.1
SCREEN_Z    = 0.72

# One hue per environment: red, blue, green, magenta.
ENV_HUES = (0.0, 0.64, 0.33, 0.83)

# The emissive texture is linear and not limited to 1: this factor makes it a light source.
EMISSION_INTENSITY = 10.0

# White props, so they take the colour of the light they receive: (x, y, radius).
PROPS = [
    (-1.5, 0.0, 0.10), (-0.9, 0.3, 0.08), (-0.4, -0.2, 0.11),
    ( 0.4, 0.0, 0.09), ( 0.9, 0.4, 0.11), ( 1.5, 0.1, 0.08),
]


def hsv_to_rgb(hue: torch.Tensor, saturation: torch.Tensor, value: torch.Tensor) -> torch.Tensor:
    """HSV images to an RGB image, every channel in [0, 1]."""
    k   = (torch.tensor((5.0, 3.0, 1.0), device=hue.device) + hue[..., None] * 6.0) % 6.0
    rgb = 1.0 - saturation[..., None] * torch.clamp(torch.minimum(k, 4.0 - k), 0.0, 1.0)
    return value[..., None] * rgb


def title_mask(title: str, subtitle: str) -> torch.Tensor:
    """Image of the screen resolution, 1 where the text is and 0 elsewhere."""
    width, height = SCREEN_RES
    image = Image.new("L", SCREEN_RES, 0)
    draw  = ImageDraw.Draw(image)
    draw.text((width / 2, 0.40 * height), title, fill=255, anchor="mm", font=ImageFont.load_default(size=72))
    draw.text((width / 2, 0.66 * height), subtitle, fill=255, anchor="mm", font=ImageFont.load_default(size=24))
    return torch.tensor(np.asarray(image), device=gs.device, dtype=torch.float32) / 255.0


def pixel_grid() -> tuple[torch.Tensor, torch.Tensor]:
    """The x and y of every texel, y in [-1, 1] going up and x scaled by the aspect ratio."""
    width, height = SCREEN_RES
    y, x = torch.meshgrid(
        torch.linspace(1.0, -1.0, height, device=gs.device),
        torch.linspace(-width / height, width / height, width, device=gs.device),
        indexing="ij",
    )
    return x, y


def albedo_images(time: float) -> torch.Tensor:
    """One RGBA uint8 sRGB image per environment: rings in the hue of the environment, spreading with time."""
    x, y   = pixel_grid()
    phase  = 2.0 * math.pi * time / DURATION
    images = torch.full((N_ENVS, *x.shape, 4), 255, dtype=torch.uint8, device=gs.device)
    for env_idx in range(N_ENVS):
        center_x = 1.1 * math.sin(phase + 6.28 * env_idx / N_ENVS)
        center_y = 0.45 * math.cos(phase + 2.0 * env_idx / N_ENVS)
        radius   = torch.sqrt((x - center_x) ** 2 + (y - center_y) ** 2)
        rings    = torch.clamp(torch.sin(9.0 * radius - 2.0 * phase), min=0.0) ** 3 * torch.exp(-0.35 * radius)
        hue      = torch.full_like(radius, ENV_HUES[env_idx])
        rgb      = hsv_to_rgb(hue, torch.full_like(hue, 0.9), rings)
        text     = title_mask("ALBEDO", f"diffuse_texture, env {env_idx}")[..., None]
        rgb      = rgb * (1.0 - text) + text
        images[env_idx, ..., :3] = (rgb * 255.0).to(torch.uint8)
    return images


def emission_images(time: float) -> torch.Tensor:
    """One RGBA float16 linear image per environment: bands glowing in shades of its hue, flowing with time."""
    x, y   = pixel_grid()
    phase  = 2.0 * math.pi * time / DURATION
    images = torch.ones((N_ENVS, *x.shape, 4), dtype=torch.float16, device=gs.device)
    for env_idx in range(N_ENVS):
        wave  = (
            torch.sin(2.4 * x + phase + 6.28 * env_idx / N_ENVS)
            + torch.sin(3.1 * y - phase)
            + torch.sin(2.0 * (x + y) + phase)
        )
        hue   = (ENV_HUES[env_idx] + 0.02 * wave) % 1.0
        value = torch.clamp(0.6 + 0.12 * wave, 0.2, 0.95)
        rgb   = hsv_to_rgb(hue, torch.full_like(hue, 0.97), value)
        text  = title_mask("EMISSIVE", f"emissive_texture, env {env_idx}")[..., None]
        rgb   = rgb * (1.0 - text)
        images[env_idx, ..., :3] = (rgb * EMISSION_INTENSITY).to(torch.float16)
    return images


def main() -> None:
    gs.init()

    scene = gs.Scene(
        sim_options=gs.options.SimOptions(dt=1.0 / FPS),
        show_viewer=False,
    )

    scene.add_entity(
        morph=gs.morphs.Plane(),
        surface=gs.surfaces.Rough(color=(0.35, 0.35, 0.37), roughness=0.35),
    )

    # Every environment holds its own image: grey until written for the albedo, black for the emission.
    albedo_texture = gs.textures.DynamicTexture(
        resolution = SCREEN_RES,
        variants   = (gs.textures.ColorTexture(color=(0.8, 0.8, 0.8)),),
        is_batched = True,
    )
    emission_texture = gs.textures.DynamicTexture(
        resolution = SCREEN_RES,
        variants   = (gs.textures.ColorTexture(color=(0.0, 0.0, 0.0)),),
        is_batched = True,
    )

    # The two screens: upright planes facing the camera, each on a dark slab.
    screens = []
    for x, surface in (
        (-SCREEN_X, gs.surfaces.Rough(diffuse_texture=albedo_texture)),
        ( SCREEN_X, gs.surfaces.Rough(emissive_texture=emission_texture)),
    ):
        screens.append(scene.add_entity(
            morph=gs.morphs.Plane(
                pos=(x, SCREEN_Y, SCREEN_Z), euler=(90.0, 0.0, 0.0), plane_size=SCREEN_SIZE, tile_size=SCREEN_SIZE,
                fixed=True, collision=False,
            ),
            surface=surface,
        ))
        scene.add_entity(
            morph=gs.morphs.Box(
                pos=(x, SCREEN_Y + 0.04, SCREEN_Z), size=(SCREEN_SIZE[0] + 0.08, 0.06, SCREEN_SIZE[1] + 0.08),
                fixed=True, collision=False,
            ),
            surface=gs.surfaces.Rough(color=(0.03, 0.03, 0.03)),
        )
    albedo_screen, emission_screen = screens

    for x, y, radius in PROPS:
        scene.add_entity(
            morph=gs.morphs.Sphere(pos=(x, y, radius), radius=radius, fixed=True, collision=False),
            surface=gs.surfaces.Rough(color=(0.9, 0.9, 0.9), roughness=0.5),
        )

    # A dark scene: a dimmed environment map and a weak directional light.
    env_map            = nps.EnvironmentMapAsset()
    env_map.texture    = ENV_MAP
    env_map.layout     = nps.EEnvMapLayout.LongLat
    env_map.multiplier = 0.03

    key_light = {
        "type":      "directional",
        "dir":       (0.25, 0.6, -0.75),
        "color":     (1.0, 0.97, 0.92),
        "intensity": 0.45,
    }

    cam = scene.add_sensor(NyxCameraOptions(
        res         = CAM_RES,
        pos         = (0.0, -3.3, 1.15),
        lookat      = (0.0,  0.6, 0.50),
        fov         = 30.0,
        spp         = 64,
        denoise     = True,
        render_mode = npr.ERenderMode.FastPathTracer,
        env_maps    = (env_map,),
        lights      = [key_light],
    ))

    def tiled_frame() -> torch.Tensor:
        """The four environments in a 2 x 2 grid, as one (H, W, 3) image."""
        rgb    = cam.read().rgb
        top    = torch.cat([rgb[0], rgb[1]], dim=1)
        bottom = torch.cat([rgb[2], rgb[3]], dim=1)
        return torch.cat([top, bottom], dim=0)

    # Stream the tiled frames to an MP4 file, one per ``scene.step()``.
    scene.add_recorder(
        data_func   = tiled_frame,
        rec_options = gs.recorders.VideoFile(filename=OUTPUT_PATH, fps=FPS),
    )

    scene.build(n_envs=N_ENVS, env_spacing=(0.0, 0.0))

    # Write one image per environment to each screen, every frame. The new pixels show in the next render.
    for frame in range(int(DURATION * FPS)):
        time = frame / FPS
        albedo_screen.set_texture(albedo_images(time))
        emission_screen.set_texture(emission_images(time))
        scene.step()
        if frame == STILL_FRAME:
            Image.fromarray(tiled_frame().cpu().numpy()).save(STILL_PATH)

    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
