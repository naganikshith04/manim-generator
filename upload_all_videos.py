"""
Upload all rendered videos to YouTube
Scans output/videos/ and uploads MP4 files with proper metadata
"""
import json
from pathlib import Path
from src.youtube_uploader import YouTubeUploader
from src.channel_router import channel_for_problem
import sys
# Force UTF-8 on Windows stdout/stderr to avoid charmap errors with emoji
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def load_problem_metadata(problem_id: str) -> dict:
    """Load problem metadata - checks pipeline v2 cache first, then problems.json"""

    # 1. Check v2 pipeline cache (AI-generated problems)
    cache_file = Path("data/pipeline_v2_cache.json")
    if cache_file.exists():
        try:
            cache = json.loads(cache_file.read_text(encoding="utf-8"))
            if problem_id in cache:
                return cache[problem_id]
        except Exception:
            pass

    # 2. Check static problems.json
    problems_file = Path("data/problems.json")
    if problems_file.exists():
        with open(problems_file, 'r') as f:
            problems = json.load(f)
        for problem in problems:
            if problem['id'] == problem_id:
                return problem

    # 3. Bare fallback — no problem_id in title
    return {
        'id': problem_id,
        'title': 'Math Challenge',
        'hook': 'Can you solve this math puzzle?',
        'category': 'mathematics',
        'difficulty': 'medium',
        'problem_statement': 'A challenging math problem.',
        'answer': 'Watch the video to find out!',
        'tags': ['math', 'education', 'problem-solving']
    }

# ── Series / playlist helpers ──────────────────────────────────────────────────
def _load_series_state(channel: str = "math") -> dict:
    fname = f"series_state_{channel}.json" if channel != "math" else "series_state.json"
    path = Path("data") / fname
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _get_series_playlist_name(state: dict, channel: str = "math") -> str:
    """Return a stable playlist name derived from the series state and channel."""
    channel_labels = {
        "math": "Math Shorts",
        "cs":   "CS Shorts",
        "ai":   "AI Shorts",
    }
    label = channel_labels.get(channel, "Shorts")
    started = state.get("started", "")
    if started:
        try:
            from datetime import datetime
            dt = datetime.strptime(started, "%Y-%m-%d")
            month_year = dt.strftime("%b %Y")
            return f"30 Days of {label} — {month_year}"
        except Exception:
            pass
    return f"30 Days of {label}"


def find_videos_to_upload():
    """Find all MP4 files in output/videos/ that haven't been uploaded"""
    videos_dir = Path("output/videos")
    uploaded_log = Path("output/uploaded_videos.json")
    
    if not videos_dir.exists():
        print("No videos directory found!")
        return []
    
    # Load already uploaded videos
    uploaded = []
    if uploaded_log.exists():
        with open(uploaded_log, 'r') as f:
            uploaded = json.load(f)
    
    # Find all videos
    all_videos = []
    for video_folder in videos_dir.iterdir():
        if video_folder.is_dir():
            # Look for MP4 files in subdirectories
            for video_file in video_folder.glob("*.mp4"):
                problem_id = video_folder.name
                if problem_id not in uploaded:
                    all_videos.append((video_file, problem_id))
    
    # Also check for videos directly in videos folder
    for video_file in videos_dir.glob("*.mp4"):
        problem_id = video_file.stem
        if problem_id not in uploaded:
            all_videos.append((video_file, problem_id))
    
    return all_videos

