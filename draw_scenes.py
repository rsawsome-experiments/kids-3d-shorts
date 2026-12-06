"""Procedural 2D stickman & cartoon scene illustrator (zero API/quota cost)."""

from pathlib import Path
from PIL import Image, ImageDraw


W, H = 1080, 1920


def draw_paper_bg() -> Image.Image:
    """Create a clean warm off-white graph-paper background like viral stickman Shorts."""
    img = Image.new("RGB", (W, H), (249, 247, 241))
    draw = ImageDraw.Draw(img)
    grid_color = (232, 229, 220)
    for x in range(0, W, 60):
        draw.line([(x, 0), (x, H)], fill=grid_color, width=2)
    for y in range(0, H, 60):
        draw.line([(0, y), (W, y)], fill=grid_color, width=2)
    return img


def draw_stickman(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    scale: float = 1.0,
    mood: str = "happy",
    suit: bool = False,
    hat: bool = False,
    arm_pose: str = "neutral",
) -> None:
    """Draw an expressive bold-ink 2D stickman character."""
    ink = (25, 28, 35)
    lw = max(8, int(12 * scale))
    r = int(58 * scale)

    # Head
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=ink, width=lw)

    # Eyes & expression
    eye_dx = int(20 * scale)
    eye_y = cy - int(10 * scale)
    er = max(4, int(6 * scale))
    if mood == "stressed":
        draw.line([(cx - eye_dx - 10, eye_y - 8), (cx - eye_dx + 10, eye_y + 4)], fill=ink, width=6)
        draw.line([(cx + eye_dx + 10, eye_y - 8), (cx + eye_dx - 10, eye_y + 4)], fill=ink, width=6)
        draw.arc([cx - 22, cy + 12, cx + 22, cy + 40], start=190, end=350, fill=ink, width=6)
    elif mood == "shocked":
        draw.ellipse([cx - eye_dx - 9, eye_y - 9, cx - eye_dx + 9, eye_y + 9], fill=ink)
        draw.ellipse([cx + eye_dx - 9, eye_y - 9, cx + eye_dx + 9, eye_y + 9], fill=ink)
        draw.ellipse([cx - 14, cy + 14, cx + 14, cy + 42], outline=ink, width=6)
    else:
        draw.ellipse([cx - eye_dx - er, eye_y - er, cx - eye_dx + er, eye_y + er], fill=ink)
        draw.ellipse([cx + eye_dx - er, eye_y - er, cx + eye_dx + er, eye_y + er], fill=ink)
        draw.arc([cx - 26, cy + 2, cx + 26, cy + 38], start=15, end=165, fill=ink, width=6)

    if hat:
        draw.polygon(
            [(cx - int(85 * scale), cy - r + 10), (cx + int(85 * scale), cy - r + 10), (cx, cy - r - int(55 * scale))],
            fill=(235, 195, 95),
            outline=ink,
        )

    # Torso
    neck_y = cy + r
    hip_y = neck_y + int(170 * scale)
    if suit:
        draw.polygon(
            [(cx - int(36 * scale), neck_y), (cx + int(36 * scale), neck_y), (cx + int(45 * scale), hip_y), (cx - int(45 * scale), hip_y)],
            fill=(45, 55, 75),
            outline=ink,
        )
        draw.polygon([(cx - 10, neck_y), (cx + 10, neck_y), (cx, neck_y + int(75 * scale))], fill=(220, 50, 50))
    else:
        draw.line([(cx, neck_y), (cx, hip_y)], fill=ink, width=lw)

    # Arms
    sh_y = neck_y + int(35 * scale)
    if arm_pose == "point_right":
        draw.line([(cx, sh_y), (cx - int(70 * scale), sh_y + int(60 * scale))], fill=ink, width=lw)
        draw.line([(cx, sh_y), (cx + int(125 * scale), sh_y - int(25 * scale))], fill=ink, width=lw)
    elif arm_pose == "wave":
        draw.line([(cx, sh_y), (cx - int(75 * scale), sh_y + int(65 * scale))], fill=ink, width=lw)
        draw.line([(cx, sh_y), (cx + int(95 * scale), sh_y - int(85 * scale))], fill=ink, width=lw)
    elif arm_pose == "head_stress":
        draw.line([(cx, sh_y), (cx - int(65 * scale), cy - int(10 * scale))], fill=ink, width=lw)
        draw.line([(cx, sh_y), (cx + int(65 * scale), cy - int(10 * scale))], fill=ink, width=lw)
    else:
        draw.line([(cx, sh_y), (cx - int(75 * scale), sh_y + int(70 * scale))], fill=ink, width=lw)
        draw.line([(cx, sh_y), (cx + int(75 * scale), sh_y + int(70 * scale))], fill=ink, width=lw)

    # Legs
    if arm_pose == "sitting":
        draw.line([(cx, hip_y), (cx + int(80 * scale), hip_y + int(20 * scale))], fill=ink, width=lw)
        draw.line([(cx + int(80 * scale), hip_y + int(20 * scale)), (cx + int(90 * scale), hip_y + int(105 * scale))], fill=ink, width=lw)
    else:
        draw.line([(cx, hip_y), (cx - int(55 * scale), hip_y + int(150 * scale))], fill=ink, width=lw)
        draw.line([(cx, hip_y), (cx + int(55 * scale), hip_y + int(150 * scale))], fill=ink, width=lw)


