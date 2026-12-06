"""3D Scene Generator for Kids Entertainment Reels (6 Distinct 3D Worlds)."""

from __future__ import annotations

import math
from typing import Callable
import numpy as np
from PIL import Image

from pipeline.renderer_3d import (
    Face3D,
    W,
    H,
    add_radial_glow,
    make_box,
    make_cylinder,
    make_gradient_bg,
    make_pyramid,
    make_ring,
    make_sphere,
    render_scene,
)


KIDS_SCRIPTS: dict[str, list[dict]] = {
    "kids_cosmo_planet_bounce": [
        {"scene": 1, "narration": "Meet Cosmo, a tiny glowing comet who wondered why planets float in space!", "badge": "COSMO SPACE", "world": "space", "motion": "bounce"},
        {"scene": 2, "narration": "He zoomed past the Moon and asked Earth, why don't you fall down?", "badge": "WHY PLANETS FLOAT", "world": "space", "motion": "orbit"},
        {"scene": 3, "narration": "Earth smiled! An invisible hug called gravity pulls from the bright Sun.", "badge": "GRAVITY'S HUG", "world": "space", "motion": "zoom_in"},
        {"scene": 4, "narration": "Because planets zoom sideways super fast, gravity bends them in a circle!", "badge": "SATURN RINGS", "world": "space", "motion": "orbit"},
        {"scene": 5, "narration": "So they never crash and never float away. They just dance forever!", "badge": "SOLAR DANCE", "world": "space", "motion": "bounce"},
        {"scene": 6, "narration": "Look up tonight and wave to Cosmo! Follow for more space adventures!", "badge": "SEE YOU IN SPACE!", "world": "space", "motion": "zoom_in"},
    ],
}


def get_script_for_topic(topic: dict) -> list[dict]:
    tid = topic["id"]
    if tid in KIDS_SCRIPTS:
        return KIDS_SCRIPTS[tid]
    short_title = topic["title"].split(":")[0][:22].upper()
    return [
        {"scene": 1, "narration": topic["hook"], "badge": short_title, "world": "space", "motion": "bounce"},
        {"scene": 2, "narration": f"Let's zoom in and explore {topic['sub_niche'].lower()} in awesome 3D!", "badge": "LET'S EXPLORE!", "world": "nature", "motion": "orbit"},
        {"scene": 3, "narration": topic["angle"], "badge": "AMAZING FACT", "world": "rainbow", "motion": "zoom_in"},
        {"scene": 4, "narration": "Every tiny detail works together like magic in our big bright world!", "badge": "HOW IT WORKS", "world": "ocean", "motion": "orbit"},
        {"scene": 5, "narration": "Now you know the cool secret behind this amazing wonder!", "badge": "NOW YOU KNOW!", "world": "robot", "motion": "bounce"},
        {"scene": 6, "narration": "Follow for a brand new 3D kids adventure every single day!", "badge": "FOLLOW FOR MORE!", "world": "space", "motion": "zoom_in"},
    ]


KIDS_SCRIPT = KIDS_SCRIPTS["kids_cosmo_planet_bounce"]


def _make_eyes(cx: float, cy: float, cz: float, dx: float = 0.22, r: float = 0.12) -> list[Face3D]:
    faces: list[Face3D] = []
    faces.extend(make_sphere(cx - dx, cy, cz, r, (25, 30, 45), lat_segs=6, lon_segs=8, emissive=0.1))
    faces.extend(make_sphere(cx + dx, cy, cz, r, (25, 30, 45), lat_segs=6, lon_segs=8, emissive=0.1))
    faces.extend(make_sphere(cx - dx + 0.03, cy + 0.04, cz + r * 0.75, r * 0.38, (255, 255, 255), lat_segs=4, lon_segs=6, emissive=0.7))
    faces.extend(make_sphere(cx + dx + 0.03, cy + 0.04, cz + r * 0.75, r * 0.38, (255, 255, 255), lat_segs=4, lon_segs=6, emissive=0.7))
    return faces


