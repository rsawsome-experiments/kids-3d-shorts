"""Google AI Studio (Gemini) Daily Kids Topic & 3D Blueprint Generator.

Uses GEMINI_API_KEY from environment (GitHub Actions Secret or local .env)
to generate 10 brand-new unique Kids Shorts ideas daily, pick #1,
and output a 6-scene 30-35s script + 3D world blueprint.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.error
import urllib.request
from typing import Any


GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-2.5-flash:generateContent"
)

VALID_WORLDS = ("space", "dino", "ocean", "rainbow", "robot", "nature")


def generate_daily_kids_plan(used_titles: list[str]) -> dict[str, Any] | None:
    """Call Gemini API to create 10 unique kids ideas + #1 6-scene 3D script.

    Returns None if GEMINI_API_KEY is not set or the request fails, allowing
    a clean fallback to the local topic bank.
    """
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    today_str = dt.date.today().isoformat()
    avoid_str = ", ".join(used_titles[-30:]) if used_titles else "None"

    prompt = f"""You are a viral YouTube Shorts Kids Entertainment creative director.
Today is {today_str}.
Previously produced titles to NEVER repeat: [{avoid_str}].

Task:
1. Invent 10 brand-new, unique, kid-friendly, high-retention 3D YouTube Shorts ideas (ages 4-10: space, dinosaurs, ocean creatures, rainbows/weather, cute robots, nature/animals, fun science).
2. Score each idea (0-100) on hook_score, curiosity_score, visual_3d_score, retention_score, rpm_score, and compute total_score = round(0.28*hook + 0.22*curiosity + 0.22*visual_3d + 0.18*retention + 0.10*rpm, 2).
3. Select the #1 highest-scoring idea as "selected_topic".
4. Write a snappy 6-scene narration script (~12-15 words per scene, ~80-88 words total so it speaks in 30-35 seconds at lively pace).
5. For each scene, pick the best matching 3D world from ONLY these exact values: {list(VALID_WORLDS)}.

Return ONLY valid JSON (no markdown fences) with this exact structure:
{{
  "top_10_kids": [
    {{
      "id": "slug_id",
      "category": "kids",
      "sub_niche": "e.g. Kids 3D Ocean Adventure",
      "title": "Catchy Kids Short Title",
      "hook": "1-sentence hook",
      "angle": "1-sentence summary",
      "hook_score": 96,
      "curiosity_score": 95,
      "visual_3d_score": 97,
      "retention_score": 95,
      "rpm_score": 88,
      "total_score": 95.32,
      "hashtags": ["#KidsShorts", "#3DAnimation", "#KidsLearning", "#Shorts", "#YouTubeKids"],
      "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"]
    }}
  ],
  "selected_index": 0,
  "world": "ocean",
  "script": [
    {{"scene": 1, "narration": "...", "badge": "SHORT BADGE", "world": "ocean", "motion": "bounce"}},
    {{"scene": 2, "narration": "...", "badge": "SHORT BADGE", "world": "ocean", "motion": "orbit"}},
    {{"scene": 3, "narration": "...", "badge": "SHORT BADGE", "world": "ocean", "motion": "zoom_in"}},
    {{"scene": 4, "narration": "...", "badge": "SHORT BADGE", "world": "ocean", "motion": "orbit"}},
    {{"scene": 5, "narration": "...", "badge": "SHORT BADGE", "world": "ocean", "motion": "bounce"}},
    {{"scene": 6, "narration": "...", "badge": "SHORT BADGE", "world": "ocean", "motion": "zoom_in"}}
  ]
}}"""

    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.9,
            "responseMimeType": "application/json",
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{GEMINI_URL}?key={api_key}",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        plan = json.loads(text)
        if not isinstance(plan.get("top_10_kids"), list) or len(plan["top_10_kids"]) < 1:
            return None
        if not isinstance(plan.get("script"), list) or len(plan["script"]) != 6:
            return None
        # Normalize world names
        default_world = plan.get("world", "space")
        if default_world not in VALID_WORLDS:
            default_world = "space"
        for sc in plan["script"]:
            if sc.get("world") not in VALID_WORLDS:
                sc["world"] = default_world
        return plan
    except (urllib.error.URLError, KeyError, IndexError, ValueError, TimeoutError) as exc:
        print(f"[AI_DIRECTOR] Gemini fallback triggered: {exc}", flush=True)
        return None
