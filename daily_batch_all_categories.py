"""
Daily Batch Generation - 5 Videos from Each Category
Generates 30 videos total (5 per category) using parallel processing
"""
import subprocess
import sys
from datetime import datetime

# All available categories
CATEGORIES = [
    "geometry",
    "algebra", 
    "probability",
    "number_theory",
    "logic_puzzles",
    "combinatorics"
]

VIDEOS_PER_CATEGORY = 5
WORKERS = 5  # Parallel workers per batch

def print_banner(text):
    print("\n" + "="*70)
    print(text)
    print("="*70 + "\n")

def generate_category_batch(category, count, workers):
    """Generate videos for a specific category"""
    print_banner(f"GENERATING: {category.upper()} ({count} videos)")
    
    cmd = [
        "python",
        "generate_supervised_parallel.py",
        "--count", str(count),
        "--workers", str(workers),
        "--category", category
    ]
    
    print(f"Command: {' '.join(cmd)}\n")
    
    try:
        result = subprocess.run(cmd, check=True)
        print(f"\n[OK] {category} batch completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] {category} batch failed: {e}")
        return False

def main():
    start_time = datetime.now()
    
    print_banner("DAILY BATCH GENERATION - ALL CATEGORIES")
    print(f"Date: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Categories: {len(CATEGORIES)}")
    print(f"Videos per category: {VIDEOS_PER_CATEGORY}")
    print(f"Total videos: {len(CATEGORIES) * VIDEOS_PER_CATEGORY}")
    print(f"Workers per batch: {WORKERS}")
    
    input("\nPress Enter to start generation...")
    
    # Track results
    successful_categories = []
    failed_categories = []
    
    # Generate for each category
    for i, category in enumerate(CATEGORIES, 1):
        print(f"\n[{i}/{len(CATEGORIES)}] Processing category: {category}")
        
        success = generate_category_batch(category, VIDEOS_PER_CATEGORY, WORKERS)
        
        if success:
            successful_categories.append(category)
        else:
            failed_categories.append(category)
    
    # Summary
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print_banner("GENERATION COMPLETE")
    print(f"Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    print(f"Successful categories: {len(successful_categories)}/{len(CATEGORIES)}")
    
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
