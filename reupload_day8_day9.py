"""
Backfill Instagram for Day 8 & Day 9 videos (geo_004, geo_024, geometry_025).
YouTube was uploaded successfully; IG failed due to the token/API bug now fixed.

Run: python reupload_day8_day9.py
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

CACHE_FILE   = Path("data/pipeline_v2_cache.json")
PLATFORM_LOG = Path("output/uploaded_platforms.json")
VIDEOS_DIR   = Path("output/videos")

# Day 8 and Day 9 videos that made it to YouTube but not Instagram
MISSING = [
    ("geo_004",       8, VIDEOS_DIR / "geo_004"       / "geo_004_final.mp4"),
    ("geo_024",       9, VIDEOS_DIR / "geo_024"       / "geo_024_final.mp4"),
    ("geometry_025",  9, VIDEOS_DIR / "geometry_025"  / "geometry_025_final.mp4"),
]

def load_cache():
    return json.loads(CACHE_FILE.read_text(encoding="utf-8"))

def load_platform_log():
    if PLATFORM_LOG.exists():
        return json.loads(PLATFORM_LOG.read_text(encoding="utf-8"))
    return {}

def save_platform_log(log):
    PLATFORM_LOG.parent.mkdir(parents=True, exist_ok=True)
    PLATFORM_LOG.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")

def main():
    ig    = InstagramUploader(channel_name="math")
    gen   = SocialMetadataGenerator()
    cache = load_cache()
    log   = load_platform_log()

    for problem_id, day, video_path in MISSING:
        print(f"\n{'='*60}")
        print(f"[{problem_id}] Day {day}/30")

        if not video_path.exists():
            print(f"  ⚠️  Video file not found: {video_path} — skipping")
            continue

        if "instagram" in log.get(problem_id, []):
            print(f"  ✅ Already on Instagram — skipping")
            continue

        problem = cache.get(problem_id, {
            "id": problem_id, "title": problem_id,
            "hook": problem_id, "category": "geometry",
            "problem_statement": ""
        })

        # Generate caption with Day tag
        try:
            meta = gen.generate(problem, platforms=["instagram"])
            caption = meta.get("instagram", {}).get("caption", "")
        except Exception as e:
            print(f"  ⚠️  Metadata gen failed ({e}), using fallback caption")
            title = problem.get("title", problem_id)
            caption = f"[Day {day}/30] {title} 🤯\n\n#Shorts #Math #MathShorts #Geometry #Learning"

        # Inject [Day X/30] prefix if not already present
        if f"[Day {day}/30]" not in caption:
            caption = f"[Day {day}/30] " + caption

        print(f"  Title : {problem.get('title', problem_id)}")
        print(f"  Video : {video_path}")
        print(f"  Caption preview: {caption[:80]}...")

        media_id = ig.upload_reel(video_path, caption)
        if media_id:
            print(f"  ✅ Instagram published — Media ID: {media_id}")
            platforms = log.get(problem_id, [])
            if "instagram" not in platforms:
                platforms.append("instagram")
            log[problem_id] = platforms
            save_platform_log(log)
        else:
            print(f"  ❌ Instagram upload failed for {problem_id}")

        print("  Sleeping 30s before next upload...")
        time.sleep(30)

    print(f"\n{'='*60}")
    print("Done.")

if __name__ == "__main__":
    main()
