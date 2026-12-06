"""3D Scene Generator for Kids Entertainment Reels (Supports all Top 10 Kids Topics)."""

from __future__ import annotations

import math
import numpy as np
from PIL import Image

from pipeline.renderer_3d import (
    Face3D,
    W,
    H,
    add_radial_glow,
    make_box,
    make_gradient_bg,
    make_pyramid,
    make_ring,
    make_sphere,
    render_scene,
)


KIDS_SCRIPTS: dict[str, list[dict]] = {
    "kids_cosmo_planet_bounce": [
        {"scene": 1, "narration": "Meet Cosmo, a tiny glowing comet who wondered why planets float in space!", "badge": "COSMO SPACE"},
        {"scene": 2, "narration": "He zoomed past the Moon and asked Earth, why don't you fall down?", "badge": "WHY PLANETS FLOAT"},
        {"scene": 3, "narration": "Earth smiled! An invisible hug called gravity pulls from the bright Sun.", "badge": "GRAVITY'S HUG"},
        {"scene": 4, "narration": "Because planets zoom sideways super fast, gravity bends them in a circle!", "badge": "SATURN RINGS"},
        {"scene": 5, "narration": "So they never crash and never float away. They just dance forever!", "badge": "SOLAR DANCE"},
        {"scene": 6, "narration": "Look up tonight and wave to Cosmo! Follow for more space adventures!", "badge": "SEE YOU IN SPACE!"},
    ],
    "kids_dino_lost_roar": [
        {"scene": 1, "narration": "Meet Bloop, a tiny green dinosaur who could only make a cute little squeak!", "badge": "DINO VALLEY"},
        {"scene": 2, "narration": "Every big dino could roar so loud, it shook the leafy treetops!", "badge": "BIG DINO ROAR"},
        {"scene": 3, "narration": "Bloop practiced every morning under the warm golden sun!", "badge": "PRACTICE TIME"},
        {"scene": 4, "narration": "One day, a lost baby bird needed help finding its cozy nest.", "badge": "HELPING A FRIEND"},
        {"scene": 5, "narration": "Bloop took a giant breath and let out the friendliest roar ever!", "badge": "FRIENDLY ROAR!"},
        {"scene": 6, "narration": "Being kind makes your voice the strongest! Follow for more dino tales!", "badge": "KINDNESS WINS"},
    ],
    "kids_rainbow_drop": [
        {"scene": 1, "narration": "Meet Pip, a bouncy blue raindrop falling from a fluffy cloud!", "badge": "RAINBOW MAGIC"},
        {"scene": 2, "narration": "Pip wondered where bright rainbows hide before the sun comes out.", "badge": "WHERE'S THE RAINBOW?"},
        {"scene": 3, "narration": "Suddenly, a warm golden sunbeam zoomed straight through Pip!", "badge": "SUNLIGHT BEAM"},
        {"scene": 4, "narration": "Inside Pip, white sunlight split into red, orange, yellow, green, and blue!", "badge": "COLOR PRISM"},
        {"scene": 5, "narration": "Millions of raindrops teamed up to paint a giant rainbow bridge!", "badge": "GIANT RAINBOW"},
        {"scene": 6, "narration": "Next time it rains, look for Pip's rainbow! Follow for more!", "badge": "NATURE MAGIC"},
    ],
}

# Fallback template generator for any other topic in Top 10 Kids
def get_script_for_topic(topic: dict) -> list[dict]:
    tid = topic["id"]
    if tid in KIDS_SCRIPTS:
        return KIDS_SCRIPTS[tid]
    short_title = topic["title"].split(":")[0][:22].upper()
    return [
        {"scene": 1, "narration": topic["hook"], "badge": short_title},
        {"scene": 2, "narration": f"Let's zoom in and explore {topic['sub_niche'].lower()} in awesome 3D!", "badge": "LET'S EXPLORE!"},
        {"scene": 3, "narration": topic["angle"], "badge": "AMAZING FACT"},
        {"scene": 4, "narration": "Every tiny detail works together like magic in our big bright world!", "badge": "HOW IT WORKS"},
        {"scene": 5, "narration": "Now you know the cool secret behind this amazing wonder!", "badge": "NOW YOU KNOW!"},
        {"scene": 6, "narration": "Follow for a brand new 3D kids adventure every single day!", "badge": "FOLLOW FOR MORE!"},
    ]


