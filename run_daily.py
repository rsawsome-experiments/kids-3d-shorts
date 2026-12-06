"""Daily YouTube Shorts Automation Runner (Kids-Only 30-35s 3D Reels).

1. Scores Top 10 Kids Trending Topics & automatically picks the next un-produced topic.
2. Saves each episode in ep01/, ep02/, ... with a fresh MP4, title, description, hashtags & tags.
3. Uses natural neural voiceover + WordBoundary exact-synced fast captions.
4. Updates dashboard stats & logs.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline.reel_builder import build_reel
from pipeline.scenes_kids import get_script_for_topic, render_kids_frame
from pipeline.topic_engine import select_daily_topics


def main() -> None:
    t_start = time.time()
    logs: list[dict] = []

    def log(stage: str, msg: str) -> None:
        entry = {
            "ts": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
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
    ep_dir = ROOT / f"ep{ep_num:02d}"
    log("TOPICS", f"Episode {ep_num:02d} selected: {kids_topic['title']} (score {kids_topic['total_score']})")

    script = get_script_for_topic(kids_topic)
    log("REEL", f"Building fast-paced 3D Kids Reel in {ep_dir.name}/...")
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

    # Record history
    used.add(kids_topic["id"])
    history = {"used_ids": sorted(used), "episode": ep_num, "last_run": dt.date.today().isoformat()}
    history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")

    elapsed = round(time.time() - t_start, 2)
    log("PIPELINE", f"Completed Episode {ep_num:02d} ({kids_meta['duration_sec']}s) in {elapsed}s.")

    stats = {
        "last_run": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "elapsed_seconds": elapsed,
        "daily_target_reels": 1,
        "reels_produced_today": 1,
        "episode": f"ep{ep_num:02d}",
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
