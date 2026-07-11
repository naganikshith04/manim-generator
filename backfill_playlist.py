"""
backfill_playlist.py — Add all already-uploaded YouTube videos to the series playlist.

Usage:
    python backfill_playlist.py           # backfill all videos in uploaded_videos.json
    python backfill_playlist.py --dry-run  # show what would be added, no API calls
    python backfill_playlist.py --list-id PLxxxxxxx  # override playlist ID (skip auto-create)

The script reads output/uploaded_videos.json for problem IDs, then resolves each to
a YouTube video ID via output/uploaded_platforms.json (or asks the YouTube API for
uploads from the channel).  It then bulk-inserts them into the series playlist.
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
sys.path.insert(0, str(Path(__file__).parent))

# Force UTF-8 console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from src.youtube_uploader import YouTubeUploader


def fetch_channel_video_ids(youtube) -> dict:
    """
    Return a map of {title_substring → video_id} for all uploaded Shorts on channel.
    Falls back gracefully; heavy — only called when platform log is missing.
    """
    print("[INFO] Fetching channel uploads from YouTube API...")
    result = {}
    try:
        # Get uploads playlist ID for the authenticated channel
        ch = youtube.channels().list(part="contentDetails", mine=True).execute()
        uploads_pl = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

        # Page through all uploads
        next_page = None
        while True:
            req = youtube.playlistItems().list(
                part="snippet",
                playlistId=uploads_pl,
                maxResults=50,
                pageToken=next_page,
            )
            resp = req.execute()
            for item in resp.get("items", []):
                vid_id = item["snippet"]["resourceId"]["videoId"]
                title = item["snippet"]["title"]
                result[vid_id] = title
            next_page = resp.get("nextPageToken")
            if not next_page:
                break
    except Exception as e:
        print(f"[WARNING] Could not fetch channel uploads: {e}")
    print(f"[INFO] Found {len(result)} videos on channel")
    return result


def main():
    parser = argparse.ArgumentParser(description="Backfill series playlist with existing uploads")
    parser.add_argument("--dry-run", action="store_true", help="Show actions without making API calls")
    parser.add_argument("--list-id", help="Use this playlist ID instead of auto-creating")
    parser.add_argument("--delay", type=float, default=0.5, help="Seconds between API calls (default 0.5)")
    args = parser.parse_args()

    # ── Load state files ──────────────────────────────────────────────────
    uploaded_yt_log = Path("output/uploaded_videos.json")   # list of problem_ids
    platform_log_path = Path("output/uploaded_platforms.json")  # {problem_id: {youtube: vid_id, ...}}

    if not uploaded_yt_log.exists():
        print("[ERROR] output/uploaded_videos.json not found — nothing to backfill")
        sys.exit(1)

    problem_ids = json.loads(uploaded_yt_log.read_text(encoding="utf-8"))
    print(f"[INFO] {len(problem_ids)} problem IDs in uploaded_videos.json")

    # Build problem_id → youtube video_id map from platform log
    pid_to_vid: dict = {}
    if platform_log_path.exists():
        platform_log = json.loads(platform_log_path.read_text(encoding="utf-8"))
        for pid, plat_data in platform_log.items():
            if isinstance(plat_data, dict) and "youtube" in plat_data:
                vid_id = plat_data["youtube"]
                if vid_id and vid_id != True:
                    pid_to_vid[pid] = vid_id

    print(f"[INFO] {len(pid_to_vid)} problem IDs have YouTube video IDs in platform log")

    # ── Authenticate ──────────────────────────────────────────────────────
    if args.dry_run:
        print("\n[DRY RUN] Would authenticate + add videos to playlist")
        print(f"[DRY RUN] Problem IDs to backfill: {len(problem_ids)}")
        resolved = sum(1 for p in problem_ids if p in pid_to_vid)
        unresolved = sum(1 for p in problem_ids if p not in pid_to_vid)
        print(f"[DRY RUN] Already have video IDs: {resolved}")
        print(f"[DRY RUN] Need channel lookup:    {unresolved}")
        print("\n[DRY RUN] No API calls made.")
        return

    print("\n[INFO] Authenticating with YouTube API...")
    uploader = YouTubeUploader(use_ai_metadata=False)

    # ── Resolve missing video IDs via channel uploads ─────────────────────
    if len(pid_to_vid) < len(problem_ids):
        channel_videos = fetch_channel_video_ids(uploader.youtube)
        # channel_videos = {vid_id: title} — we can't easily map to problem_id without
        # knowing the uploaded titles, so we just collect all vid IDs to add to playlist
        all_channel_vid_ids = list(channel_videos.keys())
        print(f"[INFO] Will use all {len(all_channel_vid_ids)} channel videos for backfill")
    else:
        all_channel_vid_ids = list(pid_to_vid.values())

    # ── Get or create playlist ────────────────────────────────────────────
    from upload_all_videos import _load_series_state, _get_series_playlist_name

    if args.list_id:
        playlist_id = args.list_id
        print(f"[INFO] Using provided playlist ID: {playlist_id}")
    else:
        series_state = _load_series_state()
        playlist_name = _get_series_playlist_name(series_state)
        playlist_desc = (
            "30-day math challenge — one YouTube Short per day. "
            "Phase 1: Geometry (Days 1–10), Phase 2: Algebra (Days 11–20), "
            "Phase 3: Probability (Days 21–30)."
        )
        print(f"[INFO] Creating/finding playlist: '{playlist_name}'")
        playlist_id = uploader.get_or_create_series_playlist(
            name=playlist_name, description=playlist_desc
        )

    if not playlist_id:
        print("[ERROR] Could not get/create playlist. Aborting.")
        sys.exit(1)

    print(f"\n[INFO] Target playlist: https://www.youtube.com/playlist?list={playlist_id}")
    print(f"[INFO] Adding {len(all_channel_vid_ids)} videos...\n")

    # ── Add all videos ────────────────────────────────────────────────────
    ok = 0
    fail = 0
    for i, vid_id in enumerate(all_channel_vid_ids, 1):
        print(f"  [{i:3d}/{len(all_channel_vid_ids)}] {vid_id} ... ", end="", flush=True)
        success = uploader.add_video_to_playlist(playlist_id, vid_id)
        if success:
            ok += 1
        else:
            fail += 1
        if args.delay > 0:
            time.sleep(args.delay)

    print(f"\n{'='*60}")
    print(f"Backfill complete: {ok} added, {fail} failed")
    print(f"Playlist: https://www.youtube.com/playlist?list={playlist_id}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