def _make_cosmo(cx: float, cy: float, cz: float, t: float) -> list[Face3D]:
    faces: list[Face3D] = []
    faces.extend(make_sphere(cx, cy, cz, 0.72, (70, 220, 255), lat_segs=10, lon_segs=14, emissive=0.35))
    faces.extend(_make_eyes(cx, cy + 0.14, cz + 0.62, dx=0.24, r=0.13))
    faces.extend(make_sphere(cx - 0.42, cy - 0.06, cz + 0.52, 0.11, (255, 130, 175), lat_segs=5, lon_segs=7, emissive=0.4))
    faces.extend(make_sphere(cx + 0.42, cy - 0.06, cz + 0.52, 0.11, (255, 130, 175), lat_segs=5, lon_segs=7, emissive=0.4))
    for i in range(1, 6):
        dx = -i * 0.48
        dy = math.sin(t * 5.0 + i) * 0.14
        r = max(0.12, 0.42 - i * 0.06)
        col = (255, 225, 90) if i % 2 == 1 else (130, 240, 255)
        faces.extend(make_sphere(cx + dx, cy + dy, cz - i * 0.25, r, col, lat_segs=5, lon_segs=8, emissive=0.55))
    return faces


def _make_earth(cx: float, cy: float, cz: float, r: float = 1.35) -> list[Face3D]:
    faces: list[Face3D] = []
    faces.extend(make_sphere(cx, cy, cz, r, (55, 155, 245), lat_segs=10, lon_segs=16, emissive=0.15))
    faces.extend(make_sphere(cx - r * 0.28, cy + r * 0.22, cz + r * 0.72, r * 0.36, (95, 210, 115), lat_segs=6, lon_segs=8, emissive=0.15))
    faces.extend(make_sphere(cx + r * 0.35, cy - r * 0.18, cz + r * 0.68, r * 0.30, (95, 210, 115), lat_segs=6, lon_segs=8, emissive=0.15))
    return faces


def _render_space(scene_idx: int, local_t: float, p: float, bg: Image.Image, stars: np.ndarray) -> Image.Image:
    if scene_idx == 0:
        faces = make_sphere(-2.6, 2.5, -3.5, 1.35, (255, 210, 65), lat_segs=10, lon_segs=14, emissive=0.65)
        faces.extend(_make_cosmo(-0.5 + p * 1.1, 0.45 * math.sin(local_t * 3.8), 0.8, local_t))
        return render_scene(faces, bg, (0.0, 0.6, 6.2), (0.0, 0.3, 0.0), fov=1150.0, particles=stars, particle_color=(255, 240, 165))
    elif scene_idx in (1, 5):
        faces = _make_earth(0.9, 0.2, -0.8, r=1.4)
        ma = local_t * 1.6
        faces.extend(make_sphere(0.9 + 2.4 * math.cos(ma), 0.7 + 0.4 * math.sin(ma), -0.8 + 2.4 * math.sin(ma), 0.42, (225, 225, 235), lat_segs=8, lon_segs=12, emissive=0.2))
        faces.extend(_make_cosmo(-1.6 + p * 2.1, 0.4 + 0.35 * math.sin(local_t * 4.5), 1.3, local_t))
        return render_scene(faces, bg, (0.2, 0.8, 6.8), (0.2, 0.2, 0.0), fov=1160.0, particles=stars, particle_color=(255, 240, 175))
    elif scene_idx == 2:
        faces = make_sphere(0.0, 0.6, -1.5, 1.5, (255, 205, 65), lat_segs=10, lon_segs=16, emissive=0.7)
        faces.extend(make_ring(0.0, 0.6, -1.5, 2.9, 3.1, (110, 230, 255), segs=32, tilt_x=0.35, emissive=0.55))
        faces.extend(make_ring(0.0, 0.6, -1.5, 4.1, 4.3, (255, 165, 220), segs=32, tilt_x=0.35, emissive=0.45))
        ea = p * 2.8
        faces.extend(_make_earth(3.0 * math.cos(ea), 0.6 + 0.6 * math.sin(ea), -1.5 + 3.0 * math.sin(ea), r=0.85))
        faces.extend(_make_cosmo(-1.6 + p * 1.2, -1.2, 1.8, local_t))
        return render_scene(faces, bg, (0.0, 2.2, 7.6), (0.0, 0.4, -0.8), fov=1140.0, particles=stars, particle_color=(255, 235, 160))
    else:
        faces = make_sphere(0.2, 0.5, -0.5, 1.35, (245, 195, 120), lat_segs=10, lon_segs=16, emissive=0.22)
        faces.extend(make_ring(0.2, 0.5, -0.5, 1.75, 2.35, (255, 220, 145), segs=32, tilt_x=0.45, tilt_z=0.22, emissive=0.35))
        faces.extend(make_ring(0.2, 0.5, -0.5, 2.48, 2.95, (145, 220, 255), segs=32, tilt_x=0.45, tilt_z=0.22, emissive=0.35))
        ca = p * 3.0
        faces.extend(_make_cosmo(0.2 + 2.5 * math.cos(ca), 1.1 + 0.3 * math.sin(ca * 2), -0.5 + 2.5 * math.sin(ca), local_t))
        return render_scene(faces, bg, (0.4 * math.sin(p * 1.5), 1.6, 7.4), (0.2, 0.5, -0.5), fov=1150.0, particles=stars, particle_color=(255, 235, 180))


