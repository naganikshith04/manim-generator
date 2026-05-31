"""
Daily Batch Generation - 5 Videos Per Day
3 videos from rotating categories + 2 DSA videos (always)
"""
import subprocess
import sys
from datetime import datetime
import json
from pathlib import Path

# Non-DSA categories (for rotation)
ROTATION_CATEGORIES = [
    "geometry",
    "algebra", 
    "probability",
    "number_theory",
    "logic_puzzles",
    "combinatorics",
    "chemistry",
    "physics"
]

# DSA is always included
DSA_CATEGORY = "dsa"

# Configuration
ROTATION_COUNT = 3  # 3 videos from rotating categories
DSA_COUNT = 2       # 2 DSA videos always
TOTAL_DAILY = ROTATION_COUNT + DSA_COUNT  # 5 videos total
WORKERS = 2  # Parallel workers
ROTATION_STATE_FILE = Path("data/rotation_state.json")

def print_banner(text):
    print("\n" + "="*70)
    print(text)
    print("="*70 + "\n")

def load_rotation_state():
    """Load the current rotation index"""
    if ROTATION_STATE_FILE.exists():
        with open(ROTATION_STATE_FILE, 'r') as f:
            data = json.load(f)
            return data.get('current_index', 0)
    return 0

def save_rotation_state(index):
    """Save the current rotation index"""
    ROTATION_STATE_FILE.parent.mkdir(exist_ok=True)
    with open(ROTATION_STATE_FILE, 'w') as f:
        json.dump({'current_index': index}, f, indent=2)

def get_todays_categories():
    """Get 3 categories for today's rotation"""
    current_index = load_rotation_state()
    
    # Get 3 consecutive categories (wrap around if needed)
    selected = []
    for i in range(ROTATION_COUNT):
        idx = (current_index + i) % len(ROTATION_CATEGORIES)
        selected.append(ROTATION_CATEGORIES[idx])
    
    # Update rotation index for next run
    next_index = (current_index + ROTATION_COUNT) % len(ROTATION_CATEGORIES)
    save_rotation_state(next_index)
    
    return selected

def generate_category_batch(category, count, workers, max_retries=3):
    """Generate videos for a specific category with retry logic"""
    print_banner(f"GENERATING: {category.upper()} ({count} video{'s' if count > 1 else ''})")
    
    successful_videos = 0
    attempts = 0
    max_total_attempts = count * max_retries
    
    while successful_videos < count and attempts < max_total_attempts:
        attempts += 1
        remaining = count - successful_videos
        
        print(f"\n[Attempt {attempts}] Generating {remaining} video(s) from {category}...")
        
        cmd = [
            "python",
            "generate_supervised_parallel.py",
            "--count", str(remaining),
            "--workers", str(workers),
            "--category", category
        ]
        
        print(f"Command: {' '.join(cmd)}\n")
        
        try:
            result = subprocess.run(cmd, check=True)
            successful_videos += remaining
            print(f"\n[OK] {category} batch completed successfully!")
            return True, successful_videos
        except subprocess.CalledProcessError as e:
            print(f"\n[WARNING] Attempt {attempts} failed: {e}")
            
            if attempts >= max_total_attempts:
                print(f"\n[ERROR] {category} failed after {attempts} attempts")
                return False, successful_videos
            
            print(f"Retrying... ({max_total_attempts - attempts} attempts remaining)")
    
    return successful_videos == count, successful_videos

