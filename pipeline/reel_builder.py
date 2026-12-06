"""Fast-Paced 30-35s 1080x1920 30fps Kids YouTube Shorts Builder.

- Zero dead gaps: scene durations match exact spoken edge-tts audio length.
- WordBoundary sync: fast 2-word kinetic captions pop on exact spoken timestamps.
- Natural human-paced neural voice (en-US-AvaMultilingualNeural @ +12%).
- Copyright-free synthesized playful background music.
"""

from __future__ import annotations

import asyncio
import json
import math
import subprocess
from pathlib import Path
from typing import Callable

import edge_tts
import imageio_ffmpeg
import numpy as np
from moviepy import AudioClip, AudioFileClip, CompositeAudioClip
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\ariblk.ttf",
        r"C:\Windows\Fonts\seguibl.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


FONT_CAPTION_LG = load_font(88)
FONT_CAPTION_MD = load_font(70)
FONT_BADGE = load_font(34)


def draw_overlay(
    img: Image.Image,
    caption: str,
    highlight: bool,
    badge: str,
    global_progress: float,
    accent_rgb: tuple[int, int, int],
) -> Image.Image:
    """Draw top safe-zone badge, fast kinetic Shorts caption, and progress bar."""
    out = img.convert("RGBA")
    draw = ImageDraw.Draw(out)

    # 1. Top pill badge (safe zone y=110)
    if badge:
        bbox = draw.textbbox((0, 0), badge, font=FONT_BADGE)
        bw = bbox[2] - bbox[0]
        bh = bbox[3] - bbox[1]
        pad_x, pad_y = 28, 14
        x0 = (W - bw) // 2 - pad_x
        y0 = 110
        x1 = (W + bw) // 2 + pad_x
        y1 = y0 + bh + pad_y * 2
        draw.rounded_rectangle(
            [x0, y0, x1, y1],
            radius=28,
            fill=(14, 18, 32, 185),
            outline=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 220),
            width=3,
        )
        draw.text(((W - bw) // 2, y0 + pad_y - 3), badge, font=FONT_BADGE, fill=(255, 255, 255, 245))

    # 2. Fast kinetic caption (safe zone y ~ 72% of 1920)
    if caption:
        font = FONT_CAPTION_LG
        bbox = draw.textbbox((0, 0), caption, font=font, stroke_width=8)
        tw = bbox[2] - bbox[0]
        if tw > W - 110:
            font = FONT_CAPTION_MD
            bbox = draw.textbbox((0, 0), caption, font=font, stroke_width=7)
            tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        cx = (W - tw) // 2
        cy = int(H * 0.72) - th // 2
        fill_col = (255, 228, 56, 255) if highlight else (255, 255, 255, 255)
        draw.text(
            (cx, cy),
            caption,
            font=font,
            fill=fill_col,
            stroke_width=8,
            stroke_fill=(0, 0, 0, 255),
        )

    # 3. Retention progress bar (y=1835)
    bar_margin = 72
    bar_w = W - bar_margin * 2
    draw.rounded_rectangle([bar_margin, 1835, bar_margin + bar_w, 1847], radius=6, fill=(255, 255, 255, 55))
    fill_w = max(12, int(bar_w * min(1.0, max(0.0, global_progress))))
    draw.rounded_rectangle(
        [bar_margin, 1835, bar_margin + fill_w, 1847],
        radius=6,
        fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 240),
    )

    return out.convert("RGB")


async def _gen_tts_with_words(text: str, voice: str, rate: str, out_mp3: Path) -> list[dict]:
    """Generate MP3 and capture exact WordBoundary timestamps (in seconds)."""
    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, boundary="WordBoundary")
    words: list[dict] = []
    with out_mp3.open("wb") as f:
        async for msg in comm.stream():
            if msg["type"] == "audio":
                f.write(msg["data"])
            elif msg["type"] == "WordBoundary":
                words.append({
                    "text": msg["text"],
                    "start": msg["offset"] / 1e7,
                    "dur": msg["duration"] / 1e7,
                })
    return words


