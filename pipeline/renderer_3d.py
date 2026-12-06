"""Lightweight 3D Software Renderer (NumPy + Pillow) for 1080x1920 Vertical Shorts.

Renders true 3D meshes (boxes, pyramids, cylinders, spheres, torus rings)
with perspective projection, 3D camera orbits, directional + rim lighting,
painter's depth sorting, 3D particle fields, and volumetric glow.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920


@dataclass
class Face3D:
    verts: np.ndarray  # (N, 3)
    color: tuple[int, int, int]
    emissive: float = 0.0
    outline: tuple[int, int, int] | None = None


def rot_y(pts: np.ndarray, angle: float) -> np.ndarray:
    c, s = math.cos(angle), math.sin(angle)
    m = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=np.float32)
    return pts @ m.T


def rot_x(pts: np.ndarray, angle: float) -> np.ndarray:
    c, s = math.cos(angle), math.sin(angle)
    m = np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=np.float32)
    return pts @ m.T


def rot_z(pts: np.ndarray, angle: float) -> np.ndarray:
    c, s = math.cos(angle), math.sin(angle)
    m = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=np.float32)
    return pts @ m.T


def make_box(
    cx: float, cy: float, cz: float,
    sx: float, sy: float, sz: float,
    color: tuple[int, int, int],
    emissive: float = 0.0,
    outline: tuple[int, int, int] | None = None,
) -> list[Face3D]:
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    v = np.array([
        [cx - hx, cy - hy, cz - hz],
        [cx + hx, cy - hy, cz - hz],
        [cx + hx, cy + hy, cz - hz],
        [cx - hx, cy + hy, cz - hz],
        [cx - hx, cy - hy, cz + hz],
        [cx + hx, cy - hy, cz + hz],
        [cx + hx, cy + hy, cz + hz],
        [cx - hx, cy + hy, cz + hz],
    ], dtype=np.float32)
    idx = [
        [0, 3, 2, 1],  # back (-Z)
        [4, 5, 6, 7],  # front (+Z)
        [0, 1, 5, 4],  # bottom (-Y)
        [3, 7, 6, 2],  # top (+Y)
        [0, 4, 7, 3],  # left (-X)
        [1, 2, 6, 5],  # right (+X)
    ]
    return [Face3D(v[f], color, emissive, outline) for f in idx]


def make_pyramid(
    cx: float, cy: float, cz: float,
    base_x: float, base_z: float, height: float,
    color: tuple[int, int, int],
    emissive: float = 0.0,
) -> list[Face3D]:
    hx, hz = base_x * 0.5, base_z * 0.5
    b0 = [cx - hx, cy, cz - hz]
    b1 = [cx + hx, cy, cz - hz]
    b2 = [cx + hx, cy, cz + hz]
    b3 = [cx - hx, cy, cz + hz]
    apex = [cx, cy + height, cz]
    tris = [
        [b0, b1, apex],
        [b1, b2, apex],
        [b2, b3, apex],
        [b3, b0, apex],
    ]
    return [Face3D(np.array(t, dtype=np.float32), color, emissive) for t in tris]


def make_cylinder(
    cx: float, cy: float, cz: float,
    r: float, height: float,
    color: tuple[int, int, int],
    segs: int = 12,
    emissive: float = 0.0,
) -> list[Face3D]:
    faces: list[Face3D] = []
    y0, y1 = cy, cy + height
    angles = np.linspace(0, 2 * math.pi, segs + 1)
    for i in range(segs):
        a0, a1 = angles[i], angles[i + 1]
        x0, z0 = cx + r * math.cos(a0), cz + r * math.sin(a0)
        x1, z1 = cx + r * math.cos(a1), cz + r * math.sin(a1)
        quad = np.array([[x0, y0, z0], [x1, y0, z1], [x1, y1, z1], [x0, y1, z0]], dtype=np.float32)
        faces.append(Face3D(quad, color, emissive))
    # Top cap
    top = np.array([[cx + r * math.cos(a), y1, cz + r * math.sin(a)] for a in angles[:-1]], dtype=np.float32)
    faces.append(Face3D(top, color, emissive))
    return faces


def make_sphere(
    cx: float, cy: float, cz: float,
    r: float,
    color: tuple[int, int, int],
    lat_segs: int = 10,
    lon_segs: int = 16,
    emissive: float = 0.0,
) -> list[Face3D]:
    faces: list[Face3D] = []
    lats = np.linspace(-math.pi / 2, math.pi / 2, lat_segs + 1)
    lons = np.linspace(0, 2 * math.pi, lon_segs + 1)

    def pt(la: float, lo: float) -> list[float]:
        return [
            cx + r * math.cos(la) * math.cos(lo),
            cy + r * math.sin(la),
            cz + r * math.cos(la) * math.sin(lo),
        ]

    for i in range(lat_segs):
        la0, la1 = lats[i], lats[i + 1]
        for j in range(lon_segs):
            lo0, lo1 = lons[j], lons[j + 1]
            if i == 0:
                tri = np.array([pt(la0, lo0), pt(la1, lo1), pt(la1, lo0)], dtype=np.float32)
                faces.append(Face3D(tri, color, emissive))
            elif i == lat_segs - 1:
                tri = np.array([pt(la0, lo0), pt(la0, lo1), pt(la1, lo0)], dtype=np.float32)
                faces.append(Face3D(tri, color, emissive))
            else:
                quad = np.array([pt(la0, lo0), pt(la0, lo1), pt(la1, lo1), pt(la1, lo0)], dtype=np.float32)
                faces.append(Face3D(quad, color, emissive))
    return faces


def make_ring(
    cx: float, cy: float, cz: float,
    r_inner: float, r_outer: float,
    color: tuple[int, int, int],
    segs: int = 28,
    tilt_x: float = 0.0,
    tilt_z: float = 0.0,
    emissive: float = 0.25,
) -> list[Face3D]:
    faces: list[Face3D] = []
    angles = np.linspace(0, 2 * math.pi, segs + 1)
    for i in range(segs):
        a0, a1 = angles[i], angles[i + 1]
        pts = np.array([
            [r_inner * math.cos(a0), 0.0, r_inner * math.sin(a0)],
            [r_outer * math.cos(a0), 0.0, r_outer * math.sin(a0)],
            [r_outer * math.cos(a1), 0.0, r_outer * math.sin(a1)],
            [r_inner * math.cos(a1), 0.0, r_inner * math.sin(a1)],
        ], dtype=np.float32)
        if tilt_x:
            pts = rot_x(pts, tilt_x)
        if tilt_z:
            pts = rot_z(pts, tilt_z)
        pts += np.array([cx, cy, cz], dtype=np.float32)
        faces.append(Face3D(pts, color, emissive))
    return faces


def make_gradient_bg(top_rgb: tuple[int, int, int], bot_rgb: tuple[int, int, int]) -> Image.Image:
    t = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    top = np.array(top_rgb, dtype=np.float32)[None, None, :]
    bot = np.array(bot_rgb, dtype=np.float32)[None, None, :]
    arr = np.broadcast_to(top * (1.0 - t) + bot * t, (H, W, 3)).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def add_radial_glow(img: Image.Image, cx: int, cy: int, radius: int, color: tuple[int, int, int], intensity: float = 0.55) -> Image.Image:
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    for step in range(5, 0, -1):
        r = int(radius * step / 5)
        alpha = int(255 * intensity * (1.0 - (step - 1) / 5) * 0.45)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(color[0], color[1], color[2], alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(12, radius // 6)))
    base = img.convert("RGBA")
    out = Image.alpha_composite(base, glow)
    return out.convert("RGB")


def render_scene(
    faces: list[Face3D],
    bg_img: Image.Image,
    cam_pos: tuple[float, float, float],
    cam_target: tuple[float, float, float],
    fov: float = 1150.0,
    light_dir: tuple[float, float, float] = (0.55, 0.85, 0.45),
    ambient: float = 0.32,
    particles: np.ndarray | None = None,
    particle_color: tuple[int, int, int] = (255, 230, 150),
) -> Image.Image:
    """Project and rasterize 3D faces + 3D particles onto bg_img."""
    img = bg_img.copy()
    draw = ImageDraw.Draw(img, "RGBA")

    cam_p = np.array(cam_pos, dtype=np.float32)
    cam_t = np.array(cam_target, dtype=np.float32)
    forward = cam_t - cam_p
    forward /= np.linalg.norm(forward) + 1e-8
    up_world = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    right = np.cross(up_world, forward)
    if np.linalg.norm(right) < 1e-5:
        right = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    right /= np.linalg.norm(right)
    up = np.cross(forward, right)

    ldir = np.array(light_dir, dtype=np.float32)
    ldir /= np.linalg.norm(ldir) + 1e-8

    # Draw 3D background/floating particles behind or around scene
    render_items: list[tuple[float, str, object]] = []

    if particles is not None and len(particles) > 0:
        rel = particles[:, :3] - cam_p
        cz_arr = rel @ forward
        cx_arr = rel @ right
        cy_arr = rel @ up
        valid = cz_arr > 0.35
        for idx in np.where(valid)[0]:
            z = float(cz_arr[idx])
            sx = W * 0.5 + (float(cx_arr[idx]) * fov) / z
            sy = H * 0.46 - (float(cy_arr[idx]) * fov) / z
            if -40 <= sx <= W + 40 and -40 <= sy <= H + 40:
                pr = max(1.5, min(11.0, (particles[idx, 3] if particles.shape[1] > 3 else 4.0) * (10.0 / z)))
                alpha = int(max(60, min(245, 255 * min(1.0, 16.0 / z))))
                render_items.append((z, "pt", (sx, sy, pr, alpha)))

    for f in faces:
        rel = f.verts - cam_p
        cz = rel @ forward
        if np.min(cz) < 0.35:
            continue
        cx = rel @ right
        cy = rel @ up

        # Surface normal in world space
        v0, v1, v2 = f.verts[0], f.verts[1], f.verts[2]
        normal = np.cross(v1 - v0, v2 - v0)
        nlen = np.linalg.norm(normal)
        if nlen < 1e-6:
            continue
        normal /= nlen

        # View-space backface check (only if not ring/double-sided)
        view_vec = np.mean(f.verts, axis=0) - cam_p
        if np.dot(normal, view_vec) > 0.0:
            # Flip normal for double-sided look on thin rings, else cull
            if f.emissive < 0.2:
                continue
            normal = -normal

        diff = max(0.0, float(np.dot(normal, ldir)))
        # Subtle rim light from opposite side
        rim = max(0.0, float(np.dot(normal, -ldir))) * 0.16
        shade = min(1.22, ambient + (1.0 - ambient) * diff + rim + f.emissive)

        r = int(min(255, max(0, f.color[0] * shade)))
        g = int(min(255, max(0, f.color[1] * shade)))
        b = int(min(255, max(0, f.color[2] * shade)))

        px = W * 0.5 + (cx * fov) / cz
        py = H * 0.46 - (cy * fov) / cz
        pts_2d = [(float(px[i]), float(py[i])) for i in range(len(px))]

        # Quick screen bounds check
        xs = [p[0] for p in pts_2d]
        ys = [p[1] for p in pts_2d]
        if max(xs) < -80 or min(xs) > W + 80 or max(ys) < -80 or min(ys) > H + 80:
            continue

        depth = float(np.mean(cz))
        render_items.append((depth, "poly", (pts_2d, (r, g, b, 255), f.outline)))

    render_items.sort(key=lambda x: x[0], reverse=True)

    for _, kind, payload in render_items:
        if kind == "poly":
            pts_2d, rgba, outline = payload  # type: ignore[misc]
            draw.polygon(pts_2d, fill=rgba, outline=outline)
        else:
            sx, sy, pr, alpha = payload  # type: ignore[misc]
            draw.ellipse([sx - pr, sy - pr, sx + pr, sy + pr], fill=(particle_color[0], particle_color[1], particle_color[2], alpha))

    return img