def _render_dino(local_t: float, p: float, bg: Image.Image, stars: np.ndarray) -> Image.Image:
    faces: list[Face3D] = []
    # Lush green ground + distant volcano
    faces.extend(make_box(0, -1.7, 0, 12.0, 0.5, 12.0, (75, 175, 85)))
    faces.extend(make_pyramid(-2.4, -1.45, -3.2, 2.8, 2.8, 3.2, (125, 88, 72)))
    faces.extend(make_sphere(-2.4, 1.9, -3.2, 0.45, (255, 125, 55), lat_segs=6, lon_segs=10, emissive=0.6))
    # Cute bouncing 3D Green Dino
    by = 0.25 * abs(math.sin(local_t * 4.0))
    dx = -0.8 + p * 1.6
    green = (95, 215, 115)
    belly = (195, 245, 155)
    faces.extend(make_sphere(dx, -0.4 + by, 0.5, 0.95, green, lat_segs=10, lon_segs=14, emissive=0.15))
    faces.extend(make_sphere(dx + 0.15, -0.45 + by, 0.95, 0.55, belly, lat_segs=8, lon_segs=10, emissive=0.15))
    # Dino head + horns + eyes
    faces.extend(make_sphere(dx + 0.55, 0.65 + by, 0.85, 0.62, green, lat_segs=10, lon_segs=14, emissive=0.2))
    faces.extend(_make_eyes(dx + 0.58, 0.78 + by, 1.38, dx=0.22, r=0.11))
    faces.extend(make_pyramid(dx + 0.35, 1.2 + by, 0.85, 0.25, 0.25, 0.45, (255, 215, 85), emissive=0.25))
    faces.extend(make_pyramid(dx + 0.75, 1.2 + by, 0.85, 0.25, 0.25, 0.45, (255, 215, 85), emissive=0.25))
    # Tail spheres
    for i in range(1, 4):
        faces.extend(make_sphere(dx - 0.7 - i * 0.35, -0.5 + by + 0.1 * i, 0.2 - i * 0.2, 0.42 - i * 0.08, green, lat_segs=6, lon_segs=8))
    cam = (1.5 * math.sin(p * 1.2), 1.4, 6.8)
    return render_scene(faces, bg, cam, (0.0, 0.1, 0.0), fov=1140.0, particles=stars, particle_color=(255, 240, 150))


def _render_ocean(local_t: float, p: float, bg: Image.Image, stars: np.ndarray) -> Image.Image:
    faces: list[Face3D] = []
    # Sandy ocean floor + glowing coral towers
    faces.extend(make_box(0, -1.8, 0, 12.0, 0.4, 12.0, (195, 175, 125)))
    for cx_c, cz_c, h_c, col_c in [(-2.3, -1.5, 2.2, (255, 115, 155)), (2.4, -1.2, 2.6, (255, 165, 85)), (-1.8, 1.2, 1.5, (145, 235, 175))]:
        faces.extend(make_cylinder(cx_c, -1.6, cz_c, 0.28, h_c, col_c, segs=10, emissive=0.25))
    # Cute 3D Baby Octopus
    ox = 0.8 * math.sin(local_t * 2.2)
    oy = 0.35 * math.sin(local_t * 3.5)
    pink = (255, 115, 195)
    faces.extend(make_sphere(ox, oy + 0.4, 0.8, 0.82, pink, lat_segs=10, lon_segs=14, emissive=0.3))
    faces.extend(_make_eyes(ox, oy + 0.5, 1.52, dx=0.26, r=0.14))
    for i in range(6):
        ang = i * (math.pi / 3) + local_t * 1.5
        tx = ox + 0.7 * math.cos(ang)
        tz = 0.8 + 0.7 * math.sin(ang)
        faces.extend(make_sphere(tx, oy - 0.45 + 0.15 * math.sin(local_t * 4 + i), tz, 0.24, (255, 145, 215), lat_segs=6, lon_segs=8, emissive=0.25))
    cam = (0.8 * math.sin(p * 1.4), 0.9, 6.4)
    return render_scene(faces, bg, cam, (0.0, 0.2, 0.4), fov=1150.0, particles=stars, particle_color=(165, 245, 255))


