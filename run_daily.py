"""Daily YouTube Shorts Automation Runner (Kids-Only 30-35s 3D Reels).

1. Scores Top 10 Kids Trending Topics & automatically picks the next un-produced topic.
2. Saves each new episode in a timestamped folder (dd-mm-yy-hh-mm-ss, IST).
3. After rendering succeeds, removes previous day's episode folders & _build_ temp files to save space.
4. Updates dashboard stats & logs.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline.reel_builder import build_reel
from pipeline.scenes_kids import get_script_for_topic, render_kids_frame
from pipeline.topic_engine import select_daily_topics

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TS_FOLDER_RE = re.compile(r"^\d{2}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}$")
EP_FOLDER_RE = re.compile(r"^ep\d+$")


def _cleanup_old_episodes(keep_folder_name: str) -> list[str]:
    """Delete previous episode folders (epXX or dd-mm-yy-hh-mm-ss) except keep_folder_name."""
    removed: list[str] = []
    for item in ROOT.iterdir():
        if not item.is_dir() or item.name == keep_folder_name:
            continue
        if EP_FOLDER_RE.match(item.name) or TS_FOLDER_RE.match(item.name):
            shutil.rmtree(item, ignore_errors=True)
            removed.append(item.name)
    return removed


def main() -> None:
    t_start = time.time()
    logs: list[dict] = []
    now_ist = dt.datetime.now(IST)

    def log(stage: str, msg: str) -> None:
        entry = {
            "ts": dt.datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S"),
            "stage": stage,
            "status": "OK",
            "message": msg,
        }
        logs.append(entry)
        print(f"[{entry['ts']}] [{stage}] {msg}", flush=True)

    out_dir = ROOT / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    history_path = out_dir / "history.json"
    history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {"used_ids": [], "episode": 0}

    log("TOPICS", "Scoring Top 10 Kids Trending Topics...")
    topics = select_daily_topics(out_dir / "daily_topics.json")
    top10 = topics["top_10_kids"]

    # Pick next un-used topic from Top 10 (reset cycle once all 10 are produced)
    used = set(history.get("used_ids", []))
    candidates = [t for t in top10 if t["id"] not in used]
    if not candidates:
        used.clear()
        candidates = top10

    kids_topic = candidates[0]
    ep_num = int(history.get("episode", 0)) + 1
    folder_name = now_ist.strftime("%d-%m-%y-%H-%M-%S")
    ep_dir = ROOT / folder_name
    log("TOPICS", f"Episode {ep_num:02d} ({folder_name}) selected: {kids_topic['title']} (score {kids_topic['total_score']})")

    script = get_script_for_topic(kids_topic)
    log("REEL", f"Building fast-paced 3D Kids Reel in {folder_name}/...")
    kids_meta = build_reel(
        name=kids_topic["id"],
        scenes=script,
        frame_fn=render_kids_frame,
        voice="en-US-AvaMultilingualNeural",
        rate="+12%",
        mood="playful",
        accent_rgb=(90, 225, 255),
        ep_dir=ep_dir,
        topic_meta=kids_topic,
    )
    log(
        "REEL",
        f"Rendered {kids_meta['video_file']} ({kids_meta['duration_sec']}s, "
        f"{kids_meta['total_frames']} frames @ {kids_meta['fps']}fps)",
    )

    # Remove _build_* temp audio folder inside new episode to keep repo small
    for build_tmp in ep_dir.glob("_build_*"):
        shutil.rmtree(build_tmp, ignore_errors=True)

    # Delete previous day's episode folders now that the new reel succeeded
    removed = _cleanup_old_episodes(keep_folder_name=folder_name)
    if removed:
        log("CLEANUP", f"Deleted previous episode folder(s): {', '.join(removed)}")

    # Record history
    used.add(kids_topic["id"])
    history = {
        "used_ids": sorted(used),
        "episode": ep_num,
        "last_folder": folder_name,
        "last_run": now_ist.strftime("%Y-%m-%d"),
    }
    history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")

    elapsed = round(time.time() - t_start, 2)
    log("PIPELINE", f"Completed {folder_name}/ ({kids_meta['duration_sec']}s) in {elapsed}s.")

    stats = {
        "last_run": now_ist.strftime("%Y-%m-%d %H:%M:%S IST"),
        "elapsed_seconds": elapsed,
        "daily_target_reels": 1,
        "reels_produced_today": 1,
        "episode": folder_name,
        "total_frames_rendered": kids_meta["total_frames"],
        "resolution": "1080x1920",
        "fps": 30,
        "duration_each_sec": kids_meta["duration_sec"],
        "cost_usd": 0.0,
        "reels": [kids_meta],
        "logs": logs,
    }
    (out_dir / "daily_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    (ep_dir / "topics_report.json").write_text(json.dumps(topics, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
