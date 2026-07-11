"""
Re-upload missed Instagram videos for Days 2 & 3 of the series.
Adds [Day X/30] tag to all captions.

Run: python reupload_ig_missed.py
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from src.instagram_uploader import InstagramUploader
from src.social_metadata_generator import SocialMetadataGenerator

CACHE_FILE    = Path("data/pipeline_v2_cache.json")
PLATFORM_LOG  = Path("output/uploaded_platforms.json")
VIDEOS_DIR    = Path("output/videos")

# Day 2 and Day 3 videos with their correct day numbers
MISSING = [
    # (problem_id, day_number, video_path)
    ("geometry_044", 2, VIDEOS_DIR / "geometry_044" / "geometry_044_final.mp4"),
    ("geometry_057", 3, VIDEOS_DIR / "geometry_057" / "geometry_057_final.mp4"),
    ("geometry_004", 3, VIDEOS_DIR / "geometry_004" / "geometry_004_final.mp4"),
    ("dsa_030",      3, VIDEOS_DIR / "dsa_030"      / "dsa_030_final.mp4"),
    ("dsa_005",      3, VIDEOS_DIR / "dsa_005"      / "dsa_005_final.mp4"),
    ("dsa_027",      3, VIDEOS_DIR / "dsa_027"      / "dsa_027_final.mp4"),
    ("dsa_094",      3, VIDEOS_DIR / "dsa_094"      / "dsa_094_final.mp4"),
]

def load_problem(problem_id: str) -> dict:
    cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    return cache.get(problem_id, {"id": problem_id, "title": problem_id, "hook": problem_id, "category": "math", "problem_statement": ""})

def load_platform_log() -> dict:
    if PLATFORM_LOG.exists():
        return json.loads(PLATFORM_LOG.read_text(encoding="utf-8"))
    return {}

def save_platform_log(log: dict):
    PLATFORM_LOG.parent.mkdir(parents=True, exist_ok=True)
    PLATFORM_LOG.write_text(json.dumps(log, indent=2), encoding="utf-8")

def main():
    ig   = InstagramUploader()
    gen  = SocialMetadataGenerator()
    log  = load_platform_log()

    for problem_id, day, video_path in MISSING:
        print(f"\n{'='*60}")
        print(f"[{problem_id}] Day {day}/30")

        # Skip if already uploaded to Instagram
        already = set(log.get(problem_id, []))
        if "instagram" in already:
            print(f"  ✅ Already on Instagram — skipping")
            continue

        if not video_path.exists():
            print(f"  ❌ Video not found: {video_path}")
            continue

        # Load problem and generate caption
        problem = load_problem(problem_id)
        print(f"  Title: {problem.get('title', problem_id)}")

        # Temporarily set series_state to correct day so the generator uses the right day
        series_state_path = Path("data/series_state.json")
        original_state = json.loads(series_state_path.read_text())
        temp_state = dict(original_state)
        temp_state["day"] = day
        series_state_path.write_text(json.dumps(temp_state, indent=2))

        print("  Generating caption...")
        try:
            caption = gen.generate_instagram_caption(problem)
        finally:
            # Always restore original state
            series_state_path.write_text(json.dumps(original_state, indent=2))

        # Ensure day tag is at the top (generator already adds it, but verify)
        day_tag = f"[Day {day}/30]"
        if not caption.startswith(day_tag):
            caption = f"{day_tag}\n{caption}"

        print(f"  Caption preview: {caption[:120]}...")

        # Upload
        media_id = ig.upload_reel(video_path, caption)
        if media_id:
            already.add("instagram")
            log[problem_id] = list(already)
            save_platform_log(log)
            print(f"  ✅ Instagram published: {media_id}")
        else:
            print(f"  ❌ Upload failed")

        # Pause between uploads to avoid rate limits
        print("  Waiting 30s before next upload...")
        time.sleep(30)

    print(f"\n{'='*60}")
    print("Done! Re-upload complete.")

if __name__ == "__main__":
    main()