def render_stickman_fisherman_set(out_dir: Path) -> list[Path]:
    """Render 5 cohesive stickman scenes for 'The Fisherman & The Millionaire'."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    # Scene 1: Happy fisherman on dock
    img = draw_paper_bg()
    d = ImageDraw.Draw(img)
    d.ellipse([740, 220, 920, 400], fill=(255, 210, 70), outline=(25, 28, 35), width=6)
    d.rectangle([0, 1080, W, H], fill=(110, 185, 235))
    d.rectangle([0, 1020, 560, 1090], fill=(165, 110, 65), outline=(25, 28, 35), width=6)
    draw_stickman(d, 360, 780, scale=1.2, mood="happy", hat=True, arm_pose="sitting")
    # Fishing rod + small fish
    d.line([(450, 860), (760, 690)], fill=(90, 55, 30), width=8)
    d.line([(760, 690), (760, 1030)], fill=(40, 40, 40), width=4)
    d.ellipse([725, 1025, 795, 1070], fill=(255, 140, 90), outline=(25, 28, 35), width=5)
    p1 = out_dir / "stickman_1.png"
    img.save(p1)
    paths.append(p1)

    # Scene 2: Stressed businessman pointing at fisherman
    img = draw_paper_bg()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1140, W, H], fill=(110, 185, 235))
    d.rectangle([0, 1060, 520, 1140], fill=(165, 110, 65), outline=(25, 28, 35), width=6)
    draw_stickman(d, 740, 720, scale=1.25, mood="shocked", suit=True, arm_pose="point_right")
    draw_stickman(d, 280, 810, scale=1.1, mood="happy", hat=True, arm_pose="sitting")
    p2 = out_dir / "stickman_2.png"
    img.save(p2)
    paths.append(p2)

    # Scene 3: Exhausted hustle at desk with clocks and papers
    img = draw_paper_bg()
    d = ImageDraw.Draw(img)
    d.rectangle([180, 980, 900, 1060], fill=(180, 130, 85), outline=(25, 28, 35), width=8)
    d.rectangle([230, 840, 360, 980], fill=(255, 255, 255), outline=(25, 28, 35), width=6)
    d.rectangle([720, 810, 850, 980], fill=(255, 255, 255), outline=(25, 28, 35), width=6)
    # Clocks
    for cx_c in (280, 540, 800):
        d.ellipse([cx_c - 70, 340, cx_c + 70, 480], fill=(255, 255, 255), outline=(25, 28, 35), width=8)
        d.line([(cx_c, 410), (cx_c, 365)], fill=(220, 50, 50), width=7)
        d.line([(cx_c, 410), (cx_c + 40, 410)], fill=(25, 28, 35), width=7)
    draw_stickman(d, 540, 740, scale=1.25, mood="stressed", suit=True, arm_pose="head_stress")
    p3 = out_dir / "stickman_3.png"
    img.save(p3)
    paths.append(p3)

    # Scene 4: Golden sunset realization
    img = Image.new("RGB", (W, H), (255, 200, 135))
    d = ImageDraw.Draw(img)
    d.ellipse([340, 520, 740, 920], fill=(255, 135, 70))
    d.rectangle([0, 960, W, H], fill=(75, 130, 195))
    d.rectangle([0, 910, 620, 970], fill=(135, 85, 50), outline=(25, 28, 35), width=6)
    draw_stickman(d, 300, 690, scale=1.15, mood="happy", hat=True, arm_pose="sitting")
    draw_stickman(d, 780, 660, scale=1.2, mood="shocked", suit=True, arm_pose="neutral")
    p4 = out_dir / "stickman_4.png"
    img.save(p4)
    paths.append(p4)

    # Scene 5: Warm wave CTA
    img = draw_paper_bg()
    d = ImageDraw.Draw(img)
    d.ellipse([360, 260, 720, 620], fill=(255, 235, 140))
    draw_stickman(d, 540, 680, scale=1.55, mood="happy", hat=True, arm_pose="wave")
    p5 = out_dir / "stickman_5.png"
    img.save(p5)
    paths.append(p5)

    return paths


def render_kids_cloud_scenes_3_to_5(out_dir: Path) -> list[Path]:
    """Render scenes 3-5 for Pip the Little Cloud in bright 2D cartoon style."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    ink = (40, 55, 85)

    def draw_cloud(d: ImageDraw.ImageDraw, cx: int, cy: int, fill_col: tuple[int, int, int]) -> None:
        puffs = [(cx - 120, cy + 20, 95), (cx + 120, cy + 20, 95), (cx - 55, cy - 55, 110), (cx + 60, cy - 45, 105), (cx, cy + 30, 115)]
        for px, py, pr in puffs:
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=fill_col, outline=ink, width=8)
        for px, py, pr in puffs:
            d.ellipse([px - pr + 8, py - pr + 8, px + pr - 8, py + pr - 8], fill=fill_col)
        # Cute eyes & smile
        d.ellipse([cx - 58, cy - 18, cx - 28, cy + 14], fill=ink)
        d.ellipse([cx + 28, cy - 18, cx + 58, cy + 14], fill=ink)
        d.ellipse([cx - 50, cy - 12, cx - 38, cy], fill=(255, 255, 255))
        d.ellipse([cx + 36, cy - 12, cx + 48, cy], fill=(255, 255, 255))
        d.arc([cx - 32, cy + 12, cx + 32, cy + 48], start=15, end=165, fill=ink, width=7)

    # Scene 3: Pip bravely turning blue and dropping raindrops
    img = Image.new("RGB", (W, H), (135, 206, 250))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1380, W, H], fill=(120, 200, 95))
    draw_cloud(d, 540, 540, (190, 232, 255))
    for rx, ry in [(390, 760), (480, 860), (570, 780), (660, 890), (440, 1020), (600, 1050), (520, 1160)]:
        d.ellipse([rx - 16, ry - 26, rx + 16, ry + 26], fill=(70, 175, 255), outline=ink, width=5)
    p3 = out_dir / "kids_scene_3.png"
    img.save(p3)
    paths.append(p3)

    # Scene 4: Happy blooming sunflower + smiling Pip
    img = Image.new("RGB", (W, H), (145, 218, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1340, W, H], fill=(105, 195, 85))
    draw_cloud(d, 540, 480, (255, 255, 255))
    for rx, ry in [(450, 740), (540, 830), (630, 750)]:
        d.ellipse([rx - 14, ry - 22, rx + 14, ry + 22], fill=(80, 185, 255), outline=ink, width=4)
    # Tall blooming sunflower
    d.line([(540, 1020), (540, 1380)], fill=(55, 145, 55), width=20)
    for angle in range(0, 360, 30):
        import math
        px = 540 + int(115 * math.cos(math.radians(angle)))
        py = 1000 + int(115 * math.sin(math.radians(angle)))
        d.ellipse([px - 42, py - 42, px + 42, py + 42], fill=(255, 215, 45), outline=ink, width=5)
    d.ellipse([465, 925, 615, 1075], fill=(140, 85, 40), outline=ink, width=6)
    p4 = out_dir / "kids_scene_4.png"
    img.save(p4)
    paths.append(p4)

    # Scene 5: Magical rainbow + smiling Pip + sunflower
    img = Image.new("RGB", (W, H), (165, 225, 255))
    d = ImageDraw.Draw(img)
    rainbow_colors = [(255, 80, 80), (255, 165, 50), (255, 235, 60), (90, 210, 110), (75, 165, 255), (155, 105, 240)]
    for i, col in enumerate(rainbow_colors):
        pad = 60 + i * 36
        d.arc([pad - 120, 260 + pad, W - pad + 120, 1560 - pad], start=180, end=360, fill=col, width=38)
    d.rectangle([0, 1340, W, H], fill=(105, 195, 85))
    draw_cloud(d, 540, 560, (255, 255, 255))
    p5 = out_dir / "kids_scene_5.png"
    img.save(p5)
    paths.append(p5)

    return paths


if __name__ == "__main__":
    base = Path(r"C:\Users\man93\.gemini\antigravity\scratch\viral-english-reels\assets")
    render_stickman_fisherman_set(base / "stickman")
    render_kids_cloud_scenes_3_to_5(base / "kids")
    print("PROCEDURAL_SCENES_OK")