def upload_videos(privacy_status='unlisted', dry_run=False, use_ai_metadata=True):
    """
    Upload all videos to YouTube
    
    Args:
        privacy_status: 'public', 'unlisted', or 'private'
        dry_run: If True, just list videos without uploading
        use_ai_metadata: If True, use Claude AI to generate optimized titles/descriptions
    """
    print("=" * 70)
    print("YouTube Video Uploader")
    if use_ai_metadata:
        print("🤖 AI Metadata Generation: ENABLED")
    print("=" * 70)
    
    # Find videos to upload
    videos = find_videos_to_upload()
    
    if not videos:
        print("\n✓ No new videos to upload!")
        return
    
    print(f"\nFound {len(videos)} video(s) to upload:\n")
    for video_path, problem_id in videos:
        try:
            print(f"  [VIDEO] {problem_id}: {video_path.name}")
        except UnicodeEncodeError:
            print(f"  [VIDEO] {problem_id}: {video_path.name}".encode('ascii', 'replace').decode('ascii'))
    
    if dry_run:
        print("\n(Dry run - no upload performed)")
        return
    
    # Confirm upload
    print(f"\nPrivacy status: {privacy_status}")
    response = input("\nProceed with upload? (y/n): ")
    if response.lower() != 'y':
        print("Upload cancelled.")
        return
    
    # Initialize uploader
    try:
        uploader = YouTubeUploader(use_ai_metadata=use_ai_metadata)
    except Exception as e:
        print(f"\n✗ Failed to initialize YouTube uploader: {e}")
        print("\nMake sure you have:")
        print("1. client_secrets.json in project root")
        print("2. Run python src/youtube_uploader.py first to authenticate")
        return
    
    # Upload each video
    uploaded_ids = []
    failed = []
    
    for i, (video_path, problem_id) in enumerate(videos, 1):
        print(f"\n{'='*70}")
        print(f"Uploading {i}/{len(videos)}: {problem_id}")
        print(f"{'='*70}")
        
        # Load problem metadata
        problem = load_problem_metadata(problem_id)
        
        try:
            video_id = uploader.upload_video(video_path, problem)
            
            if video_id:
                uploaded_ids.append(problem_id)
                print(f"✓ Successfully uploaded: https://youtube.com/shorts/{video_id}")
            else:
                failed.append(problem_id)
                print(f"✗ Upload failed for {problem_id}")
                
        except Exception as e:
            print(f"✗ Error uploading {problem_id}: {e}")
            failed.append(problem_id)
    
    # Save upload log
    uploaded_log = Path("output/uploaded_videos.json")
    all_uploaded = []
    if uploaded_log.exists():
        with open(uploaded_log, 'r') as f:
            all_uploaded = json.load(f)
    
    all_uploaded.extend(uploaded_ids)
    
    with open(uploaded_log, 'w') as f:
        json.dump(all_uploaded, f, indent=2)
    
    # Summary
    print(f"\n{'='*70}")
    print("Upload Summary")
    print(f"{'='*70}")
    print(f"✓ Successful: {len(uploaded_ids)}/{len(videos)}")
    if failed:
        print(f"✗ Failed: {len(failed)}")
        print("  Failed IDs:", ", ".join(failed))
    print(f"{'='*70}\n")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Upload videos to YouTube')
    parser.add_argument('--privacy', choices=['public', 'unlisted', 'private'],
                       default='unlisted', help='Privacy status for uploads')
    parser.add_argument('--dry-run', action='store_true',
                       help='List videos without uploading')
    parser.add_argument('--no-ai', action='store_true',
                       help='Disable AI metadata generation (use basic titles)')
    
    args = parser.parse_args()
    
    upload_videos(privacy_status=args.privacy, dry_run=args.dry_run, 
                 use_ai_metadata=not args.no_ai)

def upload_videos_batch(video_files=None, privacy='public', privacy_status=None, category=None, dry_run=False, use_ai_metadata=True) -> int:
    """
    Non-interactive batch upload for automated pipelines.
    video_files: list of paths (optional; if None, auto-discovers)
    Returns: number of videos successfully uploaded.
    """
    effective_privacy = privacy_status or privacy or 'public'

    if video_files:
        videos = [(Path(p), Path(p).parent.name) for p in video_files if Path(p).exists()]
    else:
        videos = find_videos_to_upload()

    if not videos:
        print("No videos to upload.")
        return 0

    if dry_run:
        print(f"(dry run) Would upload {len(videos)} video(s)")
        return len(videos)

    try:
        uploader = YouTubeUploader(use_ai_metadata=use_ai_metadata)
    except Exception as e:
        print(f"Failed to initialize YouTube uploader: {e}")
        return 0

    uploaded = 0
    for video_path, problem_id in videos:
        problem = load_problem_metadata(problem_id)
        try:
            vid_id = uploader.upload_video(video_path, problem)
            if vid_id:
                uploaded += 1
                print(f"Uploaded: https://youtube.com/shorts/{vid_id}")
            else:
                print(f"Upload failed: {problem_id}")
        except Exception as e:
            print(f"Error uploading {problem_id}: {e}")

    uploaded_log = Path("output/uploaded_videos.json")
    all_uploaded = []
    if uploaded_log.exists():
        with open(uploaded_log) as f:
            all_uploaded = json.load(f)
    all_uploaded.extend([vid for _, vid in videos[:uploaded]])
    with open(uploaded_log, 'w') as f:
        json.dump(all_uploaded, f, indent=2)

    return uploaded