KIDS_SCRIPT = KIDS_SCRIPTS["kids_cosmo_planet_bounce"]


def _make_cosmo(cx: float, cy: float, cz: float, t: float) -> list[Face3D]:
    faces: list[Face3D] = []
    faces.extend(make_sphere(cx, cy, cz, 0.72, (70, 220, 255), lat_segs=10, lon_segs=14, emissive=0.35))
    faces.extend(make_sphere(cx - 0.24, cy + 0.14, cz + 0.62, 0.13, (25, 30, 45), lat_segs=6, lon_segs=8, emissive=0.1))
    faces.extend(make_sphere(cx + 0.24, cy + 0.14, cz + 0.62, 0.13, (25, 30, 45), lat_segs=6, lon_segs=8, emissive=0.1))
    faces.extend(make_sphere(cx - 0.21, cy + 0.19, cz + 0.72, 0.05, (255, 255, 255), lat_segs=4, lon_segs=6, emissive=0.7))
    faces.extend(make_sphere(cx + 0.27, cy + 0.19, cz + 0.72, 0.05, (255, 255, 255), lat_segs=4, lon_segs=6, emissive=0.7))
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


_RNG = np.random.default_rng(77)
_STARS = np.column_stack([
    _RNG.uniform(-9.0, 9.0, 120),
    _RNG.uniform(-6.0, 8.0, 120),
    _RNG.uniform(-9.0, 4.0, 120),
    _RNG.uniform(3.0, 7.0, 120),
]).astype(np.float32)

_BG_CACHE: dict[int, Image.Image] = {}