def _render_rainbow(local_t: float, p: float, bg: Image.Image, stars: np.ndarray) -> Image.Image:
    faces: list[Face3D] = []
    # Colorful 3D Rainbow rings
    rainbow_cols = [(255, 85, 95), (255, 165, 65), (255, 225, 75), (95, 225, 125), (85, 195, 255)]
    for idx, col in enumerate(rainbow_cols):
        r_in = 1.6 + idx * 0.32
        faces.extend(make_ring(0.0, 0.3, -1.6, r_in, r_in + 0.26, col, segs=32, tilt_x=1.25, emissive=0.45))
    # Fluffy 3D Clouds
    for cx_cl in (-2.1, 2.1):
        faces.extend(make_sphere(cx_cl, -0.3, -0.8, 0.65, (245, 248, 255), lat_segs=8, lon_segs=12, emissive=0.35))
        faces.extend(make_sphere(cx_cl + 0.5, -0.4, -0.7, 0.5, (245, 248, 255), lat_segs=8, lon_segs=10, emissive=0.35))
    # Cute 3D Smiling Raindrop
    ry = 0.4 * math.sin(local_t * 4.2)
    rx = -1.0 + p * 2.0
    faces.extend(make_sphere(rx, ry, 1.0, 0.65, (85, 205, 255), lat_segs=10, lon_segs=14, emissive=0.3))
    faces.extend(make_pyramid(rx, ry + 0.45, 1.0, 0.65, 0.65, 0.75, (85, 205, 255), emissive=0.3))
    faces.extend(_make_eyes(rx, ry + 0.08, 1.56, dx=0.2, r=0.11))
    cam = (0.0, 0.7, 6.5)
    return render_scene(faces, bg, cam, (0.0, 0.3, -0.5), fov=1150.0, particles=stars, particle_color=(255, 245, 175))


def _render_robot(local_t: float, p: float, bg: Image.Image, stars: np.ndarray) -> Image.Image:
    faces: list[Face3D] = []
    faces.extend(make_box(0, -1.7, 0, 12.0, 0.4, 12.0, (68, 78, 115)))
    ry = 0.25 * abs(math.sin(local_t * 4.5))
    rx = 0.9 * math.sin(p * math.pi * 1.5)
    # Cute 3D Robot Body + Head + Antenna
    faces.extend(make_box(rx, -0.2 + ry, 0.6, 1.35, 1.45, 0.95, (95, 195, 245)))
    faces.extend(make_box(rx, 1.05 + ry, 0.6, 1.15, 0.95, 0.95, (185, 225, 255)))
    faces.extend(_make_eyes(rx, 1.1 + ry, 1.08, dx=0.25, r=0.13))
    faces.extend(make_cylinder(rx, 1.52 + ry, 0.6, 0.06, 0.45, (255, 210, 75), segs=8, emissive=0.4))
    faces.extend(make_sphere(rx, 2.08 + ry, 0.6, 0.18, (255, 105, 135), lat_segs=6, lon_segs=10, emissive=0.6))
    # Floating colorful toy blocks
    for bx, by_o, col in [(-2.0, 0.4, (255, 125, 95)), (2.0, 0.9, (255, 215, 85))]:
        faces.extend(make_box(bx, by_o + 0.3 * math.sin(local_t * 3 + bx), -0.4, 0.7, 0.7, 0.7, col))
    cam = (1.2 * math.sin(p * 1.3), 1.1, 6.4)
    return render_scene(faces, bg, cam, (0.0, 0.4, 0.3), fov=1140.0, particles=stars, particle_color=(165, 240, 255))