def upload_multi_platform_batch(
    video_files=None,
    problems=None,
    platforms=None,
    privacy="public",
    dry_run=False,
) -> int:
    """
    Upload to one or more platforms: youtube, instagram, tiktok.
    Returns total successful uploads across all platforms.
    """
    from src.social_metadata_generator import SocialMetadataGenerator

    platforms = platforms or ["youtube"]
    if video_files:
        videos = [(Path(p), Path(p).parent.name) for p in video_files if Path(p).exists()]
    else:
        videos = find_videos_to_upload()

    if not videos:
        print("No videos to upload.")
        return 0

    if dry_run:
        print(f"(dry run) Would upload {len(videos)} video(s) to: {', '.join(platforms)}")
        return len(videos)

    # Load per-platform upload log
    platform_log_path = Path("output/uploaded_platforms.json")
    platform_log: dict = {}
    if platform_log_path.exists():
        try:
            platform_log = json.loads(platform_log_path.read_text(encoding="utf-8"))
        except Exception:
            platform_log = {}

    # Build problem map (index by problem_id for fast lookup)
    problem_map: dict = {}
    if problems:
        for p in problems:
            problem_map[p["id"]] = p

    meta_gen = None  # lazy-init only if instagram/tiktok requested

    total_uploaded = 0

    for video_path, problem_id in videos:
        problem = problem_map.get(problem_id) or load_problem_metadata(problem_id)
        already = set(platform_log.get(problem_id, []))

        # Resolve channel for this problem (math / cs / ai)
        channel = channel_for_problem(problem)

        for platform in platforms:
            if platform in already:
                print(f"[{platform.upper()}] Already uploaded: {problem_id} — skipping")
                continue

            success = False

            # ── YouTube ──────────────────────────────────────────────────
            if platform == "youtube":
                try:
                    uploader = YouTubeUploader(use_ai_metadata=True, channel_name=channel)
                    vid_id = uploader.upload_video(video_path, problem)
                    if vid_id:
                        print(f"[YT] Uploaded: https://youtube.com/shorts/{vid_id}")
                        success = True
                        # ── Add to series playlist ───────────────────────
                        try:
                            series_state = _load_series_state(channel)
                            phase = series_state.get("phase", "")
                            day  = series_state.get("day", 0)
                            playlist_name = _get_series_playlist_name(series_state, channel)
                            playlist_key = f"series_playlist_id_{channel}" if channel != "math" else "series_playlist_id"
                            channel_descs = {
                                "math": (
                                    "30-day math challenge — one YouTube Short per day. "
                                    "Phase 1: Geometry (Days 1–10), Phase 2: Algebra (Days 11–20), "
                                    "Phase 3: Probability (Days 21–30)."
                                ),
                                "cs": (
                                    "30-day CS challenge — one YouTube Short per day covering "
                                    "data structures, algorithms, and computer science fundamentals."
                                ),
                                "ai": (
                                    "30-day AI challenge — one YouTube Short per day covering "
                                    "machine learning, neural networks, transformers, and LLMs."
                                ),
                            }
                            playlist_desc = channel_descs.get(channel, "30-day challenge — one YouTube Short per day.")
                            pl_id = uploader.get_or_create_series_playlist(
                                name=playlist_name, description=playlist_desc, key=playlist_key
                            )
                            if pl_id:
                                uploader.add_video_to_playlist(pl_id, vid_id)
                            # ── Increment day counter ────────────────────
                            try:
                                _fname = f"series_state_{channel}.json" if channel != "math" else "series_state.json"
                                _sp = Path("data") / _fname
                                if _sp.exists():
                                    _st = json.loads(_sp.read_text(encoding="utf-8"))
                                    _st["day"] = _st.get("day", 0) + 1
                                    _sp.write_text(json.dumps(_st, indent=2), encoding="utf-8")
                                    print(f"[Series] {channel} day → {_st['day']}")
                            except Exception as de:
                                print(f"[Series] Day increment skipped: {de}")
                        except Exception as pe:
                            print(f"[YT] Playlist add skipped: {pe}")
                except Exception as e:
                    print(f"[YT] Error: {e}")

            # ── Instagram ────────────────────────────────────────────────
            elif platform == "instagram":
                try:
                    from src.instagram_uploader import InstagramUploader
                    if meta_gen is None:
                        meta_gen = SocialMetadataGenerator()
                    caption = meta_gen.generate_instagram_caption(problem)
                    ig = InstagramUploader(channel_name=channel)
                    media_id = ig.upload_reel(video_path, caption)
                    if media_id:
                        print(f"[IG] Uploaded: {media_id}")
                        success = True
                except Exception as e:
                    print(f"[IG] Error: {e}")

            # ── TikTok ───────────────────────────────────────────────────
            elif platform == "tiktok":
                try:
                    from src.tiktok_uploader import TikTokUploader
                    if meta_gen is None:
                        meta_gen = SocialMetadataGenerator()
                    caption = meta_gen.generate_tiktok_caption(problem)
                    tt = TikTokUploader()
                    pub_id = tt.upload_video(video_path, caption)
                    if pub_id:
                        print(f"[TT] Uploaded: {pub_id}")
                        success = True
                except Exception as e:
                    print(f"[TT] Error: {e}")

            if success:
                total_uploaded += 1
                already.add(platform)
                platform_log[problem_id] = list(already)

        # Persist after each video to survive partial runs
        platform_log_path.parent.mkdir(parents=True, exist_ok=True)
        platform_log_path.write_text(json.dumps(platform_log, indent=2), encoding="utf-8")

    # Keep legacy uploaded_videos.json in sync for YouTube
    if "youtube" in platforms:
        yt_log = Path("output/uploaded_videos.json")
        uploaded_ids = []
        if yt_log.exists():
            try:
                uploaded_ids = json.loads(yt_log.read_text())
            except Exception:
                pass
        new_yt = [
            pid for pid, plats in platform_log.items()
            if "youtube" in plats and pid not in uploaded_ids
        ]
        uploaded_ids.extend(new_yt)
        yt_log.write_text(json.dumps(uploaded_ids, indent=2))

    print(f"\n✅ Multi-platform upload done: {total_uploaded} total uploads")
    return total_uploaded


if __name__ == "__main__":
    main()
