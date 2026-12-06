"""Build viral 9:16 English story reels with kinetic captions and background music."""

import argparse
import asyncio
import json
import math
from pathlib import Path

import edge_tts
import numpy as np
from moviepy import AudioClip, AudioFileClip, CompositeAudioClip, ImageClip, concatenate_videoclips
from PIL import Image, ImageDraw, ImageFont


TARGET_W = 1080
TARGET_H = 1920
FPS = 30


async def synthesize_voiceover(text: str, voice: str, rate: str, output_mp3: Path) -> None:
    """Generate expressive English neural TTS audio using edge-tts."""
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(output_mp3))


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a bold modern sans-serif font on Windows."""
    candidates = [
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\ariblk.ttf",
        r"C:\Windows\Fonts\seguibl.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def split_caption_chunks(text: str, max_words: int = 3) -> list[str]:
    """Split a sentence into punchy 2-3 word chunks for kinetic Shorts captions."""
    words = text.split()
    if not words:
        return [""]
    chunks = []
    for i in range(0, len(words), max_words):
        chunks.append(" ".join(words[i : i + max_words]))
    return chunks


def draw_kinetic_caption(base_img: Image.Image, chunk: str, highlight: bool = True) -> Image.Image:
    """Draw bold, high-contrast viral Shorts captions with thick black outline."""
    if not chunk:
        return base_img

    img = base_img.copy().convert("RGBA")
    draw = ImageDraw.Draw(img)
    font = load_font(86)

    bbox = draw.textbbox((0, 0), chunk, font=font, stroke_width=8)
    tw = bbox[2] - bbox[0]
    if tw > TARGET_W - 100:
        font = load_font(68)
        bbox = draw.textbbox((0, 0), chunk, font=font, stroke_width=7)
        tw = bbox[2] - bbox[0]

    th = bbox[3] - bbox[1]
    x = (TARGET_W - tw) // 2
    y = int(TARGET_H * 0.72) - th // 2

    text_color = (255, 230, 50, 255) if highlight else (255, 255, 255, 255)
    draw.text(
        (x, y),
        chunk,
        font=font,
        fill=text_color,
        stroke_width=8,
        stroke_fill=(0, 0, 0, 255),
    )
    return img.convert("RGB")


def fit_vertical_image(image_path: Path) -> Image.Image:
    """Resize and center-crop an image to 1080x1920."""
    img = Image.open(image_path).convert("RGB")
    src_ratio = img.width / img.height
    dst_ratio = TARGET_W / TARGET_H

    if src_ratio > dst_ratio:
        new_h = TARGET_H
        new_w = int(new_h * src_ratio)
    else:
        new_w = TARGET_W
        new_h = int(new_w / src_ratio)

    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - TARGET_W) // 2
    top = (new_h - TARGET_H) // 2
    return img.crop((left, top, left + TARGET_W, top + TARGET_H))


def make_dynamic_scene_clip(
    base_img: Image.Image,
    narration: str,
    duration: float,
    zoom_in: bool = True,
) -> ImageClip:
    """Create a dynamic Ken Burns clip with timed kinetic caption chunks."""
    chunks = split_caption_chunks(narration, max_words=3)
    chunk_dur = duration / max(len(chunks), 1)
    base_arr = np.array(base_img)
    h, w, _ = base_arr.shape

    # Pre-render caption overlays once per chunk for fast encoding
    chunk_arrays = []
    for idx, chunk in enumerate(chunks):
        # Alternate yellow/white emphasis for visual rhythm
        captioned = draw_kinetic_caption(base_img, chunk, highlight=(idx % 2 == 0))
        chunk_arrays.append(np.array(captioned))

    def make_frame(t: float) -> np.ndarray:
        progress = min(max(t / max(duration, 0.01), 0.0), 1.0)
        scale = (1.0 + 0.10 * progress) if zoom_in else (1.10 - 0.10 * progress)
        chunk_idx = min(int(t / max(chunk_dur, 0.01)), len(chunk_arrays) - 1)
        src = chunk_arrays[chunk_idx]

        crop_w = int(w / scale)
        crop_h = int(h / scale)
        x1 = (w - crop_w) // 2
        y1 = (h - crop_h) // 2
        cropped = Image.fromarray(src[y1 : y1 + crop_h, x1 : x1 + crop_w])
        resized = cropped.resize((TARGET_W, TARGET_H), Image.Resampling.BILINEAR)
        return np.array(resized)

    clip = ImageClip(base_arr).with_duration(duration)
    return clip.transform(lambda get_frame, t: make_frame(t))


def make_copyright_free_bgm(duration: float, mood: str = "upbeat") -> AudioClip:
    """Synthesize a soft, copyright-free ambient chord bed."""
    # Warm C-G-Am-F progression (Hz)
    chords = (
        [(261.63, 329.63, 392.00), (196.00, 246.94, 293.66), (220.00, 261.63, 329.63), (174.61, 220.00, 261.63)]
        if mood == "upbeat"
        else [(220.00, 261.63, 329.63), (174.61, 220.00, 261.63), (261.63, 329.63, 392.00), (196.00, 246.94, 293.66)]
    )

    def make_audio(t):
        t_arr = np.asarray(t, dtype=np.float64)
        chord_idx = (t_arr / 3.0).astype(int) % len(chords)
        sig = np.zeros_like(t_arr)
        for i, chord in enumerate(chords):
            mask = chord_idx == i
            if np.any(mask):
                tm = t_arr[mask]
                val = sum(math.sin(2 * math.pi * f) if False else np.sin(2 * math.pi * f * tm) for f in chord) / 3.0
                # Gentle rhythmic pulse
                pulse = 0.65 + 0.35 * np.sin(2 * math.pi * 1.5 * tm)
                sig[mask] = val * pulse * 0.08
        # Fade out last 1.0 second
        fade = np.clip((duration - t_arr) / 1.0, 0.0, 1.0)
        stereo = np.stack([sig * fade, sig * fade], axis=-1) if t_arr.ndim > 0 else np.array([sig * fade, sig * fade])
        return stereo

    return AudioClip(make_audio, duration=duration, fps=44100)


def build_reel(config_path: Path) -> Path:
    """Build a complete vertical MP4 story reel from a JSON config."""
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    out_dir = Path(cfg["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    output_mp4 = out_dir / cfg["output_filename"]
    voice = cfg.get("voice", "en-US-AndrewNeural")
    rate = cfg.get("rate", "+10%")
    mood = cfg.get("mood", "upbeat")
    scenes = cfg["scenes"]

    scene_clips = []
    temp_audio_files: list[Path] = []

    try:
        for idx, scene in enumerate(scenes, start=1):
            audio_path = out_dir / f"_tmp_{config_path.stem}_scene_{idx}.mp3"
            temp_audio_files.append(audio_path)
            asyncio.run(synthesize_voiceover(scene["narration"], voice, rate, audio_path))

            audio_clip = AudioFileClip(str(audio_path))
            duration = max(audio_clip.duration + 0.18, 2.2)

            base_img = fit_vertical_image(Path(scene["image"]))
            video_clip = make_dynamic_scene_clip(
                base_img=base_img,
                narration=scene["narration"],
                duration=duration,
                zoom_in=(idx % 2 == 1),
            )
            video_clip = video_clip.with_audio(audio_clip)
            scene_clips.append(video_clip)

        final_video = concatenate_videoclips(scene_clips, method="compose")
        bgm = make_copyright_free_bgm(final_video.duration, mood=mood)
        mixed_audio = CompositeAudioClip([final_video.audio, bgm])
        final_video = final_video.with_audio(mixed_audio)

        final_video.write_videofile(
            str(output_mp4),
            fps=FPS,
            codec="libx264",
            audio_codec="aac",
            preset="veryfast",
            threads=4,
            logger=None,
        )
        final_video.close()
    finally:
        for clip in scene_clips:
            try:
                clip.close()
            except Exception:
                pass
        for tmp in temp_audio_files:
            if tmp.exists():
                tmp.unlink()

    return output_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a viral English story reel MP4.")
    parser.add_argument("config", type=Path, help="Path to reel JSON config")
    args = parser.parse_args()
    out = build_reel(args.config)
    print(f"BUILT_REEL: {out}")


if __name__ == "__main__":
    main()