def _render_nature(local_t: float, p: float, bg: Image.Image, stars: np.ndarray) -> Image.Image:
    faces: list[Face3D] = []
    faces.extend(make_box(0, -1.7, 0, 12.0, 0.4, 12.0, (85, 195, 95)))
    # Giant 3D Flowers
    for fx, fz, col in [(-1.8, -0.8, (255, 125, 185)), (1.9, -1.0, (255, 195, 75)), (0.0, -2.0, (165, 135, 255))]:
        faces.extend(make_cylinder(fx, -1.5, fz, 0.12, 1.8, (75, 175, 85), segs=8))
        faces.extend(make_sphere(fx, 0.45, fz, 0.55, col, lat_segs=8, lon_segs=12, emissive=0.25))
    # Cute 3D Golden Bee
    bx = -1.2 + p * 2.4
    by = 0.8 + 0.35 * math.sin(local_t * 6.0)
    faces.extend(make_sphere(bx, by, 1.0, 0.55, (255, 210, 55), lat_segs=8, lon_segs=12, emissive=0.35))
    faces.extend(make_sphere(bx - 0.35, by, 0.85, 0.45, (45, 45, 55), lat_segs=8, lon_segs=10, emissive=0.1))
    faces.extend(_make_eyes(bx + 0.1, by + 0.1, 1.48, dx=0.18, r=0.1))
    cam = (0.8 * math.sin(p * 1.4), 0.9, 6.4)
    return render_scene(faces, bg, cam, (0.0, 0.2, 0.0), fov=1140.0, particles=stars, particle_color=(255, 240, 150))


_RNG = np.random.default_rng(77)
_STARS = np.column_stack([
    _RNG.uniform(-9.0, 9.0, 120),
    _RNG.uniform(-6.0, 8.0, 120),
    _RNG.uniform(-9.0, 4.0, 120),
    _RNG.uniform(3.0, 7.0, 120),
]).astype(np.float32)

_WORLD_PALETTES = {
    "space": ((16, 18, 62), (48, 28, 108), (110, 215, 255)),
    "dino": ((35, 115, 215), (145, 225, 195), (255, 215, 95)),
    "ocean": ((8, 42, 96), (16, 125, 165), (95, 240, 255)),
    "rainbow": ((45, 135, 235), (175, 225, 255), (255, 220, 95)),
    "robot": ((24, 28, 72), (68, 45, 128), (120, 225, 255)),
    "nature": ((42, 145, 235), (165, 235, 185), (255, 225, 115)),
}


def make_kids_frame_fn(script: list[dict]) -> Callable[[int, float, float], Image.Image]:
    """Build a per-episode 3D frame renderer driven by the episode's 6-scene worlds."""
    bg_cache: dict[str, Image.Image] = {}

    def _get_world_bg(world: str) -> Image.Image:
        if world not in bg_cache:
            top, bot, glow = _WORLD_PALETTES.get(world, _WORLD_PALETTES["space"])
            bg_cache[world] = add_radial_glow(make_gradient_bg(top, bot), W // 2, int(H * 0.36), 400, glow, 0.6)
        return bg_cache[world]

    def _render(scene_idx: int, local_t: float, scene_dur: float) -> Image.Image:
        p = min(max(local_t / max(scene_dur, 0.01), 0.0), 1.0)
        sc = script[min(scene_idx, len(script) - 1)]
        world = sc.get("world", "space")
        bg = _get_world_bg(world)

        if world == "dino":
            return _render_dino(local_t, p, bg, _STARS)
        elif world == "ocean":
            return _render_ocean(local_t, p, bg, _STARS)
        elif world == "rainbow":
            return _render_rainbow(local_t, p, bg, _STARS)
        elif world == "robot":
            return _render_robot(local_t, p, bg, _STARS)
        elif world == "nature":
            return _render_nature(local_t, p, bg, _STARS)
        return _render_space(scene_idx, local_t, p, bg, _STARS)

    return _render


render_kids_frame = make_kids_frame_fn(KIDS_SCRIPT)
