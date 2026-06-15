"""
Upload all rendered videos to YouTube
Scans output/videos/ and uploads MP4 files with proper metadata
"""
import json
from pathlib import Path
from src.youtube_uploader import YouTubeUploader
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


if __name__ == "__main__":
    main()