def _get_bg(scene_idx: int) -> Image.Image:
    if scene_idx in _BG_CACHE:
        return _BG_CACHE[scene_idx]
    base = make_gradient_bg((16, 18, 62), (48, 28, 108))
    if scene_idx == 0:
        bg = add_radial_glow(base, int(W * 0.25), int(H * 0.24), 340, (255, 215, 85), 0.65)
    elif scene_idx == 1:
        bg = add_radial_glow(base, W // 2, int(H * 0.38), 380, (100, 195, 255), 0.5)
    elif scene_idx == 2:
        bg = add_radial_glow(base, W // 2, int(H * 0.35), 440, (255, 200, 75), 0.7)
    elif scene_idx == 3:
        bg = add_radial_glow(base, W // 2, int(H * 0.38), 420, (255, 185, 120), 0.55)
    elif scene_idx == 4:
        bg = add_radial_glow(base, W // 2, int(H * 0.38), 440, (255, 210, 80), 0.68)
    else:
        bg = add_radial_glow(base, W // 2, int(H * 0.35), 420, (110, 220, 255), 0.6)
    _BG_CACHE[scene_idx] = bg
    return bg


def render_kids_frame(scene_idx: int, local_t: float, scene_dur: float) -> Image.Image:
    """Render a single 1080x1920 3D frame for Cosmo & friends."""
    p = min(max(local_t / max(scene_dur, 0.01), 0.0), 1.0)
    bg = _get_bg(scene_idx)

    if scene_idx == 0:
        faces: list[Face3D] = []
        faces.extend(make_sphere(-2.6, 2.5, -3.5, 1.35, (255, 210, 65), lat_segs=10, lon_segs=14, emissive=0.65))
        bounce_y = 0.45 * math.sin(local_t * 3.8)
        faces.extend(_make_cosmo(-0.5 + p * 1.1, bounce_y, 0.8, local_t))
        return render_scene(faces, bg, (0.0, 0.6, 6.2), (0.0, 0.3, 0.0), fov=1150.0, particles=_STARS, particle_color=(255, 240, 165))

    elif scene_idx == 1:
        faces = []
        faces.extend(_make_earth(0.9, 0.2, -0.8, r=1.45))
        ma = local_t * 1.6
        faces.extend(make_sphere(0.9 + 2.5 * math.cos(ma), 0.7 + 0.5 * math.sin(ma), -0.8 + 2.5 * math.sin(ma), 0.45, (225, 225, 235), lat_segs=8, lon_segs=12, emissive=0.2))
        faces.extend(_make_cosmo(-1.8 + p * 2.2, 0.4 + 0.35 * math.sin(local_t * 4.5), 1.3, local_t))
        return render_scene(faces, bg, (0.2, 0.8, 6.8), (0.2, 0.2, 0.0), fov=1160.0, particles=_STARS, particle_color=(255, 240, 175))

    elif scene_idx == 2:
        faces = []
        faces.extend(make_sphere(0.0, 0.6, -1.5, 1.55, (255, 205, 65), lat_segs=10, lon_segs=16, emissive=0.7))
        faces.extend(make_ring(0.0, 0.6, -1.5, 2.9, 3.1, (110, 230, 255), segs=32, tilt_x=0.35, emissive=0.55))
        faces.extend(make_ring(0.0, 0.6, -1.5, 4.1, 4.3, (255, 165, 220), segs=32, tilt_x=0.35, emissive=0.45))
        ea = p * 2.8
        faces.extend(_make_earth(3.0 * math.cos(ea), 0.6 + 0.6 * math.sin(ea), -1.5 + 3.0 * math.sin(ea), r=0.85))
        faces.extend(_make_cosmo(-1.6 + p * 1.2, -1.2, 1.8, local_t))
        return render_scene(faces, bg, (0.0, 2.2, 7.6), (0.0, 0.4, -0.8), fov=1140.0, particles=_STARS, particle_color=(255, 235, 160))

    elif scene_idx == 3:
        faces = []
        faces.extend(make_sphere(0.2, 0.5, -0.5, 1.35, (245, 195, 120), lat_segs=10, lon_segs=16, emissive=0.22))
        faces.extend(make_ring(0.2, 0.5, -0.5, 1.75, 2.35, (255, 220, 145), segs=32, tilt_x=0.45, tilt_z=0.22, emissive=0.35))
        faces.extend(make_ring(0.2, 0.5, -0.5, 2.48, 2.95, (145, 220, 255), segs=32, tilt_x=0.45, tilt_z=0.22, emissive=0.35))
        ca = p * 3.0
        faces.extend(_make_cosmo(0.2 + 2.5 * math.cos(ca), 1.1 + 0.3 * math.sin(ca * 2), -0.5 + 2.5 * math.sin(ca), local_t))
        return render_scene(faces, bg, (0.4 * math.sin(p * 1.5), 1.6, 7.4), (0.2, 0.5, -0.5), fov=1150.0, particles=_STARS, particle_color=(255, 235, 180))

    elif scene_idx == 4:
        faces = []
        faces.extend(make_sphere(0.0, 0.4, -1.8, 1.3, (255, 210, 65), lat_segs=10, lon_segs=14, emissive=0.7))
        for rad, col_r, speed, r_p, col_p in [
            (2.4, (130, 220, 255), 2.4, 0.48, (255, 110, 85)),
            (3.6, (150, 255, 185), 1.7, 0.72, (55, 160, 245)),
            (4.8, (255, 200, 130), 1.1, 0.85, (245, 195, 120)),
        ]:
            faces.extend(make_ring(0.0, 0.4, -1.8, rad - 0.08, rad + 0.08, col_r, segs=30, tilt_x=0.3, emissive=0.45))
            ang = local_t * speed + rad
            px, pz = rad * math.cos(ang), -1.8 + rad * math.sin(ang)
            py = 0.4 + 0.3 * math.sin(ang)
            faces.extend(make_sphere(px, py, pz, r_p, col_p, lat_segs=8, lon_segs=12, emissive=0.25))
            if r_p > 0.8:
                faces.extend(make_ring(px, py, pz, 1.05, 1.45, (255, 220, 150), segs=20, tilt_x=0.4, emissive=0.35))
        faces.extend(_make_cosmo(-1.5 + p * 3.0, -1.6 + 0.3 * math.sin(local_t * 3), 1.5, local_t))
        return render_scene(faces, bg, (0.0, 3.0, 8.2), (0.0, 0.2, -1.2), fov=1120.0, particles=_STARS, particle_color=(255, 245, 185))

    else:
        faces = []
        faces.extend(_make_earth(-1.2, 0.4, -0.8, r=1.25))
        faces.extend(make_sphere(-2.5, 1.8, -1.5, 0.42, (235, 235, 245), lat_segs=8, lon_segs=10, emissive=0.25))
        faces.extend(_make_cosmo(1.0, 0.35 + 0.3 * math.sin(local_t * 5.0), 1.0, local_t))
        return render_scene(faces, bg, (0.0, 0.6, 6.4), (0.0, 0.4, 0.0), fov=1160.0, particles=_STARS, particle_color=(255, 240, 165))
