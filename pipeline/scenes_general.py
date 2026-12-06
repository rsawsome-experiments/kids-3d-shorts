"""3D Scene Generator for General Viral Reel #1: Kailasa Temple (Ellora)."""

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
    make_cylinder,
    make_gradient_bg,
    make_pyramid,
    make_ring,
    make_sphere,
    render_scene,
    rot_y,
)


GENERAL_SCRIPT = [
    {
        "scene": 1,
        "duration": 9.0,
        "narration": "Engineers say carving this temple today would be almost impossible.",
        "badge": "ANCIENT TECH • EP 01",
    },
    {
        "scene": 2,
        "duration": 11.0,
        "narration": "In 756 AD, builders did not stack stones upward. They carved straight down into one solid volcanic mountain.",
        "badge": "TOP-DOWN EXCAVATION",
    },
    {
        "scene": 3,
        "duration": 11.0,
        "narration": "They removed four hundred thousand tons of dark basalt rock without using a single drop of mortar.",
        "badge": "400,000 TONS REMOVED",
    },
    {
        "scene": 4,
        "duration": 11.0,
        "narration": "Every towering pillar, sky bridge, and sculpted hall was freed from one unbroken piece of stone.",
        "badge": "ZERO MORTAR • ONE ROCK",
    },
    {
        "scene": 5,
        "duration": 11.0,
        "narration": "Aligned with sacred cosmic geometry, Kailasa Temple has survived twelve centuries of monsoons untouched.",
        "badge": "SACRED GEOMETRY",
    },
    {
        "scene": 6,
        "duration": 9.0,
        "narration": "If ancient builders carved a mountain from the sky down, what else did history forget? Subscribe for part two!",
        "badge": "HISTORY'S GREATEST MYSTERY",
    },
]


def _build_kailasa_temple(reveal: float = 1.0) -> list[Face3D]:
    """Construct 3D Kailasa Temple complex: stepped vimana, mandapa, pillars, and cliff pit."""
    faces: list[Face3D] = []
    stone_dark = (105, 86, 74)
    stone_mid = (142, 114, 92)
    stone_warm = (182, 142, 102)
    gold = (245, 198, 72)
    cliff = (68, 56, 52)

    # Courtyard floor
    faces.extend(make_box(0, -1.6, 0, 12.0, 0.3, 12.0, (78, 66, 60)))

    # Surrounding excavated basalt cliff walls (U-shaped canyon)
    wall_h = 4.6
    faces.extend(make_box(0, -1.5 + wall_h * 0.5, -5.8, 12.4, wall_h, 1.2, cliff))
    faces.extend(make_box(-5.8, -1.5 + wall_h * 0.5, 0, 1.2, wall_h, 12.0, cliff))
    faces.extend(make_box(5.8, -1.5 + wall_h * 0.5, 0, 1.2, wall_h, 12.0, cliff))

    if reveal <= 0.05:
        return faces

    # Temple plinth / base platform
    faces.extend(make_box(0, -1.0, -0.3, 5.2, 0.9, 7.0, stone_dark))

    # Main Mandapa hall
    if reveal > 0.2:
        faces.extend(make_box(0, 0.15, 0.6, 4.0, 1.4, 3.6, stone_mid))
        # Carved pillars along sides
        for px in (-2.2, 2.2):
            for pz in (-0.8, 0.4, 1.6):
                faces.extend(make_cylinder(px, -0.55, pz, 0.16, 1.4, stone_warm, segs=8))

    # Stepped Dravidian Vimana (rear sanctum tower)
    if reveal > 0.35:
        tiers = [
            (3.4, 0.9, 3.4, 0.25, stone_mid),
            (2.7, 0.85, 2.7, 1.12, stone_warm),
            (2.0, 0.75, 2.0, 1.92, stone_mid),
            (1.35, 0.65, 1.35, 2.62, stone_warm),
        ]
        for sx, sy, sz, cy, col in tiers:
            faces.extend(make_box(0, cy, -1.9, sx, sy, sz, col))

        # Shikhara dome + golden Kalasha finial
        faces.extend(make_pyramid(0, 2.95, -1.9, 1.25, 1.25, 1.15, gold, emissive=0.18))
        faces.extend(make_sphere(0, 4.28, -1.9, 0.18, (255, 225, 110), lat_segs=6, lon_segs=10, emissive=0.45))

    # Front Gopuram gate + Nandi pavilion
    if reveal > 0.55:
        faces.extend(make_box(0, -0.05, 3.2, 2.2, 1.1, 1.1, stone_mid))
        faces.extend(make_pyramid(0, 0.5, 3.2, 1.8, 0.9, 0.9, stone_warm))

    return faces


# Deterministic 3D particle cloud
_RNG = np.random.default_rng(42)
_DUST_PTS = np.column_stack([
    _RNG.uniform(-7.0, 7.0, 90),
    _RNG.uniform(-1.5, 6.5, 90),
    _RNG.uniform(-7.0, 7.0, 90),
    _RNG.uniform(2.5, 5.5, 90),
]).astype(np.float32)


_BG_CACHE: dict[int, Image.Image] = {}


