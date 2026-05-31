"""
Upload all rendered videos to YouTube
Scans output/videos/ and uploads MP4 files with proper metadata
"""
import json
from pathlib import Path
from src.youtube_uploader import YouTubeUploader
import sys

def load_problem_metadata(problem_id: str) -> dict:
    """Load problem metadata from problems.json"""
    problems_file = Path("data/problems.json")
    
    if not problems_file.exists():
        return {
            'id': problem_id,
            'title': f'Math Problem {problem_id}',
            'category': 'mathematics',
            'difficulty': 'medium',
            'answer': 'See video for solution',
            'tags': ['math', 'education', 'problem-solving']
        }
    
    with open(problems_file, 'r') as f:
        problems = json.load(f)
    
    # Find matching problem
    for problem in problems:
        if problem['id'] == problem_id:
            return problem
    
    # Return default if not found
    return {
        'id': problem_id,
        'title': f'Math Problem {problem_id}',
        'category': 'mathematics',
        'difficulty': 'medium',
        'answer': 'See video for solution',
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
        print(f"  📹 {problem_id}: {video_path.name}")
    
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

if __name__ == "__main__":
    main()