def _group_word_chunks(words: list[dict], scene_offset: float, max_words: int = 2) -> list[dict]:
    """Group WordBoundary events into fast 1-2 word kinetic caption chunks."""
    if not words:
        return []
    chunks = []
    for i in range(0, len(words), max_words):
        grp = words[i : i + max_words]
        start = scene_offset + grp[0]["start"]
        end = scene_offset + grp[-1]["start"] + max(grp[-1]["dur"], 0.18)
        chunks.append({
            "text": " ".join(w["text"] for w in grp),
            "start": start,
            "end": end,
            "highlight": (len(chunks) % 2 == 0),
        })
    # Extend each chunk seamlessly to next chunk start so captions never flicker off mid-sentence
    for i in range(len(chunks) - 1):
        if chunks[i]["end"] < chunks[i + 1]["start"]:
            chunks[i]["end"] = chunks[i + 1]["start"]
    return chunks


def build_voice_and_captions(
    scenes: list[dict],
    voice: str,
    rate: str,
    cache_dir: Path,
    out_wav: Path,
) -> tuple[float, list[dict], list[dict]]:
    """Synthesize tight, zero-gap voiceover + exact word-synced caption timeline."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    voice_clips = []
    scene_timeline = []
    caption_events = []
    t_cursor = 0.0

    for idx, sc in enumerate(scenes):
        mp3_path = cache_dir / f"scene_{idx+1}.mp3"
        words = asyncio.run(_gen_tts_with_words(sc["narration"], voice=voice, rate=rate, out_mp3=mp3_path))
        clip = AudioFileClip(str(mp3_path))
        spoken_dur = float(clip.duration)
        # Minimal 0.08s natural breath between scenes — zero awkward gaps!
        sc_dur = spoken_dur + 0.08

        voice_clips.append(clip.with_start(t_cursor))
        scene_timeline.append({
            "idx": idx,
            "t0": t_cursor,
            "t1": t_cursor + sc_dur,
            "dur": sc_dur,
            "badge": sc["badge"],
        })
        caption_events.extend(_group_word_chunks(words, scene_offset=t_cursor, max_words=2))
        t_cursor += sc_dur

    total_sec = round(t_cursor + 0.15, 2)
    combined = CompositeAudioClip(voice_clips).with_duration(total_sec)
    combined.write_audiofile(str(out_wav), fps=44100, logger=None)
    for c in voice_clips:
        c.close()
    combined.close()
    return total_sec, scene_timeline, caption_events


def make_bgm_wav(out_wav: Path, total_sec: float, mood: str = "playful") -> None:
    """Synthesize cheerful copyright-free background music matching exact reel length."""
    chords = [
        (261.63, 329.63, 392.00, 523.25),
        (196.00, 246.94, 293.66, 392.00),
        (220.00, 261.63, 329.63, 440.00),
        (174.61, 220.00, 261.63, 349.23),
    ]
    tempo = 3.0

    def make_audio(t):
        t_arr = np.asarray(t, dtype=np.float64)
        chord_idx = (t_arr / 2.5).astype(int) % len(chords)
        sig = np.zeros_like(t_arr)
        for ci, (f0, f1, f2, f3) in enumerate(chords):
            mask = chord_idx == ci
            if np.any(mask):
                tm = t_arr[mask]
                pad = (
                    0.32 * np.sin(2 * math.pi * f0 * tm)
                    + 0.25 * np.sin(2 * math.pi * f1 * tm)
                    + 0.20 * np.sin(2 * math.pi * f2 * tm)
                )
                arp_env = 0.5 + 0.5 * np.sin(2 * math.pi * tempo * tm)
                arp = 0.18 * arp_env * np.sin(2 * math.pi * f3 * tm)
                sig[mask] = pad + arp

        fade_in = np.clip(t_arr / 0.6, 0.0, 1.0)
        fade_out = np.clip((total_sec - t_arr) / 1.0, 0.0, 1.0)
        sig = sig * fade_in * fade_out * 0.12
        return np.column_stack([sig, sig])

    bgm = AudioClip(make_audio, duration=total_sec, fps=44100)
    bgm.write_audiofile(str(out_wav), fps=44100, logger=None)
    bgm.close()


def build_reel(
    name: str,
    scenes: list[dict],
    frame_fn: Callable[[int, float, float], Image.Image],
    voice: str,
    rate: str,
    mood: str,
    accent_rgb: tuple[int, int, int],
    ep_dir: Path,
    topic_meta: dict,
) -> dict:
    """Render a fast-paced 30-35s 1080x1920 30fps MP4 reel with word-synced captions."""
    ep_dir.mkdir(parents=True, exist_ok=True)
    build_dir = ep_dir / f"_build_{name}"
    build_dir.mkdir(parents=True, exist_ok=True)

    voice_wav = build_dir / "voice.wav"
    bgm_wav = build_dir / "bgm.wav"
    mix_wav = build_dir / "mix.wav"
    out_mp4 = ep_dir / f"{name}_short.mp4"
    grid_png = ep_dir / f"inspect_{name}_grid.png"

    print(f"[{name}] Generating natural voiceover + word timestamps ({voice}, {rate})...", flush=True)
    total_sec, timeline, caption_events = build_voice_and_captions(
        scenes, voice=voice, rate=rate, cache_dir=build_dir / "tts", out_wav=voice_wav
    )
    total_frames = int(round(total_sec * FPS))
    print(f"[{name}] Exact natural duration: {total_sec}s ({total_frames} frames @ {FPS}fps)", flush=True)

    print(f"[{name}] Synthesizing copyright-free BGM ({mood})...", flush=True)
    make_bgm_wav(bgm_wav, total_sec=total_sec, mood=mood)

    v_clip = AudioFileClip(str(voice_wav))
    b_clip = AudioFileClip(str(bgm_wav))
    mixed = CompositeAudioClip([b_clip, v_clip]).with_duration(total_sec)
    mixed.write_audiofile(str(mix_wav), fps=44100, logger=None)
    v_clip.close()
    b_clip.close()
    mixed.close()

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{W}x{H}",
        "-pix_fmt", "rawvideo" if False else "rgb24",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(mix_wav),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", f"{total_sec:.2f}",
        "-movflags", "+faststart",
        str(out_mp4),
    ]

    print(f"[{name}] Rendering {total_frames} 3D frames...", flush=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    sample_frames: list[Image.Image] = []
    captured_scenes: set[int] = set()

    for frame_idx in range(total_frames):
        t = frame_idx / FPS
        sc_info = timeline[-1]
        for item in timeline:
            if item["t0"] <= t < item["t1"]:
                sc_info = item
                break

        local_t = t - sc_info["t0"]
        sc_dur = sc_info["dur"]

        # Find exact spoken caption chunk for timestamp t
        cap_text = ""
        cap_hi = True
        for ev in caption_events:
            if ev["start"] <= t <= ev["end"]:
                cap_text = ev["text"]
                cap_hi = ev["highlight"]
                break

        base = frame_fn(sc_info["idx"], local_t, sc_dur)
        composed = draw_overlay(
            base,
            caption=cap_text,
            highlight=cap_hi,
            badge=sc_info["badge"],
            global_progress=t / total_sec,
            accent_rgb=accent_rgb,
        )
        proc.stdin.write(composed.tobytes())

        if sc_info["idx"] not in captured_scenes and local_t >= sc_dur * 0.45:
            captured_scenes.add(sc_info["idx"])
            sample_frames.append(composed.copy())

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed for {name}: {stderr_out[-1000:]}")

    if sample_frames:
        tw, th = 360, 640
        grid = Image.new("RGB", (tw * 3, th * 2), (10, 12, 20))
        for i, sf in enumerate(sample_frames[:6]):
            grid.paste(sf.resize((tw, th), Image.Resampling.LANCZOS), ((i % 3) * tw, (i // 3) * th))
        grid.save(grid_png)

    meta_out = {
        "reel_name": name,
        "video_file": str(out_mp4),
        "inspect_grid": str(grid_png),
        "duration_sec": total_sec,
        "fps": FPS,
        "resolution": f"{W}x{H}",
        "total_frames": total_frames,
        "topic": topic_meta,
        "youtube_title": f"{topic_meta['title']} #Shorts",
        "youtube_description": (
            f"{topic_meta['hook']}\n\n"
            f"{topic_meta['angle']}\n\n"
            f"{' '.join(topic_meta['hashtags'])}"
        ),
        "hashtags": topic_meta["hashtags"],
        "tags": topic_meta["tags"],
        "script": scenes,
    }
    (ep_dir / f"{name}_metadata.json").write_text(json.dumps(meta_out, indent=2), encoding="utf-8")
    print(f"[{name}] Done -> {out_mp4}", flush=True)
    return meta_out