def _get_bg(scene_idx: int) -> Image.Image:
    if scene_idx in _BG_CACHE:
        return _BG_CACHE[scene_idx]
    if scene_idx == 0:
        bg = add_radial_glow(make_gradient_bg((22, 16, 38), (195, 96, 48)), W // 2, int(H * 0.28), 380, (255, 175, 70), 0.65)
    elif scene_idx == 1:
        bg = add_radial_glow(make_gradient_bg((14, 18, 36), (110, 58, 36)), W // 2, int(H * 0.42), 340, (255, 200, 80), 0.5)
    elif scene_idx == 2:
        bg = add_radial_glow(make_gradient_bg((18, 22, 46), (165, 88, 44)), W // 2, int(H * 0.35), 360, (255, 195, 85), 0.55)
    elif scene_idx == 3:
        bg = add_radial_glow(make_gradient_bg((12, 16, 34), (72, 48, 86)), W // 2, int(H * 0.42), 400, (255, 185, 70), 0.55)
    elif scene_idx == 4:
        bg = add_radial_glow(make_gradient_bg((6, 10, 28), (28, 32, 72)), W // 2, int(H * 0.30), 420, (255, 200, 95), 0.6)
    else:
        bg = add_radial_glow(make_gradient_bg((16, 12, 34), (210, 112, 52)), W // 2, int(H * 0.36), 460, (255, 210, 100), 0.72)
    _BG_CACHE[scene_idx] = bg
    return bg


def render_general_frame(scene_idx: int, local_t: float, scene_dur: float) -> Image.Image:
    """Render a single 1080x1920 3D frame for the Kailasa Temple reel."""
    p = min(max(local_t / max(scene_dur, 0.01), 0.0), 1.0)
    bg = _get_bg(scene_idx)

    if scene_idx == 0:
        # Scene 1: Dramatic sunset cliff & orbiting overview
        faces = _build_kailasa_temple(reveal=1.0)
        angle = -0.65 + p * 0.85
        cam = (9.5 * math.sin(angle), 3.6 - p * 0.7, 9.5 * math.cos(angle))
        pts = _DUST_PTS.copy()
        pts[:, 1] += (local_t * 0.25) % 2.0
        return render_scene(faces, bg, cam, (0, 0.7, -0.5), fov=1150.0, light_dir=(0.7, 0.6, 0.4), particles=pts)

    elif scene_idx == 1:
        # Scene 2: Top-down carving laser/slice descending into the solid basalt block
        cut_y = 3.2 - p * 3.6
        faces = _build_kailasa_temple(reveal=min(1.0, 0.15 + p * 0.85))
        # Remaining uncarved top rock block shrinking downward
        if cut_y > -0.2:
            faces.extend(make_box(0, cut_y + 1.1, 0, 5.5, max(0.3, 3.4 - p * 3.0), 7.2, (82, 68, 62)))
        # Glowing golden laser excavation plane
        faces.extend(make_ring(0, cut_y, 0, 3.8, 4.3, (255, 215, 80), segs=24, emissive=0.55))
        angle = 0.25 + p * 0.9
        cam = (9.8 * math.sin(angle), 5.2, 9.8 * math.cos(angle))
        return render_scene(faces, bg, cam, (0, 0.6, -0.4), fov=1120.0, particles=_DUST_PTS)

    elif scene_idx == 2:
        # Scene 3: Close-up 3D orbit around towering Vimana & carved pillars
        faces = _build_kailasa_temple(reveal=1.0)
        angle = 1.1 + p * 1.1
        dist = 7.4 - p * 1.2
        cam = (dist * math.sin(angle), 2.4 + 0.6 * math.sin(p * math.pi), dist * math.cos(angle))
        return render_scene(faces, bg, cam, (0, 1.3, -1.2), fov=1220.0, particles=_DUST_PTS)

    elif scene_idx == 3:
        # Scene 4: Sacred geometry rings + low-angle monumental perspective
        faces = _build_kailasa_temple(reveal=1.0)
        faces.extend(make_ring(0, 1.8, -1.2, 4.2, 4.45, (255, 210, 90), segs=32, tilt_x=0.35 * math.sin(local_t), emissive=0.5))
        faces.extend(make_ring(0, 1.8, -1.2, 5.0, 5.2, (120, 210, 255), segs=32, tilt_z=0.3 * math.cos(local_t), emissive=0.45))
        angle = -0.5 + p * 1.0
        cam = (8.2 * math.sin(angle), 1.4 + p * 1.5, 8.2 * math.cos(angle))
        return render_scene(faces, bg, cam, (0, 1.1, -0.8), fov=1180.0, particles=_DUST_PTS)

    elif scene_idx == 4:
        # Scene 5: Starry cosmic night alignment with rotating golden chakra
        faces = _build_kailasa_temple(reveal=1.0)
        # Overhead cosmic chakra ring
        faces.extend(make_ring(0, 4.9, -1.9, 1.5, 1.85, (255, 215, 95), segs=28, tilt_x=0.25, emissive=0.6))
        faces.extend(make_ring(0, 4.9, -1.9, 2.3, 2.5, (255, 150, 70), segs=28, tilt_x=-0.25, emissive=0.5))
        angle = 0.5 + p * 0.9
        cam = (8.8 * math.sin(angle), 2.8, 8.8 * math.cos(angle))
        return render_scene(faces, bg, cam, (0, 1.5, -1.2), fov=1160.0, light_dir=(0.2, 0.9, 0.3), particles=_DUST_PTS, particle_color=(190, 225, 255))

    else:
        # Scene 6: Grand heroic pull-back reveal
        faces = _build_kailasa_temple(reveal=1.0)
        angle = -0.35 + p * 0.7
        dist = 7.8 + p * 2.4
        cam = (dist * math.sin(angle), 2.2 + p * 1.8, dist * math.cos(angle))
        return render_scene(faces, bg, cam, (0, 1.0, -0.8), fov=1180.0, particles=_DUST_PTS)
