"""Daily YouTube Shorts Automation Runner (AI-Powered Kids 30-35s 3D Reels).

1. Uses Google AI Studio (GEMINI_API_KEY) to invent 10 unique Kids ideas daily & pick #1
   with a custom 6-scene script & 3D world blueprint (falls back to local bank if offline).
2. Saves each new episode in a timestamped folder (dd-mm-yy-hh-mm-ss, IST).
3. After rendering succeeds, removes previous day's episode folders & _build_ temp files.
4. Updates dashboard stats, topics, and logs.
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

from pipeline.ai_director import generate_daily_kids_plan
from pipeline.reel_builder import build_reel
from pipeline.scenes_kids import get_script_for_topic, make_kids_frame_fn
from pipeline.topic_engine import select_daily_topics

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TS_FOLDER_RE = re.compile(r"^\d{2}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}$")
EP_FOLDER_RE = re.compile(r"^ep\d+$")


def _cleanup_old_episodes(keep_folder_name: str) -> list[str]:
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
    history = (
        json.loads(history_path.read_text(encoding="utf-8"))
        if history_path.exists()
        else {"used_ids": [], "used_titles": [], "episode": 0}
    )

    used_ids = set(history.get("used_ids", []))
    used_titles: list[str] = list(history.get("used_titles", []))

    log("AI_TOPICS", "Generating 10 unique Kids Trending ideas via Gemini AI Studio...")
    ai_plan = generate_daily_kids_plan(used_titles)

    if ai_plan is not None:
        top10 = sorted(ai_plan["top_10_kids"], key=lambda x: x.get("total_score", 0), reverse=True)[:10]
        kids_topic = top10[0]
        script = ai_plan["script"]
        topics = {
            "generated_at": now_ist.isoformat(),
            "date_local": now_ist.strftime("%Y-%m-%d"),
            "source": "gemini-2.5-flash",
            "top_10_kids": top10,
            "selected": {"kids": kids_topic},
        }
        (out_dir / "daily_topics.json").write_text(json.dumps(topics, indent=2), encoding="utf-8")
        log("AI_TOPICS", f"Gemini selected #1: {kids_topic['title']} (score {kids_topic['total_score']})")
    else:
        log("TOPICS", "GEMINI_API_KEY not set or unavailable; using local Top 10 Kids fallback...")
        topics = select_daily_topics(out_dir / "daily_topics.json")
        top10 = topics["top_10_kids"]
        candidates = [t for t in top10 if t["id"] not in used_ids]
        if not candidates:
            used_ids.clear()
            candidates = top10
        kids_topic = candidates[0]
        script = get_script_for_topic(kids_topic)
        log("TOPICS", f"Selected #1: {kids_topic['title']} (score {kids_topic['total_score']})")

    ep_num = int(history.get("episode", 0)) + 1
    folder_name = now_ist.strftime("%d-%m-%y-%H-%M-%S")
    ep_dir = ROOT / folder_name

    log("REEL", f"Building fast-paced 3D Kids Reel in {folder_name}/...")
    frame_fn = make_kids_frame_fn(script)
    kids_meta = build_reel(
        name=kids_topic["id"],
        scenes=script,
        frame_fn=frame_fn,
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

    for build_tmp in ep_dir.glob("_build_*"):
        shutil.rmtree(build_tmp, ignore_errors=True)

    removed = _cleanup_old_episodes(keep_folder_name=folder_name)
    if removed:
        log("CLEANUP", f"Deleted previous episode folder(s): {', '.join(removed)}")

    used_ids.add(kids_topic["id"])
    used_titles.append(kids_topic["title"])
    history = {
        "used_ids": sorted(used_ids),
        "used_titles": used_titles[-100:],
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