def main():
    start_time = datetime.now()
    
    print_banner("DAILY BATCH GENERATION - 5 VIDEOS")
    print(f"Date: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Strategy: {ROTATION_COUNT} rotating + {DSA_COUNT} DSA = {TOTAL_DAILY} videos")
    print(f"Workers: {WORKERS}")
    
    # Get today's categories
    rotation_cats = get_todays_categories()
    all_categories = rotation_cats + [DSA_CATEGORY]
    
    print(f"\nToday's Selection:")
    print(f"  Rotation: {', '.join(rotation_cats)} (1 video each)")
    print(f"  Always: {DSA_CATEGORY} ({DSA_COUNT} videos)")
    print(f"  Total: {TOTAL_DAILY} videos")
    
    input("\nPress Enter to start generation...")
    
    # Track results
    successful_categories = []
    failed_categories = []
    
    total_successful = 0
    video_generation_attempts = {}
    
    # Generate rotation categories (1 video each)
    for i, category in enumerate(rotation_cats, 1):
        print(f"\n[{i}/{len(all_categories)}] Processing: {category} (1 video)")
        
        success, count = generate_category_batch(category, 1, WORKERS)
        total_successful += count
        video_generation_attempts[category] = count
        
        if success:
            successful_categories.append(category)
        else:
            failed_categories.append(category)
            print(f"[WARNING] {category} failed to generate. Will compensate with extra videos.")
    
    # Generate DSA videos (2 videos)
    print(f"\n[{len(rotation_cats)+1}/{len(all_categories)}] Processing: {DSA_CATEGORY} ({DSA_COUNT} videos)")
    success, count = generate_category_batch(DSA_CATEGORY, DSA_COUNT, WORKERS)
    total_successful += count
    video_generation_attempts[DSA_CATEGORY] = count
    
    if success:
        successful_categories.append(f"{DSA_CATEGORY} (x{count})")
    else:
        failed_categories.append(DSA_CATEGORY)
        print(f"[WARNING] {DSA_CATEGORY} failed to generate {DSA_COUNT - count} video(s).")
    
    # GUARANTEE: Keep trying until we get exactly 5 videos
    max_guarantee_attempts = 10
    guarantee_attempt = 0
    
    while total_successful < TOTAL_DAILY and guarantee_attempt < max_guarantee_attempts:
        guarantee_attempt += 1
        needed = TOTAL_DAILY - total_successful
        
        print_banner(f"GUARANTEE MECHANISM: Need {needed} more video(s)")
        print(f"Attempt {guarantee_attempt}/{max_guarantee_attempts}")
        print(f"Trying to generate {needed} video(s) from {DSA_CATEGORY}...")
        
        success, count = generate_category_batch(DSA_CATEGORY, needed, WORKERS)
        total_successful += count
        
        if total_successful >= TOTAL_DAILY:
            print(f"\n[OK] Target achieved! Generated {total_successful} videos total.")
            break
        else:
            print(f"[WARNING] Still need {TOTAL_DAILY - total_successful} more. Retrying...")
    
    if total_successful < TOTAL_DAILY:
        print(f"\n[ERROR] Could not reach target of {TOTAL_DAILY} videos after {guarantee_attempt} guarantee attempts.")
        print(f"Final count: {total_successful} videos")
    
    # Summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print_banner("GENERATION COMPLETE")
    print(f"Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    print(f"Videos generated: {total_successful}/{TOTAL_DAILY}")
    print(f"Successful categories: {len(successful_categories)}/{len(all_categories)}")
    
    if successful_categories:
        print("\n[OK] Successful:")
        for cat in successful_categories:
            print(f"  - {cat}")
    
    if failed_categories:
        print("\n[ERROR] Failed:")
        for cat in failed_categories:
            print(f"  - {cat}")
    
    # Ask about upload
    if successful_categories:
        print("\n" + "="*70)
        response = input("\nUpload all videos to YouTube? (y/n): ")
        
        if response.lower() == 'y':
            print("\nUploading to YouTube...")
            
            privacy = input("Privacy (public/unlisted/private) [public]: ").strip().lower()
            if not privacy:
                privacy = "public"
            
            cmd = ["python", "upload_all_videos.py", "--privacy", privacy]
            
            try:
                subprocess.run(cmd, check=True)
                print("\n[OK] Upload complete!")
            except subprocess.CalledProcessError as e:
                print(f"\n[ERROR] Upload failed: {e}")
        else:
            print("\nVideos saved locally. Upload later with:")
            print("  python upload_all_videos.py --privacy public")
    
    print("\n" + "="*70)
    print("DAILY BATCH COMPLETE")
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Operation interrupted by user")
        sys.exit(1)
